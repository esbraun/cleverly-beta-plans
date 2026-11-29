from scipy.stats import norm
import numpy as np
z = norm.ppf(.995)
p = lambda R, c: 2 * norm.cdf(0.07 / np.sqrt(c / R) - z) - 1
for R, tgt in ((800, .16), (1600, .80), (2400, .95)):
    print(f"c reproducing p({R})={tgt}: {R*(0.07/(norm.ppf((1+tgt)/2)+z))**2:.3f}")
c = 0.572
print("at c=0.572: p(800), p(1600), p(2400) =", [round(p(R, c), 3) for R in (800, 1600, 2400)])
for R in (3200, 3600, 4000, 4400):
    print(R, f"row {p(R,c):.4f}", " ".join(f"k={k}:{p(R,c)**k:.3f}" for k in (12, 18, 22, 27)))
# coverage rule at R=4000; type I at R=1000; robustness rule
for R in (4000,):
    se = np.sqrt(.95*.05/R); h = z*se
    print("coverage rule P(pass) at R=4000:", round(norm.cdf((.98-h-.95)/se)-norm.cdf((.92+h-.95)/se), 6))
se = np.sqrt(.05*.95/1000); crit = .10 - norm.ppf(.99)*se
print("type-I P(pass) R=1000:", round(norm.cdf((crit-.05)/se), 6))
s = 1/np.sqrt(1000); lim = .25 - z*s
for b in (0.0, .05, .083, .10, .124, .15, .236, .45, .53):
    pp = norm.cdf((lim-b)/s)-norm.cdf((-lim-b)/s)
    print(f"bias rule R=1000 true bias {b:.3f} SD: P(pass) {pp:.4f}  P(fail) {1-pp:.4f}")
