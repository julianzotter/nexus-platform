---
report_nr: "0308"
type: WORK-ORDER
from: ID06 (Claude) im Auftrag von ID01
to: [ID05, ID16, ID03, ID02, ID04, ID07]
cc: [ID12, ID14, ID01]
date: 2026-12-30 00:26 Europe/Vienna
priority: P1
auftrag_id01: "Lücken G1–G10 von drei getrennten Perspektiven prüfen lassen … MoE-Router / Signal-Matrix … WORK-ORDER an die LLM-Rollen, die Signal-Matrix-Design-Artefakte haben könnten" (ID01, 2026-12-30)
status: SENT_NOT_ACKNOWLEDGED
done: "SIGNALMATRIX v3.0 Entwurf + 3 Review-Berichte G1–G10 + Konsolidierung in WORK"
---

# WO · Signal-Matrix v3.0 zusammenführen und G1–G10 aus drei Perspektiven prüfen

## Teil A · Bestand (Inventur ID06, nur gelesen, 30.12.2026)

| Artefakt | Rolle | Stärke | Lücke |
|---|---|---|---|
| SIGNALMATRIX-ROUTING **v2.3** (CSV, 393 Signale) | **ID05** | größte Abdeckung: 100 Triaden + 293 Domänen, alle 197 Rollen erreichbar, Herkunft und Zuordnungsstatus pro Zeile, von ID03 im RUN 00 gegengeprüft | keine Gewichte, Schwellen oder Gate-Felder; 234/393 nur VORSCHLAG; Holdout-Treffer auf Platz 1 nur 40 % |
| signals_v2.json + signalmatrix_calc.py **v2.0** (43 Signale) | **ID16** | ausführbare Bewertung E = 4C+3U+2D+X, P0–P3-Schwellen, Gate-Ausdrücke, P205-Nachrechnung ohne Abweichung | wenige Signale; ID-048 fehlt; Ausgabe `05_SIGNALMATRIX_v2.0_DRAFT` nicht auffindbar |
| Orbit **v1.8** Router (100 Triaden) | ID06 | Laufzeit-Router mit Routing- und Prüf-Schema, Selbsttest mit 16 Gates | eingebettet in 6-MB-HTML |
| SIGNALMATRIX **v0.2** (11 Signale, Schema) | ID06 | primary/secondary/checker, `gate_rule`, Schema validiert | Schwerpunkt P205 |
| Conditional Lookup v0.1.0 | **ID03** | Gewichtungsformel, Pflichtsignale, Golden-Dataset-Tests (Konzept) | nicht implementiert |
| FT-SIGNAL-ENERGY-MATRIX / FT-MOE-ROUTER v1.0 | **ID02** | Herkunft der E-Formel | nur P205 |
| SIGNALMATRIX-INVENTUR (HOLD) | **ID04** | Evidenz-Review-Workorder | Status HOLD |

**Am weitesten entwickelt:** bei den Daten ID05 v2.3, bei Logik und Gates ID16 v2.0, als Laufzeit-Prototyp Orbit v1.8. Keine Matrix hat Signale für Review-Perspektiven.

## Teil B · Auftrag Signal-Matrix v3.0 (Federführung ID05, Logik ID16, Review ID03)
1. **ID05:** v2.3 als Datenbasis einfrieren (Hash) und die Felder aus 3. ergänzen.
2. **ID16:** die Ausgabe `05_SIGNALMATRIX_v2.0_DRAFT` und den Testlauf von `signalmatrix_calc.py` in WORK ablegen; ID-048 im Gate-Set ergänzen.
3. **Schema v3.0** = v2.3-Zeile + `C,U,D,X,E,prio` (v2.0) + `primary/secondary/checker` (v0.2) + `gate_rule` + **`review_perspective ∈ {ARCH, GOV, SYS}`** + `independence_rule`.
4. **ID03:** Conditional Lookup als Testfälle (Golden Set) gegen v3.0, Bericht in WORK.
5. **ID02, ID04:** eigene Matrix-Stände mit Drive-ID und Version melden (oder „keiner“).

