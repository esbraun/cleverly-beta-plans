from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
from tests.unit.test_replicate_weights_longitudinal import _jk1_frame, _glm_ltmle, KW
from cleverly.longitudinal.data import LongitudinalData
from cleverly.learners.crossfit import Folds
import warnings
warnings.simplefilter("ignore")
frame, design = _jk1_frame(J=20, seed=3)
data = LongitudinalData.from_frame(frame, replicates=design, **KW)
p = frame.psu.to_numpy()
from cleverly.interventions import ModifiedPolicy, FittedPolicy
from cleverly.longitudinal import DynamicRegimen
import numpy as np
for switch in (False,True):
    rng = np.random.default_rng(42)
    calls = []
    def step(rows):
        arm = int(switch and len(calls)>=5 and rng.integers(2))
        calls.append(arm)
        return ModifiedPolicy("arm",apply=lambda a,h: np.full(len(a),float(arm)),policy_kind="known")
    from cleverly.longitudinal import LTMLE
    template = _glm_ltmle()
    plans = [DynamicRegimen("p",(1,FittedPolicy("f",fit=step,target="fold_average")))]
    est = LTMLE(plans,n_folds=1,random_state=0,replicate_variance="refit",
        outcome_learner=template.outcome_learner,treatment_learner=template.treatment_learner)
    r = est.refit(data, frozen_folds=(Folds(p%5,5),))
    x = next(iter(r.estimates.values()))
    print(x.name,len(calls),sum(calls),x.psi,x.std_error,x.inference)
