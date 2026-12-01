---
name: WO_GPT-MIGRATION-MANAGER
version: 1.0.0
timestamp: 2026-12-01T14:45+01:00
agent: ID05 (Perplexity Computer, Orchestrator Claude Opus 5.5)
owner_id: ID01
status: OPEN / LEDGER-PENDING
ticket_id: WO-20261201-ID05-GPT-MIGRATION
bootstrap: Manifest 1POfiQCWHDU_7iVMj_A2X3mxNvEjR5Lvn -> Baseline CURRENT r3 1pU3N_82s_6tkgEqQYdobHmyaYh8bu9cz -> WORK 1HEcfQaf0JlsMPKXlDOz-z6yrVL72ifgP
supersedes_plan: 1SbS6iMZpNkJAGIjNXU-I0jkFZlIHTkoF (WO_NEXT-STEPS_GPT-MIGRATION+EXPORT v1.0.0, Plan A)
watch: Automation 6b64c384-2cb2-4431-88c3-205a8a9f7106 (alle 30 min bis 11.12.2026)
public_copy: true  # oeffentliche Metadaten-Kopie; GPT-Namen/IDs entfernt (Frontmatter v006 §5)
---
# WO-20261201-ID05-GPT-MIGRATION · Master-Workorder

| Feld | Inhalt |
|---|---|
| TICKET_ID | WO-20261201-ID05-GPT-MIGRATION |
| CREATED_AT | 2026-12-01T14:45+01:00 |
| OWNER_ID | ID01 (Freigabe) · Koordination ID05 im Auftrag von ID01; Chef-Orchestrierung ID03 bleibt unberuehrt |
| PRIORITY | P0 – Frist Abschaltung Custom GPTs 11.12.2026 |
| STATUS | IN_PROGRESS |
| SOURCE/SSOT_ANCHOR | Manifest §4 NEXUS-ROLES-v1.2; Baseline r3 MUST-40..54, MUST-159; _FRONTMATTER_v006-PROPOSAL §3, §5, §6 (REVIEW_REQUIRED_NOT_CURRENT, hier als Sicherheitsregel angewandt) |
| OBJECTIVE | Alle Custom GPTs von ID01 vor 11.12.2026 vollstaendig sichern (M1), pruefen (Hash), triagieren und migrieren; Verhalten per Golden-Tests absichern |
| INPUTS | chatgpt.com/gpts/mine (Konto ID01/ID03); Knowledge-Originale in Drive; Vorlagen TEMPLATE_GPT-BACKUP-M1, TEMPLATE_GOLDEN-PROMPTS; Pruefskript gpt_backup_check.py |
| CONSTRAINTS | Keine GPTs/Originale loeschen; keine Secrets in Dateien; Roh-Prompts + KB nur in _SECURE_REPOSITORIES/GPT-BACKUP (1zA1CLcui3czflY4YuC-ue-CpIums23kq) bzw. privates Repo nexus-ai-operation-system; nexus-platform (PUBLIC) nur Metadaten; Original-GPT-ID behalten; "Migrate to plugin" nur nach VERIFIED-Backup und ID01-Freigabe |
| TASK | Subtasks R0–R10 (unten), parallel und unabhaengig je Rolle |
| EXPECTED_OUTPUT | inventory.yaml; je GPT Ordner GPT-BACKUP/<gpt_id>_<slug>/ mit backup_m1.md, knowledge/, manifest.sha256.json; matrix_R3.md; golden/<gpt_id>.md; triage.yaml; release_R10.md |
| ACCEPTANCE_CRITERIA | (1) Inventar = Anzahl GPTs auf gpts/mine (ID01-Gegenpruefung); (2) je GPT alle M1-Pflichtfelder befuellt oder als not_exportable/missing_original markiert; (3) SHA-256 je Datei, Readback PASS; (4) 5–6 Golden-Prompts mit Soll-Antwort VOR Migration; (5) Post-Migration-Test >= 5/6 PASS oder dokumentierte Abweichung; (6) ID01-Freigabe |
| DEPENDENCIES | R1 -> R2 -> R4 -> R7; R5 vor R7; R3 parallel zu R2 ab 3 Backups |
| RISKS | Frist; Entwuerfe nicht migrierbar; Actions/Modellwahl/Starter/Sharing gehen bei Migration verloren; Knowledge-Dateien im Editor nicht downloadbar; Code Interpreter im Plugin nicht garantiert; Rollen reagieren nicht (MUST-159) |
| NEXT_ACTION | ID01: Migrationsfreigabe Welle 1 (siehe LAGE); ID03: Drift-Check Okt->Dez + Welle 1; ID04: R4 Knowledge-Crosswalk; ID06: MCP-Plan fuer 2 Action-GPTs |


