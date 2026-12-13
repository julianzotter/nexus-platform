---
name: nexus-anythingsearch-discovery
description: Deterministische, read-only NEXUS Discovery und Reconciliation zwischen AnythingSearch.db, lokalen/gemounteten Laufwerken, Google-Drive-Metadaten-Dumps und file-registry.jsonl. Verwenden bei 404/Unmapped-Dateien, Pfad-/Namenskollisionen, Inventar-Refresh oder kontinuierlicher Discovery.
---

# NEXUS AnythingSearch Discovery

## Zweck
Lokale Codex-/Agent-Skill-Anleitung für die NEXUS-Gesamtinventur. Quellen bleiben read-only. Alle Ergebnisse sind Kandidaten/Nachweise mit klarer Statusgrenze; keine automatische Übernahme in die kanonische Registry und kein Release.

## Aktivieren bei
- fehlenden oder nicht abrufbaren Dateien (404, Unmapped, NOT_FOUND)
- Abgleich AnythingSearch.db ↔ Mount ↔ Drive-Metadaten ↔ `file-registry.jsonl`
- Mehrdeutigen Datei-/Namens-/Pfadtreffern
- Aufbau eines wiederholbaren lokalen Discovery-Refreshs
- Prüfung des NEXUS-Discovery-/SSOT-Sync-Bundles

## Governance
1. AnythingSearch.db ausschließlich über SQLite `mode=ro`/Backup-API lesen.
2. Drive-Mount und Quellregistries nicht verändern.
3. Ausgabe nur in isoliertem lokalen Discovery-/Staging-Verzeichnis.
4. Secrets, Credential-Dateien, Tokens und versteckte Konfigurationen nicht exportieren.
5. Keine automatische Löschung, Deduplizierung oder Registry-Masterentscheidung.
6. Konflikte `AMBIGUOUS` / `CONFLICT_MANUAL_ID01` belassen.
7. `FOUND`, `PATH_SIZE` oder Google-Objekt-Zuordnung ist kein SHA-256-Integritätsnachweis.
8. Cloud-Dumps sind keine Live-API-Delta-Abfrage; Löschungen/Tombstones müssen separat geprüft werden. Der Cloud-vs-Mount-Pfadvergleich muss Windows-case-insensitive erfolgen; die integrierte Implementierung verwendet dafür casefold-Schlüssel.
9. Jeder Run erhält Zeitstempel, Run-ID, Eingangsquellen und Status. `NO_RELEASE_GO` bleibt bestehen.

## Lokale Installation
Kopiere den gesamten Ordner `nexus-anythingsearch-discovery` nach:

`%USERPROFILE%\.codex\skills\nexus-anythingsearch-discovery\`

Die erwartete Struktur ist diese Skill-Datei plus `nexus_source/`, `scripts/`, `tests/` und `references/`. Nicht nur `SKILL.md` kopieren.

## Ablauf
### 1. Preflight
- Windows 11 / Python 3.12+ prüfen.
- Lokale Pfade und Rechte nur lesend prüfen.
- AnythingSearch DB eindeutig lokalisieren; bei 0 oder mehr als 1 Treffer STOP.
- SQLite Schema (`Files`, `Folders`) und `PRAGMA quick_check` prüfen.
- Drive-Mount Scan muss vollständig sein; jeder Scanfehler blockiert den Run.

### 2. Discovery Refresh
Aus dem Skill-Verzeichnis bzw. korrekt gesetztem Python-Paketpfad:

```powershell
python -X utf8 -m unittest discover -s tests -v
python -X utf8 scripts/nexus_cli.py (Bundle-CLI) + scripts/discovery.py (JUL entrypoint) + scripts/reconcile_cloud.py (Cloud-Dump wrapper) discover-refresh `
  --root "G:\Meine Ablage" `
  --db "$env:LOCALAPPDATA\Packages\4789ZeroByte.AnythingSearch_...\LocalCache\Local\AnythingSearch_...\AnythingSearch.db" `
  --home "$env:LOCALAPPDATA\NEXUS\Discovery"
```

Den tatsächlichen DB-Pfad vor Ausführung ermitteln; keine Platzhalter wörtlich übernehmen. Für `-I` muss das Paket installiert oder `PYTHONPATH` explizit über eine sichere Umgebung verfügbar sein.

### 3. Exact lookup
```powershell
python -X utf8 scripts/nexus_cli.py (Bundle-CLI) + scripts/discovery.py (JUL entrypoint) + scripts/reconcile_cloud.py (Cloud-Dump wrapper) discover-find `
  --home "$env:LOCALAPPDATA\NEXUS\Discovery" `
  --name "Dateiname.ext"
```
Nur exakte Basenames; mehrere Treffer manuell auflösen.

### 4. Cloud-vs-Mount
Nur nach Export eines aktuellen, read-only Drive-Metadaten-Dumps:
```powershell
python -X utf8 scripts/nexus_cli.py (Bundle-CLI) + scripts/discovery.py (JUL entrypoint) + scripts/reconcile_cloud.py (Cloud-Dump wrapper) cloud-reconcile `
  --mount-db "$env:LOCALAPPDATA\NEXUS\Discovery\inventory.sqlite" `
  --cloud-dir "C:\NEXUS\Discovery\cloud-dumps" `
  --base-root "G:\Meine Ablage\_developement" `
  --out-csv "C:\NEXUS\Discovery\Drive_Abgleich.csv" `
  --out-json "C:\NEXUS\Discovery\Drive_Abgleich.json"
