import time, warnings
warnings.simplefilter("ignore")
import cleverly
assert "beta-x13" in cleverly.__file__
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeContrast, TimeToEvent
from cleverly.datasets import make_point_survival
t0 = time.time()
frame, truth = make_point_survival(n=1_000, seed=4, n_times=4)
design = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4))
curve = CausalStudy(frame, design=design).estimate(
    RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(2, 4)),
    outcome_learner=LinearRegression(),
    pseudo_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000),
    cross_fit=False,
)
print(curve["ate_regimen[arm1 vs arm0 @ t=4]"].ci, truth["ate_regimen[arm1 vs arm0 @ t=4]"])
print("seconds", time.time() - t0)
print(curve.result.mechanism.no_censoring_nodes if hasattr(curve, "result") else "")