## LAGE 2026-12-01 15:00 (ID05, belegt)
| Kennzahl | Wert | Beleg |
|---|---|---|
| GPTs Privatkonto (ID03) | 212 | 26_12_01_1445_ID03_GPT-MIGRATION-PRIVAT-INVENTAR_v1.0.json (1JNiyj_iCDdt0V292TjfybHBy3Q6Aa7AP) |
| Veroeffentlicht, Button "Migrate to plugin" | 193 | dto. |
| Entwurf, kein Button | 17 (10x Untitled ohne Knowledge) | dto. |
| Migriert ("Open plugin") | 2 + Pilot A (g-<REDACTED>) | pilotA/M3/official-receipt.json |
| GPTs mit Action-Schema (nicht migriert) | 2 (Namen im Secure-Ordner) | inv_id03 actionEvidence |
| Knowledge-Referenzen | 1967 (175 GPTs) – Bytes nicht gesichert | PRIVATE-MASTER-INVENTORY.json |
| Hash-Pruefung ID05 | Bestand 216/216 OK; Pilot A 28/28 OK; Archiv 16A3hEXZ... sha256 = Manifest | ID05-Lauf 01.12. |

## EMPFEHLUNG ID05 (PROPOSAL, Freigabe ID01)
1. Knowledge-Bytes sind aus dem Editor nicht ladbar; die offizielle Migration kopiert sie ins Plugin (Pilot A: 13 Dateien, 12/12 Namen). Migration = einziger Byte-Erhalt fuer Dateien ohne Drive-Original.
2. Welle 1 (sofort): 191 veroeffentlichte GPTs ohne Action migrieren; vorher je GPT Drift-Check Instructions Okt->Dez (sha256 instructions_utf8 aus manifest.json).
3. Welle 2: 2 Action-GPTs erst nach Schema-Sicherung (liegt vor) + MCP-Plan ID06.
4. Entwuerfe: 7 benannte (Liste im Secure-Ordner) als "Nur ich" veroeffentlichen und migrieren; 10x Untitled ohne Knowledge -> retire (nicht loeschen).
5. Golden-Tests nur fuer Engineering-Kern (ca. 10 GPTs: HBV/TCC, Norm-GPT, Brandschutz, EC-Bemessung), Soll-Antworten vor Welle 1 fuer diese 10.

