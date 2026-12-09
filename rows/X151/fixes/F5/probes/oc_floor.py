"""X151-F5 re-review items 1-9: operating characteristics of the plan rev 3 D3 floor rule and of the
registered study's bars, by simulation and exact binomial arithmetic (no fits).

Part A draws each D3 cell's per-replicate bounding counts (kappa) by Monte Carlo on the true
propensity (n = 2000, R = 2000, truncation bound 0.0147), except the k = 30 ladder's treated counts,
which are rescaled to the fitted-`g_n` medians of `out/kish.txt` (0.07 by the 0.05 ratio). It
prints each cell-estimand's count quantiles and fixes the routed (ample-support) set: p1 >= 450.
Part B simulates the rev 3 rule (Holm failure tests per bin + pooled positive boundary bar) under
coverage scenarios and prints the pass probability of each candidate F and the distribution of the
selected F_C1. Part C prints the exact pass and detection probabilities quoted in plan rev 3.

Assumptions: coverage indicators are independent across estimands and replicates given kappa (ATE
and EY1 of one cell share kappa, so this understates the positive dependence of their readings and
makes the family-wise pass a lower bound); the per-bin SE ratio is read as normal with sd
0.75/sqrt(n_bin) (0.72 from sd(psi) under normality plus CV(se) 0.15; the re-review's +-0.10 99%
half-width at R = 300 gives 0.67).
Usage: python oc_floor.py [SIMS]   (default 2000 simulated D3 runs per scenario)
"""
import sys
import numpy as np
from scipy.special import expit, logit
from scipy.stats import beta, binom, norm

SIMS = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
R, N, B = 2000, 2000, 0.0147
rng = np.random.default_rng(20261209)
CL = np.repeat(np.arange(100), 20)
CANDS = (60, 80, 100, 120, 150, 200, 300)
ALPHA = 0.01


def kish_rows(h, m):
    """Kish count of h over mask m, row-wise over replicates (R x N arrays)."""
    hm = np.where(m, h, 0.0)
    return hm.sum(1) ** 2 / (hm ** 2).sum(1)


def mix_g(k, hi, lo):
    hv = np.zeros((R, 100), bool)
    for r in range(R):
        hv[r, rng.permutation(100)[:k]] = True
    hr = hv[:, CL]
    return np.where(hr, hi, lo), hr


def binary_counts(g, w=None):
    A = rng.random(g.shape) < g
    w = np.ones_like(g) if w is None else w
    gb = np.clip(g, B, 1 - B)
    tr = kish_rows(w / gb, A)
    co = kish_rows(w / (1 - gb), ~A)
    att = kish_rows(w * gb / (1 - gb), ~A)
    return tr, co, att


cells = {}   # name -> {estimand: kappa array}
FITTED = {0.01: 38.6, 0.02: 57.4, 0.03: 83.6, 0.04: 109.2, 0.05: 134.7}
ratio05 = None
for lo in (0.05, 0.01, 0.02, 0.03, 0.04, 0.07):
    g, _ = mix_g(30, 0.9, lo)
    tr, co, att = binary_counts(g)
    if lo == 0.05:
        ratio05 = FITTED[0.05] / np.median(tr)
    tr = tr * (FITTED[lo] / np.median(tr) if lo in FITTED else ratio05)
    for idk in ("id", "noid"):
        e = {"ATE": np.minimum(tr, co), "EY1": tr, "EY0": co}
        if idk == "noid":
            e["ATT"] = att
        cells[f"L{lo}_{idk}"] = e
g, _ = mix_g(6, 0.9, 0.02); tr, co, att = binary_counts(g)
cells["mix6_id"] = {"ATE": np.minimum(tr, co)}            # EY1, EY0 withheld (lead); ATT F4
cells["mix6_noid"] = {"ATE": np.minimum(tr, co), "EY1": tr, "EY0": co, "ATT": att}
for k, hi, ids in ((30, 0.85, ("id", "noid")), (30, 0.8, ("id", "noid")), (30, 0.7, ("id", "noid")), (15, 0.8, ("noid",))):
    g, _ = mix_g(k, hi, 0.02); tr, co, att = binary_counts(g)
    for idk in ids:
        e = {"ATE": np.minimum(tr, co), "EY1": tr, "EY0": co}
        if idk == "noid":
            e["ATT"] = att
        cells[f"ATT{k}_{hi}_{idk}"] = e
