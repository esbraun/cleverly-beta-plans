"""X17: one-sample probe of the drtmle binary-recode pairing (finding 4).

Writes C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x17_rprobe/<law>.csv with W, A, Y,
cleverly's initial Qbar per arm (q<a>), cleverly's bounded per-arm g (g<a>), and prints cleverly's
per-arm psi and SE.  The R side is _x17_r_probe.R.
"""

import json
import os
import sys
import warnings

import numpy as np

warnings.simplefilter("ignore")
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17")
import cleverly  # noqa: E402
from cleverly.estimators import CTMLE  # noqa: E402
from tests.studies import oat_per_arm_laws as laws  # noqa: E402

assert "beta-x17" in cleverly.__file__
OUT = "C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x17_rprobe"
os.makedirs(OUT, exist_ok=True)
report = {}
for law in (laws.BINARY_ACTIVE, laws.THREE_ARM_ACTIVE):
    frame, _ = law.sample(1500, 7)
    result = (
        CTMLE(
            strategy="oat",
            outcome_learner=laws.interaction_outcome(law.k),
            treatment_learner=laws.cubic_logit_learner(),
            cross_fit=False,
            simultaneous=False,
            estimands=("ey0", "ey1") if law.k == 2 else ("ey",),
            g_bounds=laws.G_BOUNDS,
            max_iter=100,
            tol=1e-10,
            random_state=0,
        )
        .fit(frame, outcome="Y", treatment="A")
        .single()
    )
    data = result.data
    out = frame.loc[:, ["W1", "W2", "W3", "Y"]].copy()
    out["A"] = [list(data.arm_codes).index(code) for code in data.treatment]
    raw = result.nuisance.propensity.values
    for j, arm in enumerate(data.arm_codes):
        out[f"q{j}"] = np.asarray(result.nuisance.outcome.arms[arm])
        out[f"g{j}"] = raw[:, j]
    out.to_csv(f"{OUT}/{law.name}.csv", index=False, float_format="%.17g")
    names = list(result.estimates)
    report[law.name] = {
        name: [float(result[name].psi), float(result[name].std_error)] for name in names
    }
    report[law.name]["bound_rows"] = int(
        np.sum((raw <= laws.G_BOUNDS[0]) | (raw >= laws.G_BOUNDS[1]))
    )
print(json.dumps(report, indent=1))