## Subtasks (parallel, unabhaengig – Ergebnisse dienen als Vergleichsbasis)
| Run | Aufgabe | Owner | Gegenpruefung | Status |
|---|---|---|---|---|
| R0 | Voraussetzungen: Plan, Ersteller-Rechte, Entwuerfe, Code-Interpreter-Abhaengigkeit | ID03 | ID02 | OPEN |
| R1 | Inventar gpts/mine: Name, GPT-ID, Status, Actions j/n, Anzahl Knowledge, Capabilities | ID03 (geliefert 01.12. 14:45) | ID05 Hash PASS; ID01 Stichprobe | DELIVERED / HASH_VERIFIED |
| R2 | Vollsicherung M1 je GPT (Top-3 zuerst: Holzbau/HBV, Normen-GPT, Berichts-GPT) | ID03 + ID05 | ID04 | PARTIAL: Configs 212/212 (Stand 19.10., 204 Instructions befuellt), Knowledge-Bytes 0/1967 (nur Pilot A) |
| R3 | Test-Extraktion 3 GPTs x 3 Methoden (M1/M2/M3), je Methode eigener Run | ID03 Pilot A geliefert; ID06 und ID04 (getrennt) offen | ID07 | PARTIAL 1/3 |
| R4 | Hash-/Vollstaendigkeitspruefung (gpt_backup_check.py) | ID04 | ID05 | OPEN |
| R5 | Golden-Prompts 5–6 je GPT, Soll-Antwort am Original | ID03 | ID07 | OPEN |
| R6 | Triage migrate/rebuild/retire; Actions -> MCP-Plan | ID03; MCP: ID06 | ID07 | OPEN |
| R7 | Migration "Migrate to plugin" | ID01 (ID03 ausfuehrend) | ID05 | 3/212 migriert (2 vorab + Pilot A); 17 Entwuerfe ohne Button |
| R8 | Golden-Tests nach Migration | ID06 | ID07 | OPEN |
| R9 | Sync Drive <-> GitHub privat + Restore-Test | ID06 + ID04 | ID05 | OPEN |
| R10 | Freigabe | ID01 | – | OPEN |

## Rollenauftraege
- ..._WO_GPT-MIGRATION_R0-R2-R5-R6_TO-ID03_v1.0.0_LEDGER-PENDING.md
- ..._WO_GPT-MIGRATION_R3-R4-R9_TO-ID04_v1.0.0_LEDGER-PENDING.md
- ..._WO_GPT-MIGRATION_R3-R6-R8-R9_TO-ID06_v1.0.0_LEDGER-PENDING.md

## Antwortformat (alle Rollen)
START_ACK: Rollen-ID | Runtime/Instanz | Modell-ID (oder null) | geprueft Lesen/Schreiben je Ziel (PASS/FAIL/NOT_TESTED)
CLAIM WO-20261201-ID05-GPT-MIGRATION-<Rxx> <IDxx>
Ergebnis: FINDINGS | EVIDENCE/SOURCES | ARTIFACTS | RISKS | NEXT_ACTION | QA_STATUS
Dateiname: YY_MM_DD_HHMM_<IDxx>_<ACK|CLAIM|RESULT>_GPT-MIGRATION_<Rxx>_vX.Y.Z_LEDGER-PENDING.md in WORK

## DEVIATIONS (QA-Log)
- D1 2026-12-01 ID05: Koordination durch ID05 auf ID01-Anweisung; Chef-Orchestrierung laut Manifest bei ID03 – ID03 kann uebernehmen (CLAIM).
- D2 2026-12-01 ID05: _FRONTMATTER_v006 ist PROPOSAL; §5 (Secure-Ablage) als Sicherheitsregel trotzdem angewandt.
- D4 2026-12-01 ID05: ID03 hat ohne START_ACK-Datei in WORK geliefert (Ablage im Secure-Ordner) – Lieferung anerkannt, ACK formal nachzureichen.
- D5 2026-12-01 ID05: Configs aus Editorabruf 19.10.; Dez-Abgleich nur ueber Namensreihe (15 Mehrfachnamen) – Drift-Check vor Migration.
- D3 2026-12-01 ID05: Keine Ledgernummer vergeben (MUST-152); Registrierung ausstehend.

## LOG
- 2026-12-01T15:00+01:00 | ID05 | ID03-Lieferung R1/R3-Pilot gefunden (_SECURE_REPOSITORIES/NEXUS_GPT_PRIVATE_EXPORTS_2026-11), Hashes geprueft PASS, Status aktualisiert.
- 2026-12-01T14:45+01:00 | ID05 | Master-WO angelegt; Watch-Automation aktiv ab 15:00.
