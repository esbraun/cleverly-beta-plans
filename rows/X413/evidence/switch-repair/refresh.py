"""Run the same dump for repaired cases only, preserving its four-shard order."""
import json,runpy,sys
from pathlib import Path
from tests.unit._capability_sweep_support import KINDS
chosen={"vector_policy","optimal_rule_level_study","learned_rule+level","separable"}
paths=[Path(f"out/d{i}.jsonl") for i in range(4)]
rows=[[json.loads(line) for line in f.read_text().splitlines()] for f in paths]
assert len(KINDS)==sum(map(len,rows))
subset={k:v for k,v in KINDS.items() if k in chosen}
KINDS.clear()
KINDS.update(subset)
sys.argv=["dump.py","0","1"]
runpy.run_path(str(Path(__file__).with_name("dump.py")))
new={r["kind"]:r for r in map(json.loads,paths[0].read_text().splitlines())}
for path,parts in zip(paths,rows):
 path.write_text("".join(json.dumps(new.get(r["kind"],r))+"\n" for r in parts))
assert all("refused" not in new[k] for k in chosen)
print("Refreshed",sorted(new))
