"""X165 p06b: LearnedRegimen with weights= (documented refusal), polars input, a plain Pipeline pseudo learner."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE, LearnedRegimen
warnings.simplefilter("ignore")
frame, _ = make_longitudinal(n=2000, seed=0)
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
LT = lambda **o: LTMLE(**{**dict(regimens=LearnedRegimen(), outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000), n_folds=10, random_state=0), **o})
r0 = LT().fit(frame, **kw)
w = np.random.default_rng(1).uniform(0.2, 3.0, len(frame))
for tag, fr in [("weights all 1", frame.assign(w=1.0)), ("weights uniform(0.2,3)", frame.assign(w=w))]:
    try:
        r = LT().fit(fr, weights="w", **kw)
        e = r["ey_regimen[learned regimen]"]
        print(tag, "FIT psi", round(e.psi, 5), "unweighted", round(r0["ey_regimen[learned regimen]"].psi, 5), "label", e.support.label, "| key weighting:", getattr(r.config, "support_key", None))
    except Exception as ex:
        print(tag, type(ex).__name__, str(ex)[:250])
for tag, fn in [("plain pipeline pseudo", lambda: LT(pseudo_learner=make_pipeline(StandardScaler(), LinearRegression())).fit(frame, **kw)),
                ("polars", lambda: LT().fit(__import__("polars").from_pandas(frame), **kw)),
                ("pyarrow", lambda: LT().fit(__import__("pyarrow").Table.from_pandas(frame), **kw)),
                ("static LTMLE polars", lambda: LTMLE({"a": 1, "n": 0}, outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression(), n_folds=2).fit(__import__("polars").from_pandas(frame), **kw))]:
    try:
        r = fn(); fr = r.to_frame(); print(tag, "FIT", type(fr).__module__, list(fr["psi"])[0], list(fr["support"])[0])
    except Exception as ex:
        import traceback; tb = traceback.extract_tb(ex.__traceback__)[-1]
        print(tag, type(ex).__name__, str(ex)[:250], f"at {tb.filename.split('src/')[-1]}:{tb.lineno}")
