"""X168 probe 19: the hazard one-step curve never dips, on a law whose hazard is near zero at a node
(hazard_scale) where an iterated-mean curve can dip; and the isotonic projection then moves it."""
import warnings
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeMean, TimeToEvent
from cleverly.datasets import make_point_survival
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=1000)
dips = {"im": 0, "hazard": 0, "isotonic": 0}; moved = 0
for seed in range(30):
    f, _ = make_point_survival(n=400, seed=seed, n_times=6, hazard_scale={3: 0.02, 4: 0.02})
    D = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=tuple(range(1, 7)))
    for label, kw in (("im", dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression())),
                      ("hazard", dict(outcome_learner=LR, survival_model="hazard", targeting="one_step")),
                      ("isotonic", dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), isotonic=True))):
        r = CausalStudy(f, design=D).estimate(RegimeMean({"arm1": 1, "arm0": 0}), treatment_learner=LR, censoring_learner=LR, cross_fit=False, **kw)
        c = r.curve()
        for arm in ("arm1", "arm0"):
            s = c[c.regimen == arm]
            if np.any(np.diff(s.psi.values) < -1e-12): dips[label] += 1
            if label == "isotonic" and np.any(np.diff(s.ci_upper.values) < -1e-12): dips[label] += 100
        if label == "isotonic": moved += bool(r.isotonic_moves)
print("arm-curves that dip out of 60:", dips, "isotonic fits that moved:", moved)
