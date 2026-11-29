"""Review 4: the g_slow coverage gate, through the harness's own helper
(tests/studies/repeated_sizing.py coverage_floor_pass_probability, Clopper-Pearson 99% lower end
>= 0.90). Coverage of a normal estimator with standardized bias b and SE ratio s:
Phi(1.96 s - b) - Phi(-1.96 s - b). Also: the chance the pilot rule (R_p = 1,000 lower bound
>= 0.90) declares a rung that then fails at R = 2,000.  Usage: r4_coverage.py"""
import sys, numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
from scipy.stats import norm, binom, beta
from tests.studies.repeated_sizing import coverage_floor_pass_probability
from tests.studies.evidence.registry import Margins
M = Margins()
cov = lambda b, s: norm.cdf(1.96 * s - b) - norm.cdf(-1.96 * s - b)
def first(R):
    k = np.arange(1, R + 1); lo = beta.ppf(0.005, k, R - k + 1); return k[lo >= 0.90][0]
for b in (0.14, 0.18, 0.23):
    for s in (1.0, 0.95, 0.93, 0.90, 0.88):
        c = cov(b, s); p2000 = coverage_floor_pass_probability(M, 2000, c)
        pdecl = binom.sf(first(1000) - 1, 1000, c)
        print(f"bias {b:.2f} SE ratio {s:.2f}: coverage {c:.4f}  P(pass at R=2000) {p2000:.4f}  "
              f"P(pilot R_p=1000 keeps the gate) {pdecl:.3f}  P(declared and red) {pdecl*(1-p2000):.3f}")
