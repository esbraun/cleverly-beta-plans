"""X168 probe 13b: hazard_pooling='pooled' through CausalStudy.estimate actually pools (witness: a
main-terms logistic learner gives a different answer pooled than node-wise)."""
import warnings
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeMean, TimeToEvent
from cleverly.datasets import make_point_survival
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=1000)
f, _ = make_point_survival(n=3000, seed=4, n_times=4)
D = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4))
for model in ("iterated_mean", "hazard"):
    kw = dict(treatment_learner=LR, censoring_learner=LR, cross_fit=False)
    kw.update(dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression()) if model == "iterated_mean" else dict(outcome_learner=LR, survival_model="hazard", targeting="one_step"))
    a = CausalStudy(f, design=D).estimate(RegimeMean({"arm1": 1}, horizons=(4,)), **kw)
    b = CausalStudy(f, design=D).estimate(RegimeMean({"arm1": 1}, horizons=(4,)), **kw, hazard_pooling="pooled")
    k = "risk_regimen[arm1 @ t=4]"
    print(model, a[k].psi, b[k].psi, a[k].support.label, b[k].support.label)
