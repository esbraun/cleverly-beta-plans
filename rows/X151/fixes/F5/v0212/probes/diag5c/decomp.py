import sys, pickle, numpy as np
sys.path.insert(0, "<scratch>/wt-read/rows/X151/fixes/F5/v0212")
import d2_select as d2
s = d2.d1._study()
SP = "<scratch>"
cells = ["S:L0.04_id:ate", "S:SATT0.01_3:ate", "S:SATT0.02_3:att", "S:SATT0.01_3:att", "S:ATT30_0.85_id:ate", "S:ATT30_0.85_id:ey1", "S:L0.03_id:ey0",
         "S:ct_equal100:att", "S:ct_equal100:ate", "W:W_heavy_cl:ate", "W:W_heavy_cl:ey0", "W:W_heavy_cl:ey1", "W:W_heavy:ate", "W:W_heavy:ey1"]
for sub in ("dev",):
    data = pickle.load(open(f"{SP}/diag5c/sw_{sub}.pkl", "rb"))
    for c in cells:
        bl, name, est = c.split(":")
        rows = data[f"{bl}:{name}"]
        truth = d2._sas_truth(f"{bl}:{name}")
        out = []
        for key in ("none|weighted|+0.0", "none|every|+0.0", "K0_2.42|weighted|+0.0"):
            recs = d2._candidate_records(d2._records_of(rows, "k20", est), key, {})
            fl = d2.floor_of(d2._cross_fit(f"{bl}:{name}"), est, 20, 24, 160)
            z = d2.arrays(recs, float(truth[est]), fl)
            m = s.supported(z)
            psi = z["psi"][m]; sd = psi.std(ddof=1)
            se_ic = z["se_ic"][m]; se = z["se"][m]; mult = z["mult"][m]; df = z["df"][m]
            full = ((z["hi"] - z["lo"]) / 2)[m]
            cov = ((z["lo"] <= z["truth"]) & (z["truth"] <= z["hi"]))[m].mean()
            dfe = 2 * np.mean(se**2) ** 2 / np.var(se**2)
            out.append(f"{key.split('|')[0]}/{key.split('|')[1][:2]}: base {se_ic.mean()/sd:.3f} SE/SD {se.mean()/sd:.3f} width {full.mean()/(1.96*sd):.3f} med df {np.median(df):.1f} cov {cov:.3f}")
        # known / raw base ratios (no candidate)
        extra = []
        for var in ("known", "raw"):
            recs = d2._records_of(rows, var, est)
            if not recs: continue
            psi = np.array([r["psi"] for r in recs]); se_ic = np.array([r["se_ic"] for r in recs])
            extra.append(f"{var} base {se_ic.mean()/psi.std(ddof=1):.3f}")
        print(c, "| n", int(m.sum()), "| SE df_eff(k20 none) %.0f" % dfe, "|", " ; ".join(extra))
        for o in out: print("    ", o)
