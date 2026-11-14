import json, sys, collections, glob, numpy as np
rows = []
for f in sys.argv[1:]:
    rows += [json.loads(l) for l in open(f)]
learner = lambda r: r.get("src", "")
g = collections.defaultdict(list)
for r in rows: g[(r.get("lr", "?"), r["law"], r["n"], r["grid"])].append(r)
cols = [c for c in ("step", "v4", "lfp", "slfp_out", "cslfp_out", "cpoly", "cpoly_norenorm") if c in rows[0]]
for k, rs in sorted(g.items()):
    print(k, len(rs), " ".join(f"{c}={np.median([r[c] for r in rs]):.3f}/{np.max([r[c] for r in rs]):.2f}" for c in cols))
