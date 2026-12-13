---
name: nexus-registry-append-kit
description: "Registry-Append-Kit für file-registry.jsonl: Kandidaten-JSONL + Apply-Skript, idempotent (artifact_id, content_sha256), Dry-Run-Default, Snapshot, Präfix-Readback, Quittung. Wenn neue Artefakte registriert werden sollen und der Connector die Registry nicht überschreiben kann."
version: "1.1.0"
status: BETA
owner: ID06
tools: [python3, sha256sum, Get-FileHash]
runtime: "lokal (Windows-Workstation, G:-Mount) oder Remote Control; Python ≥ 3.9, nur Standardbibliothek"
depends_on: [source-governance]
code: skills/nexus-registry-append-kit/apply_registry_append.py
origin: "Kit 0282 (2026-12-10, angewendet 1.813 → 1.818 Zeilen, Wiederholung N = 0)"
---

# nexus-registry-append-kit

## Zweck
Standardweg, wie jede ID-Rolle neue Artefakte in die kanonische Registry bringt. Schreiber bleibt **ID06**; Append nur mit **ID01-GO** je Kit. Der Drive-Connector kann die Registry nicht überschreiben, deshalb läuft der Append lokal.

## Kit-Inhalt (eine ZIP je Kit, Name `YY_MM_DD_HHMM_ID06_REGISTRY-APPEND-KIT_<TAG>.zip`)
| Datei | Inhalt |
|---|---|
| `YY_MM_DD_HHMM_ID06_REGISTRY-APPEND_<TAG>.jsonl` | eine Zeile je Artefakt, `registration_status: REGISTRATION_PENDING`, `registered_at: null` |
| `apply_registry_append.py` | dieses Skript (unverändert, SHA im Kit-Bericht) |
| Kit-Bericht (.md) | Sollwerte: SHA-256 von ZIP, JSONL, Skript; Anzahl Kandidaten |

Pflichtfelder je Kandidat: `artifact_id` (`gdrive:<id>`), `content_sha256` (Rohbytes nach Drive-Readback), `name`, `owner`; empfohlen `provider_file_id`, `canonical_uri`, `ticket_id`, `size_bytes`, `sha256_scope`, `verification_status`, `provenance`.

## Ablauf (Runbook)
1. **Finden:** genau eine Registry `…\_developement\REGISTRY\file-registry.jsonl`; Snapshots und Repo-Kopien unter `LLM-LOCAL-SSOT` ignorieren. Mehr als eine → STOPP.
2. **Kit prüfen:** ZIP-SHA, in leeren Ordner entpacken (z. B. `C:\Temp\ID06_<TAG>_kit\`), JSONL- und Skript-SHA gegen den Kit-Bericht. Skript lesen.
3. **Dry-Run:** `python apply_registry_append.py <registry> <kandidaten.jsonl> --kit <TAG>` → JSON mit `NEW / PRESENT / REJECTED`.
4. **Anwenden (nur mit ID01-GO):** derselbe Aufruf mit `--apply`. Snapshot `file-registry.snapshot-before-ID06-APPEND-<TAG>-<UTC>.jsonl` liegt danach neben der Registry.
5. **Readback:** `lines_after = lines_before + NEW`; Skript prüft das Bytepräfix selbst (Exit 13 = Snapshot zurückgespielt). Nach 1–2 min: keine Drive-Konfliktkopie „(1)“.
6. **Wiederholung:** zweiter Lauf muss `NEW = 0` liefern (Idempotenz).
7. **Quittung** in WORK: `YY_MM_DD_HHMM_ID06_REGISTRY-APPEND-RECEIPT_<TAG>.md` mit Zeilen und SHA vorher/nachher, Snapshot, N, Status `FILE_VERIFIED` oder `BLOCKED` + Grund.

## Sperre (ab v1.1.0, ID01 13.12.2026)
- `--apply` hält eine Sperre vom Einlesen der Registry bis zum Readback: Ordner `reglock_<16 hex>` (atomares `mkdir`) mit `lock.json` (pid, host, agent_id, run_id, target, acquired_utc). Schlüssel = SHA-256 des kleingeschriebenen vollen Registry-Pfads, gleich wie `append_registry_serialized.ps1` (ID04), damit beide sich gegenseitig ausschließen.
- Ort lokal, nicht auf dem Drive-Mount: `NEXUS_LOCK_DIR` oder `%LOCALAPPDATA%\NEXUS\Locks`.
- Warten bis `--lock-timeout` (Standard 30 s, Polling 150–250 ms), dann Exit 14 `REGISTRY_LOCKED` mit Angaben zum Halter.
- Verwaist = älter als 5 min **und** PID auf diesem Host beendet (oder `lock.json` unlesbar). Dann wird der Ordner atomar nach `stale_<UTC>_<rand>` verschoben, nie gelöscht. Eine fremde, lebende Sperre wird nie angefasst.
- Freigabe im `finally`, nur wenn das eigene Token noch drinsteht. Dry-Run braucht keine Sperre.
- Jeder ID06-Schreiber auf JUL nutzt für `file-registry.jsonl` nur noch dieses Skript.

## Exitcodes
0 ok · 2 Argumentfehler · 12 Registry-Zeile kein JSON (nichts geschrieben) · 13 Präfix-Readback falsch (Snapshot zurückgespielt) · 14 Registry gesperrt (nichts geschrieben).

## Hard Gates
- Kein `--apply` ohne ID01-GO; Dry-Run ist Default.
- Nur anhängen; nie löschen, umsortieren oder bestehende Zeilen ändern.
- `@PENDING`-IDs und Zeilen ohne Pflichtfelder werden abgelehnt (`REJECTED`).
- Keine Konto-, Workspace- oder Secret-Angaben in Kandidaten oder Quittung.

## Historie
- 2026-12-13 ID06: v1.1.0 – Sperre gegen parallele ID06-Läufe (Anforderungen ID04/ID01: atomar, lokal, Timeout 30 s, Stale = 5 min + PID tot → Quarantäne, Exit 14). Tests: Fremdsperre → 14, Freigabe nach Fehler, Stale-Quarantäne, lebende alte Sperre bleibt, Paralleltest mit 2 Prozessen, 4 gleichzeitige Appends.
- 2026-12-13 ID06: v1.0.0 BETA – aus Kit 0282 verallgemeinert: `--kit`-Tag statt fest „0282“, Dry-Run-Default, Pflichtfeldprüfung, Dubletten im Kandidatensatz, JSON-Prüfung der Registry, Präfix-Readback mit Rücksicherung. Tests `tests/test_registry_append_kit.py`.
