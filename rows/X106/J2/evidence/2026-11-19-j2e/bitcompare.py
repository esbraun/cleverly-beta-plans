"""Usage: bitcompare.py BASE.jsonl CAND.jsonl -- one row per configuration present in CAND."""
import json, sys
def load(p):
    return {r["name"]: r for r in map(json.loads, open(p))}
base, cand = load(sys.argv[1]), load(sys.argv[2])
print(f"{'configuration':28} {'n':>6} {'base':8} {'cand':8} bitwise  differing parts")
for name, c in cand.items():
    b = base.get(name)
    if b is None:
        print(f"{name:28} missing in base"); continue
    if b["status"] == c["status"] == "ok":
        same = b["digest"] == c["digest"]
        if name.startswith(("hazard_", "survival_")) and int(c["parts"].get("normalised", "0")) == 0:
            same = False  # J2e: a hazard cell must normalise at least one record
        diff = [k for k in sorted(set(b["parts"]) | set(c["parts"])) if b["parts"].get(k) != c["parts"].get(k)]
    else:
        same = (b["status"], b.get("error"), b.get("message")) == (c["status"], c.get("error"), c.get("message"))
        diff = [] if same else ["status/message"]
    print(f"{name:28} {c['n']:>6} {b['status']:8} {c['status']:8} {'yes' if same else 'NO':7}  {','.join(diff)}")
