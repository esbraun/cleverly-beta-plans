import json, collections, numpy as np
rows = [json.loads(l) for l in open("/tmp/claude-0/fix9-plan/lrn.jsonl") if l.startswith("{")]
g = collections.defaultdict(list)
for r in rows: g[(r["learner"], r["law"], r["n"])].append(r)
for (lr, law, n), rs in sorted(g.items()):
    ks = [k for k in rs[0] if "|" in k or k.startswith("sec") or k.startswith("B_")]
    out = []
    for k in ks:
        v = np.array([r[k] for r in rs if k in r], float)
        out.append(f"{k}={np.median(v):.4g}" + (f"[{v.min():.3g},{v.max():.3g}]" if "|" in k else ""))
    print(lr, law, n, len(rs), " ".join(out))
