import sys, warnings
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f1")
import numpy as np
import cleverly
assert "beta-f1" in cleverly.__file__
from cleverly.msm import MSM
from cleverly.longitudinal import LTMLE
from tests import discrete_law_survival as survival
from tests import longitudinal_policies as policies
from tests.unit.test_influence_gateaux_longitudinal_policy import SURVIVAL_COLUMNS, NO_TRUNCATION
warnings.simplefilter("ignore")
cells = [(l, h) for l in ("never", "draw") for h in (1, 2)]
model = MSM(design=lambda label, horizon, w: np.column_stack([np.full(len(w), float((label, horizon) == c)) for c in cells]),
            terms=tuple(f"{l}_{h}" for l, h in cells), design_kind="known")
def fit(msm):
    kw = dict(outcome_learner=survival.CellMeans(), pseudo_learner=survival.CellMeans(), treatment_learner=survival.CellMeans(),
              censoring_learner=survival.CellMeans(), n_folds=1, g_bounds=NO_TRUNCATION, simultaneous=False)
    if msm is not None: kw["msm"] = msm
    return LTMLE({"never": 0, "draw": policies.survival_regimen()}, **kw).fit(survival.frame(), **{**SURVIVAL_COLUMNS, "outcome": ["Y1", "Y2"]})
sep, proj = fit(None), fit(model)
for (l, h) in cells:
    a = proj.psi(f"msm_regimen[{l}_{h}]"); b = sep.psi(f"risk_regimen[{l} @ t={h}]")
    ica = proj.influence_curves[f"msm_regimen[{l}_{h}]"]; icb = sep.influence_curves[f"risk_regimen[{l} @ t={h}]"]
    print(l, h, a - b, float(np.max(np.abs(ica - icb))))
