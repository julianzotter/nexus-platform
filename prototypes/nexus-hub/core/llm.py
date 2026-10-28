"""Optionaler LLM-Slot (OpenAI-kompatibel, z. B. Ollama). Modell = Umgebungsvariable, nichts hartkodiert.

  LLM_BASE_URL=http://localhost:11434/v1   LLM_MODEL=llama3.1   LLM_API_KEY=ollama
"""
from __future__ import annotations

import json
import os
import urllib.request


def available() -> bool:
    return bool(os.getenv("LLM_MODEL"))


def chat(prompt: str, system: str = "") -> str | None:
    if not available():
        return None
    base = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1").rstrip("/")
    body = json.dumps({"model": os.environ["LLM_MODEL"], "messages": [
        {"role": "system", "content": system}, {"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(f"{base}/chat/completions", body, {
        "Content-Type": "application/json", "Authorization": f"Bearer {os.getenv('LLM_API_KEY', 'none')}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)["choices"][0]["message"]["content"]
    except Exception as e:
        return f"(LLM nicht erreichbar: {e})"
