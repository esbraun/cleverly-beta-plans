"""X165 p07b: Separable warnings on separated cells and sparse arms; refute on one estimand."""
import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, TimeToEvent, RegimeContrast
from cleverly.datasets import make_point_survival
from cleverly.longitudinal import Separable
two, _ = make_point_survival(n=1_000, seed=4, n_times=4, causes=2)
L = LogisticRegression(max_iter=1000)
split = Separable(arms={"relapse": 1, "death": 0}, first="death")
des = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), causes={1: "relapse", 2: "death"})
def est(data):
    return CausalStudy(data, design=des).estimate(RegimeContrast({"arm0": 0, "split": split}, reference="arm0", horizons=(4,)),
        survival_model="hazard", targeting="one_step", outcome_learner=L, treatment_learner=L, censoring_learner=L, cross_fit=False)
for tag, data in [("no relapse in arm1", two.assign(event=np.where((two.A == 1) & (two.event == 1), 0, two.event))),
                  ("1% treated", two.assign(A=(np.arange(len(two)) < 10).astype(int)))]:
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = est(data)
        print(tag, r.to_frame().iloc[:, :6].to_dict("records"))
        print("  warnings:", sorted({f"{x.category.__name__}: {str(x.message)[:200]}" for x in w}))
r = est(two)
try:
    rr = r.diagnostics.refute(estimand="ate_regimen[split vs arm0, relapse @ t=4]")
    print("refute:", type(rr).__name__)
except Exception as e:
    print("refute:", type(e).__name__, getattr(getattr(e, "refusal", None), "reason", None), str(e)[:300])
