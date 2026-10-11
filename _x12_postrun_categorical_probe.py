"""Post-run review probe: is the categorical calibration cell's efficiency excess structural?

The cell fits QuasiBinomialGLM (logit-linear) and LinearRegression on a law whose outcome mean
is linear on the probability scale.  If the outcome side is misspecified, the reported SE over
the bound stays above 1 as n grows; with saturated learners it should approach 1.
One draw per size and configuration; reported SE * sqrt(n) / bound.  Not committed.
"""

import json
import sys
import warnings

WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT + "/src", WT]
warnings.simplefilter("ignore")

import numpy as np  # noqa: E402

import cleverly  # noqa: E402

assert cleverly.__file__.replace("\\", "/").startswith(WT), cleverly.__file__

from cleverly.longitudinal import LTMLE  # noqa: E402
from tests import discrete_law_longitudinal as binary_law  # noqa: E402
from tests import discrete_law_longitudinal_multivalue as multivalue  # noqa: E402
from tests.studies import canonical_longitudinal_mtp as s  # noqa: E402
from tests.studies import longitudinal_mtp_common as common  # noqa: E402
from tests.studies import longitudinal_mtp_properties as p  # noqa: E402

bound = p.EFFICIENCY_SD["categorical_mtp"]
out = {}
for n in (2_000, 20_000, 80_000):
    for k in range(3):
        f = common.CATEGORICAL_LAW.sample(n, 9_100_000 + 17 * k + n)
        declared = p.categorical_fit(f)[p.CATEGORICAL_NAME]
        saturated = LTMLE(
            s.regimens(s.CATEGORICAL),
            reference="natural",
            outcome_learner=binary_law.CellMeans(),
            pseudo_learner=binary_law.CellMeans(),
            treatment_learner=multivalue.CellProbabilities(),
            n_folds=1,
            g_bounds=s.G_BOUNDS,
            simultaneous=False,
            max_iter=100,
            tol=1e-10,
            random_state=0,
        ).fit(f, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]])[
            p.CATEGORICAL_NAME
        ]
        out.setdefault(n, []).append(
            {
                "declared_reported_over_bound": float(declared.std_error * np.sqrt(n) / bound),
                "saturated_reported_over_bound": float(saturated.std_error * np.sqrt(n) / bound),
                "declared_minus_saturated_psi_times_sqrt_n": float(
                    (declared.psi - saturated.psi) * np.sqrt(n)
                ),
            }
        )
    print(n, json.dumps(out[n]), flush=True)
