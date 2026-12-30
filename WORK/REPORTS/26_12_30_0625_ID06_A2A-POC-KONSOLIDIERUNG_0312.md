---
report_nr: "0312"
author: ID06 (Claude, Cloud-Session)
date: 2026-12-30 06:25 Europe/Vienna
auftrag: "PoC konsolidieren" (ID01, 30.12.2026) – Drive-PoC „nexus-chat-a2a-knowledge-poc“ mit tools/a2a_materials zusammenführen
branch: claude/gifted-planck-467wpm (PR #269, offen)
vorgaenger: "0311"
status: DONE_SLICE · NOT_RELEASED · REVIEW_REQUIRED
---

# A2A-PoC-Konsolidierung (Slice 2a)

## TL;DR
- **Entscheid: eine Codebasis, nämlich `tools/a2a_materials`.** Sie verwendet das offizielle `a2a-sdk` 1.4.1, ist mehragentig (BOSS + 6 Experten), getestet und liegt im Repo. Aus dem Drive-PoC habe ich die tragfähigen **Konzepte** übernommen, keinen Code.
- Übernommen: **SSE-Streaming** mit Fortschritt je Experte, **Evidenzklassen VER/CHK/HYP/BLK** (VER nur mit Byte-Hash und Fundstelle), **v0.3-Kompatibilität** auf demselben Endpunkt, Regressionstest für **CancelTask** und unbekannte Tasks.
- E2E-Suite: **14/14 bestanden** (vorher 10). Gegenprobe: 4 der 5 neuen bzw. verschärften Tests schlagen gegen den alten Code (Commit 4f0edf6) fehl.
- ⚠ **Möglicher Datenverlust im Drive-PoC:** `knowledge_engine.py`, `tests/test_e2e_nexus_chat_a2a.py` und `chat_a2a_agent/app.py` sind seit 03:21Z leer (0 Byte). Zu `knowledge_engine.py` gibt es eine ältere Revision von 00:25Z.

## Bestandsvergleich

| Merkmal | Drive-PoC (DRAFT, 30.12. ~01:25) | tools/a2a_materials (Repo) | Ergebnis |
|---|---|---|---|
| Protokoll-Stack | handgeschriebene FastAPI/Pydantic-Modelle; v1.0-Methodennamen mit v0.3-Enums (`completed`, `kind`) | offizielles `a2a-sdk` 1.4.1 (protobuf-JSON, `TASK_STATE_*`) | Repo behalten. Die PoC-Aussage „direkt kompatibel mit a2a-sdk-Clients“ ist **nicht geprüft** und wegen der Enum-Mischung zweifelhaft |
| Agenten | 1 Wissensagent + Google-Chat-Client | BOSS + 6 MoE-Experten, je eigener Server | Repo |
| Streaming (SSE) | ja | **neu**: SDK-Streaming, BOSS meldet Fortschritt je Experte | übernommen |
| CancelTask / GetTask-Fehler | ja (eigene Implementierung) | SDK (−32002 / −32001), jetzt mit Test | übernommen (Test) |
| v0.3-Aliase | ja | **neu**: `enable_v0_3_compat` (SDK) | übernommen |
| Evidenz/Provenienz | VER/CHK/HYP/BLK, `source_sha256`, Locator | **neu**: aus dem Status abgeleitet; VER nur mit 64-hex-Hash und Locator; Validator weist halbe Angaben ab | übernommen |
| Routing | Exact-ID → FTS5/BM25 über MOE_EXPERT_INVENTORY v0.2 + SIGNAL_MATRIX.csv | Signal-Matrix (Schlagwörter) + Szenario-Regeln | **offen**: Engine-Datei leer, siehe unten |
| Rechenkerne | N04, EC2-Platte NA-AT, HBV-8m | – (`tools/vorstatik_core` hat 6 Befunde auf der unsicheren Seite, Bericht 0306) | **zurückgestellt**, bis B1–B6 behoben sind |
| Google Chat (`spaces.streamMessages`) | Mock + Live-Client (NOT_RUN) | – | zurückgestellt (braucht GCP/ADC und eine ID01-Freigabe) |
| Cloud-Run-Deploy | Runbook, NOT_RUN | – | zurückgestellt |
| UI + MD-Download/Upload | Demo-UI `/demo` | Chat-UI, Trace-Panel, MD mit Hash | Repo |

## Änderungen (Commit siehe Branch)
- `knowledge.py`: `EVIDENCE_BY_STATUS` (NORM_REFERENCE/SOURCE_POINTER → CHK, USER_PROVIDED/TO_VERIFY → HYP), `evidence()`. VER nur bei gültigem `source_sha256` und `locator`; der Validator lehnt halbe Angaben ab.
- `agents.py`: Agent Cards mit `streaming: true`; Expertentext nennt die Evidenzklasse.
- `boss.py`: Statusmeldungen „Experten angefragt: …“ und „<EXPERTE>: <Status> (n/6)“ über `asyncio.as_completed`; ausgefallene Disziplin wird als `[BLK]` markiert; jede Aussage trägt „Evidenz CHK/HYP“.
- `server.py`: v0.3-Kompatibilität auf `/a2a`.
- Tests: 4 neue Tests (Streaming, v0.3, Cancel/NotFound, Evidenz); BLK-Assertion verschärft.
- `.gitattributes`: `tools/a2a_materials/static/index.html -text` (Hash-Stabilität unter Windows).
- `prototypes/design-gallery/designs.manifest.js` neu gebaut: Die Chat-UI ist seit 4f0edf6 von git erfasst, ohne Neubau wäre `test_design_gallery` rot.

## Tests
- `tests/test_a2a_materials_e2e.py`: 14 bestanden (lokal, inkl. Playwright-UI).
- Gesamtsuite: mit SDK 826 bestanden, ohne SDK 813 bestanden (A2A-Modul übersprungen), 0 fehlgeschlagen.
- Korrektur: Commit d8475f5 ging mit einem roten Test hinaus (`test_gallery_eol`: die neue UI-Datei fehlte in `.gitattributes -text`). Im Folgecommit behoben; der Befund bleibt hier dokumentiert.
- Gegenprobe gegen 4f0edf6: Streaming, v0.3, Evidenz und BLK schlagen fehl; Cancel/NotFound besteht auch vorher (SDK-Verhalten, reiner Regressionsschutz).

## Offene Punkte / Entscheidungen für ID01
1. **Drive-PoC wiederherstellen:** 3 Dateien sind seit 03:21Z leer (wahrscheinlich ein Sync-Abbruch). In Drive über „Versionen verwalten“ prüfen bzw. die lokale Kopie auf der Workstation sichern.
2. **Routing auf MOE_EXPERT_INVENTORY v0.2:** erst wenn `knowledge_engine.py` wieder lesbar ist. Die Inventardaten (interne Profiltexte) bleiben in WORK und werden zur Laufzeit per Pfad geladen, nicht ins öffentliche Repo übernommen (D1).
3. **Rechenkerne im Chat:** erst nach Behebung von B1–B6 in `vorstatik_core` und einem unabhängigen Review.
4. **Google-Chat-Anbindung und Cloud Run:** eigener Slice; braucht GCP-Projekt, Service-Account-Freigabe und eine Entscheidung zu Kosten und Datenschutz.
5. PoC-Autor bzw. -Rolle ist unbekannt (Workstation, Windows/Python 3.12.10). Bitte zuordnen, damit die Weiterentwicklung nur in `tools/a2a_materials` läuft.

## Nächster Slice (Vorschlag 2b)
Geprüfte Kennwerte als VER-Aussagen anbinden (Curtainwall-PDF, MA-39-Prüfberichte, ÖKOBAUDAT-CSV), jeweils mit sha256 der Quelldatei und Seiten- bzw. Tabellenangabe. Erst dann erscheint „Evidenz VER“ in der Antwort.
