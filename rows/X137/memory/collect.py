"""collect.py OUT CODE: put the finished grid's records (sched.py) into CODE's committed record files."""
import json, sys
from pathlib import Path
OUT, D = Path(sys.argv[1]), Path(sys.argv[2]) / "tests/diagnostics"
for kind in ("structural", "blip"):
    rows = [json.loads(p.read_text()) for m in ("traced", "resident", "tree") for p in sorted((OUT / kind / m).glob("*.json"))]
    (D / f"x141_p3_memory/{kind}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(kind, len(rows))
order = [c["id"] for c in json.loads((Path(__file__).parent / "glm/cells-refit.json").read_text())]
files = {}
for name in order:
    row = json.loads((OUT / "glm" / f"{name}.json").read_text()); files.setdefault(row.pop("file"), []).append(row)
for name, rows in files.items():
    (D / f"x106_j2d_memory/glm/{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(name, len(rows))
