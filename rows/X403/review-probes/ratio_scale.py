"""X403 finding 2: a SplitPoint without a scale. Data seed 3, fit seed 0. Run from the tmle root (python -P, root on PYTHONPATH)."""
import warnings
import numpy as np
from tests.unit.test_few_folds import GLM, TMLE, _columns, _frame

warnings.simplefilter("ignore")


def show(tag, frame, **extra):
    fit = TMLE(estimands=("ate", "rr", "or"), outcome_learner=GLM(), treatment_learner=GLM(),
               random_state=0, simultaneous=False, n_folds=2, repeats=3)
    result = fit.fit(frame, **_columns(TMLE, **extra)).single()
    for name, e in result.repeats[0].estimates.items():
        s = e.plugin_std_error
        print(f"{tag:8} {name:3} {e.scale:10} psi {e.psi:.3f} plugin_spread {s:.3f} own limits "
              f"{e.ci[0]:.3f} {e.ci[1]:.3f} | psi -/+ 1.96 spread {e.psi - 1.96 * s:.3f} {e.psi + 1.96 * s:.3f}")


base = _frame()
show("base", base)
show("zero wt", base.assign(wt=(np.arange(240) % 4 != 0) * 1.0), weights="wt")
show("12 clust", base.assign(g=np.arange(240) % 12), id="g")
