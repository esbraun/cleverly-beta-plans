import sys, pickle
import numpy as np
sys.path.insert(0, "<scratch>/wt-read/rows/X151/fixes/F5/v0212")
import d2_select as d2
d1 = d2.d1; s = d1._study()
SP = "<scratch>"
for blk in ("dev", "held"):
    data = pickle.load(open(f"{SP}/diag5c/sw_{blk}.pkl", "rb"))
    for key in ("none|weighted|+0.0", "K1_2.42|weighted|+0.0", "K0_2.42|weighted|+0.0"):
        tot = {}
        for name, rows in data.items():
            if not name.startswith("S:") or name[2:] not in s.STRATUM_CELLS: continue
            truth = d2._sas_truth(name)
            for est in ("ate", "ey1", "ey0"):
                if est not in truth: continue
                recs = d2._candidate_records(d2._records_of(rows, "k20", est), key, {})
                fac = np.array([float(r["c_fac"]) for r in recs])
                z = d2.arrays(recs, float(truth[est]), 20.0)
                rd = d2.reading(z, s.boot_seed(name, est))
                st = rd.mask & (np.nan_to_num(fac, nan=np.inf) < 20) & (rd.c_lab >= 20)
                g = "con" if est == "ate" else "arm"
                tot.setdefault(g, {})[name[2:]+":"+est] = (int(st.sum()), int((st & rd.covers).sum()))
        for g, d in tot.items():
            n = sum(v[0] for v in d.values()); k = sum(v[1] for v in d.values())
            ex = {c: v for c, v in d.items() if not c.startswith("iid_")}
            n2 = sum(v[0] for v in ex.values()); k2 = sum(v[1] for v in ex.values())
            print(blk, key, g, f"all {k}/{n} lo {s.cp(k,n)[0]:.4f} | no iid {k2}/{n2} lo {s.cp(k2,n2)[0]:.4f}" if n2 else "", {c: v for c, v in d.items() if v[0]})
    del data
