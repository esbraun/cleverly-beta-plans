"""How R1s moves the multiplier's inputs: c_fac, mult and the base SE, raw vs k20, per cell and estimand (dev block)."""
import gzip, json, glob, sys, collections
import numpy as np
acc = collections.defaultdict(lambda: collections.defaultdict(list))
for root in sys.argv[1:]:
    for path in glob.glob(f"{root}/dev/*.jsonl.gz"):
        cell = path.split("/")[-1].rsplit(".", 3)[0]
        for line in gzip.open(path, "rt"):
            r = json.loads(line); v = r["variants"]
            if "k20" not in v: continue
            for est, k in v["k20"].items():
                raw = v["raw"].get(est)
                if raw is None or not np.isfinite(raw["c_fac"]) or not np.isfinite(k["c_fac"]): continue
                a = acc[(cell, est)]
                a["c_raw"].append(raw["c_fac"]); a["c_k"].append(k["c_fac"])
                a["m_raw"].append(raw["mult"]); a["m_k"].append(k["mult"])
                a["se_ratio"].append(k["se_ic"] / raw["se_ic"])
                a["lab_raw"].append(raw["c_lab"]); a["lab_k"].append(k["c_lab"])
print(f"{'cell:est':34s} {'c_fac raw':>9s} {'k20':>7s} {'m raw':>7s} {'k20':>7s} {'base SE k20/raw':>15s} {'c_lab raw':>9s} {'k20':>7s}")
for (cell, est), a in sorted(acc.items()):
    if est not in ("ey1", "ate", "att", "ey[2.0]", "ey0"): continue
    med = {k: float(np.median(v)) for k, v in a.items()}
    q = np.quantile(a["se_ratio"], [0.1, 0.5, 0.9])
    print(f"{cell+':'+est:34s} {med['c_raw']:9.1f} {med['c_k']:7.1f} {med['m_raw']:7.3f} {med['m_k']:7.3f}   {q[0]:.3f}/{q[1]:.3f}/{q[2]:.3f} {med['lab_raw']:9.1f} {med['lab_k']:7.1f}")
