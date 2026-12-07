"""X166 p13: the study string path with method settings, and the singular-GLM message."""
import warnings

import cleverly
import numpy as np
import pandas as pd
from _common import COLS, attempt, fit, frame

warnings.simplefilter("ignore")
data, _ = frame(600, 0)
study = cleverly.CausalStudy(data, design=cleverly.LongitudinalTreatment(**COLS))
est = cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never")
for method, kw in [("parametric_gformula", {"covariate_types": {"L2": "normal"}}),
                   ("parametric_gformula", {"n_draws": 20}),
                   ("ipw", {"normalization": "horvitz_thompson"})]:
    attempt(f"study method={method!r} {kw}", lambda: study.estimate(est, method=method, **kw))
print("-- a singular outcome design: 200 noise baseline columns at n = 600")
rng = np.random.default_rng(0)
wide = pd.concat([data, pd.DataFrame(rng.normal(size=(len(data), 400)), columns=[f"X{j}" for j in range(400)], index=data.index)], axis=1)
cols = dict(COLS, baseline=["W1", "W2"] + [f"X{j}" for j in range(400)])
for kind in ("gcomp", "ipw", "gformula"):
    attempt(kind, lambda: fit(kind, wide, cols=cols))
print("-- the string form with no settings on a panel with a Gaussian L2")
attempt("study method='parametric_gformula'", lambda: study.estimate(est, method="parametric_gformula"))
