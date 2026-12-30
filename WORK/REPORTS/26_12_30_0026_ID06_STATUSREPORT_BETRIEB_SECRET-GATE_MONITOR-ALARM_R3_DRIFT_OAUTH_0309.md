---
report_nr: "0309"
author: ID06 (Claude, Cloud-Session "Material+Bauteilkatalog-Dashboard(UI)")
date: 2026-12-30 00:26 Europe/Vienna
branch: claude/gifted-planck-467wpm (kein PR; Merge durch ID01)
status: DONE_PARTIAL · NOT_MERGED · NOT_RELEASED
---

# Statusbericht · Secret-Gate, Monitor-Alarm, R3, G10, Versionsdrift, OAuth

## TL;DR
- **Gebaut und getestet:** Secret-Scan-Gate (gitleaks, in Actions grün), Monitor-Alarm bei mehr als 24 h ohne Zustellung, R3 (Berichtsnummern berücksichtigen offene PRs), Blocker `test_data_dashboard` behoben.
- **G10 gelöst:** Der aktuelle Ausfall läuft seit 18.12. 00:37Z, genau 7 Tage nach der Neuautorisierung am 10.12. 23:34Z. Damit ist der Testing-Modus als Ursache belegt.
- **Versionsdrift:** Drive ist konsistent (AGBS v007.4 und Manifest ROLES-v1.4, TOC-Hashes stimmen). Offen sind die Baseline r3 (nennt v1.2) und der Repo-Spiegel (v1.3, ID21 fehlt).
- **WORK-ORDERs:** 0307 (ID03, geplante Aufgaben reduzieren) und 0308 (Signal-Matrix v3.0 und Drei-Perspektiven-Review G1–G10).

## 1 Ergebnisse (Commits auf dem Branch)

| Run | Commit | Test | Wirkung |
|---|---|---|---|
| Monitor-Alarm (G1/O2) | 3f48da3 | 7 neue Tests, Gegenprobe gegen den alten Code rot; Monitor-Suite 48/48 | Ein Zustell-Workflow ohne Erfolg seit mehr als 24 h macht den Monitor rot und erzeugt eine `::error`-Annotation, die GitHub als Fehlschlag meldet. Fehlende Metadaten gelten als UNVERIFIED und lösen keinen Fehlalarm aus. Der Monitor prüft nie sich selbst |
| test_data_dashboard (G9) | ffc2767 | flacher Klon: 7 bestanden, 2 übersprungen mit Grund; CI=true: Fehler; volle Historie: 9/9 | In CI wird nie übersprungen |
| Secret-Gate (G8) | 11e028c, 99611eb | Repo: Exit 0; synthetischer Token: Exit 1; Actions-Run grün; Vertragstest 2/2 | gitleaks 8.28.0 mit gepinnter sha256, volle Historie und Arbeitsbaum, Werte geschwärzt; 5 Fehlalarme (Vokabular eines Vektorindex, sha256 einer Datei) mit Begründung in `.gitleaksignore` |
| R3 Ledger (G3/O3) | 1fb0af7 | 2 neue Tests, Gegenprobe rot; 12/12 | `allocate` holt alle Branch- und PR-Stände; ohne Netz gesperrt, mit `--offline` vermerkt. Restrisiko: eine parallele, noch nicht gepushte Vergabe bleibt unsichtbar |
| Fachreview PR #259 | 30f0de5 | Bericht 0306 | 14 Befunde, 6 auf der unsicheren Seite |

Gesamtsuite (flacher Klon, vor dem Fix): 806 bestanden, 2 fehlgeschlagen (test_data_dashboard). Danach 0 bekannte Fehler.

**Nicht erledigt:** Die native GitHub-Secret-Erkennung und der Push-Schutz sind **deaktiviert** (API: `secret_scanning: disabled`). Für öffentliche Repos sind sie kostenlos; aktivieren kann sie nur ID01 unter Settings → Code security.

