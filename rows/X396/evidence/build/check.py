from pathlib import Path
import json

import cleverly

here = Path(__file__).resolve().parent
root = Path(cleverly.__file__).resolve()
assert root.is_relative_to(Path("base/src").resolve())
print("import verified", root.relative_to(Path("base").resolve()).as_posix())
source = here.parents[1] / "probes" / "inventory.py"
scope = {"__file__": str(here / source.name)}
exec(compile(source.read_bytes(), str(source), "exec"), scope)
old = [json.loads(line) for line in source.with_suffix(".txt").read_text().splitlines()]
new = scope["seen"]
for label, records in [("plan", old), ("BASE", new)]:
    print(label, len(records), sum(r["rows"] for r in records), sum(bool(r["tags"]) for r in records))
for r in new:
    match = next((x for x in old if x["slug"] == r["slug"]), {})
    if any(match.get(k) != r[k] for k in ("rows", "tags", "files")):
        print("changed", r["slug"], match.get("rows"), r["rows"], r["tags"])
print("removed", sorted({r["slug"] for r in old} - {r["slug"] for r in new}))
