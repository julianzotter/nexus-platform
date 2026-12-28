"""NEXUS System-/Connectivity-Check (nur lesend) fuer Windows-Workstation und Laptop.

Prueft: System, Ollama-Umgebung, GPU, lokale Dienste (Ollama 11434, AnythingLLM 3001,
MCP-Gateway 8766, Control Tower 8770), Speicherquellen (Drive G:, OneDrive, NEXUS-Runtime),
Werkzeuge (git, gh, docker, python), Aufgabe NEXUS-LocalStack, Secrets nur SET/NOT_SET.
Referenzstand (S12-S14): Modell-Digests/Quantisierung/Lizenz-Hash, UI-Software, Konfiguration und Codestand.
Schreibt nach jedem Check einen Zwischenstand (Lehre aus hwbench-Abbruch 25.11.).
Stdlib only. Keine Installation, kein Schreiben ausser eigenem Report-Ordner.

  python nexus_syscheck.py [--device DEV-JUL] [--out-dir DIR] [--drive-root "G:\\Meine Ablage\\_developement"]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable

Result = tuple[str, dict]  # (PASS|WARN|FAIL|INFO|NOT_INSTALLED|NOT_RUN, detail)
OLLAMA = "http://127.0.0.1:11434"
PORTS = {"ollama": 11434, "anythingllm": 3001, "mcp_gateway": 8766, "control_tower": 8770}
OLLAMA_ENV = ("OLLAMA_FLASH_ATTENTION", "OLLAMA_KV_CACHE_TYPE", "OLLAMA_NUM_PARALLEL", "OLLAMA_MAX_LOADED_MODELS",
              "OLLAMA_KEEP_ALIVE", "OLLAMA_HOST", "OLLAMA_CONTEXT_LENGTH", "OLLAMA_NO_CLOUD", "NEXUS_PRIVACY_MODE")
OLLAMA_EXPECTED = {"OLLAMA_FLASH_ATTENTION": "1", "OLLAMA_KV_CACHE_TYPE": "q8_0", "OLLAMA_NUM_PARALLEL": "1",
                   "OLLAMA_MAX_LOADED_MODELS": "2", "OLLAMA_KEEP_ALIVE": "30m",
                   "OLLAMA_HOST": "127.0.0.1:11434", "OLLAMA_CONTEXT_LENGTH": "16384"}
SECRET_ENV = ("GITHUB_TOKEN", "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "PERPLEXITY_API_KEY",
              "DEEPSEEK_API_KEY", "GOOGLE_VISION_API_KEY", "ANYTHINGLLM_API_KEY", "HF_TOKEN", "NEXUS_SITES_READ_TOKEN")
UI_PORTS = {"open_webui_docker": (3000, "/api/version"), "open_webui_pip": (8080, "/api/version"), "lm_studio": (1234, "/v1/models")}
UI_PRODUCTS = ("ollama", "lm studio", "open webui", "anythingllm", "docker desktop")
DEVICE_BY_HOST = {"JUL": "DEV-JUL"}


def run(cmd: list[str], timeout: float = 20.0) -> tuple[int | None, str]:
    """Befehl ausfuehren; (None, '') wenn nicht installiert."""
    if not shutil.which(cmd[0]):
        return None, ""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, errors="replace")
        return p.returncode, (p.stdout + p.stderr).strip()
    except subprocess.TimeoutExpired:
        return -1, f"timeout {timeout}s"


def http_json(url: str, timeout: float = 4.0, data: bytes | None = None,
              headers: dict | None = None) -> tuple[int | None, object]:
    """(status, json|text); status None = keine Verbindung."""
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode("utf-8", "replace")
            status = r.status
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:300]
    except (urllib.error.URLError, OSError):
        return None, None
    try:
        return status, json.loads(body)
    except ValueError:
        return status, body[:300]


def port_open(port: int, host: str = "127.0.0.1", timeout: float = 1.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def check_system() -> Result:
    root = Path(os.environ.get("SystemDrive", "C:") + "\\") if os.name == "nt" else Path("/")
    du = shutil.disk_usage(root)
    free_gb = round(du.free / 2**30, 1)
    d = {"os": platform.platform(), "host": socket.gethostname(), "python": platform.python_version(),
         "cpu_logical": os.cpu_count(), "disk_root": str(root), "disk_free_gb": free_gb}
    return ("WARN" if free_gb < 50 else "PASS"), d


def check_env() -> Result:
    vals = {k: os.environ.get(k) for k in OLLAMA_ENV}
    diff = {k: {"ist": vals.get(k), "soll": v} for k, v in OLLAMA_EXPECTED.items() if vals.get(k) != v}
    secrets = {k: ("SET" if os.environ.get(k) else "NOT_SET") for k in SECRET_ENV}
    return ("PASS" if not diff else "WARN"), {"ollama_env": vals, "abweichung_soll": diff, "secrets": secrets}


def check_gpu() -> Result:
    rc, out = run(["nvidia-smi", "--query-gpu=name,memory.total,memory.used,driver_version,temperature.gpu",
                   "--format=csv,noheader,nounits"])
    if rc is None:
        return "NOT_INSTALLED", {"nvidia-smi": "fehlt"}
    if rc != 0:
        return "FAIL", {"out": out[:300]}
    gpus = []
    for line in out.splitlines():
        f = [x.strip() for x in line.split(",")]
        if len(f) >= 5:
            gpus.append({"name": f[0], "vram_total_mib": int(float(f[1])), "vram_used_mib": int(float(f[2])),
                         "driver": f[3], "temp_c": f[4]})
    return ("PASS" if gpus else "FAIL"), {"gpus": gpus}


def check_ollama() -> Result:
    st, ver = http_json(f"{OLLAMA}/api/version")
    if st is None:
        return "FAIL", {"api": "keine Verbindung 127.0.0.1:11434"}
    _, tags = http_json(f"{OLLAMA}/api/tags")
    _, ps = http_json(f"{OLLAMA}/api/ps")
    names = sorted(m.get("name", "") for m in (tags or {}).get("models", [])) if isinstance(tags, dict) else []
    loaded = []
    for m in (ps or {}).get("models", []) if isinstance(ps, dict) else []:
        size, vram = m.get("size", 0), m.get("size_vram", 0)
        loaded.append({"name": m.get("name"), "ctx": m.get("context_length"),
                       "gpu_pct": round(100 * vram / size) if size else None})
    need = {"nexus-q35-9b-16k:latest", "nomic-embed-text:latest"}
    missing = sorted(need - set(names))
    offload = [m for m in loaded if (m["gpu_pct"] or 0) < 100]
    status = "FAIL" if missing else ("WARN" if offload else "PASS")
    return status, {"version": ver, "models": names, "missing": missing, "loaded": loaded, "cpu_offload": offload}


def check_ports() -> Result:
    res = {n: port_open(p) for n, p in PORTS.items()}
    return ("PASS" if res["ollama"] else "FAIL"), {f"{n}:{PORTS[n]}": ("OPEN" if v else "CLOSED") for n, v in res.items()}


def check_anythingllm() -> Result:
    st, body = http_json("http://127.0.0.1:3001/api/ping")
    appdata = Path(os.environ.get("APPDATA", str(Path.home() / ".config")))
    storage = appdata / "anythingllm-desktop" / "storage"
    d = {"ping_3001": st, "body": body, "desktop_storage": str(storage), "desktop_storage_exists": storage.exists()}
    if st is None and not storage.exists():
        return "NOT_INSTALLED", d
    return ("PASS" if st == 200 else "INFO"), d


def check_mcp_gateway() -> Result:
    st, body = http_json("http://127.0.0.1:8766/healthz")
    if st is None:
        return "NOT_RUN", {"healthz": "keine Verbindung (Local Stack nicht gestartet?)"}
    probe = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}).encode()
    st2, _ = http_json("http://127.0.0.1:8766/mcp", data=probe, headers={"Content-Type": "application/json"})
    tok = runtime_dir() / "token.txt"
    d = {"healthz": body, "unauth_tools_list_http": st2, "token_file": "PRESENT" if tok.exists() else "MISSING",
         "hinweis": "Tiefentest: Test-NexusLocal.ps1 (T5-T7)"}
    return ("PASS" if st == 200 and st2 == 401 else "FAIL"), d


def check_control_tower() -> Result:
    st, body = http_json("http://127.0.0.1:8770/healthz")
    if st is None:
        return "NOT_RUN", {"healthz": "keine Verbindung"}
    return ("PASS" if isinstance(body, dict) and body.get("service") == "nexus-control-tower" else "FAIL"), {"healthz": body}


def runtime_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA", str(Path.home() / ".local" / "share"))
    return Path(base) / "NEXUS" / "local"


def sha_head(p: Path) -> str | None:
    try:
        return hashlib.sha256(p.read_bytes()).hexdigest()
    except OSError:
        return None


def check_storage(drive_root: Path) -> Result:
    work = drive_root / "LLM-LOCAL-SSOT" / "WORK"
    paths = {"drive_root": drive_root, "work": work, "usecase": drive_root / "USECASES" / "OLLAMA_AnythingLLM",
             "history_log": drive_root / "LLM-LOCAL-SSOT" / "LLM-HISTORY-LOG", "nexus_runtime": runtime_dir()}
    one = os.environ.get("OneDrive")
    if one:
        paths["onedrive_nexus"] = Path(one) / "NEXUS"
    d = {k: {"path": str(v), "exists": v.exists()} for k, v in paths.items()}
    d["agbs_sha256"] = sha_head(work / "_AGBS.md")
    d["folder_md_sha256"] = sha_head(work / "Folder.md")
    d["onedrive_env"] = "SET" if one else "NOT_SET"
    core_ok = d["drive_root"]["exists"] and d["work"]["exists"] and d["agbs_sha256"]
    return ("PASS" if core_ok else "FAIL"), d


def check_tools() -> Result:
    d = {}
    for name, cmd in {"git": ["git", "--version"], "gh_auth": ["gh", "auth", "status"],
                      "docker_ps": ["docker", "ps", "--format", "{{.Names}}"], "ollama_cli": ["ollama", "--version"],
                      "pwsh": ["pwsh", "-v"]}.items():
        rc, out = run(cmd)
        d[name] = "NOT_INSTALLED" if rc is None else ("OK" if rc == 0 else f"FAIL rc={rc}")
        if name == "docker_ps" and rc == 0:
            d["docker_containers"] = out.splitlines()[:10]
    return ("PASS" if d["git"] == "OK" else "WARN"), d


def check_task() -> Result:
    if os.name != "nt":
        return "NOT_RUN", {"grund": "nur Windows"}
    rc, out = run(["schtasks", "/Query", "/TN", "NEXUS-LocalStack", "/FO", "LIST"])
    if rc != 0:
        return "WARN", {"task": "nicht registriert (Install-NexusLocal.ps1 nicht gelaufen?)"}
    keep = [ln.strip() for ln in out.splitlines() if ln.split(":")[0].strip() in ("Status", "Next Run Time",
            "Last Run Time", "Last Result", "Status:", "Nächste Laufzeit", "Letzte Laufzeit", "Letztes Ergebnis")]
    return "PASS", {"task": keep or out.splitlines()[:6]}


def text_sha(value: object) -> str | None:
    return hashlib.sha256(value.encode("utf-8")).hexdigest() if isinstance(value, str) and value else None


def model_identity(tag: dict) -> dict:
    """Eindeutige Artefaktdaten eines installierten Modells; /api/show laedt das Modell nicht in die GPU."""
    name = tag.get("name", "")
    st, show = http_json(f"{OLLAMA}/api/show", timeout=15, data=json.dumps({"model": name}).encode(),
                         headers={"Content-Type": "application/json"})
    show = show if st == 200 and isinstance(show, dict) else {}
    det = tag.get("details") or {}
    lic = show.get("license")
    return {"name": name, "digest": tag.get("digest"), "size_bytes": tag.get("size"), "modified_at": tag.get("modified_at"),
            "family": det.get("family"), "parameter_size": det.get("parameter_size"), "quantization": det.get("quantization_level"),
            "parameters": show.get("parameters"), "template_sha256": text_sha(show.get("template")),
            "license_sha256": text_sha(lic), "license_first_line": lic.strip().splitlines()[0][:120] if isinstance(lic, str) and lic.strip() else None}


def check_models() -> Result:
    st, tags = http_json(f"{OLLAMA}/api/tags")
    if st != 200 or not isinstance(tags, dict):
        return "NOT_RUN", {"grund": "Ollama nicht erreichbar"}
    models = [model_identity(t) for t in tags.get("models", [])]
    incomplete = [m["name"] for m in models if not (m["digest"] and m["quantization"] and m["license_sha256"])]
    status = "FAIL" if not models else ("WARN" if incomplete else "PASS")
    return status, {"models": models, "ohne_digest_quantisierung_oder_lizenz": incomplete}


def installed_products() -> list[dict]:
    """DisplayName/DisplayVersion aus den Windows-Uninstall-Schluesseln (nur lesend)."""
    if os.name != "nt":
        return []
    import winreg
    sub = r"Software\Microsoft\Windows\CurrentVersion\Uninstall"
    roots = [(winreg.HKEY_CURRENT_USER, sub), (winreg.HKEY_LOCAL_MACHINE, sub),
             (winreg.HKEY_LOCAL_MACHINE, r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall")]
    found = []
    for hive, path in roots:
        try:
            root = winreg.OpenKey(hive, path)
        except OSError:
            continue
        with root:
            for i in range(winreg.QueryInfoKey(root)[0]):
                try:
                    with winreg.OpenKey(root, winreg.EnumKey(root, i)) as k:
                        name = winreg.QueryValueEx(k, "DisplayName")[0]
                        try:
                            version = winreg.QueryValueEx(k, "DisplayVersion")[0]
                        except OSError:
                            version = None
                except OSError:
                    continue
                if any(p in str(name).lower() for p in UI_PRODUCTS):
                    found.append({"name": name, "version": version})
    return found


def check_ui_software() -> Result:
    services = {}
    for name, (port, path) in UI_PORTS.items():
        st, body = http_json(f"http://127.0.0.1:{port}{path}")
        services[name] = {"port": port, "http": st, "version": body.get("version") if isinstance(body, dict) else None}
    rc, out = run(["docker", "ps", "-a", "--format", "{{.Names}}|{{.Image}}|{{.Status}}"])
    d = {"services": services, "installed": installed_products(), "docker": out.splitlines()[:20] if rc == 0 else None}
    return "INFO", d


def check_reference_state(repo: Path) -> Result:
    """Konfiguration und Codestand; Konfigurationsinhalt nur als Auswahl nicht geheimer Felder plus Hash."""
    path = runtime_dir() / "nexus-local.json"
    d: dict = {"config": str(path), "config_sha256": sha_head(path)}
    if d["config_sha256"]:
        cfg = json.loads(path.read_text(encoding="utf-8-sig"))
        d["default_model"] = (cfg.get("ollama") or {}).get("default_model")
        d["allowed_models"] = (cfg.get("ollama") or {}).get("allowed_models")
        d["bridges"] = [{"name": b.get("name"), "enabled": b.get("enabled", True)} for b in cfg.get("bridges", [])]
        d["bridge_dry_run"] = cfg.get("bridge_dry_run")
    app = runtime_dir() / "app"
    d["installed_app_commits"] = sorted(p.name for p in app.iterdir() if p.is_dir()) if app.is_dir() else []
    rc, out = run(["git", "-C", str(repo), "rev-parse", "HEAD"])
    d["repo_commit"] = out if rc == 0 else None
    rc, out = run(["git", "-C", str(repo), "status", "--porcelain"])
    d["repo_changed_files"] = len(out.splitlines()) if rc == 0 else None
    return ("PASS" if d["config_sha256"] and d["repo_commit"] else "WARN"), d


def all_checks(drive_root: Path) -> list[tuple[str, str, Callable[[], Result]]]:
    return [("S01", "System/Disk", check_system), ("S02", "Umgebungsvariablen", check_env),
            ("S03", "GPU nvidia-smi", check_gpu), ("S04", "Ollama API/Modelle", check_ollama),
            ("S05", "Ports lokal", check_ports), ("S06", "AnythingLLM", check_anythingllm),
            ("S07", "MCP-Gateway 8766", check_mcp_gateway), ("S08", "Control Tower 8770", check_control_tower),
            ("S09", "Speicher Drive/OneDrive/Runtime", lambda: check_storage(drive_root)),
            ("S10", "Werkzeuge", check_tools), ("S11", "Aufgabe NEXUS-LocalStack", check_task),
            ("S12", "Modell-Identitaeten", check_models), ("S13", "UI-Software", check_ui_software),
            ("S14", "Konfiguration und Codestand", lambda: check_reference_state(Path(__file__).resolve().parents[2]))]


def write(report: dict, out: Path) -> str:
    text = json.dumps(report, ensure_ascii=False, indent=2, default=str)
    data = text.encode("utf-8")
    out.write_bytes(data)  # exact bytes: write_text would turn \n into \r\n on Windows and break the .sha256 sidecar
    return hashlib.sha256(data).hexdigest()


def summary_md(report: dict) -> str:
    lines = [f"# NEXUS Systemcheck {report['run_id']} ({report['device']})", "",
             "| ID | Check | Status |", "|---|---|---|"]
    lines += [f"| {c['id']} | {c['name']} | {c['status']} |" for c in report["checks"]]
    counts = {s: sum(c["status"] == s for c in report["checks"]) for s in ("PASS", "WARN", "FAIL", "NOT_RUN", "NOT_INSTALLED", "INFO")}
    lines += ["", "Summe: " + ", ".join(f"{k} {v}" for k, v in counts.items() if v)]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="NEXUS Systemcheck (nur lesend)")
    ap.add_argument("--device", default=None)
    ap.add_argument("--out-dir", type=Path, default=runtime_dir() / "reports")
    ap.add_argument("--drive-root", type=Path, default=Path(os.environ.get("NEXUS_DRIVE_ROOT", r"G:\Meine Ablage\_developement")))
    a = ap.parse_args(argv)
    host = socket.gethostname()
    run_id = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    a.out_dir.mkdir(parents=True, exist_ok=True)
    out = a.out_dir / f"syscheck_{run_id}.json"
    report = {"run_id": run_id, "device": a.device or DEVICE_BY_HOST.get(host.upper(), f"DEV-{host.upper()}"),
              "host": host, "started": dt.datetime.now().astimezone().isoformat(), "state": "RUNNING", "checks": []}
    for cid, name, fn in all_checks(a.drive_root):
        try:
            status, detail = fn()
        except Exception as e:  # ein Check darf den Lauf nie abbrechen
            status, detail = "FAIL", {"exception": f"{type(e).__name__}: {e}"}
        report["checks"].append({"id": cid, "name": name, "status": status, "detail": detail})
        print(f"[{status}] {cid} {name}")
        write(report, out)
    report["state"] = "DONE"
    report["finished"] = dt.datetime.now().astimezone().isoformat()
    digest = write(report, out)
    md = out.with_suffix(".md")
    md.write_text(summary_md(report), encoding="utf-8")
    out.with_suffix(".json.sha256").write_text(f"{digest}  {out.name}\n", encoding="utf-8")
    print(summary_md(report))
    print(f"JSON: {out}\nSHA-256: {digest}")
    return 1 if any(c["status"] == "FAIL" for c in report["checks"]) else 0


if __name__ == "__main__":
    sys.exit(main())