## 2 G10 · Belege (Actions, Läufe pro Tag)
- Drive-Poll: zuletzt erfolgreich nach Zeitplan am 17.12., erster Fehlschlag 18.12. 02:04Z.
- Zustellung: erster Fehlschlag 18.12. 00:37Z.
- Neuautorisierung 10.12. 23:34Z (`workflow_dispatch` erfolgreich), danach bis 17.12. grün.
- 10.12. 23:34Z + 7 d = 17.12. 23:34Z → Fehlschlag ab 18.12. 00:37Z. Das passt zur 7-Tage-Grenze im Testing-Modus ([Google OAuth 2.0, Refresh token expiration](https://developers.google.com/identity/protocols/oauth2#expiration)).
- **Korrektur:** Meine frühere Aussage „0 erfolgreiche Läufe vom 07.12. bis 28.12.“ war **falsch**; vom 10.12. bis 17.12. lief alles. #265 („seit 18. Dez“) ist richtig.

## 3 BOOTSTRAP_ACK und Versionsdrift (ID01-GO 30.12.)
- **BOOTSTRAP_ACK:** WORK lesbar; TOC v1.2612150140 (`all_active: true`); die Hashes stimmen mit `tools/nexus_canon.json` überein.

| Datei (WORK) | Version | sha256 (live, gelesen 30.12.) | TOC/canon | Repo-Spiegel |
|---|---|---|---|---|
| _AGBS.md | v007.4 / ROLES-v1.4 | 594931980370… | ✓ gleich | ✗ v007.3 / v1.3 |
| Manifest §4 | ROLES-v1.4 (13.12.) | 10ed939b59bd… | ✓ gleich | ✗ ROLES-v1.2 |
| Baseline r3 | r3, **Text: ROLES-v1.2** | edd53ac17fb6… | ✓ gleich | ✗ andere Datei (ROLES-v1.3) |
| Rollenmatrix (Repo) | 1.3.0, ID01–ID20 | – | – | ✗ ID21 fehlt, ID13 alte Definition |

**Ursachen:**
1. Die Baseline nennt eine feste Rollenversion statt nur auf Manifest §4 zu verweisen.
2. Der Repo-Spiegel wird bei Rollen-Updates nicht mitgezogen; #224 hat v1.3 übernommen, ein v1.4-PR fehlt.
3. In anderen Ordnern liegen gleichnamige Kopien `00_NEXUS_MANIFEST__CURRENT__2026-09-28.md` mit altem Stand (9028 B). Wer nach Titel sucht, findet v1.2; daher kommt die Angabe „Manifest §4 v1.2“ in #247.
4. Die Drive-Beschreibung von `_AGBS.md` sagt noch „Inhalt = v006“.

**Auflösung:**
- (a) Baseline r4: nur den Rollenverweis versionsneutral formulieren („Manifest §4, aktuelle Fassung laut TOC“). Braucht ID01-Freigabe für den Text und danach `nexus_canon.py` freeze/release auf dem ID01-PC.
- (b) Repo-Übernahme v1.4 nach Muster #224: Rollenmatrix 1.4.0 (ID21 neu, ID13 = Dot Private), ROLE-ADOPTION-v1.4, AGENTS-Kopf, panel_roles, Tests; danach den geschwärzten AGBS-Spiegel v007.4 → **nächster Run von ID06** (GO liegt vor).
- (c) Die alten gleichnamigen Kopien umbenennen in `…__STALE-COPY__…`. Der Connector darf diese Dateien nicht ändern → ID01 manuell oder per Skript.
- (d) Beschreibung von `_AGBS.md` korrigieren → ID01.

## 4 OAuth-Erneuerung (G2) · Anleitung
**Empfehlung: Variante A (Production).** Ein Klick, danach einmal neu autorisieren. Refresh-Tokens laufen dann nicht mehr nach 7 Tagen ab (Google: die 7-Tage-Grenze gilt nur für den Testing-Status). Es erscheint die Warnung „nicht verifizierte App“, die du für deine eigene Nutzung bestätigst (Limit 100 Nutzer).

| Schritt | Wer/womit | Aktion |
|---|---|---|
| A1 | du im Browser, optional mit **Claude in Chrome** | Google Cloud Console → Projekt des Desktop-Clients → *Google Auth Platform → Zielgruppe (Audience)* → Status „Testing“ → **„App veröffentlichen“** → bestätigen |
| A2 | du, PowerShell im Repo auf dem PC | `powershell -ExecutionPolicy Bypass -File .\tools\windows\repair_drive_oauth.ps1` öffnet die Google-Zustimmung; Anmeldung und „Zulassen“ klickst **du selbst** |
| A3 | Skript | prüft Refresh und WORK-Zugriff und setzt die GitHub-Secrets über stdin |
| A4 | GitHub | „NEXUS Drive to GitHub“ manuell starten, dann 2 Polls hintereinander OK und 1 Zustellung mit Byte-Abgleich. Der neue Monitor-Alarm wird danach von selbst grün |

**Variante B (laut #265): neuer Desktop-Client im Personal-Modus.** Neues Projekt über die Personal-Onboarding-Seite, Drive API aktivieren, Client-JSON außerhalb synchronisierter Ordner ablegen, dann `repair_drive_oauth.ps1 -ClientJson "C:\…\client_secret.json"`. Die Verfügbarkeit des Personal-Modus habe ich nicht selbst geprüft (Quelle: docs/NEXUS-OAUTH-RECOVERY.md).

**Browser-Unterstützung:**
- **Claude in Chrome** (Browser-Erweiterung auf deinem PC) kann die Console-Navigation in A1/B übernehmen: Seite öffnen, Projekt wählen, Button finden. Du bleibst angemeldet und bestätigst selbst.
- Anmeldung, Zustimmungsdialog und Client-Secrets **nicht** automatisieren und **nie** in den Chat kopieren.
- A2/A3 laufen lokal (py, gh); das kann keine Browser-Erweiterung.
- Aus dieser Cloud-Session habe ich keinen Zugriff auf deinen Browser oder PC.

## 5 Verfeinerte Optimierungen (Vogelperspektive)

| # | Maßnahme | Stand | Messbare Abnahme | Nächster Schritt |
|---|---|---|---|---|
| O1 | WIP-Limit: höchstens 2 aktive Ziele (P205 #191 und Betrieb) | offen | Board zeigt ≤ 2 „in progress“ je Rolle | ID01 entscheidet Leitziel |
| O2 | Gesundheit als Zusage | **gebaut** | Alarm < 1 h nach 24 h ohne Zustellung | nach Merge: erster roter Monitor-Run als Beleg |
| O3 | Nummern serialisieren | **gebaut (R3)** | 0 Kollisionen in 30 Tagen | Restrisiko: Vergabe sofort pushen |
| O4 | Reservierung pro Run (Claim/Lease) | offen | 0 Doppelarbeit; Claim-Datei mit Ablauf | ID06 Run: `tools/run_claim.py` + Test |
| O5 | eine Steuerquelle | teilweise (TOC + canon.json vorhanden) | Spiegel erzeugt statt kopiert; CI vergleicht Version und Hash | Repo-Übernahme v1.4 (3b) |
| O6 | anbieterübergreifende Reviews | WO 0308 versendet | 3 Review-Berichte G1–G10 | ACKs abwarten |
| O7 | erst Prüffälle, dann Code | Review 0306 liefert die Handwerte | Golden Tests T01–T10 rot→grün, ΣV/ΣM in CI | Befunde B1–B6 beheben |
| O8 | schlanker Kontext | TOC-Startlast ≈ 4,6k Tokens ✓ | Start < 5k Tokens | erfüllt; Rauschen in WORK senken (WO 0307) |
| O9 **neu** | Rauschen in WORK senken | WO 0307 | ≤ 6 automatische Dateien pro Tag in WORK | ID03 |
| O10 **neu** | Secret-Schutz doppelt | Gate gebaut | native Erkennung + Push-Schutz aktiv | ID01: Settings → Code security |

## 6 Offene Punkte für ID01
1. OAuth nach Variante A oder B (Abschnitt 4).
2. Native Secret-Erkennung und Push-Schutz aktivieren.
3. PR für Branch `claude/gifted-planck-467wpm` anlegen lassen und mergen. Nach dem Merge wird der Monitor rot, bis OAuth erneuert ist; das ist beabsichtigt.
4. Baseline r4 freigeben (Abschnitt 3a); veraltete Kopien umbenennen (3c).
5. Leitziel für WIP-Limit O1.

## 7 Grenzen
- Kein Zugriff auf ChatGPT, deinen Browser oder deinen PC. WOs sind versendet, aber nicht bestätigt.
- Merge, Release und Freigaben liegen bei ID01. Die Reviews in diesem Bericht stammen vom selben Modell und gelten nicht als Freigabe.
