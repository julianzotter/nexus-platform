---
report_nr: "0281"
id: ID06
runtime: "Claude Code (Opus 5.5, claude.ai Cloud-Session)"
agbs_gelesen: "_AGBS.md v007.3"
auftrag: "ID01 2026-12-10 21:05: Dashboard-Fakten direkt korrigieren, danach oder bei Problemen Statusreport"
bezug: "Bericht 0280 (Quellen-Check)"
status: BLOCKED_DIRECT_EDIT
---
# Statusreport · Dashboard-Fakten-Korrektur

## TL;DR
- **Direkte Korrektur nicht möglich (BLOCKED):** Das Dashboard „AI-AEC-STRUCTURAL-ENGINEERING-KNOWLEDGE-SYSTEM.html“ liegt in einem claude.ai-Design-Projekt (`/design/p/019e0fa8…`). Diese Session erreicht es nicht: Die Artifact-Tools listen nur das Plakat (`3cc8de75…`, ohne Meilensteine) und „AEC AI ENGINEERING KNOWLEDGE SYSTEMS“ (`1cae0276…`, Prix Beton/Wissens-Atlas, keine Treffer für Aspdin/Hetzer). Die Text-Kopie in WORK (`26_12_10_ID01_EVALUATION…md`) gehört ID01 und ist für den Connector nicht bearbeitbar (canEdit=false).
- **Workaround:** Ersetzungstabelle und fertiger Prompt für Claude Design unten. Einfügen dauert ca. 2 min.
- Statusregel: VER nur bei Quelle ≥ P2 (Patent/Statistik ≥ P1/P2), sonst bleibt CHK mit verbesserter Quelle.

## 1 Ersetzungen (alt → neu)
| # | Stelle | Alt | Neu | Status alt → neu |
|---|---|---|---|---|
| E1 | 1.2 Probleme · Emissionen | Hohe graue Emissionen mineralischer Bindemittel, v. a. Zement | Zement: ca. 8 % der globalen CO2-Emissionen inkl. Energie; Prozessemission 1,58 Gt CO2 (2023), Karbonatisierungs-Senke 0,84 Gt/a · Quelle: Chatham House 2018; Niu et al., ESSD 17:2231 (2025) | CHK → VER |
| E2 | 1.2 Probleme · Abfall | Bau- und Abbruchabfälle als großer Abfallstrom (Eurostat) | Bauwirtschaft: 38,2 % von 2 196 Mio. t EU-Abfall (2024), größter Einzelstrom · Quelle: Eurostat, Waste statistics (Datenstand 10/2026) | CHK → VER |
| E3 | 2.2 · 1824 Patent | Britisches Patent 1824, J. Aspdin · Quelle: GB-Patent Nr. 5022 (1824) | GB-Patent Nr. 5022, erteilt 21.10.1824, J. Aspdin, Leeds: „An Improvement in the Modes of Producing an Artificial Stone“ · Quelle: Patentschrift GB 5022/1824 | VER → VER (präzisiert) |
| E4 | 2.2 · 1824 Relevanz | Basis moderner Betonbauweise; Hauptquelle grauer Emissionen · Quelle: Übersichtsliteratur | Namensgeber des Portlandzements; Produkt 1824 ≈ hydraulischer Kalk, Klinkerung bei ca. 1450 °C erst 1843/44 (W. Aspdin, I. C. Johnson) · Quelle: MPA „Portland Cement 200 Years“ (2024), nach Blezard | CHK → CHK (Quelle P4; Primär Blezard offen) |
| E5 | 2.2 · 1906 Patent | DRP 197773, O. Hetzer, 1906 · Quelle: DRP 197773 | DRP 197773, O. Hetzer, Weimar; Anmeldung 21.06.1906, Schutz ab 22.06.1906 · Quelle: DRP 197773 (Register DE197773C) | VER → VER (präzisiert) |
| E6 | Status-Zähler | REVIEW: 8 OFFEN / VER 5 · CHK 4 | unverändert: Zähler bezieht sich auf das Demo-Audit (9 Fakten, unbekannte Zuordnung); nach Einpflegen neu zählen | offen |

## 2 Prompt für Claude Design (kopieren)
```
Aktualisiere in AI-AEC-STRUCTURAL-ENGINEERING-KNOWLEDGE-SYSTEM.html ausschließlich diese Texte und Statusbadges, Layout unverändert:
E1 Abschnitt 1.2 "Emissionen": Text = "Zement: ca. 8 % der globalen CO2-Emissionen inkl. Energie; Prozessemission 1,58 Gt CO2 (2023), Karbonatisierungs-Senke 0,84 Gt/a", Quelle = "Chatham House 2018; Niu et al., ESSD 17:2231 (2025)", Status VER.
E2 Abschnitt 1.2 "Abfall": Text = "Bauwirtschaft: 38,2 % von 2 196 Mio. t EU-Abfall (2024), größter Einzelstrom", Quelle = "Eurostat, Waste statistics (10/2026)", Status VER.
E3 Meilenstein 1824 "Patent": Text = "GB-Patent Nr. 5022, erteilt 21.10.1824, J. Aspdin, Leeds", Quelle = "Patentschrift GB 5022/1824", Status VER.
E4 Meilenstein 1824 "Relevanz": Text = "Namensgeber des Portlandzements; Produkt 1824 ≈ hydraulischer Kalk, Klinkerung ~1450 °C erst 1843/44 (W. Aspdin, I. C. Johnson)", Quelle = "MPA 2024 nach Blezard", Status CHK.
E5 Meilenstein 1906 "Patent": Text = "DRP 197773, O. Hetzer, Weimar; Anmeldung 21.06.1906, Schutz ab 22.06.1906", Quelle = "DRP 197773 (DE197773C)", Status VER.
Danach die VER/CHK-Zähler neu zählen.
```

## 3 Status je Ebene (AGBS §8)
| Ebene | Status |
|---|---|
| Dashboard geändert | BLOCKED (kein Zugriff auf Design-Projekt) |
| Korrekturvorlage | erstellt (dieser Bericht) |
| Drive WORK | WRITTEN, Größenabgleich |
| GitHub | Branch id06/nexus-l1-source-check |
| Registry | REGISTRATION_PENDING |

## 4 Nächster Schritt
ID01: Prompt in Claude Design einfügen **oder** Design-Projekt als Artifact in dieses Projekt holen bzw. die HTML-Datei hochladen; dann setzt ID06 E1–E5 direkt um und verifiziert per Readback.
