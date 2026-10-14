import sys
import numpy as np
sys.path.insert(0, "/home/claude/cleverly-tmle")
from tests import discrete_law_longitudinal as law
from scipy.stats import norm
names = ["ey_regimen[never]", "ey_regimen[always]", "ey_regimen[treat_if_l2]",
         "ate_regimen[always vs never]", "ate_regimen[treat_if_l2 vs never]"]
print([n for n in law.NAMES][:20])
E = np.column_stack([law.eif(n) for n in names])
C = (E * law.PROBS[:, None]).T @ E
sd = np.sqrt(np.diag(C)); R = C / np.outer(sd, sd)
print("eif sd", np.round(sd, 4)); print("corr\n", np.round(R, 3))
rng = np.random.default_rng(0); Z = rng.multivariate_normal(np.zeros(5), R, size=2_000_000)
m = np.abs(Z).max(1)
print("joint coverage of pointwise 95%:", np.mean(m <= 1.959964))
print("max-t 95% critical:", np.quantile(m, 0.95))
for n in (2000,):
    psi = law.TRUTH["ate_regimen[always vs never]"]; s = sd[3]
    print("static ate truth", psi, "power at n", n, norm.cdf(np.sqrt(n)*abs(psi)/s - 1.96))
