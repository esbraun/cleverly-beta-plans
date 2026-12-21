import sys, pickle
import numpy as np
sys.path.insert(0, "<scratch>/wt-read/rows/X151/fixes/F5/v0212")
import d2_select as d2
d1 = d2.d1
SP = "<scratch>"
data = pickle.load(open(f"{SP}/diag5c/sw_dev.pkl", "rb"))
bars = d1.bar_readings()
print("bar readings", len(bars), sorted(bars)[:60])
key = "none|weighted|+0.0"
tot = {}
for name, rows in data.items():
    if not name.startswith("S:"): continue
    if not d2._stratum_cell(name[2:]): continue
    truth = d2._sas_truth(name)
    for est in sorted({e for r in rows for e in r["variants"]["k20"]}):
        if est not in truth: continue
        recs = d2._candidate_records(d2._records_of(rows, "k20", est), key, {})
        fac = np.array([float(r["c_fac"]) for r in recs]); lab = np.array([float(r["c_lab"]) for r in recs])
        z = d2.arrays(recs, float(truth[est]), 20.0)
        sup = d1._study().supported(z)
        st = sup & (fac < 20) & (lab >= 20)
        allst = (fac < 20) & (lab >= 20)
        isbar = (name[2:], est) in bars
        print(f"{name:22s} {est:22s} bar={isbar!s:5s} grp={d2._bar_group(est)} n={len(recs)} stratum_sup={st.sum():4d} (any {allst.sum():4d}) med c_fac {np.median(fac):.1f} med c_lab {np.median(lab):.1f}")
