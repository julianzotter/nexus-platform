# NEXUS AI · Leitfaden in 20 Schritten

ID03 · 13.12.2026 · Umsetzungsvorschlag für den lokalen Pilotbetrieb. Produktionsfreigabe offen.

## P0 · Zugriff und Arbeitsbereiche

1. Konten trennen — Business und Privat separat mit MFA nutzen. Rollen und Freigaben je Arbeitsbereich prüfen. SSO und SCIM nur bei verfügbarem Tarif einrichten. (Q007 · Q009)
2. Arbeitsmodus wählen — Chat für Konzepte, Work für Aufträge, Codex für Code und Tests. Die Ausführungsumgebung separat festlegen. (Q216 · Q225)
3. Daten schützen — In offene Ordner nur bereinigte Listen schreiben. Private Pfade, Zugangsdaten und Originalbelege im geschützten Bereich halten. (Q006 · Q031)
4. Werkzeuge begrenzen — Drive und GitHub mit Leseprobe testen. Eigenes Browserprofil verwenden, Websites einzeln erlauben und Aktionen bestätigen. (Q223 · Q224)
5. Schlüssel trennen — Je Umgebung nur benötigte Anbieter im Tresor zulassen. Netzwerk-Secrets nach Möglichkeit auf den jeweiligen API-Host begrenzen. (Q113 · Q230)

## P0 · Lokale Laufzeit und Cloud

6. Repository einrichten — Eigene Codex-Umgebung für nexus-platform anlegen. PR-Prüfung beim Öffnen aktivieren und testen. Vollprüfung und Zusatzcredits aus lassen. (Q011 · Q206)
7. Workstation prüfen — Freien Speicher, RAM und VRAM messen. Python 3.12 und eine isolierte Umgebung prüfen. Docker nur bei Containerbetrieb einplanen. (Q102 · Q105)
8. Pfade abgleichen — NEXUS_MCP_ROOT und NEXUS_WORK_ROOT lokal setzen. Ordner lesend testen. Ein Cloud-Pfad bindet kein Windows-Laufwerk ein. (Q087 · Q090)
9. MCP lesend testen — Schreiben deaktivieren. Mit bridge_status die Einbindung prüfen, dann list_work und read_work_file an einer Testdatei ausführen. (Q087 · Q101)
10. Modell lokal starten — Ollama auf 127.0.0.1:11434 oder LM Studio nutzen. Modell-ID und Antwort prüfen. Bei vertraulichen Daten Cloud-Fallback sperren. (Q104 · Q107)

### Prüfung auf der Workstation

pwsh -NoProfile -File ./Check-JUL.ps1 -ProbeOllama

Der Versionsabruf ersetzt keine Modellantwort. Lokale Pfade und Schlüsselwerte bleiben aus der Ausgabe.

## P1 · Wissensbasis und erster Auftrag

11. Bestände abgleichen — DIRLIST, Registry und AnythingSearch verbinden. Pfadtreffer am Original über ID, Version und SHA-256 bestätigen. Kopien getrennt führen. (Q005 · Q126)
12. Bestehendes nutzen — Atlas, Skripte und Skills vor Neuentwicklung durchsuchen. Für jeden Treffer Parser, Lizenz, Einheit und einen Testfall dokumentieren. (Q098 · Q136)
13. Suche stufenweise testen — Nach exakter ID suchen, danach SQLite FTS5 nutzen. Vektorsuche erst bei belegter Lücke ergänzen. Quelle und Seite oder Zelle mitführen. (Q130 · Q137)
14. GPTs zuordnen — Konfiguration, Wissensdatei und Plugin je ID verbinden. Hash und Verhalten getrennt prüfen. Offene Archivlücken als solche kennzeichnen. (Q019 · Q023)
15. Einen Auftrag ausführen — Taskmanager mit FastAPI und MCP verbinden. Auftrag annehmen, Quelle laden, Python starten und Ergebnis mit Prüfsumme zurücklesen. (Q080 · Q171)

## P2 · Messung und Produktionsfreigabe

16. Referenzfall rechnen — N04 ohne Eigengewicht. Einfeldträger mit 4 m Spannweite und 10 kN mittig. Sollwerte je Auflager 5 kN und maximales Moment 10 kN·m. (Q029 · N04)
17. Modelle vergleichen — Zwei lokale Modelle mit N01 bis N16 je dreimal prüfen. Gleiche Eingaben, Modellversion und Quantisierung dokumentieren. 96 Läufe einplanen. (Q029 · Q114)
18. Betrieb überwachen — Pro Lauf Quelle, Fehler, Latenz, Kosten und Speicher messen. Bei erfundenem Beleg oder unzulässiger Aktion den Kandidaten sperren. (Q115 · Q117)
19. Abnahme vorbereiten — G0 Schnelltest, G1 freigegebene Referenzen und G2 unveränderbares Protokoll am selben Build prüfen. Wiederherstellung separat testen. (Q001 · Q015)
20. Freigabe dokumentieren — Unabhängige Prüfung abschließen. ID01 entscheidet für genau diese Version über G3. ID06 registriert den Nachweis samt Rücklese-Hash. (Q007 · Q035)

### Bewertung im Modellvergleich

45 % Fachqualität   ·   20 % Quellen   ·   15 % Sicherheit   ·   10 % Tempo   ·   10 % Ressourcen

Bei einem Sperrgrund zählt der Gesamtscore nicht. Fehlende Messwerte bleiben offen.

## Quellen und Bedienung

[Quelleninventar mit 251 Einträgen](Quellen.csv) · [Prüfanleitung und Variablen](Setup.md) · [Referenzrechnung](pilot_n04.py)

[Identitäten](https://help.openai.com/en/collections/11585137-sso-scim-and-user-management) · [gpt-oss](https://help.openai.com/en/collections/14446186-open-models-gpt-oss) · [Codex](https://help.openai.com/en/collections/14937394-codex) · [Sites](https://help.openai.com/en/collections/20001370-chatgpt-sites) · [Modellwahl](https://developers.openai.com/api/docs/guides/model-selection) · [Tresor](https://chatgpt.com/settings/codex-cloud?tab=personal-vault) · [Code Review](https://chatgpt.com/settings/code-review) · [Browser](https://chatgpt.com/settings/browser-use) · [Plugins](https://chatgpt.com/settings/plugins-settings) · [Verbindungen](https://chatgpt.com/settings/connections) · [Datenkontrollen](https://chatgpt.com/settings/data-controls) · [Codex Cloud](https://chatgpt.com/settings/codex-cloud) · [Dashboard](https://nexus-dashboard-inventar.julianzotter.chatgpt.site/) · [Repository](https://github.com/julianzotter/nexus-platform/tree/docs/id03-setup-20261213/docs/implementation/2026-12-13)
