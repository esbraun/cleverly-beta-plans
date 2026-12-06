"""Summarize p09 smoke JSON lines: rejection rates with exact binomial 95% intervals."""
import sys, json, glob, numpy as np
from scipy import stats
rows = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
n = len(rows)
def rate(k, label, alpha=0.05):
    lo, hi = stats.binomtest(k, n).proportion_ci(0.95)
    print(f"{label:48s} {k:4d}/{n} = {k/n:.3f}  95% CI [{lo:.3f}, {hi:.3f}]")
rate(sum(r["placebo_p"] < 0.05 for r in rows), "placebo rejections (null true)")
rate(sum(r["placebo_passed"] is False for r in rows), "placebo printed failed")
rate(sum(r["nco_valid_p"] < 0.05 for r in rows), "NCO valid control rejections")
rate(sum(r["nco_conf_p"] < 0.05 for r in rows), "NCO confounded control rejections (power)")
rate(sum(r["stale_p"] < 0.05 for r in rows), "stale-row placebo rejections (power)")
rate(sum(r["subset_p"] < 0.05 for r in rows), "subset rho p < 0.05 (reading only)")
rho = np.array([r["subset_rho"] for r in rows]); print(f"subset rho median {np.median(rho):.3f}, mean {rho.mean():.3f}, sd(log) {np.log(rho).std():.3f}")
sh = np.array([r["noise_shift"] for r in rows]); print(f"noise shift (SE units) mean {sh.mean():+.4f}, max |.| {np.abs(sh).max():.4f}")
ate = np.array([r["ate"] for r in rows]); se = np.array([r["se"] for r in rows])
print(f"ATE mean {ate.mean():.4f} (truth 1), sd {ate.std(ddof=1):.4f}, mean SE {se.mean():.4f}, coverage {np.mean(np.abs(ate-1) < 1.96*se):.3f}")
print("rungs:", {k: sum(r["placebo_rung"] == k for r in rows) for k in set(r["placebo_rung"] for r in rows)})
