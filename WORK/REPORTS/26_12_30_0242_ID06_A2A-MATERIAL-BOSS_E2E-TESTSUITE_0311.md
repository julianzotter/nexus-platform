---
report_nr: "0311"
author: ID06 (Claude, Cloud-Session)
date: 2026-12-30 02:42 Europe/Vienna
auftrag: "End-to-End-Testsuite, A2A-Testimplementierung, Frontend → Backend → MATERIAL-BOSS → MoE-Experten" (ID01, 30.12.2026)
branch: claude/gifted-planck-467wpm (PR #269, offen)
status: DONE_SLICE · NOT_RELEASED · REVIEW_REQUIRED
---

# A2A-MATERIAL-BOSS · E2E-Testsuite (Slice 1)

## TL;DR
- Lauffähiger Cluster nach **A2A v1.0** mit dem offiziellen `a2a-sdk` 1.4.1 (JSON-RPC, Agent Card unter `/.well-known/agent-card.json`): **MATERIAL-BOSS + 6 MoE-Experten** (STROH, LEHM, HOLZ, BAUPHYSIK, PREFAB, LCA), jeder als eigener HTTP-Server, dazu ein Frontend-Gateway mit Chat-UI und MD-Download/Upload.
- **E2E-Suite: 10/10 bestanden**, darunter ein Browser-Test mit Playwright und Chromium. Zwei Mutationsproben (Kontext-Weitergabe entfernt; ungeprüfte Aussage als Fakt ausgegeben) machen den jeweils zuständigen Test rot.
- Gesamtsuite mit SDK: 822 bestanden, 0 fehlgeschlagen. CI installiert die Abhängigkeiten gepinnt; fehlt das SDK in CI, schlägt die Suite fehl statt übersprungen zu werden.
- Deterministisch und quellengebunden: kein LLM, keine Zahlenwerte ohne geprüfte Quelle (NO_SOURCE_NO_CLAIM).

## Architektur (Nachrichten- und Datenfluss)
1. **Frontend** (`static/index.html`) → `POST /api/chat` an das **Gateway**.
2. Gateway → A2A `SendMessage` an den **BOSS** (Agent Card wird aufgelöst, JSON-RPC, `A2A-Version: 1.0`).
3. BOSS → **Signal-Matrix** (Schlüsselwort-Treffer + Szenario-Regel „Außenwand/Curtainwall ⇒ BAUPHYSIK, LCA, PREFAB“) → parallele A2A-`SendMessage` an die Experten, mit derselben `contextId` und `referenceTaskIds` = BOSS-Task.
4. Jeder Experte → Task `SUBMITTED → WORKING → COMPLETED`, Artefakt = Datenteil (Aussagen mit Quelle und Status) + Textteil.
5. BOSS → Markdown-Antwort: Abschnitt je Disziplin (nur NORM_REFERENCE als Fakt), „Offene Punkte“ (TO_VERIFY, USER_PROVIDED, SOURCE_POINTER), Quellenliste, A2A-Trace-Tabelle.
6. Gateway → UI (Antwort + Trace-Panel) und Konversationsspeicher; `GET /api/export` liefert Markdown mit Front-Matter und `body_sha256`, `POST /api/import` prüft den Hash und setzt die `contextId` fort.

## Testabdeckung (`tests/test_a2a_materials_e2e.py`)

| Test | Prüft |
|---|---|
| Agent Cards | alle 7 Agenten: Bindung JSONRPC, Protokoll 1.0, URL, Skills |
| JSON-RPC roh | `SendMessage` an LEHM → COMPLETED, Historie, Aussagen mit Quelle |
| Protokollfehler | unbekannte Methode → JSON-RPC-Fehler −32601 |
| Gesamtfluss | Frontend → BOSS → 6 Experten COMPLETED; gleiche `contextId`; `GetTask` je Expertentask; `referenceTaskIds` |
| keine erfundenen Aussagen | jede zitierte ID stammt aus einem Experten-Artefakt und dem Wissenspaket; Fakt ⇔ NORM_REFERENCE |
| Signal-Matrix | Einzelrouting (LEHM), Szenario-Regeln, Rückfrage (`INPUT_REQUIRED`) ohne Treffer |
| Quellen-Gate | Aussage ohne Quelle → `KnowledgeError` |
| Teilausfall | STROH nicht erreichbar → `UNREACHABLE`, Lücke benannt, keine STROH-Aussagen |
| MD-Roundtrip | Export mit Front-Matter; manipulierter Text → 422; Import → Fortsetzung mit derselben `contextId` |
| Browser-UI | Eingabe → 6 Experten-Abschnitte, 6 Trace-Zeilen, Download, Reload, Upload → 2 Beiträge; keine Konsolenfehler; Status-Darstellung korrekt |

Beim ersten Browserlauf fiel ein Fehler auf: Unterstriche wurden als Kursiv gerendert (`TASK_STATE_…` erschien verstümmelt). Behoben, der Test prüft das jetzt.

## Wissensbasis (`knowledge/experts.json`)
- 26 Aussagen: 17 NORM_REFERENCE (nur Norm- bzw. Regelwerksbezug, z. B. EN 15026, EN ISO 6946, EN 1995-1-1, EN 14732, EN 15804+A2, EN 16449, DIN 4108-3/-7, DIN 18947/18948, OIB-RL 2/6), 1 USER_PROVIDED (LOPAS, ISOSTROH, RiceHouse), 6 TO_VERIFY, 2 SOURCE_POINTER (dataholz.eu, ÖKOBAUDAT).
- **Bewusst keine Kennwerte** (λ, ρ, μ, GWP), solange keine geprüfte Primärquelle verknüpft ist.

## Inventur wiederverwendbarer Wissensobjekte (nur gelesen; Fundorte privat, hier nur Titel)

| Domäne | Wichtigste Funde | Kopplung |
|---|---|---|
| Curtainwall Stroh-Holz-Lehm | PDF „CURTAINWALL Holzriegelwand-Strohdämmung-Lehmputz-VHF“ (Bauteilrechner nach DIN 4108, 2024: Schichtaufbau, U-Wert, Trocknungsreserve, Brandklasse) | STROH, LEHM, HOLZ, BAUPHYSIK |
| Brandschutz | LOPAS-Brandschutz-Wegweiser (Repo) + MA-39-Prüfberichte (EN 13823, EN 1364-1) | BAUPHYSIK, STROH, LEHM |
| Stroh/Lehm | LOPAS-Projekt-Wissensbasis (Kennwerte stammen aus einer KI-Sekundärquelle und müssen geprüft werden); Chat-KBs Strohdämmung μ-Wert, Lehmbauplatte Brandschutz; Herstellerübersicht Lehmplatten | STROH, LEHM |
| Holzbau | dataholz_catalog.csv (12 Aufbauten, darunter eine Timber Curtain Wall; einige Codes ungeprüft); KB_CHUNKS_TIMBER_GK4_GK5; W100-Aufbaufamilien (Repo) | HOLZ, BAUPHYSIK |
| Ökobilanz/GWP | CSV biobasierter Dämmstoffe (ÖKOBAUDAT-ähnlich, GWP nach Modulen); OIB-GWP-Datenliste (Entwurf) | LCA |
| MoE/A2A | **Drive-Ordner „nexus-chat-a2a-knowledge-poc“ vom 30.12.2026** (A2A v1.0, Agent Card, E2E-Test, Status DRAFT); MOE_EXPERT_INVENTORY v0.2; Ontologie v1.2; MASTER-BUILDER-Chatprotokoll (MD-Format) | BOSS |

**Lücken:** keine WUFI- bzw. hygrothermischen Simulationsdaten; Vorfertigung, Kran und Transport dünn (Ontologie-Cluster CL06 Bauphysik und CL20 Fertigung leer); ISOSTROH, RiceHouse, Hanf und Myzel ohne Treffer. `_INDEX_LNK` und `00_WORKFLOW_PATTERNS` gibt es in Drive nicht unter genau diesem Titel. OneDrive: 6 Treffer, LOW–MED.

## Risiken und offene Punkte
- **Doppelarbeit:** Der Drive-PoC „nexus-chat-a2a-knowledge-poc“ (heute, vermutlich andere Session oder Rolle) verfolgt dasselbe Ziel. Vor Slice 2 zusammenführen, dabei nur eine Codebasis behalten.
- Kennwerte aus der Inventur sind bis zur Prüfung gegen die Primärquelle (DoP/ETA/EPD/Prüfbericht) nicht übernommen.
- Der Browser-Test läuft lokal mit Node-Playwright; in CI wird er ohne Node-Playwright übersprungen. Ein eigener CI-Job fehlt noch.
- Kein LLM angebunden; eine Formulierung durch ein LLM wäre später nur als Gateway hinter dem Quellen-Gate zulässig.

## Nächste Slices (Vorschlag)
1. Mit dem Drive-PoC konsolidieren (FTS5/BM25-Wissensmodul + MOE_EXPERT_INVENTORY als Router-Quelle).
2. Geprüfte Kennwerte anbinden: Curtainwall-PDF, MA-39-Berichte, ÖKOBAUDAT-CSV → Aussagen mit Status VERIFIED und Seitenangabe.
3. Orbit-3D-Ansicht (v2.0-Engine) als Frontend: Experten = Knoten, Trace = animierte Kanten.
4. CI-Job für den Browser-Test (Playwright) und Streaming (`SendStreamingMessage`) für den Live-Fortschritt.