for gmin, b in ((0.01, 2), (0.01, 4), (0.02, 2), (0.02, 3), (0.02, 4), (0.03, 3)):
    w0 = rng.normal(size=(R, N)); g = expit(logit(gmin) + b * norm.cdf(w0)); tr, co, att = binary_counts(g)
    cells[f"S{gmin}_{b}"] = {"ATE": np.minimum(tr, co), "EY1": tr, "EY0": co, "ATT": att}
for gmin, b in ((0.01, 3), (0.02, 2), (0.02, 3), (0.03, 3)):
    w0 = rng.normal(size=(R, N)); g = expit(logit(1 - gmin) - b * norm.cdf(w0)); tr, co, att = binary_counts(g)
    cells[f"SATT{gmin}_{b}"] = {"ATE": np.minimum(tr, co), "EY1": tr, "EY0": co, "ATT": att}
# weighted: mix30 lo 0.05, w = exp(0.5 z) * (1.5 low clusters, 1 high), mean 1; in-sample (T06), no ATT
g, hr = mix_g(30, 0.9, 0.05)
w = np.exp(0.5 * rng.normal(size=(R, N))) * np.where(hr, 1.0, 1.5); w /= w.mean(1, keepdims=True)
A = rng.random(g.shape) < g; gb = np.clip(g, B, 1 - B)
trw, cow = kish_rows(w / gb, A), kish_rows(w / (1 - gb), ~A)
tru = kish_rows(1 / gb, A)
cells["W"] = {"ATE": np.minimum(trw, cow), "EY1": trw, "EY0": cow}
# 3-arm: arm 2 at 0.03 (70 low clusters) / 0.2 (30 high); arms 0, 1 split the rest; in-sample (T08)
hv = np.zeros((R, 100), bool)
for r in range(R):
    hv[r, rng.permutation(100)[:30]] = True
p2 = np.where(hv[:, CL], 0.2, 0.03); p1 = (1 - p2) / 2; u = rng.random(p2.shape)
A3 = np.where(u < p2, 2, np.where(u < p2 + p1, 1, 0))
k2, k1, k0 = (kish_rows(1 / np.maximum(p, B), A3 == a) for p, a in ((p2, 2), (p1, 1), (p1, 0)))
cells["A3"] = {"EY[2]": k2, "EY[1]": k1, "EY[0]": k0, "ATE[2v0]": np.minimum(k2, k0), "ATE[1v0]": np.minimum(k1, k0)}
GROUP = {"ATE": "contrast", "ATE[2v0]": "contrast", "ATE[1v0]": "contrast", "EY1": "arm mean", "EY0": "arm mean",
         "EY[2]": "arm mean", "EY[1]": "arm mean", "EY[0]": "arm mean", "ATT": "ATT"}

print("A. Cell-estimand bounding counts (median, p1, p10, p90, p99) and routing (p1 >= 450 routed)")
gated, routed = [], []
for c, es in cells.items():
    for e, k in es.items():
        q = np.percentile(k, [50, 1, 10, 90, 99])
        tag = "routed" if q[1] >= 450 else "gated"
        (routed if tag == "routed" else gated).append((c, e))
        print(f"  {c:16s} {e:9s} " + " ".join(f"{x:7.1f}" for x in q) + f"  {tag}")
print(f"  gated cell-estimands {len(gated)}, routed {len(routed)}")
print("  routed list:")
for i in range(0, len(routed), 6):
    print("    " + ", ".join(f"{c}:{e}" for c, e in routed[i:i + 6]))
print(f"  weighted cell: unweighted 1/g treated count median (p10, p90) "
      f"{np.median(tru):.1f} ({np.percentile(tru, 10):.1f}, {np.percentile(tru, 90):.1f})")
for F in (60, 80, 100, 120, 150):
    sh = np.mean((tru >= F) & (trw < F))
    print(f"  weighted cell, F = {F}: share with unweighted count >= F and weighted < F: {sh:.3f}")


def bins_for(F, k):
    edges = [F]
    while edges[-1] < k.max():
        edges.append(edges[-1] * 1.5)
    idx = np.digitize(k, edges) - 1            # -1 below F
    return idx, len(edges) - 1


