# NEXUS Hub

Pace-Layer-Repo: fast (UI/Prompts) · medium (Agenten/Skills/Backend) · slow (Daten/Protokolle).

```
core/        SQLite (IDs, FTS5), Skills-Gate, Stack-Check, Semantic Layer
agents/      Orchestrator A0-A4
mcp_hub/     FastAPI MCP-lite (tools/list, tools/call)
adk_agents/  ADK-Agent (ungetestet)
skills/      agentskills.io-Format
prompts/     Prompt-Templates
knowledge_base/{fast,medium,slow}/
evals/       15 Tests
frontend/    React/TS-Mockup
LINKS.md     kuratierte Quellen
```

## Start
```
pip install -r requirements.txt
python evals/run_evals.py     # 15 Evals
python app.py                 # http://localhost:7860
uvicorn mcp_hub.server:app --port 8800
cd frontend && npm install && npm run dev
```
LLM optional: `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` (z. B. Ollama).

## Plan (Gates nach 4 und 6)
1 eigene md-Daten · 2 Skills registrieren · 3 Stack-Katalog · 4 Semantic Layer + Golden-Fall **[Gate]** · 5 Panel-Funktionen als MCP-Tools · 6 Gemini-Live-Client mit Tools **[Gate]** · 7 Port ins TS-Studio · 8 Tauri.