```
Der Cloud-Dump muss dem im Code erwarteten JSON-Arrayformat entsprechen. Kein OAuth-Token in Kommandozeile, Log oder Datei schreiben.

### 5. Registry Reconciliation
- Nur Shadow-DB verwenden.
- Primär-/Sekundär-JSONL getrennt laden.
- Identität über Artifact-ID, Drive-ID, Revision und SHA-256 prüfen; Name nur Suchhinweis.
- Konflikte nicht automatisch mergen.
- Erst nach unabhängiger Prüfung und ID01-Freigabe in die kanonische Registry überführen.

## Statusvertrag
- `PATH_SIZE`: lokaler Pfad und Dateigröße stimmen überein; kein Byte-Hash-Beweis.
- `Google-Objekt`: Google-native Datei; lokaler `.gdoc/.gsheet/.gslides`-Verweis gefunden.
- `nur Cloud`: im Dump, nicht im Mount gefunden.
- `nur Mount`: im Mount, nicht im Cloud-Dump gefunden.
- `Größe prüfen`: Pfad vorhanden, Größenvergleich nicht bestätigt.
- `AMBIGUOUS_MOUNT`: mehrere lokale Einträge zum gleichen relativen Pfad.
- `NOT_FOUND`: in geprüften Quellen nicht gefunden; keine Aussage über endgültige Löschung.
- `CONFLICT_MANUAL_ID01`: widersprüchliche Identität/Hashes; manuelle Entscheidung erforderlich.

## Maintenance / Scheduler
Die Bundle-Skripte `scripts/run_nexus_maintenance_15m.ps1` und `scripts/register_nexus_scheduler_15m.ps1` sind nur Kandidaten. Vor Registrierung:
- Pfade und Python-Interpreter explizit konfigurieren.
- `-DryRun` ausführen und Ausgabe prüfen.
- prüfen, dass der Maintenance-Runner nur Shadow-DB/Staging schreibt.
- Task-Principal, S4U-Anmeldung, Netzlaufwerk-Verfügbarkeit, Laufzeitlimit und Logs testen.
- Erst nach separater Freigabe Scheduler installieren. Ein S4U-Task kann gemappte Netzlaufwerke ggf. nicht sehen; `G:` muss im Task-Kontext getestet werden.

## Abnahmekriterien
- Unit-/Integrationstests bestehen.
- Scanner-Fehlerzahl = 0.
- SQLite `quick_check` = `ok`.
- Run-ID in Status und DB konsistent.
- keine Schreibzugriffe auf AnythingSearch.db, Mount oder kanonische Registry.
- Mehrdeutigkeiten bleiben sichtbar.
- SHA-256 wird nur dort behauptet, wo Rohbytes tatsächlich gelesen und verglichen wurden.
- Cloud-Deletion-/Tombstone-Abgleich separat nachgewiesen.
- Cloud- und lokale Pfade case-insensitiv unter Windows vergleichen; Originalschreibweise und Duplikate dennoch erhalten.
- unabhängiger Review und ID01-Freigabe vor produktiver Aktivierung.


## Cloud Delta / Tombstone Reconciliation (separate from metadata dump comparison)

Use `scripts/drive_changes_reconciler.py` for Google Drive Changes API polling:
- OAuth scope: `drive.metadata.readonly`.
- Initialize once: `python scripts/drive_changes_reconciler.py --initialize`.
- Poll: `python scripts/drive_changes_reconciler.py`.
- State checkpoint: `%LOCALAPPDATA%/NEXUS/Discovery/drive_changes_state.json`.
- Append-only event ledger: `%LOCALAPPDATA%/NEXUS/Discovery/drive_changes.jsonl`.
- `TRASHED` means Drive item is in Trash (recoverable); `REMOVED_FROM_SCOPE` means removed from this account's change feed/scope, not necessarily permanent deletion.
- The script never deletes local files or registry entries. All deletion candidates require manual review and independent reconciliation.
- Page-token checkpoint advances only after the final page supplies `newStartPageToken`; ledger writes are fsync'd and replay-idempotent by a deterministic SHA-256 event identity derived from `file_id`, event time, removed/trashed state and available file metadata.

The existing `reconcile_cloud.py` remains a static metadata-dump reconciler; it is not the Changes API poller.

## Domain taxonomy and source inventory

- `taxonomy/domain_taxonomy.json` / `.csv`: German hierarchical domains and use cases.
- `taxonomy/source_inventory.json` / `.csv`: curated Drive-ID-based source inventory.
- `references/ARCHIVE_SCAN_REPORT.md`: secondary archive scan, including code-block and script-name candidates.
- Taxonomy classification never replaces Drive file IDs, repository commit IDs, or SHA-256 integrity evidence.


## RECOVERED-7 integrity verification

When a recovered seven-file bundle is extracted, run `scripts/verify_recovered_7_originals.py` against the extracted directory and the embedded `RECOVERED_7_SHA256SUMS.json` manifest. The verifier checks exact byte counts AND SHA-256. It rejects duplicate manifest names, flags duplicate case-insensitive filenames as `AMBIGUOUS`, and does not follow symlinks. `all_verified=true` proves only that the inspected extracted files match the supplied manifest; it does not prove Google Drive or WORK writeback/readback, original Drive identity, registry registration, independent review, or release approval. The release gate stays `NO_RELEASE_GO`.