def cov_flat(p, r):
    return lambda kap: (np.full(kap.shape, p), np.full(kap.shape, r))


def cov_ramp(c0, c1, plo=0.93, phi=0.95, rlo=0.92, rhi=1.0):
    def f(kap):
        t = np.clip((kap - c0) / (c1 - c0), 0, 1)
        return plo + t * (phi - plo), rlo + t * (rhi - rlo)
    return f


def holm_reject(pv, alpha=ALPHA):
    pv = np.sort(np.asarray(pv)); m = len(pv)
    return bool(m) and pv[0] < alpha / m      # Holm rejects anything iff the smallest p < alpha/m


def one_run(F, model, draw):
    pvals, pooled = [], {}
    for c, e in gated:
        k = cells[c][e]
        idx, nb = bins_for(F, k)
        for b in range(nb):
            sel = idx == b
            n = int(sel.sum())
            if n == 0:
                continue
            pc, rr = model(k[sel])
            x = draw.binomial(1, pc).sum()
            if b == 0:
                g = GROUP[e]; a = pooled.setdefault(g, [0, 0]); a[0] += x; a[1] += n
            if n >= 200:
                pvals.append(binom.cdf(x, n, 0.95))
                rhat = draw.normal(rr.mean(), 0.75 / np.sqrt(n))
                pvals.append(norm.cdf((rhat - 0.96) / (0.75 / np.sqrt(n))))
    if holm_reject(pvals):
        return False, pooled, len(pvals)
    for g, (x, n) in pooled.items():
        if n >= 400 and (beta.ppf(0.005, x, n - x + 1) < 0.92 or x / n < 0.935):
            return False, pooled, len(pvals)
    return True, pooled, len(pvals)


print("\nB. Rule rev 3 (Holm over all bins with >= 200 replicates, coverage and SE-ratio tests, alpha 0.01;"
      " pooled boundary bar per group: n >= 400 -> CP99 lower >= 0.92 and point >= 0.935)")
draw = np.random.default_rng(7)
for label, model in (("flat 0.95, SE ratio 1.00", cov_flat(0.95, 1.0)), ("flat 0.945, SE ratio 0.98", cov_flat(0.945, 0.98))):
    out = []
    for F in CANDS:
        res = [one_run(F, model, draw) for _ in range(SIMS)]
        pp = np.mean([r[0] for r in res]); m = res[0][2]
        pn = {g: v[1] for g, v in res[0][1].items()}
        out.append(f"F={F}: pass {pp:.3f} (tests {m}; pooled boundary n {pn})")
    print(f"  {label}:"); [print("    " + o) for o in out]
for label, model in (("ramp 0.93 below 85 -> 0.95 at 110 (SE 0.92 -> 1.00)", cov_ramp(85, 110)),
                     ("ramp 0.93 below 120 -> 0.95 at 150", cov_ramp(120, 150)),
                     ("ramp 0.93 below 85 -> 0.945 at 110, SE 0.92 -> 0.98", cov_ramp(85, 110, phi=0.945, rhi=0.98))):
    sel = []
    for _ in range(SIMS):
        pick = "none"
        for F in CANDS:
            if one_run(F, model, draw)[0]:
                pick = F; break
        sel.append(pick)
    vals, cnt = np.unique(np.array(sel, dtype=str), return_counts=True)
    print(f"  {label}: selected F_C1 " + ", ".join(f"{v}: {c / SIMS:.3f}" for v, c in zip(vals, cnt)))

print("\nB2. Single-bin detection under Holm (one bin failing, family of m tests): P(reject)")
for m in (60, 120):
    for n, p in ((400, 0.92), (400, 0.90), (1000, 0.92), (1000, 0.90), (2000, 0.92)):
        xs = np.arange(n + 1); pv = binom.cdf(xs, n, 0.95)
        print(f"  m={m} n={n} true {p}: {binom.pmf(xs, n, p)[pv < ALPHA / m].sum():.3f}")


def cp_lo(x, n, a=0.005):
    return beta.ppf(a, x, n - x + 1) if x > 0 else 0.0


def cp_hi(x, n, a=0.005):
    return beta.ppf(1 - a, x + 1, n - x) if x < n else 1.0


