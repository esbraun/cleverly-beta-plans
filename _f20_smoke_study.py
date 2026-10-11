import time
import warnings

import numpy as np

import cleverly
from tests import discrete_law_mar as mar
from tests.studies import canonical_mar_attributable as s

assert "beta-f20" in cleverly.__file__
warnings.simplefilter("ignore")

print("truths L1", s.truths(s.L1))
print("truths L3", s.truths(s.L3))
print("eff sd", s.EFFICIENCY_SD)
cov = s.stack_covariance(s.L1)
print("L1 cov diag sd", np.sqrt(np.diag(cov)))
# compare with discrete_law_mar EIF
for i, name in enumerate(s.BINARY_NAMES):
    for j, other in enumerate(s.BINARY_NAMES):
        exact = float(np.sum(mar.PROBS.reshape(-1) * mar.eif(name) * mar.eif(other)))
        assert abs(exact - cov[i, j]) < 1e-10, (name, other, exact, cov[i, j])
print("L1 stack covariance equals the Gateaux covariance")
print("weighted truths", s.TRUTHS[s.WEIGHTED])
lim = s.stack_limit(s.L1)
print("limit at truth", lim)
for scenario in s.SCENARIOS:
    t = time.time()
    frame, truth = s.draw_scenario(scenario, s.PRIMARY_N, 0)
    result = s.fit_cleverly(frame, scenario)
    sample = s.reference_sample(frame, result, scenario=scenario, replicate=0)
    rows = s.cleverly_rows(frame, truth, scenario, 0, result=result)
    print(scenario, f"{time.time() - t:.2f}s", sample.shape, list(sample.columns)[-6:])
    for row in rows:
        print("   ", row["estimand"], round(row["truth"], 4), round(row["estimate"], 4), round(row["std_error"], 4), round(row["initial_estimate"], 4))
