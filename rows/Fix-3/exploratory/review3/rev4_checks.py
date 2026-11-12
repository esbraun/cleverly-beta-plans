"""Review 3, rev 4 confirmation: exact paired-gain power and the family product at w(H2) = 0.0016.
Usage: python rev4_checks.py"""
import numpy as np
from scipy import stats
from scipy.stats import binom
R = 2000; pb, pc = 159 / 3000, 69 / 3000
pw = 0.
for b in range(0, 400):
    pB = binom.pmf(b, R, pb)
    if pB < 1e-14: continue
    c = np.arange(0, 300); pC = binom.pmf(c, R - b, pc / (1 - pb))
    ok = (b > 0) & (stats.beta.ppf(.005, max(b, 1), c + 1) > .5)
    pw += pB * pC[ok].sum()
print("paired gain boundary_mean exact power (multinomial at rev 1 discordance rates): %.4f" % pw)
def two(p, R=2000, w=0.0):
    tot = 0.; S = np.arange(R + 1); pS = binom.pmf(S, R, 1 - w); keep = pS > 1e-13
    ks = np.arange(R + 1); lo = np.where(ks > 0, stats.beta.ppf(.005, np.maximum(ks, 1), R - ks + 1), 0.); cmin = ks[lo >= .92].min()
    for s, ps in zip(S[keep], pS[keep]):
        C = np.arange(s + 1); hi = np.where(C < s, stats.beta.ppf(.995, C + 1, np.maximum(s - C, 1)), 1.)
        tot += ps * binom.pmf(C, s, p)[(C >= cmin) & (hi <= .98)].sum()
    return tot
ws = [1.2e-4, 0, 1.2e-4, 0, 1.8e-4, 0, 0, 0, 1.9e-4, 1.9e-4, .0016, .0016, 0, 0]
cells = np.prod([two(.95, w=x) for x in ws])
ks = np.arange(R + 1); lo = np.where(ks > 0, stats.beta.ppf(.005, np.maximum(ks, 1), R - ks + 1), 0.); nh = binom.pmf(ks, R, .95)[lo >= .92].sum()
print("H2 cell at w=.0016: %.5f ; 14 cells %.4f ; family with gain .987: %.4f ; with exact gain: %.4f" % (two(.95, w=.0016), cells, cells * .987 * .9996 * nh**2, cells * pw * .9996 * nh**2))
