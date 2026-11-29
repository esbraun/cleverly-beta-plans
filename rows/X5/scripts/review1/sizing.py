from scipy.stats import norm
import numpy as np
p = lambda R, c: 2*norm.cdf(0.07/np.sqrt(c/R) - norm.ppf(0.995)) - 1
for R, tgt in ((800, .16), (1600, .80), (2400, .95)):
    c = R*(0.07/(norm.ppf((1+tgt)/2)+norm.ppf(.995)))**2
    print(f"c that reproduces guide p({R})={tgt}: {c:.3f};  p({R}) at c=0.55: {p(R,.55):.3f}")
for c in (.55, .572):
    print(f"c={c}: " + "; ".join(f"R={R}: 1 row {p(R,c):.4f}, 12 rows {p(R,c)**12:.3f}, 18 rows {p(R,c)**18:.3f}" for R in (3200, 3600, 4000)))
s = 1/np.sqrt(1000); lim = 0.25 - norm.ppf(.995)*s
for b in (.05, .10, .15, .20):
    print(f"robustness rule R=1000, true bias {b:.2f} SD: P(pass) = {norm.cdf((lim-b)/s)-norm.cdf((-lim-b)/s):.4f}")
