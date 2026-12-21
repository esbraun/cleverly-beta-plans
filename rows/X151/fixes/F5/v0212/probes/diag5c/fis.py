"""The fits F_is = 40 would newly support: in-sample (cross_fit=False) fits with 40 <= c_lab < 160, by cell and pooled."""
import sys, pickle, numpy as np
sys.path.insert(0, "<scratch>/wt-read/rows/X151/fixes/F5/v0212")
import d2_select as d2
s = d2.d1._study()
SP = "<scratch>"
key = "none|weighted|+0.0"
for sub in ("dev", "held"):
    data = pickle.load(open(f"{SP}/diag5c/sw_{sub}.pkl", "rb"))
    N = K = 0; rows_out = []; rs = []
    for name, rows in data.items():
        if d2._cross_fit(name): continue
        truth = d2._sas_truth(name)
        for est in sorted({e for r in rows for e in r["variants"].get("k20", {})}):
            if est not in truth: continue
            recs = d2._candidate_records(d2._records_of(rows, "k20", est), key, {})
            fl = d2.floor_of(False, est, 20, 24, 40)
            z = d2.arrays(recs, float(truth[est]), fl)
            m = s.supported(z) & (z["c_lab"] < 160)
            n = int(m.sum())
            if n == 0: continue
            cov = s.covers(z)
            k = int((m & cov).sum()); N += n; K += k
            hw = s.half_width(z); sd = np.std(z["psi"][m], ddof=1) if n > 2 else np.nan
            rows_out.append((name, est, n, k / n, float(np.mean(hw[m]) / sd) if n > 2 else np.nan))
    print(f"== {sub}: in-sample fits with 40 <= c_lab < 160: n {N}, coverage {K/N:.4f}, CP99 {s.cp(K, N)}")
    for r in sorted(rows_out, key=lambda x: -x[2]):
        if r[2] >= 50: print("   %-24s %-6s n %4d cov %.3f hw/sd %.3f" % r)
