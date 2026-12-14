# c't / NEXUS — Fokusnavigator und Archiv-Skill

Stand: 14.12.2026 · additive Sicherung · Version 1.0

## Öffnen

`ct_focus_dashboard.html` herunterladen und im Browser öffnen. Die einzelne Datei enthält Daten, CSS und JavaScript. Suche, Themen-/Prioritäts-/Heftfilter, Detaildialog, lokale Merkliste und CSV-Export benötigen keinen Server. Nur bewusst geöffnete Verlagslinks benötigen Internet und gegebenenfalls ein Heise-Abonnement. Es gibt keine automatische Cloudübertragung.

## Belegter Umfang

- 81 kuratierte Einträge: 79 aus CROSSYEAR v1.1 + H1/20, ergänzt um zwei P0-Artikel-Auszüge aus Heft 26/2026.
- 26 vom Nutzer bereitgestellte Heftlinks. Das ist kein vollständiges Inhaltsverzeichnis aller Hefte.
- 13 redaktionelle P0-Leseempfehlungen. Priorität ist keine Fachfreigabe oder Produktverifikation.
- Die beiden neuen Wissensobjekte ergänzen bestehende Artikelidentitäten. Vier handschriftliche Themen-Leads bleiben getrennt und nicht volltextgeprüft.
- Konstruierte URLs, im Quellenindex beobachtete Links und gedruckte Kurzlinks bleiben gekennzeichnet. Keine neue Live-Linkprüfung in diesem Lauf.

## Reproduzieren

Python 3 und Node.js; keine zusätzlichen Bibliotheken für den Navigator.

```bash
python3 build_ct_dashboard.py --source base_input.json --extra issue26_input.json --output dist/index.html
node test_ct_dashboard.mjs
```

`CT_FOCUS_81.csv` ist der statische, maschinenlesbare Export. `base_input.json` und `issue26_input.json` enthalten ausschließlich die freigegebenen Navigationsfelder. Die vollständige private Quellarbeitsmappe wird hier nicht repliziert.

## Qualität und Grenzen

24 Logik-/Viewmodel-Prüfungen mit Node.js und minimalen DOM-Stubs bestanden. Browser-, CSS-Layout- und Geräteprüfung: NOT_RUN_ENVIRONMENT; die verfügbare Vorschau-Infrastruktur war nicht erreichbar. Der separate Skill-Validator besitzt 21 bestandene Offline-Tests. Herkunfts- und Strukturprüfungen bestätigen keine aktuellen Produktfunktionen.

Der Ordner `skills/ct-magazine-archiv-ssot` im Repository enthält SKILL.md, Datenschema, Validator, Tests und Darstellungsmetadaten. Seine Kernquellen wurden gegen die installierte Fassung geprüft. Keine neue produktive MCP-/RAG-Anbindung wurde deployt.

## Öffentliches Backup / private Originale

Diese Sicherung enthält bibliografische Metadaten, eigene kurze Einordnungen, Linklisten, Navigator, portable Skill-Dateien und QA-/Buildcode. Die pfadbereinigte `USERGUIDE_PUBLIC.md` ist eine Ableitung des 28-seitigen Druckdossiers.

Nicht öffentlich enthalten: lizenzierte Magazin-PDFs, Scans, Volltexte/OCR, private Notizen, private Drive-Routen und interne Steuer-/Statusdateien. Vollständiges PostScript/PDF-Dossier, Originalquellen, Ablagebelege und operativer Bericht verbleiben in der beauftragten SSOT. Dieses Paket ist deshalb ein bereinigtes öffentliches Backup, kein bitidentischer Spiegel der privaten Ablage.

Der Backup-Branch verändert weder `main` noch das kanonische NEXUS-Registry-Ledger. Die Registrierung durch die zuständige Rolle bleibt getrennt.
