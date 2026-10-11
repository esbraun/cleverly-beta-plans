import tempfile
import warnings
from pathlib import Path

import numpy as np

from cleverly import load
from cleverly.interventions import Stochastic
from cleverly.longitudinal import LTMLE, DynamicRegimen
from tests import discrete_law_longitudinal as binary_law
from tests import discrete_law_longitudinal_multivalue as law

warnings.simplefilter("ignore")
settings = dict(
    outcome_learner=binary_law.CellMeans(),
    pseudo_learner=binary_law.CellMeans(),
    treatment_learner=law.CellProbabilities(),
    n_folds=1,
    simultaneous=False,
)
cols = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]])
for plan in (
    DynamicRegimen("r", ("low", lambda h: np.where(h["L2"] == 1, "high", "low")), rule_kind="known"),
    DynamicRegimen("r", ("low", Stochastic(lambda h: np.full((len(h), 3), 1 / 3), "u", density_kind="known"))),
):
    result = LTMLE({"r": plan}, **settings).fit(law.frame(), **cols)
    with tempfile.TemporaryDirectory() as d:
        try:
            restored = load(result.save(Path(d) / "x.joblib"))
            print("saved", restored.psi("ey_regimen[r]") == result.psi("ey_regimen[r]"))
        except Exception as e:
            print(type(e).__name__, str(e)[:300])
