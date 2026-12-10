---
report_nr: "0280"
id: ID06
runtime: "Claude Code (Opus 5.5, claude.ai Cloud-Session)"
agbs_gelesen: "_AGBS.md v007.3 (gdrive:10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg), 2026-12-10 19:3x UTC"
auftrag: "IMPROVEMENT#10 + #11 (ID01, 2026-12-10 20:22 Europe/Vienna)"
status: REVIEW_PENDING
registration_status: REGISTRATION_PENDING
---
# Quellen-Check Meilensteine + L1-Ingestion/RAG-Gate

## TL;DR
- 4 CHK-Fakten geprüft: **2 VER** (Aspdin GB 5022, Hetzer DRP 197773), **3 KORR** (Aspdin-Relevanz, Zement-CO2, Bauabfall präzisiert). Kein Fakt widerlegt.
- #10 → **Skill** `nexus-source-check` (kein Plugin: ein Ablauf, keine eigene Laufzeit).
- #11 → Python-MVP `tools/nexus_l1` (Preparse → Structured → Semantic → Clause-Index/BM25 → NO_SOURCE_NO_CLAIM-Gate), **17/17 Tests grün**; Skill `knowledge-ingestion` v0.2.0 erweitert, neuer Skill `nexus-rag-gate`.
- Norm-PDFs nicht geladen → nur synthetische Fixture getestet; echte EC2/EC5/OIB-Läufe offen.

## 1 Quellen-Check (#10)
| Fakt | Status | Korrigierte Fassung | Beleg (Stufe) |
|---|---|---|---|
| Aspdin 1824 | VER | GB-Patent Nr. 5022, erteilt 21.10.1824, „An Improvement in the Modes of Producing an Artificial Stone“ | [Transkript Patentschrift](https://cementkilns.co.uk/cemkilndoc008.html) (P1) |
| Aspdin = Basis moderner Beton | KORR | 1824-Produkt ≈ hydraulischer Kalk; Klinkerung ~1450 °C erst 1843/44 (W. Aspdin, I. C. Johnson) | [MPA 2024, S. Timeline](https://cement.mineralproducts.org/MPACement/media/Cement/Publications/2024/Portland_Cement_200_Years_of_Building_for_the_Future.pdf) (P4) |
| Hetzer 1906 | VER | DRP 197773; Anmeldung 21.06.1906, Schutz ab 22.06.1906, Ablauf 22.06.1926 | [Google Patents DE197773C](https://patents.google.com/patent/DE197773C/enExample) (P1-Register) + Hetzer-100-Broschüre (Drive) |
| Zement-Emissionen | KORR | ~8 % globaler CO2 inkl. Energie (2018); Prozessemission 1,58 Gt CO2 (2023); Karbonatisierungs-Senke 0,84 Gt/a | [Chatham House 2018](https://www.chathamhouse.org/2018/06/making-concrete-change-innovation-low-carbon-cement-and-concrete-0/executive-summary) (P4), [Niu et al. 2025, ESSD 17:2231](https://essd.copernicus.org/articles/17/2231/2025/) (P3) |
| Bau-/Abbruchabfall | KORR | EU-27 2024: 2 196 Mio. t gesamt, Bau 38,2 % (2022: 38,4 %) | [Eurostat Waste statistics](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Waste_statistics) (P2) |

Offen: Patentschrift-PDF DEPATISnet (Ausgabedatum), Blezard-Primärquelle, aktueller GCB-Anteil (OWID-Host im Netz gesperrt), AT-Abfallwert (BAWP).
Maschinenlesbar: `knowledge/source-checks/26_12_10_2029_milestones.jsonl`.

## 2 L1-Ingestion + RAG-Gate (#11)
| Stufe | Modul | Prüfung |
|---|---|---|
| Preparse | preparse.py (MD/TXT/PDF via pypdf) | L03 text_raw erhalten, G06 PDF-Anker Seite |
| Structured | structured.py, Clause-ID `DOC#6.1.2(3)`, `:eq()`, `:tab()`, `:noteN`, Anhang | L04 |
| Semantic | semantic.py: Modalität, Symbole, Zahl+Einheit, Xrefs, NDP, Tags | L05, L07 |
| Index | index.py: clauses.jsonl, clause_index.json, bm25.json, manifest (root_hash), atomar | L01 Determinismus, L02 Config-Hash |
| Gate | gate.py: R1–R4 Retrieval, G1–G6 Claim-Gate | G01–G05 |

Tests: `pytest tests/test_nexus_l1.py` → 17 passed. Gesamtsuite: 603 passed, 2 failed (`test_data_dashboard`, schon vor der Änderung rot: Commit fehlt im Shallow-Clone).
Sicherheit: `data/packages/` in `.gitignore` ergänzt (lizenzierte Normtexte nie ins Repo).

## 3 Skills
- NEU `skills/nexus-source-check/SKILL.md`
- NEU `skills/nexus-rag-gate/SKILL.md`
- ERWEITERT `skills/knowledge-ingestion/SKILL.md` v0.2.0 (Kopie des Account-Skills + L1-Abschnitt)
Account-Skills: als Vorschlag zum Speichern an ID01 übergeben.

## 4 Nächste Schritte
1. ID01: Norm-PDF (z. B. EN 1995-1-1 + ÖNORM B 1995-1-1) lokal ingestieren, Klassifikation `restricted`.
2. Gold-Set 20 Fragen je Norm für Recall@5 (knowledge-quality-gate Q07).
3. Dashboard-Fakten auf die korrigierten Fassungen umstellen.
4. Unabhängiger Review (AGENTS.md Pkt. 8) vor Release.
