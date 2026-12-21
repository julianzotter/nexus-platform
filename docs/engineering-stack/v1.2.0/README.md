# NEXUS AEC stack v1.2.0
- Read 01_STACK_MATRIX.md then 02_BLUEPRINT.md.
- Run: python -m unittest discover -s tests -v
- Optional adapters (not executed in this run): install and pin compatible mcp, fastapi, pydantic and uvicorn in isolated environment; python assets/bridge.py for stdio; from assets/ run uvicorn rest:app --host 127.0.0.1 --port 8000. No public tunnel. Verify dependencies and generated interface before any deployment.
- The synthetic kernel is a reference calculation, not a normative engineering design or deployed service.
- SHA256SUMS covers all package files except itself. No registry update. Review pending.
