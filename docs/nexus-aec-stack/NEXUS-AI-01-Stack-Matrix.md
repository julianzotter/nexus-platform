---
title: NEXUS AI Application Programming Interface & Context Protocol Stack
version: 0.1.0
status: DESIGN_REVIEW
language: de-AT
---
# Task 1 · NEXUS AI Stack
- TL;DR = MCP für KI-Toolzugriff, HTTP/OpenAPI für Systemgrenzen, gRPC/Protobuf für typisierte interne Worker, Python für Berechnung, Drive als Dokument-SSOT, GitHub als Code- und Review-Spiegel.
- Ranking = Architekturpriorität nach Quellenprüfung, Wiederholbarkeit, AEC-Nutzen und Betriebsaufwand. A = MVP. B = bei nachgewiesenem Bedarf. Bewertungsstand = Entwurf mit Dokumentationsquellen, ohne Live-Adaptertests.

## Teil 1 · Top 10 HTTP/gRPC/MCP-Anbindungen

| Rang | Protokoll und Operation | Aufgabe | Good Practice / Abnahme | Quelle |
|---|---|---|---|---|
| 01 A | MCP stdio · initialize, tools/list, tools/call | Lokaler KI-Host → Kernel | Referenzprofil 2025-11-25. Protokollrevision und Fähigkeiten aushandeln. JSON-RPC auf stdout. Logs auf stderr. Tool-Schemas im Contract-Test prüfen. | [MCP Transports](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) |
| 02 A | MCP · resources/list, resources/read | Revisionsgebundene Belege | URI bindet Dokumentversion und Anker. Zugriff pro Ressource prüfen. Bei fehlender Freigabe keine Inhalte liefern. | [MCP Resources](https://modelcontextprotocol.io/specification/2025-11-25/server/resources) |
| 03 A | HTTP GET /v1/sources/{source_id}/revisions/{revision} | Quellenmetadaten und Rohbyte-Hash | NEXUS-Entwurf. ACL vor Zugriff. ETag als Validator, SHA-256 als separaten Inhaltsnachweis führen. | [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) |
| 04 A | HTTP POST /v1/runs und GET /v1/runs/{id} | Extraktion und Prüfung als Job | NEXUS-Entwurf. 202 mit Statusreferenz. Deduplizierung über Request-ID und Payload-Hash. Zustand vor Retry klären. | [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3) |
| 05 A | MCP tools/call · check_model, run_calc | Geprüfte BIM-/Python-Aktionen | NEXUS-Entwurf. Typisierte Eingaben, Ausgabevalidierung, Laufbeleg und Stopp bei unbekannter Regelversion. | [MCP Tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) |
| 06 A | HTTP GET /v1/runs/{id}/artifacts/{id} | Berechtigter Belegabruf | NEXUS-Entwurf. MIME, Größe, Hash und Lizenzstatus dokumentieren. Berechtigung vor Abruf oder Link-Ausgabe. | [OpenAPI 3.1.1](https://spec.openapis.org/oas/v3.1.1.html) |
| 07 B | MCP Streamable HTTP · /mcp | Gemeinsamer Gateway für zugelassene Hosts | Authentisierung, Origin-Prüfung, methodenbezogene ACL, Audit. Unterstützte Revision im Handshake und End-to-End-Test belegen. | [MCP Transports](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) |
| 08 B | gRPC Unary · CalculationService.Run | Isolierter Python-/Solver-Worker | NEXUS-Entwurf. Protobuf-Vertrag, Deadline, Cancellation, explizite Einheiten und Solver-Fingerprint. | [gRPC Deadlines](https://grpc.io/docs/guides/deadlines/) |
| 09 B | gRPC Server Streaming · RunService.Watch | Jobfortschritt und Prüfbefunde | NEXUS-Entwurf. Ereignis-ID, Cursor und Zustandsabruf nach Verbindungsabbruch. Lasttest für langsame Clients. | [gRPC Core Concepts](https://grpc.io/docs/what-is-grpc/core-concepts/) |
| 10 B | gRPC Health · Check/Watch | Worker-Bereitschaft | Readiness getrennt von Jobqualität prüfen. Retry-Budget und Statuscodes je Operation festlegen. | [gRPC Health Checking](https://grpc.io/docs/guides/health-checking/) |

## Teil 2 · Top 10 Drittanbieter-API-Calls, SDKs und Plugins

| Rang | Schnittstelle und konkreter Aufruf | NEXUS-Zweck | Abnahme vor Nutzung | Primärquelle |
|---|---|---|---|---|
| 01 A | Google Drive REST · GET /drive/v3/files/{fileId}, alt=media für Blob | Freigegebenen Dokumentstand holen | MIME, Revision und Rohbyte-Hash prüfen. Native Workspace-Dateien über passenden Exportpfad beziehen. | [files.get](https://developers.google.com/workspace/drive/api/reference/rest/v3/files/get) |
| 02 A | IfcOpenShell / IfcTester Python · ifcopenshell.open(path), specs.validate(model) | IFC lesen, IDS-Anforderungen prüfen | IFC-/IDS-Version pinnen. GUID, Pset, Einheit und Findings übernehmen. IDS-Prüfung deckt genau die codierten Anforderungen ab. | [IfcTester](https://docs.ifcopenshell.org/ifctester.html) |
| 03 A | Dlubal RFEM 6 · API II Python/gRPC, app.get_object(rfem.structure_core.Node(no=1), model_id=model_id) | Revisionsbezogener Modellabgleich | SDK, Launcher, Lizenz und Modell-ID verifizieren. Änderungen auf isolierter Kopie. Ergebnis mit Datenstand und Solver belegen. | [Dlubal get_object](https://apidocs.dlubal.com/source/rst_methods/rfem/get_object.html) |
| 04 A | buildingSMART BCF REST · GET /bcf/3.0/projects/{project_id}/topics | Koordinationsbefunde übernehmen | Supported Version, Pagination falls vom Anbieter unterstützt, Projektzuordnung und Topic-GUID kontrollieren. | [BCF API](https://github.com/buildingSMART/BCF-API) |
| 05 A | GitHub REST · GET /repos/{owner}/{repo}/contents/{path}?ref={sha} | Vertrag/Regelstand zum Commit abrufen | Commit pinnen und Blob bzw. LFS-Auflösung prüfen. Veröffentlichung separat freigeben. | [Repository contents](https://docs.github.com/en/rest/repos/contents) |
| 06 B | buildingSMART bSDD · GET /api/Class/v1?Uri={uri} | AEC-Terminologie und Pset-Anreicherung | Wörterbuchrevision und URI führen. Norm-Anwendbarkeit aus autorisierter Primärquelle bestimmen. | [bSDD OpenAPI](https://github.com/buildingSMART/bSDD/blob/master/Documentation/bSDD%20OpenAPI.yaml) |
| 07 B | Autodesk APS Data Management · GET /project/v1/hubs | CDE-Zugang inventarisieren | OAuth-Rechte und Projektzugriff prüfen. Modellbelege auf konkrete Item-Version binden. | [APS Get Hubs](https://aps.autodesk.com/en/docs/data/v2/reference/http/hubs-GET/) |
| 08 B | Speckle · POST /graphql, project(id) | Modell- und Versionsmetadaten abrufen | Schema des Zielservers pinnen, Projekt- und Versions-ID speichern, Objekttransfer getrennt testen. | [Speckle SDK](https://specklepy.speckle.systems/specklepy/api/client/) |
| 09 B | OGC API Features · GET /collections/{collectionId}/items | GIS-Objekte und Projektbezug lesen | Capability, CRS, Achsenreihenfolge und Datenstand vor Raumbezug prüfen. | [OGC API Features](https://ogcapi.ogc.org/features/) |
| 10 B | Autodesk Revit .NET Add-in · new FilteredElementCollector(doc).WhereElementIsNotElementType().ToElements() | Native BIM-Elemente und Parameter inventarisieren | Revit-Version, Dokumentrevision, UniqueId und Einheiten erfassen. Änderungen über eigene Transaktion. | [Revit API Developers Guide](https://help.autodesk.com/cloudhelp/2025/ENU/Revit-API/files/Revit_API_Developers_Guide/Basic_Interaction_with_Revit_Elements/Revit_API_Revit_API_Developers_Guide_Basic_Interaction_with_Revit_Elements_Filtering_html.html) |

## Teil 3 · Top 20 Methoden

- FLOW = [Quelle] -> [Rohbytes + Revision] -> [Struktur + Anker] -> [Regel / Python] -> [Gegenprüfung] -> [Befund + Beleg]
- 01 SSOT + Content Addressing = Quellrevision, Objekt-ID und SHA-256 gemeinsam führen. Index aus registrierten Quellen ableiten.
- 02 Strukturtreue Extraktion = Quelldatei vollständig erhalten. Text, Lesereihenfolge, Tabellenraster, Formeln, Symbole, Titel, Datum, Inhaltsverzeichnis, Nomenklatur und Metatags nach Format erfassen. OCR- und Parserlücken markieren.
- 03 Layout- und strukturabhängiges Chunking = Normabschnitt, Seite/BBox, Tabellenzelle, Gleichung und IFC-GUID als stabile Anker. Original und normalisierte Ansicht verknüpfen.
- 04 Autoritäts- und Geltungsfilter = Projekt, Jurisdiktion, Ausgabe, Zeitraum, Lizenz und Zugriff vor Retrieval prüfen. Konflikt als Befund ausgeben.
- 05 Hybrid Retrieval = Exakte Kennzeichen, BM25 und Embeddings. Versionierte Indizes und stabile Sortierung.
- 06 Reciprocal Rank Fusion = Kandidatenrankings mit festen Parametern vereinigen. Gegen exakte Suche evaluieren. [Cormack et al.](https://research.google/pubs/reciprocal-rank-fusion-outperforms-condorcet-and-individual-rank-learning-methods/)
- 07 MMR = Relevanz und Vielfalt für Belegauszüge abwägen. Zwingende Fundstellen und Normverweise vor Verdrängung schützen. [Carbonell und Goldstein](https://doi.org/10.1145/290941.291025)
- 08 Conditional Pattern Memory Lookup = Freigegebene Abläufe nach Aufgabe, Projektklasse und Regelstand auswählen. Historische Lösungen mit Ablaufdatum und Herkunft führen.
- 09 Policy-First Routing / MoE = Regelbasiertes Routing für verbindliche Entscheidungen. Optionales Modellrouting für Lesearbeit anhand aufgabenspezifischer Evaluation. [Switch Transformers](https://arxiv.org/abs/2101.03961)
- 10 Procedural Long-Context Injection = Nur einschlägige, versionierte Verfahrenspakete nachladen. Übergebene Quell- und Regel-IDs protokollieren.
- 11 Progressive Disclosure = Werkzeug- und Kontextdetails erst je Workflowstufe zuladen. Schutz- und Geltungsregeln bei jedem Schritt anwenden.
- 12 Context Distillation / Noise Reduction / Prompt Synthesis = Duplikate über Referenzen bündeln. Auszüge, Fehlstellen und Quellenanker erhalten. Prompt als versioniertes Template erzeugen.
- 13 Schema-Constrained Output = JSON Schema für Typen, Einheiten, Status und Belege. Schema- und Inhaltsprüfung in getrennten Schritten. [JSON Schema](https://json-schema.org/draft/2020-12)
- 14 Deterministische Python-Kernel = Eingaben validieren. Einheiten, in der Regel festgelegte Toleranz, Testvektoren, Abhängigkeiten und Ausgaben protokollieren.
- 15 IFC/IDS und technische Regelprüfung = IFC-Struktur, Informationsanforderungen und fachliche Regelbefunde einzeln ausweisen. [buildingSMART Standards](https://standards.buildingsmart.org/)
- 16 Self-Refine = Einen begrenzten redaktionellen Korrekturlauf einsetzen. Befunde anschließend erneut gegen dieselbe Evidenz prüfen. [Madaan et al.](https://arxiv.org/abs/2303.17651)
- 17 Unabhängige Opposition = LLM2 prüft Originale ohne Erstentwurf. LLM3 bewertet begründete Streitfälle. Freigabe durch zuständige Fachrolle.
- 18 Claim-to-Evidence + Abstention = Jede entscheidungsrelevante Aussage mit Beleg und Anker verbinden. Fehlende Evidenz als UNBESTIMMT ausgeben. [W3C PROV](https://www.w3.org/TR/prov-overview/)
- 19 Evaluation und Replay = Gold-Fixtures, Grenzfälle, Versionsdeltas, Recall@k nach Quellenklasse, Belegtreue, Zahlenübereinstimmung und Fehlfreigaben messen. Werte aus Tests ermitteln. [NIST AI 600-1](https://doi.org/10.6028/NIST.AI.600-1)
- 20 MVC + MVP + TL;DR = Fachkernel, Ablaufsteuerung und Ausgabe modular halten. MVP = schmaler Ende-zu-Ende-Fall. Primärausgabe JSON/JSONL, Leseransicht kurze Key-Values und ASCII-Ablauf.
