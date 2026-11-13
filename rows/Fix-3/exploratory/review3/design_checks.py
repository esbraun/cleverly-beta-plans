"""Review 3: exact design checks of the held-out laws (no sampling, no fit) and the family product.
Usage (from cleverly-tmle): PYTHONPATH=. python <this file>"""
import numpy as np
from scipy.special import expit
from scipy import stats
from scipy.stats import binom
from tests.studies import stratified_law as L1
n = 2000
# H1: independent brute-force enumeration of the ey[1] and ate influence curve kurtosis
pw = np.array([.4, .3, .2, .1]); w = np.arange(4.)
g = expit(-3.4 + .25 * w); q1 = expit(1.8 + .35 * w); q0 = expit(-.6 + .35 * w)
for name, f in (("ey1", lambda a, y, i: a / g[i] * (y - q1[i]) + q1[i]),
                ("ate", lambda a, y, i: a / g[i] * (y - q1[i]) - (1 - a) / (1 - g[i]) * (y - q0[i]) + q1[i] - q0[i])):
    vals, probs = [], []
    for i in range(4):
        for a in (0, 1):
            pa = g[i] if a else 1 - g[i]; q = q1[i] if a else q0[i]
            for y in (0, 1):
                vals.append(f(a, y, i)); probs.append(pw[i] * pa * (q if y else 1 - q))
    v, p = np.array(vals), np.array(probs); psi = np.sum(p * v); u = v - psi
    k = np.sum(p * u**4) / np.sum(p * u**2)**2
    print(f"H1 {name}: truth {psi:.6f} kappa {k:.1f} nu_pop {2*n/(k-1):.1f}")
# H1 smallest treated cell
print("H1 expected rows per treated cell:", np.round(n * pw * g, 1), " P(empty) max %.1e" % ((1 - (pw * g).min())**n))
# H2 saturated cell-mean learner: empty (A, W, V=2) cells
pv2 = 0.06; pwv = L1.P_W_GIVEN_V[2]
pe = []
for a in (0, 1):
    for wi in range(3):
        ga = expit(-.2 + .5 * wi - .8); pc = pv2 * pwv[wi] * (ga if a else 1 - ga)
        pe.append((1 - pc)**n); print(f"H2 cell A={a} W={wi} V=2: P(cell) {pc:.5f}, expected rows {n*pc:.1f}, P(empty) {(1-pc)**n:.2e}")
pe = np.array(pe); print("H2 P(at least one empty V=2 cell) %.4f ; expected fits with one at R=2000: %.1f" % (1 - np.prod(1 - pe), 2000 * (1 - np.prod(1 - pe))))
# family product (exact)
def two(p, R=2000, w=0.0):
    tot = 0.; S = np.arange(R + 1); pS = binom.pmf(S, R, 1 - w); keep = pS > 1e-13
    ks = np.arange(R + 1); lo = np.where(ks > 0, stats.beta.ppf(.005, np.maximum(ks, 1), R - ks + 1), 0.); cmin = ks[lo >= .92].min()
    for s, ps in zip(S[keep], pS[keep]):
        C = np.arange(s + 1); hi = np.where(C < s, stats.beta.ppf(.995, C + 1, np.maximum(s - C, 1)), 1.)
        tot += ps * binom.pmf(C, s, p)[(C >= cmin) & (hi <= .98)].sum()
    return tot
def one_lo(p, R=2000):
    ks = np.arange(R + 1); lo = np.where(ks > 0, stats.beta.ppf(.005, np.maximum(ks, 1), R - ks + 1), 0.)
    return binom.pmf(ks, R, p)[lo >= .92].sum()
ws = [1.2e-4, 0, 1.2e-4, 0, 1.8e-4, 0, 0, 0, 1.9e-4, 1.9e-4, 0, 0, 0, 0]
cal = np.prod([two(.95, w=x) for x in ws]); nh = one_lo(.95)
print("14 cells at calibration %.4f; family %.4f" % (cal, cal * .987 * .9996 * nh**2))
pred = {0: .9547/(1-1.2e-4), 2: .9533/(1-1.2e-4), 3: .954, 4: .956/(1-1.8e-4), 5: .9535, 6: .948, 7: .9435}
pr = np.prod([two(min(pred.get(i, .95), .9999), w=x) for i, x in enumerate(ws)])
print("14 cells at predicted %.4f; family %.4f (law L at committed .964/.968: %.4f, %.4f)" % (pr, pr * .987 * .9996 * one_lo(.964) * one_lo(.968), one_lo(.964), one_lo(.968)))
print("lognormal06_ey1 pass at .9435: %.4f; at .9435 +/- 2.58 MC SE (.0052): %.4f / %.4f" % (two(.9435), two(.9435 - .0134), two(.9435 + .0134)))
print("family without lognormal06_ey1 gated, predicted: %.4f" % (pr / two(.9435) * .987 * .9996))
