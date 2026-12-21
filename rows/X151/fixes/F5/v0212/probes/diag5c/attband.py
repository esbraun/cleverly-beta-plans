import sys, pickle, numpy as np
sys.path.insert(0, "<scratch>/wt-read/rows/X151/fixes/F5/v0212")
import d2_select as d2
s = d2.d1._study()
SP = "<scratch>"
for sub in ("dev", "held"):
    data = pickle.load(open(f"{SP}/diag5c/sw_{sub}.pkl", "rb"))
    acc = {"[20,24)": [0, 0], "[24,32)": [0, 0], "[20,26.7)": [0, 0]}
    for name, rows in data.items():
        if not name.startswith("S:") or not d2._cross_fit(name): continue
        truth = d2._sas_truth(name)
        if "att" not in truth: continue
        recs = d2._candidate_records(d2._records_of(rows, "k20", "att"), "none|weighted|+0.0", {})
        z = d2.arrays(recs, float(truth["att"]), 20.0)
        m = s.supported(z); c = s.covers(z); cl = z["c_lab"]
        for lab, lo, hi in (("[20,24)", 20, 24), ("[24,32)", 24, 32), ("[20,26.7)", 20, 80 / 3)):
            mm = m & (cl >= lo) & (cl < hi); acc[lab][0] += int(mm.sum()); acc[lab][1] += int((mm & c).sum())
    print(sub, {k: (v[1], v[0], round(v[1] / v[0], 4) if v[0] else None, round(s.cp(v[1], v[0])[0], 4) if v[0] else None) for k, v in acc.items()})
