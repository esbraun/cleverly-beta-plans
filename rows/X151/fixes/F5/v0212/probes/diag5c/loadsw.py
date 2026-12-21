"""Load dev or held S'/W records from both shards, evaluate candidates on S/W only, and pickle."""
import sys, pickle, json, time
from pathlib import Path
sys.path.insert(0, "<scratch>/wt-read/rows/X151/fixes/F5/v0212")
import d2_select as d2
SP = "<scratch>"
ROOTS = [f"{SP}/f5out/o0/rows/X151/fixes/F5/v0212/out", f"{SP}/f5out/o1/rows/X151/fixes/F5/v0212/out"]
sub = sys.argv[1]
t = time.time()
seen = {}
for root in ROOTS:
    folder = Path(root) / sub
    for path in sorted([*folder.glob("S~*.jsonl"), *folder.glob("S~*.jsonl.gz"), *folder.glob("W~*.jsonl"), *folder.glob("W~*.jsonl.gz")]):
        if path.suffix == ".jsonl" and path.with_suffix(".jsonl.gz").exists():
            continue
        stem = path.name.rsplit(".", 3 if path.suffix == ".gz" else 2)[0]
        name = stem.replace("~", ":")
        rows = seen.setdefault(name, {})
        for row in map(d2._slim, d2.read_lines(path)):
            rows.setdefault((sub, row["rep"]), row)
data = {n: [r[k] for k in sorted(r)] for n, r in seen.items()}
print("loaded", len(data), sum(len(v) for v in data.values()), "draws", round(time.time() - t), "s", flush=True)
pickle.dump(data, open(f"{SP}/diag5c/sw_{sub}.pkl", "wb"), protocol=5)
