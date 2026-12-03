import warnings, sys
warnings.filterwarnings("ignore")
from tests.unit._capability_sweep_support import KINDS
from cleverly.validation._learner_assessment import learner_assessment
for name in sys.argv[1:]:
    try:
        fit = KINDS[name].build()
        a = learner_assessment(fit, ("calibration","history","drift","overfit_gap","swaps"), random_state=0)
        print(name, [(c.name, c.status, (c.reading or "")[:90]) for c in a.checks])
    except Exception as e:
        print(name, "ERROR", type(e).__name__, str(e)[:300])
