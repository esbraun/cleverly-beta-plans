"""X159 p11: EffectCurveResult surface on a projection curve and an EP curve (C2 path agreement, C7).

save/load round trip (predictions identical), fitted_learners with and without keep_learners,
replayability, sensitivity redirect, outside_share under outside="clip", prediction_column,
to_frame length, n_jobs=1 against n_jobs=4, keep_learners=True against False (no reported
number moves), repeat with a fixed random_state.
"""
import os, sys, tempfile, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cleverly
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Cosine, Linear, Modifiers, Sieve
from _law import make

frame, _ = make(2000, seed=5)
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3")))
mods = Modifiers(["x1"], domains={"x1": (-0.8, 0.8)}, outside="clip")
grid = {"x1": [-0.9, -0.3, 0.0, 0.3, 0.9]}
def kw(**e):
    d = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), outcome_by_arm=True, random_state=0, q_bounds=(-8, 8)); d.update(e); return d
def show(label, fn):
    try:
        print(f"{label}: {fn()}")
    except Exception as e:
        print(f"{label}: RAISE {type(e).__name__}: {str(e)[:200]}")
for kind in ("projection", "ep"):
    if kind == "projection":
        make_curve = lambda **e: st.identify(ConditionalContrast(mods, model=Cosine(["x1"], 3))).estimate(**kw(**e)).effect_curve(grid=grid, random_state=0)
    else:
        make_curve = lambda **e: st.identify(ConditionalContrast(mods)).estimate("ep", sieve=Sieve(Cosine(["x1"], 6), size=lambda n: 4), **kw(**e))
    c = make_curve()
    print(f"--- {kind}")
    show("prediction_column", lambda: c.prediction_column)
    show("to_frame rows == n", lambda: len(c.to_frame()) == len(frame))
    show("outside_share (expected ~0.2: |x1| > 0.8 of U(-1,1))", lambda: round(c.outside_share, 3))
    show("predict outside the domain clips", lambda: np.round(c.predict({"x1": [0.8, 0.95]}), 6).tolist())
    d = tempfile.mkdtemp(); p = os.path.join(d, "c.cleverly")
    show("save/load predictions identical", lambda: (c.save(p), np.array_equal(np.asarray(cleverly.load(p).predict(grid)), np.asarray(c.predict(grid))))[1])
    show("loaded summary runs", lambda: bool(str(cleverly.load(p).summary())))
    show("fitted_learners (default)", lambda: type(c.fitted_learners).__name__)
    show("replayability", lambda: str(c.replayability)[:120])
    show("sensitivity", lambda: str(c.sensitivity)[:160])
    a = np.asarray(make_curve().predict(grid)); b = np.asarray(make_curve().predict(grid))
    show("fixed random_state repeats bit for bit", lambda: np.array_equal(a, b))
    show("n_jobs=4 equals n_jobs=1", lambda: np.array_equal(np.asarray(make_curve(n_jobs=4).predict(grid)), a))
    show("keep_learners=True changes nothing", lambda: np.array_equal(np.asarray(make_curve(keep_learners=True).predict(grid)), a))
    show("max_memory_bytes small equals unconstrained", lambda: np.array_equal(np.asarray(make_curve(max_memory_bytes=50_000_000).predict(grid)), a))
    show("row-permuted frame (different folds) moves the curve by", lambda: float(np.max(np.abs(np.asarray(
        (CausalStudy(frame.sample(frac=1, random_state=1), design=st.design).identify(ConditionalContrast(mods, model=Cosine(["x1"], 3))).estimate(**kw()).effect_curve(grid=grid, random_state=0)
         if kind == "projection" else CausalStudy(frame.sample(frac=1, random_state=1), design=st.design).identify(ConditionalContrast(mods)).estimate("ep", sieve=Sieve(Cosine(["x1"], 6), size=lambda n: 4), **kw())).predict(grid)) - a))))
