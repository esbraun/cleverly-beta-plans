"""X82 rev 2, M1/M7: trial counts at the planned reading counts, and the study budget."""
import importlib.util, sys
spec = importlib.util.spec_from_file_location("m1", "m1.py")
from scipy import stats
exec(open("m1.py").read().split('print("size cells')[0])
for K in (81, 75, 7):
    N, k, a, pc, pf, p07 = size_N(K)
    print(f"K={K}: N={N}, allowed rejections <= {k}, per-cell pass {pc:.5f}, family pass {pf:.4f}, P(pass | size 0.07) {p07:.1e}")
# budget: (label, seconds per fit, fits per trial, configs)
NB, NC, NP = 5600, 5500, 400
rows = [
 ("B core GLM TMLE (P1-P4)", 0.07, 42, 4, NB),
 ("B TMLE shallow booster cross-fit (P5, P6)", 4.6, 42, 2, NB),
 ("B C-TMLE greedy placebo-only (P7, P8)", 1.0, 21, 2, NB),
 ("B C-TMLE oat per-arm parametric (P9)", 1.0, 42, 1, NB),
 ("B DR-TMLE GLM known mechanism (P10)", 0.5, 42, 1, NB),
 ("B DR-TMLE GLM estimated g placebo-only (P11)", 0.5, 21, 1, NB),
 ("B DR-TMLE booster estimated g placebo-only (P12)", 5.0, 21, 1, NB),
 ("B axis cells, GLM cross-fit (18)", 0.3, 42, 18, NB),
 ("B power cells (about 30)", 1.0, 42, 30, NP),
 ("C LTMLE GLM, 4 outcome kinds x 2 fold configs", 0.5, 42, 8, NC),
 ("C SDR and IPSI GLM (6)", 0.8, 42, 6, NC),
 ("C baselines GLM (3)", 0.1, 42, 3, NC),
 ("C LTMLE GLM axis cells (6) and long horizon (1)", 0.8, 42, 7, NC),
 ("D SNMM GLM (1)", 0.5, 42, 1, NC),
 ("C LTMLE shallow booster cross-fit (1)", 10.6, 42, 1, NC),
 ("C power cells (about 30)", 1.0, 42, 30, NP),
]
tot = 0
for lab, s, f, c, N in rows:
    h = s * f * c * N / 3600; tot += h
    print(f"{lab}: {s} s x {f} fits x {c} configs x {N} trials = {h:,.0f} CPU-h")
print(f"total {tot:,.0f} CPU-h = {tot / 4 / 24:.1f} days on one 4-vCPU VM")
for lab, s in (("point default library (30-120 s per fit)", (30, 120)), ("LTMLE default library (920 s per fit)", (920, 920))):
    print(lab, "one config:", [f"{x * 42 * NB / 3600:,.0f} CPU-h" for x in s])
