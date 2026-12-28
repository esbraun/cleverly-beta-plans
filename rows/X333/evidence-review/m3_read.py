import sys, pandas as pd, numpy as np
for path in sys.argv[1:]:
    d = pd.read_csv(path); d = d[d.nR2 >= 2]
    print(path, len(d), "admitted; replicates lost to R2 %.0f%% on average; sd of estimate %.3f" % (100 * (1 - d.nR2.mean() / 200), d.fpsi.std()))
    for name, s in (("all", d), ("interval shown", d[d.fwith == 0]), ("lost >50%", d[d.nR2 < 100]), ("shown, lost >50%", d[(d.fwith == 0) & (d.nR2 < 100)]), ("rare <= median", d[d.rare <= d.rare.median()])):
        for lo, hi, lab in (("r2_lo", "r2_hi", "fold, R2 drops"), ("all_lo", "all_hi", "fold, keeps all"), ("p_lo", "p_hi", "pooled")):
            c = ((s[lo] <= 1) & (1 <= s[hi])).mean(); print(f"  {name:18s} {lab:16s} n={len(s):4d} coverage {c:.3f} (MCSE {np.sqrt(max(c*(1-c),1e-9)/max(len(s),1)):.3f}) width {(s[hi]-s[lo]).mean():.2f}")
    w = np.abs(d.fpsi - 1) < 1.96 * d.fse; print("  Wald, plug-in SE: all %.3f; shown %.3f" % (w.mean(), w[d.fwith == 0].mean()))
