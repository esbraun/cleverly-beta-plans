"""Empty results (X145 observation) and figures left behind when a plot raises.

Run from the cleverly-tmle clone. Prints, for each call, the outcome, where it raised and the
figures left registered with pyplot."""
import warnings, traceback
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ModifiedTreatmentPolicyEffect, IncrementalEffect, ATE
from cleverly.interventions import Shift, Incremental
from cleverly.datasets import make_shift_dose, make_linear_ate
import cleverly.plotting as P
warnings.simplefilter("ignore")

def call(label, fn):
    before = set(plt.get_fignums())
    try:
        fig = fn(); out = "draws"
        left = len(set(plt.get_fignums()) - before) - 1
    except Exception as e:
        fr = traceback.extract_tb(e.__traceback__)[-1]
        out = f"{type(e).__name__}: {' '.join(str(e).split())[:110]} @{fr.filename.split('site-packages/')[-1].split('src/')[-1]}:{fr.lineno}"
        left = len(set(plt.get_fignums()) - before)
    print(f"{label:48s} {out}  | stray figures: {left}")
    plt.close("all")

frame, _ = make_shift_dose(n=400, seed=0)
bounds = (float(frame["Y"].min()) - 1, float(frame["Y"].max()) + 1)
L = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=0)
design = PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), treatment_kind="continuous")
for label, eff in [("MTP one Shift(0.5, cap=None)", ModifiedTreatmentPolicyEffect([Shift(0.5, cap=None)])),
                   ("MTP two shifts", ModifiedTreatmentPolicyEffect([Shift(0.5, cap=None), Shift(-0.5, cap=None)]))]:
    try:
        r = CausalStudy(frame, design=design).identify(eff).estimate(**L)
    except Exception as e:
        print(label, "FIT", type(e).__name__, str(e)[:150]); continue
    print(label, "estimates:", list(getattr(r, "estimates", {}) or {})[:6], "to_frame rows:", len(r.to_frame()))
    call(f"{label}: result.plot()", r.plot)
    call(f"{label}: forest", lambda: P.forest(r))
    call(f"{label}: curve", lambda: P.curve(r))

bf, _ = make_linear_ate(n=400, seed=0)
bd = PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4"))
try:
    r = CausalStudy(bf, design=bd).identify(IncrementalEffect([Incremental(2.0)])).estimate(**L)
    print("Incremental(2.0) estimates:", list(getattr(r, "estimates", {}) or {})[:6])
    call("Incremental(2.0): result.plot()", r.plot)
    call("Incremental(2.0): forest", lambda: P.forest(r))
    call("Incremental(2.0): curve", lambda: P.curve(r))
except Exception as e:
    print("Incremental FIT", type(e).__name__, str(e)[:150])

# Refusals raised after a figure exists: truth that names no row, a bad legend, ax with 2 scales
ate = CausalStudy(bf, design=bd).identify(ATE()).estimate(**L)
call("forest truth names no row", lambda: P.forest(ate, truth={"nope": 1.0}))
call("forest legend='sideways'", lambda: P.forest(ate, legend="sideways"))
call("forest labels mismatch", lambda: P.forest(ate, ate, labels=["a"]))
call("forest no items", lambda: P.forest())
call("forest xlabel list too long", lambda: P.forest(ate, xlabel=["a", "b", "c"]))
call("forest figsize negative", lambda: P.forest(ate, figsize=(-1, 2)))
call("curve of ATE result (TypeError)", lambda: P.curve(ate))
