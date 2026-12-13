from pathlib import Path
import ast, hashlib, json, sqlite3, sys
root=Path(__file__).resolve().parents[1]
required=["SKILL.md","nexus_source/__init__.py","nexus_source/discovery_sidecar.py","scripts/nexus_cli.py","tests/test_nexus_ssot.py"]
missing=[x for x in required if not (root/x).is_file()]
syntax=[]
for p in root.rglob("*.py"):
    try: ast.parse(p.read_text(encoding="utf-8"))
    except Exception as e: syntax.append({"file":str(p.relative_to(root)),"error":str(e)})
print(json.dumps({"root":str(root),"missing":missing,"python_syntax_errors":syntax,"status":"PASS" if not missing and not syntax else "FAIL"},indent=2))
sys.exit(0 if not missing and not syntax else 1)
