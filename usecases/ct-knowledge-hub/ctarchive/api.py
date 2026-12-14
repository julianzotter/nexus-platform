"""Loopback-only, read-only HTTP adapter for the archive's shared query core."""
from __future__ import annotations

import argparse
import os
import sqlite3
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse

from .core import ArchiveStore

STATIC = Path(__file__).parent / "static"


def create_app(db_path: str | Path, archive_root: str | Path | None = None, port: int = 8787) -> FastAPI:
    db_path = Path(db_path).expanduser().resolve()
    archive_root = Path(archive_root).expanduser().resolve() if archive_root else None
    app = FastAPI(title="c’t · Lokales Archiv", version="1.0.0", docs_url=None,
                  redoc_url=None, openapi_url="/api/openapi.json")
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    allowed_origins = {f"http://{host}" for host in allowed_hosts}

    @app.middleware("http")
    async def local_boundary(request: Request, call_next):
        if request.headers.get("host", "").lower() not in allowed_hosts:
            return JSONResponse({"detail": "Host nicht freigegeben."}, status_code=421)
        origin = request.headers.get("origin")
        if origin is not None and origin not in allowed_origins:
            return JSONResponse({"detail": "Origin nicht freigegeben."}, status_code=403)
        if request.headers.get("sec-fetch-site") == "cross-site":
            return JSONResponse({"detail": "Cross-site-Zugriff nicht freigegeben."}, status_code=403)
        if request.method not in {"GET", "HEAD"}:
            return JSONResponse({"detail": "Dieser Dienst erlaubt nur Lesen."}, status_code=405)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; connect-src 'self'; frame-src 'self'; "
            "object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
        )
        response.headers["Cache-Control"] = "no-store"
        return response

    def run(method: str, *args, **kwargs):
        if not db_path.is_file():
            raise HTTPException(503, "Datenbank fehlt. Zuerst den lokalen Import ausführen.")
        store = None
        try:
            store = ArchiveStore(db_path, archive_root=archive_root, readonly=True)
            return method(store, *args, **kwargs) if callable(method) else getattr(store, method)(*args, **kwargs)
        except KeyError:
            raise HTTPException(404, "Eintrag nicht vorhanden.") from None
        except FileNotFoundError:
            raise HTTPException(404, "Lokale Quelldatei nicht vorhanden.") from None
        except PermissionError:
            raise HTTPException(403, "Quelldatei liegt außerhalb des freigegebenen Archivordners.") from None
        except ValueError as exc:
            if str(exc) == "Unsupported archive database schema":
                raise HTTPException(503, "Schema der Archivdatenbank nicht kompatibel.") from exc
            raise HTTPException(400, "Ungültige Suchparameter oder Quellenzuordnung.") from exc
        except sqlite3.DatabaseError as exc:
            raise HTTPException(503, "Archivdatenbank nicht lesbar oder Schema nicht kompatibel.") from exc
        finally:
            if store is not None and callable(getattr(store, "close", None)):
                store.close()

    @app.get("/")
    def homepage():
        return FileResponse(STATIC / "index.html", media_type="text/html")

    @app.get("/dashboard.js")
    def javascript():
        return FileResponse(STATIC / "dashboard.js", media_type="text/javascript")

    @app.get("/orbit-graph.js")
    def graph_javascript():
        return FileResponse(STATIC / "orbit-graph.js", media_type="text/javascript")

    @app.get("/dashboard.css")
    def stylesheet():
        path = STATIC / "dashboard.css"
        if not path.is_file():
            raise HTTPException(404)
        return FileResponse(path, media_type="text/css")

    @app.get("/api/issues")
    def issues(year: Annotated[int | None, Query(ge=1900, le=2200)] = None, nexus_only: bool = False):
        return run("list_issues", year=year, nexus_only=nexus_only)

    @app.get("/api/search")
    def search(q: Annotated[str, Query(max_length=400)] = "",
               year: Annotated[int | None, Query(ge=1900, le=2200)] = None,
               issue: Annotated[int | None, Query(ge=1, le=99)] = None,
               section: Annotated[str | None, Query(max_length=160)] = None,
               limit: Annotated[int, Query(ge=1, le=100)] = 20,
               offset: Annotated[int, Query(ge=0, le=1000000)] = 0,
               nexus_only: bool = False,
               coverage: Literal["all", "metadata", "fulltext"] = "all",
               domain: Annotated[str | None, Query(max_length=100)] = None):
        if domain:
            from .graph import search_domain
            return run(search_domain, domain, query=q, year=year, issue=issue,
                       nexus_only=nexus_only, coverage=coverage, limit=limit, offset=offset, section=section)
        return run("search_articles", query=q, year=year, issue=issue, section=section,
                   limit=limit, offset=offset, nexus_only=nexus_only, coverage=coverage)

    @app.get("/api/stats")
    def statistics():
        return run("get_statistics")

    @app.get("/api/health")
    def health():
        statistics = run("get_statistics")
        return {"api": "ok", "database": "ready", "read_only": True,
                "records": statistics["records"], "mcp": "not_monitored"}

    @app.get("/api/mcp/status")
    async def mcp_status():
        if not db_path.is_file():
            raise HTTPException(503, "Datenbank fehlt.")
        from .mcp_server import create_server
        server = create_server(db_path, archive_root if archive_root and archive_root.is_dir() else None)
        tools = await server.list_tools()
        return {"configured": True, "transport": "stdio", "runtime_status": "not_tested",
                "tools": [{"name": t.name, "description": t.description,
                           "input_schema": t.inputSchema,
                           "annotations": t.annotations.model_dump() if t.annotations else {}}
                          for t in tools],
                "message": "MCP-Werkzeuge aus dem SDK registriert. Die HTTP-API überwacht keine MCP-Clientverbindung."
                }

    @app.get("/api/graph")
    def graph(q: Annotated[str, Query(max_length=400)] = "",
              year: Annotated[int | None, Query(ge=1900, le=2200)] = None,
              issue: Annotated[int | None, Query(ge=1, le=99)] = None,
              nexus_only: bool = False):
        from .graph import graph_summary
        return run(graph_summary, query=q, year=year, issue=issue, nexus_only=nexus_only)

    @app.get("/api/graph/{article_id}")
    def article_graph(article_id: str):
        from .graph import graph_context
        result = run(graph_context, article_id)
        if result is None:
            raise HTTPException(404, "Eintrag nicht vorhanden.")
        return result

    @app.get("/api/topics")
    def topics(topic: Annotated[str, Query(max_length=400)] = ""):
        return run("get_topic_statistics", topic)

    @app.get("/api/article/{article_id}/references")
    def references(article_id: str):
        result = run("get_page_reference", article_id)
        if result is None:
            raise HTTPException(404, "Eintrag nicht vorhanden.")
        return result

    @app.get("/api/article/{article_id}/file")
    def source_file(article_id: str):
        result = run("safe_file_for_article", article_id)
        if not result:
            raise HTTPException(404, "Für diesen Eintrag ist keine lokale PDF verknüpft.")
        path = result[0] if isinstance(result, tuple) else result
        return FileResponse(path, media_type="application/pdf", content_disposition_type="inline")

    @app.get("/api/article/{article_id}")
    def article(article_id: str, max_chars: Annotated[int, Query(ge=0, le=12000)] = 12000):
        result = run("get_article", article_id, max_chars=max_chars)
        if result is None:
            raise HTTPException(404, "Eintrag nicht vorhanden.")
        return result

    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="Lokales c’t-Archiv und Dashboard starten")
    parser.add_argument("--db", default=os.environ.get("CT_ARCHIVE_DB", "data/ct.sqlite"))
    parser.add_argument("--archive-root", default=os.environ.get("CT_ARCHIVE_ROOT", "input"))
    parser.add_argument("--port", type=int, default=8787)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("--port muss zwischen 1024 und 65535 liegen")
    import uvicorn
    uvicorn.run(create_app(args.db, args.archive_root, args.port), host="127.0.0.1",
                port=args.port, access_log=False)


if __name__ == "__main__":
    main()
