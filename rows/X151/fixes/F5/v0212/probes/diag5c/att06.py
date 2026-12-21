import sys, pickle, numpy as np
sys.path.insert(0, "<scratch>/wt-read/rows/X151/fixes/F5/v0212")
import d2_select as d2
SP = "<scratch>"
for sub in ("dev", "held"):
    data = pickle.load(open(f"{SP}/diag5c/sw_{sub}.pkl", "rb"))
    rows = data["S:ATT30_0.6_noid"]
    for var in ("known", "raw", "k20"):
        recs = d2._records_of(rows, var, "ey0")
        psi = np.array([r["psi"] for r in recs]); se = np.array([r["se"] for r in recs]); se_ic = np.array([r["se_ic"] for r in recs])
        mult = np.array([r["mult"] for r in recs]); cf = np.array([r["c_fac"] for r in recs])
        sd = psi.std(ddof=1); q75, q25 = np.percentile(psi, [75, 25]); rsd = (q75 - q25) / 1.349
        z = (psi - psi.mean()) / sd
        print(f"{sub:4s} {var:5s} n {len(psi)} sd {sd:.5f} robust sd {rsd:.5f} meanSE {se.mean():.5f} SE/SD {se.mean()/sd:.3f} SE/robustSD {se.mean()/rsd:.3f} |z|>3: {(abs(z)>3).sum()} kurt {((z**4).mean()-3):.2f} med mult {np.median(mult):.4f} med c_fac {np.median(cf):.0f}")
