"""Short-study sizing for the X82 scope change: pass probabilities of small size and power cells,
and CPU-hours from the rev 2 timing probes (8.6)."""
from scipy import stats
for N, k in ((200, 17), (300, 25)):
    print(f"size cell N={N}, pass if rejections <= {k}: P(pass|0.05)={stats.binom.cdf(k, N, 0.05):.4f} "
          f"P(pass|0.10)={stats.binom.cdf(k, N, 0.10):.4f} P(pass|0.15)={stats.binom.cdf(k, N, 0.15):.5f}")
for N, k in ((50, 38), (40, 30)):
    print(f"power cell N={N}, pass if detections >= {k}: P(pass|0.95)={stats.binom.sf(k - 1, N, 0.95):.4f} "
          f"P(pass|0.80)={stats.binom.sf(k - 1, N, 0.80):.4f} P(pass|0.50)={stats.binom.sf(k - 1, N, 0.50):.2e}")
# cost: (label, s per fit, fits per trial, trials)
rows = [("TMLE GLM cross-fit: placebo+subset+NC size", 0.07, 42, 200), ("TMLE booster: placebo size only", 4.6, 21, 200),
        ("C-TMLE greedy: placebo size", 1.0, 21, 200), ("DR-TMLE GLM: placebo+subset+NC size", 0.5, 42, 200),
        ("LTMLE GLM survival: placebo+subset+NC size", 0.5, 42, 200), ("SDR GLM: placebo+subset+NC size", 0.4, 42, 200),
        ("IPSI GLM: placebo+subset+NC size", 0.4, 42, 200), ("baselines GLM (3): size", 0.1, 42, 600),
        ("power cells: 3 rules x 7 families, GLM", 0.5, 21, 50 * 21)]
tot = 0
for lab, s, f, n in rows:
    h = s * f * n / 3600; tot += h; print(f"{lab}: {h:.1f} CPU-h")
print(f"total {tot:.1f} CPU-h")
