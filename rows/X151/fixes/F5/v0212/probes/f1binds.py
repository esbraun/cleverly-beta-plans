"""Share of clustered D-F18-2 fits (dev, k20) whose df sits below c_lab - 1, i.e. where F1's cluster t binds."""
import gzip, json, glob, sys, collections
import numpy as np
res = collections.defaultdict(lambda: [0, 0])
for root in sys.argv[1:]:
    for p in glob.glob(f"{root}/dev/*.jsonl.gz"):
        cell = p.split("/")[-1].rsplit(".", 3)[0]
        if not (cell.endswith("_id") or cell in ("iid_equal100", "ct_equal100")):
            continue
        for line in gzip.open(p, "rt"):
            for est, v in json.loads(line)["variants"]["k20"].items():
                if np.isfinite(v["c_lab"]):
                    res[cell][0] += 1
                    res[cell][1] += abs(v["df"] - (v["c_lab"] - 1)) > 1e-9
for c, (n, b) in sorted(res.items()):
    print(f"{c:20s} fits {n:5d}  F1 t binds {b:5d} ({b / n:.2f})")