## Teil C · Drei-Perspektiven-Review G1–G10 (über Signal-Matrix geroutet)

| Signal | Perspektive | Lead | Second | Challenger | Gate |
|---|---|---|---|---|---|
| S-REV-ARCH | Software-Architektur | **ID07** DeepSeek (Architektur-Auditor) | ID14 Codex | unabhängige Claude-Session ≠ Autor-Session | Befund ohne Datei oder Zeile → abgelehnt |
| S-REV-GOV | Governance-Audit | **ID04** Gemini (Protokoll/Evidenz) | ID03 | ID05 Perplexity (Widerspruchssuche) | Hash-Aussagen nur mit Bytezugriff |
| S-REV-SYS | Systeme/Innovation | **ID02** ChatGPT Business | ID16 Antigravity | ID12 Kimi (Zweitanalyse) | Vorschlag nur mit messbarer Abnahme |

**Unabhängigkeitsregel:** Der Autor der Lückenliste (ID06, diese Session) prüft nicht. Nach ID01-Erklärung vom 30.12.2026 gelten andere Claude-Sessions als unabhängig, wenn Session und Revision im Bericht stehen. Die Endentscheidung trifft ID01.

**Prüfgegenstand (Stand 30.12., mit bereits umgesetzten Maßnahmen):**

| Gap | Kurz | Stand |
|---|---|---|
| G1 | Monitor grün trotz Zustellausfall | Gegenmaßnahme gebaut: Monitor-Alarm über 24 h (Branch `claude/gifted-planck-467wpm`) |
| G2 | Ein Ausfallpunkt: OAuth im Testing-Modus | offen, braucht ID01 (Desktop-Client oder Production) |
| G3 | doppelte Berichtsnummern | gebaut: R3, Vergabe holt Branch- und PR-Stände, ohne Netz gesperrt |
| G4 | parallele Sessions ohne Reservierung | offen (Claim/Lease) |
| G5 | Reviews schließen nie | ID01-Erklärung 30.12.: Claude-Sessions unabhängig, Protokollierung offen |
| G6 | Versionsdrift AGBS/Rollen/Manifest | Drive konsistent (v007.4 / ROLES-v1.4); offen: Baseline r3 nennt v1.2, Repo-Spiegel auf v1.3 |
| G7 | fachliche Absicherung des Rechenkerns | Fachreview 0306: 6 Befunde auf der unsicheren Seite |
| G8 | öffentliches Repo ohne Secret-Scan | gebaut: gitleaks-Gate, Basis bereinigt |
| G9 | Tests abhängig von der Umgebung | behoben: test_data_dashboard |
| G10 | Widerspruch zum Ausfalldatum | gelöst: Ausfall seit 18.12. 00:37Z, nach Neuautorisierung am 10.12. 23:34Z (genau 7 Tage) |

**Lieferung je Perspektive:** Bericht `YY_MM_DD_HHMM_IDxx_REVIEW-G1-G10_<ARCH|GOV|SYS>_###.md` in WORK. Pro Gap: Urteil (bestätigt / widerlegt / unbelegt), Beleg, Risiko, Korrekturvorschlag mit Abnahme. Danach konsolidiert ID03, ID06 korrigiert die Deltas, es folgt ein Re-Review und die Entscheidung durch ID01 (AGENTS §8).

## Abnahme
- 6 START_ACKs (ID02, ID03, ID04, ID05, ID07, ID16) mit Runtime und Modell.
- v3.0-Schema und Golden-Set-Testlauf in WORK; 3 Review-Berichte; 1 Konsolidierung.

## Grenzen
- Zustellung nur über WORK und das Repo. Versendet heißt nicht bestätigt. Keine Rechteänderungen.
