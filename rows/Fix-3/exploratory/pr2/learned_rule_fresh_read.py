"""Re-read learned_rule_fresh.csv: package ci against the hand logit formula, paired coverage."""

import sys

import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import expit, logit

f = pd.read_csv(sys.argv[1])
p, se, t = f.estimate, f.std_error, f.truth
z = stats.norm.ppf(0.975)
h = z * se / (p * (1 - p))
lo, hi = expit(logit(p) - h), expit(logit(p) + h)
print("max |pkg ci - hand logit|", max(abs(lo - f.ci_low).max(), abs(hi - f.ci_high).max()))


def cp(k, n):
    return stats.beta.ppf(0.005, k, n - k + 1), stats.beta.ppf(0.995, k + 1, n - k)


ci = (p - z * se <= t) & (t <= p + z * se)
cs = (f.ci_low <= t) & (t <= f.ci_high)
for name, c in (("identity", ci), ("shipped", cs)):
    print(name, int(c.sum()), c.mean(), cp(int(c.sum()), len(f)))
d = cs.astype(int) - ci.astype(int)
print("paired diff", d.mean(), "se", d.std(ddof=1) / np.sqrt(len(d)))
for b in range(3):
    s = slice(b * 1200, (b + 1) * 1200)
    print("block", b, ci[s].mean(), cs[s].mean())
