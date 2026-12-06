"""X168 probe 06: path agreement (C2): random_state repeat, n_jobs, keep_learners, max_memory_bytes,
save/load, LTMLE direct class, to_frame/curve/summary agreement, row order under cross-fitting."""
import warnings, tempfile, os
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly import CausalStudy, RegimeContrast, RegimeMean, TimeToEvent
from cleverly.datasets import make_point_survival
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=1000)
frame, truth = make_point_survival(n=2000, seed=3, n_times=4, causes=2)
design = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), causes={1: "relapse", 2: "death"})
EST = RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4))
def fit(model, **extra):
    kw = dict(treatment_learner=LR, censoring_learner=LR, random_state=11)
    kw.update(dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression()) if model == "iterated_mean" else dict(outcome_learner=LR, survival_model="hazard", targeting="one_step"))
    kw.update(extra)
    return CausalStudy(frame, design=design).estimate(EST, **kw)
def vec(r):
    return np.array([[e.psi, e.std_error] for e in r.estimates.values()])
for model in ("iterated_mean", "hazard"):
    a = fit(model)
    for label, kw in [("repeat", {}), ("n_jobs=4", {"n_jobs": 4}), ("keep_learners=True", {"keep_learners": True}),
                      ("max_memory_bytes small", {"max_memory_bytes": 2_000_000})]:
        try:
            b = fit(model, **kw)
            d = np.max(np.abs(vec(a) - vec(b)))
            print(model, label, "max abs diff", d)
        except Exception as exc:
            print(model, label, type(exc).__name__, str(exc)[:250])
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "r.joblib")
        a.save(p); b = cleverly.load(p)
        print(model, "save/load diff", np.max(np.abs(vec(a) - vec(b))), "rmst", a.rmst("arm1", 4).psi - b.rmst("arm1", 4).psi)
    tf = a.to_frame(); cv = a.curve()
    m = tf.set_index("estimand")["psi"] if "estimand" in tf else tf.set_index(tf.columns[0])["psi"]
    print(model, "to_frame vs curve", np.max(np.abs(cv.set_index("parameter")["psi"] - m.reindex(cv["parameter"]).values)))
    # row-order under cross-fitting with default folds: report the diff (not an exact promise unless folds keyed to ids)
    g = frame.sample(frac=1, random_state=1)
    b = CausalStudy(g, design=design).estimate(EST, **dict(treatment_learner=LR, censoring_learner=LR, random_state=11, **(dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression()) if model == "iterated_mean" else dict(outcome_learner=LR, survival_model="hazard", targeting="one_step"))))
    print(model, "shuffled rows cross-fit diff (report only)", np.max(np.abs(vec(a) - vec(b))))
    print(model, "planned_fits", end=" ")
    try:
        print(CausalStudy(frame, design=design).planned_fits(EST, **dict(treatment_learner=LR, censoring_learner=LR, **(dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression()) if model == "iterated_mean" else dict(outcome_learner=LR, survival_model="hazard", targeting="one_step")))))
    except Exception as exc:
        print(type(exc).__name__, str(exc)[:200])
