import numpy as np

from tests import discrete_law_mar as mar
from tests.studies import canonical_mar_attributable as s
from tests.studies import mar_attributable_properties as p
from tests.studies.default_band_properties import control_power, design

n = 2000
cov = s.stack_covariance(s.L1)
names = s.BINARY_NAMES
sd = {name: float(np.sqrt(cov[i, i])) for i, name in enumerate(names)}
print("sd", sd)
for configuration, tables in p.CONFIGURATIONS.items():
    lim = s.stack_limit(s.L1, **tables)
    bias = lim["par"] - s.TRUTHS[s.BINARY]["par"]
    print(configuration, f"par bias {bias:+.5f} std {bias / (sd['par'] / np.sqrt(n)):+.3f}",
          f"paf bias {lim['paf'] - s.TRUTHS[s.BINARY]['paf']:+.5f}")
# inflated se ratios
i_obs, i_0, i_par, i_paf = 0, 1, 2, 3
indep_par = np.sqrt(cov[0, 0] + cov[1, 1])
o, z = s.TRUTHS[s.BINARY]["ey_obs"], s.TRUTHS[s.BINARY]["ey0"]
indep_paf = np.sqrt(cov[1, 1] / o**2 + cov[0, 0] * z**2 / o**4)
print("inflated ratio par", indep_par / sd["par"], "paf", indep_paf / sd["paf"])
# complete case
cc_obs = float(mar.observed_only_functional(mar.PROBS, "ey_obs"))
cc_0 = float(mar.observed_only_functional(mar.PROBS, "ey0"))
d_par = (cc_obs - cc_0) - s.TRUTHS[s.BINARY]["par"]
d_paf = (1 - cc_0 / cc_obs) - s.TRUTHS[s.BINARY]["paf"]
print("cc par", d_par, d_par / (sd["par"] / np.sqrt(n)), "paf", d_paf, d_paf / (sd["paf"] / np.sqrt(n)))
# untargeted par with wrong Q: plug-in of 1 - Q
wq = p.WRONG_Q
psi_obs = float(s.L1.p_w @ (s.L1.g * wq).sum(axis=1))
psi_0 = float(s.L1.p_w @ wq[:, 0])
d_unt = (psi_obs - psi_0) - s.TRUTHS[s.BINARY]["par"]
print("untargeted par displacement", d_unt, d_unt / (sd["par"] / np.sqrt(n)))
# bands
for label, law in (("binary", s.L1), ("three_arm", s.L3)):
    c = s.stack_covariance(law)
    scale = np.sqrt(np.diag(c))
    corr = c / np.outer(scale, scale)
    print(label, np.round(np.linalg.eigvalsh(corr), 4))
    numbers = design(corr, 2400)
    print(label, numbers, control_power(numbers.p0, 2400))
