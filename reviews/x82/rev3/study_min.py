"""X82 rev 3: operating characteristics of the short-study pass thresholds and the CPU-hour
budget of the minimal design (section 8). Per-fit seconds are the rev 2 probes (8.6)."""
from scipy import stats

print("size cell N=200, pass if rejections <= 17:")
for p in (0.05, 0.06, 0.08, 0.10, 0.15):
    print(f"  true size {p:.2f}: P(pass) = {stats.binom.cdf(17, 200, p):.4f}")
print("power cell N=50, pass if detections >= 38:")
for p in (0.95, 0.90, 0.80, 0.70, 0.50):
    print(f"  true power {p:.2f}: P(pass) = {stats.binom.sf(37, 50, p):.4g}")
print("coverage cell N=200, pass if covers >= 180 (Parts G, H):")
for p in (0.95, 0.93, 0.90, 0.85):
    print(f"  true coverage {p:.2f}: P(pass) = {stats.binom.sf(179, 200, p):.4f}")

# size cells: (id, label, s per fit, fits per trial). 42 = original + 20 placebo + 20 subset + 1 NC;
# 21 = original + 20 placebo.
size = [("T1", "TMLE GLM cross-fit, Gaussian", 0.07, 42), ("T2", "TMLE GLM cross-fit, binary", 0.07, 42),
        ("T3", "TMLE booster cross-fit, binary", 4.6, 21), ("C1", "C-TMLE greedy GLM", 1.0, 21),
        ("D1", "DR-TMLE GLM, known mechanism", 0.5, 42), ("D2", "DR-TMLE GLM, estimated g", 0.5, 21),
        ("L1", "LTMLE GLM survival T=2", 0.5, 42), ("S1", "SDR GLM", 0.4, 42), ("I1", "IPSI GLM", 0.4, 42),
        ("B1", "g-computation GLM", 0.1, 42), ("B2", "sequential IPW GLM", 0.1, 42),
        ("B3", "parametric g-formula GLM", 0.1, 42)]
tot_s = 0.0
print("size cells, 200 trials:")
for cid, lab, s, f in size:
    h = s * f * 200 / 3600; tot_s += h
    print(f"  {cid} {lab}: {h:.2f} CPU-h")
# power cells: placebo 50 trials x 20 refits (the trial's original fit is shared with a size
# trial); negative control 50 x 1 control fit; subset reuses the first 50 size trials (0 fits).
tot_p = 0.0
print("power cells, 50 trials:")
for cid, lab, s, f in size:
    nc = 1 if f == 42 else 0
    h = s * (20 + nc) * 50 / 3600; tot_p += h
    print(f"  {cid}: placebo{' + negative control' if nc else ''}: {h:.2f} CPU-h")
print(f"size total {tot_s:.1f}, power total {tot_p:.1f}, all {tot_s + tot_p:.1f} CPU-h")
print(f"left out: LTMLE booster (10.6 s) size + power = {10.6 * (42 * 200 + 21 * 50) / 3600:.1f} CPU-h")
