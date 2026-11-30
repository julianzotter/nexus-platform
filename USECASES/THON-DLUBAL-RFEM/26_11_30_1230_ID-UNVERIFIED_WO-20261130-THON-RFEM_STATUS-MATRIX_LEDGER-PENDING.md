---
name: 26_11_30_1230_ID-UNVERIFIED_WO-20261130-THON-RFEM_STATUS-MATRIX_LEDGER-PENDING
artifact_type: STATUSREPORT
version: '1.0'
status: ENTWURF
timestamp: '2026-11-30T12:30:00+01:00'
timezone: Europe/Vienna
role_id: ID-UNVERIFIED
verfasser: "Claude (Projekt-Thread THON-DLUBAL-RFEM); Rollen-ID ungeklaert, _AGBS §9"
executor: "claude.ai Projekt-Thread + Remote Control (Windows-Host JUL, RFEM 5.29)"
model_id: null
ticket_id: WO-20261130-THON-RFEM
ticket_status: PROPOSED (nicht im TICKET_REGISTRY registriert)
registration_status: REGISTRATION_PENDING
verification_status: WRITTEN_UNVERIFIED
quellen:
  - "SANDBOX\\2026-11-30\\TASK-STATUS-MATRIX.md (PC, Remote-Control-Lauf)"
  - "26_11_30_STATUS-MATRIX_THON-DLUBAL-RFEM.md (Projekt-Thread)"
regelwerk: "_AGBS.md v007.2 (gdrive:10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg), §4 Dateiregel, §5 Ablage, §7 Persistenz"
hash_scope: body_utf8_after_closing_frontmatter_lf
content_hash_sha256: 11f9e85e3f5ea9d58a872ef768660b6560d31f4a382dff639ddce8d00f8dcf4e
---
# STATUS-COMPLETION-MATRIX (MASTER) · THON-DLUBAL-RFEM · Stand 30.11.2026, 12:20

**TL;DR:** RUN0–RUN3 erledigt: Inventar, DXF-Parse, RF5 per COM gelesen, Abgleich. **Blockiert** bei RUN4, weil drei Entscheidungen von Julian fehlen: Basisdatei, Stahlgüte, Querdach Ost. RUN5–RUN9 sind offen.

| RUN | Task | Status | % | Evidenz / Artefakt | Blocker / Nächster Schritt |
|---|---|---|---|---|---|
| RUN0 | Preparse: Inventar, Hashes, Prompt | ✅ PASS | 100 | Prompt v1.0 (.md), SHA-256-Liste | – |
| RUN1 | DXF→NSM (ezdxf, SEMA2D-Blocknamen) | ✅ PASS | 100 | `sema2d_parser.py` (case-insensitive), 305 Kandidaten | Nennmaß ≠ Hüllbox (QS runden) |
| RUN2 | RF5 per COM lesen (Kopie, Selbsttest) | ✅ PASS | 100 | Selbsttest 16/16, `rf5_model.json`, CSVs | – |
| RUN3 | Abgleich DXF ↔ RF5 + Korrekturliste | ✅ PASS_SCOPED | 90 | `diff.csv`, `korrekturliste.md` | Achsabstand Median 142 mm; Zuordnung Exzentrizität verfeinern |
| RUN4 | G2-Gate: Ingenieur-Entscheide | ⛔ BLOCKED | 0 | – | ① Basisdatei v1.0 (= Ordner „Achtung nicht richtig“)? ② S235/S355? ③ Querdach Ost ja/nein? + Kopplungen starr, Fußpfetten-Lager |
| RUN5 | RF5 korrigieren (neue Arbeitskopie) | ○ offen | 0 | – | wartet RUN4: Material C24 EN 338, Stahl EN 10025-2, QS, fehlende Bauteile |
| RUN6 | Lasten / LK prüfen (EN 1990 + ÖNORM B 1991) | ○ offen | 10 | LF1–7, 14 LK erfasst | LF-Kategorien alle „Ständig“ → S/W korrigieren; GZG-LK + RK fehlen |
| RUN7 | Berechnung (Clean + CalculateAll, ΣV/ΣM) | ○ offen | 0 | – | nach RUN5/6 |
| RUN8 | Bemessung EC5 (Holz) + EC3 (Stahl), η-Tabelle | ○ offen | 0 | – | KLED/NKL, kmod, γM, kh, ksys, Imperfektionen festlegen |
| RUN9 | Report → Drive `_INDEX` + SQLite-Ledger | ◐ laufend | 30 | Prompt, Parser, RUN2-3-Ordner im `_INDEX` | Endbericht nach RUN8 |

**Gesamtfortschritt:** ca. 25 %, gewichtet nach Aufwand. Nach Anzahl gezählt sind 4 von 10 RUNs erledigt, also 40 %. Für Entscheidungen gilt der gewichtete Wert.

## Entscheidungs- und Aufgabenliste (Details zu RUN4–8)
| # | Aufgabe | Stufe | Status | Was fehlt |
|---|---|---|---|---|
| B1 | v1.0 als Grundlage bestätigen | Mensch | ⛔ | deine Bestätigung |
| B2 | Stahl-QS auf S235/S355 (EN 10025-2) | G1 | ⛔ | Stahlgüte |
| B3 | Holz auf C24 nach EN 338 | G1 | ⬜ | nach B1 |
| B4 | Einwirkungskategorien Schnee/Wind | G1 | ⬜ | nach B1 |
| B5 | QS korrigieren (Stäbe 38, 16, 26, 39, Zangen) | G1 | ⛔ | Planprüfung |
| B6 | Querdach Ost (Firstpfette 17,5/33, Sparren, Kehlbohlen) | G2 | ⛔ | Modellgrenze ja/nein |
| B7 | Kopplungen als Starrstab | G2 | ⛔ | Freigabe |
| B8 | Lager Fußpfette, Rahmenfuß | G2 | ⛔ | Verankerungsdetail |
| B9 | GZG/RK, KLED/NKL, Imperfektionen | G1 | ⬜ | nach B2–B4 |
| B10 | Rechnen in neuer Arbeitskopie, ΣV/ΣM | G1 | ⬜ | nach B2–B9 |
| B11 | Bemessung EC5/EC3 | G1 | ⬜ | nach B10 |
| B12 | Ingenieurfreigabe | G4 | ⬜ | nur Mensch |
| B13 | Bezugsachse: Systemlinie Plan oder DXF-Schwerachse (Δ Median 142 mm) | G2 | ⛔ | Entscheid |

**Hinweis:** Diese Datei ist die einzige gültige Matrix (SSOT). `TASK-STATUS-MATRIX.md` auf dem PC ist überholt.

**Ablage:** `G:\Meine Ablage\_INDEX\THON-DLUBAL-RFEM_RUN2-3_2026-11-30\` · Prompt `26_11_29_ID01_PROMPT_…_v1.0.md` (Drive `_INDEX`)

**Korrektur gegenüber v1.0:** „ASME A53“ ist kein Modellmaterial, sondern ein Bibliotheksrest. Tatsächlich hängen alle Profile, auch HEA/HEB/QRO, an C24 DIN 1052.
