# AEC engineering reference stack v1.3.0

Public-safe prototype: 10/10/20 technology matrix, portable skill, local analytical beam reference, REST/MCP bridge source, schemas and tests. No project data or internal governance report. Not a certified design tool. MCP/gRPC and vendor services not tested.

Decode the archived assets using Python:

```bash
python -c "import base64,pathlib; p=pathlib.Path('stack.zip.b64'); pathlib.Path('stack.zip').write_bytes(base64.b64decode(p.read_text()))"
```

Expected decoded ZIP SHA-256: `366ed940fa5ba625a817abcfcbde4ca4bb313529ca5a3ef57d01ba441d30ddaa`. Review before use. No production deployment.
