"""Table 2 (2,000): medians [max] over draws from cached learned fits."""
import json, collections, numpy as np
rows = [json.loads(l) for l in open("/tmp/claude-0/fix9-plan/dread2k_lr.jsonl")]
rows = [r for r in rows if not (r["lr"] == "hgb" and r["law"] == "S")]
for l in open("/tmp/claude-0/fix9-plan/dread_hgbS2k.jsonl"):
    r = json.loads(l); r["lr"] = "hgb"; rows.append(r)
rows = [r for r in rows if not (r["lr"] == "pooled" and r["law"] in "TS")]
rows += [json.loads(l) for l in open("/tmp/claude-0/fix9-plan/dread_pooledTS.jsonl")]
g = collections.defaultdict(list)
for r in rows:
    g[(r["lr"], r["law"], r["grid"])].append(r)
COLS = [("equal", "step"), ("equal", "cpoly"), ("v3", "step"), ("v3", "v4"), ("v3", "slfp_out"), ("v3", "cpoly"), ("v3w2", "cpoly"), ("v3f40", "cpoly")]
print("| learner | law | " + " | ".join(f"{a} {b}" for a, b in COLS) + " |")
for lr in ("hgb", "pooled", "perbin"):
    for law in "GTCS":
        cells = []
        for gr, rd in COLS:
            rs = g.get((lr, law, gr), [])
            if not rs:
                cells.append(""); continue
            v = np.array([r[rd] for r in rs])
            cells.append(f"{np.median(v):.3f} [{v.max():.2g}]" if v.max() < 100 else f"{np.median(v):.3g} [{v.max():.1e}]")
        n = len(g.get((lr, law, "v3"), []))
        print(f"| {lr} ({n}) | {law} | " + " | ".join(cells) + " |")
