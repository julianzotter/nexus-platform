# NEXUS · Lokaler Konfigurationscheck

Stand 13.12.2026 · Referenz im Repository `3ced8ee` · PowerShell 7

## P0 · Zugänge und Schreibschutz

1. Privat und Business mit MFA trennen. Im [Tresor](https://chatgpt.com/settings/codex-cloud?tab=personal-vault) je Umgebung nur benötigte Anbieter bereitstellen. Getrennte Schlüssel für Entwicklung, Tests und Betrieb. Bei kompatiblen Netzwerk-Secrets nur den jeweiligen API-Host erlauben. Keine Schlüsselwerte in Chat, Git, WORK oder Protokollen.
2. [Code Review](https://chatgpt.com/settings/code-review) für dieses Projekt beim Öffnen eines PR einschalten. Vollprüfung und Zusatzcredits ausgeschaltet lassen. Einstellung am nächsten PR überprüfen. [Browser](https://chatgpt.com/settings/browser-use) mit eigenem Profil, Webseiten einzeln freigeben, Aktionen bestätigen.
3. Lokal ohne Profil im Skriptordner starten. Die zweite Variante prüft zusätzlich den festen Loopback-Port ohne Proxy oder Weiterleitung.

```powershell
pwsh -NoProfile -File ./Check-JUL.ps1
pwsh -NoProfile -File ./Check-JUL.ps1 -ProbeOllama
```

`present` meldet nur nichtleere Prozessvariablen. Ein fehlender lokaler API-Key ist bei rein lokaler Nutzung zulässig. Die Ausgabe trifft keine Aussage über Tresor, Zugriffsrechte oder Dienststart. Bei `bridgeWriteRequested=true` den Lesepiloten stoppen und die Startumgebung korrigieren. `VERSION_RESPONSE_OK` bestätigt eine Versionsantwort auf Port 11434. Eine Modellantwort separat testen.

## P1 · Namen im Startprozess abgleichen

| Name | Zuordnung und Prüfschritt |
|---|---|
| `DeepSeek_Bridge` | Eigene Schnittstelle. Verbraucher vor einer Umstellung ermitteln. |
| `NEXUS_MCP` | Für den Kontext-Router den geprüften Werkzeugordner als `NEXUS_MCP_ROOT` setzen. |
| `NEXUS_WORK` | Für den MCP-Server den geprüften Arbeitsordner als `NEXUS_WORK_ROOT` setzen. |
| `OneDrive` | Nur lokal für synchronisierte Exporte. Synchronisationsstatus prüfen. |
| `PERPLEXITY_API_KEY` | Recherche · `api.perplexity.ai` |
| `OPENAI_API_KEY` | Entwürfe und Extraktion · `api.openai.com` |
| `OLLAMA_HOST` | Server lokal an `127.0.0.1:11434` binden. Client über `ollama.base_url` prüfen. |
| `GEMINI_API_KEY` | Lange Dokumente · `generativelanguage.googleapis.com` |
| `DEEPSEEK_API_KEY` | Python-Entwürfe und Testideen · `api.deepseek.com` |
| `CLAUDE_API_KEY` | Alias im geprüften Routing ungenutzt. Drittskripte vor Entfernung prüfen. |
| `ANTHROPIC_API_KEY` | Code und Review · `api.anthropic.com` |

Die beiden Altbezeichnungen werden von Router bzw. Server nicht automatisch übernommen. Bei leerem `missingExplicitRoots` sind beide Zielnamen belegt. Vorhandensein und Lesbarkeit der Ordner auf dem Zielrechner separat kontrollieren. Auch `NEXUS_SSOT_ROOT` und `NEXUS_REPO_ROOT` mit den Vorgaben vergleichen. Neue Prozesse nach Änderungen starten. In der Cloud eigene Arbeitsverzeichnisse verwenden.

## P2 · Leseprobe und Abnahme

Chat für Entwürfe, Work für Koordination und Codex für Tests einsetzen. `NEXUS_MCP_WRITE` beim Lesetest ungesetzt lassen. In der MCP-Bridge `bridge_status` prüfen, nur die Flags `work_mounted=true`, `repo_present=true`, `write_enabled=false` protokollieren. Mit `list_work` eine freigegebene Probe auswählen, über `read_work_file` lesen und den Hash vergleichen. Für vertrauliche Aufgaben den lokalen Pfad ohne Cloud-Fallback testen. Abnahme nach unabhängiger Prüfung durch ID01 dokumentieren.

Quellstand im Repository · `mcp_bridge/ctx_router.py` Z. 34–35 · `mcp_bridge/nexus_mcp_server.py` Z. 55–59, 158–194 · `orchestrator/config/routing.json` (Entwurf 1.3.0) · `local_stack/nexus_local/wiring.py` Z. 15, 41 · `tests/test_mcp_bridge.py`.
