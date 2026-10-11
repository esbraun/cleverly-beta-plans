import warnings

import numpy as np

from cleverly.longitudinal import LTMLE
from tests import discrete_law_longitudinal as binary_law
from tests import discrete_law_longitudinal_policy as policy
from tests import discrete_law_longitudinal_multivalue as law

warnings.simplefilter("ignore")
for folds in (1,):
    fit = LTMLE(
        policy.regimens(),
        reference="low",
        outcome_learner=binary_law.CellMeans(),
        pseudo_learner=binary_law.CellMeans(),
        treatment_learner=law.CellProbabilities(),
        n_folds=folds,
        g_bounds=(1e-8, 1.0 - 1e-8),
        simultaneous=False,
    ).fit(law.frame(), outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]])
    rows = law.first_row_of()
    for name in policy.NAMES:
        est = fit.psi(name)
        ic = fit.influence_curves[name][rows]
        eif = policy.eif_policy(policy.PROBS, name)
        print(f"{name:40s} {est - policy.TRUTH[name]: .2e} {np.max(np.abs(ic - eif)): .2e}")
print(fit.config.describe(contrast=True))