def p_bar(n, p, bar=0.92, point=None):
    xs = np.arange(n + 1); ok = np.array([cp_lo(x, n) >= bar for x in xs])
    if point is not None:
        ok &= xs / n >= point
    return binom.pmf(xs, n, p)[ok].sum()


print("\nC. Exact probabilities")
for n in (1000, 2000, 4000, 8000):
    print(f"  registered row R={n}: P(CP99 lower >= 0.92) at 0.95 {p_bar(n, .95):.4f}, 0.945 {p_bar(n, .945):.4f},"
          f" 0.94 {p_bar(n, .94):.4f}, 0.935 {p_bar(n, .935):.4f}")
for n in (800, 1200, 1800):
    a, b2 = p_bar(n, .95, point=0.935), p_bar(n, .945, point=0.935)
    print(f"  bootstrap pilot pooled n={n}: P(CP99 lower >= 0.92 and point >= 0.935) at 0.95 {a:.4f}, 0.945 {b2:.4f}")
pa, pb = p_bar(1800, .95, point=.935), p_bar(1200, .95, point=.935)
print(f"  bootstrap pilot at R = 600 a cell (ATE, EY1 pooled 1800; ATT 1200), all three at 0.95, independent: {pa * pa * pb:.4f}")
pa, pb = p_bar(1200, .95, point=.935), p_bar(800, .95, point=.935)
print(f"  bootstrap pilot at R = 400 a cell (ATE, EY1 pooled 1200; ATT 800), all three at 0.95, independent: {pa * pa * pb:.4f}")
for n in (1200, 1800):
    sd = 0.75 / np.sqrt(n)
    for r0 in (1.2, 1.0, 0.95):
        print(f"  pilot SE-ratio failure test (99% upper end < 0.96) n={n}, true {r0}: P(flag) "
              f"{norm.cdf((0.96 - 2.576 * sd - r0) / sd):.4f}; the review's 'lower end >= 0.96' passes {r0} with "
              f"{1 - norm.cdf((0.96 + 2.576 * sd - r0) / sd):.4f}")
xs = np.arange(601); flag = np.array([cp_hi(x, 600) < 0.95 for x in xs])
for p in (0.95, 0.94, 0.93, 0.92, 0.90):
    print(f"  SuperLearner detector R=600: P(CP99 upper < 0.95) at true {p}: {binom.pmf(xs, 600, p)[flag].sum():.4f}")
sd6 = 0.75 / np.sqrt(600)
for r0 in (1.0, 0.95, 0.92, 0.90, 0.88):
    print(f"  SuperLearner detector R=600: P(SE-ratio 99% upper < 0.96) at true {r0}: "
          f"{norm.cdf((0.96 - 2.576 * sd6 - r0) / sd6):.4f}")
sd4 = 0.75 / np.sqrt(4000)
for r0 in (1.05, 1.0, 0.98, 0.96, 0.94):
    print(f"  calibration SE criterion R=4000 (99% lower end >= 0.92): pass at true {r0}: "
          f"{1 - norm.cdf((0.92 + 2.576 * sd4 - r0) / sd4):.4f}")
for s in (0.990, 0.993, 0.995, 0.998):
    print(f"  safety gate R=2000 (share not supported >= 0.99): pass at true share {s}: "
          f"{1 - binom.cdf(1979, 2000, s):.4f}")
xs = np.arange(2001); lo_ = np.array([cp_lo(x, 2000) for x in xs])
kmin = int(xs[lo_ >= 0.993][0])
print(f"  safety selection: D3 share kappa < F with CP99 lower >= 0.993 needs >= {kmin} of 2000")
for n, p in ((2000, 0.94), (4000, 0.94), (8000, 0.94), (8000, 0.935)):
    print(f"  boundary row R={n} at true {p}: pass {p_bar(n, p):.4f}")
for n in (1700, 1800, 2000):
    for p in (0.93, 0.92):
        print(f"  control 5 (weighted, unweighted-count supported replicates) n={n} true {p}: P(fail bar) {1 - p_bar(n, p):.4f}")
for n in (400, 600, 1000):
    print(f"  bin of {n} at 0.95: P(point < 0.935) {binom.cdf(int(np.ceil(0.935 * n)) - 1, n, 0.95):.4f}")
