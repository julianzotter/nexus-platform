# NEXUS API-Key sicher ablegen und nutzen

Regel: Der Wert eines API-Keys steht nie im Repository, in Reports, Markdown oder Chat. Dokumentiert werden nur Name und Speicherort.

| Secret | Zweck | Speicherort | Zugriff |
|---|---|---|---|
| `NEXUS_API_KEY` | API-Zugriff der nexus-platform | GitHub Actions Secret / Codespaces Secret / Secret Manager | per Umgebungsvariable zur Laufzeit |

## Ablegen

- **GitHub Actions:** Repo → Settings → Secrets and variables → Actions → *New repository secret*, oder
  `gh secret set NEXUS_API_KEY --repo julianzotter/nexus-platform` (Wert interaktiv eingeben).
- **Copilot Cloud Agent:** Settings → Environments → `copilot` → Environment secret. Für MCP-Server mit Präfix `COPILOT_MCP_`.
- **Codespaces / Dev-Container:** Settings → Codespaces → Secrets.
- **Lokal:** `.env.example` nach `.env` kopieren und Wert eintragen. `.env` ist in `.gitignore`.
- **Mehrere NEXUS-AIs:** Secret Manager (z. B. Azure Key Vault, 1Password, Vault) mit rollenbasiertem Zugriff.

## Nutzen

```python
import os
api_key = os.environ["NEXUS_API_KEY"]  # KeyError, wenn nicht gesetzt
```

```yaml
env:
  NEXUS_API_KEY: ${{ secrets.NEXUS_API_KEY }}
```

## Bei Leak

1. Key sofort beim Anbieter rotieren/widerrufen.
2. Secret an allen Speicherorten ersetzen.
3. Vorfall protokollieren (ohne Wert).
