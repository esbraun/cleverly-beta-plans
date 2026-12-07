"""T13 x-order (the CDR-006 class): curve on inputs given in unsorted order.

For each figure, every drawn Line2D with 3+ points and every PolyCollection ribbon must have
monotone x (or monotone y for horizontal plots). Prints the x data of each non-monotone line.
Run from the cleverly-tmle clone."""
import warnings
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, TimeToEvent, RegimeContrast, RegimeMean, ModifiedTreatmentPolicyEffect
from cleverly.estimators import TMLE
from cleverly.estimators.dose_response import DoseResponse, DoseResponseTMLE
from cleverly.interventions import Shift
from cleverly.datasets import make_shift_dose, make_multi_arm
import cleverly.plotting as P
warnings.simplefilter("ignore")

def check(label, fig):
    bad = []
    for ax in fig.axes:
        for ln in ax.get_lines():
            x = np.asarray(ln.get_xdata(), float)
            if ln.get_linestyle() in ('None', '', ' ', 'none'):
                continue  # markers only (band brackets), no joined path
            if x.size >= 3 and np.all(np.isfinite(x)):
                d = np.diff(x)
                if not (np.all(d >= -1e-12) or np.all(d <= 1e-12)):
                    bad.append((ax.get_title(loc="left")[:30], ln.get_label()[:30], np.round(x, 3).tolist()))
    xt = [[t.get_text() for t in ax.get_xticklabels()] for ax in fig.axes]
    print(f"{label:45s} {'monotone' if not bad else 'NON-MONOTONE'}")
    for b in bad: print("    ", b)
    plt.close("all")

def run(label, fn):
    try:
        check(label, fn())
    except Exception as e:
        print(f"{label:45s} RAISED {type(e).__name__}: {str(e)[:150]}")

LR, LG = LinearRegression(), LogisticRegression(max_iter=1000)
frame, _ = make_shift_dose(n=400, seed=0)
bounds = (float(frame["Y"].min()) - 1, float(frame["Y"].max()) + 1)
for order in ([Shift(1.0, cap=None), Shift(-1.0, cap=None), Shift(0.5, cap=None), Shift(-0.5, cap=None)],):
    r = TMLE(outcome_learner=LR, treatment_learner=LG, cross_fit=False, random_state=0, simultaneous=False,
             policies=order, q_bounds=bounds).fit(frame, outcome="Y", treatment="A").single()
    run("TMLE policies unsorted: curve", lambda: P.curve(r))
    run("TMLE policies unsorted: result.plot", lambda: r.plot())
design = PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), treatment_kind="continuous")
r2 = CausalStudy(frame, design=design).identify(ModifiedTreatmentPolicyEffect(
    [Shift(1.0, cap=None), Shift(-1.0, cap=None), Shift(0.5, cap=None)])).estimate(
    outcome_learner=LR, treatment_learner=LG, cross_fit=False, random_state=0)
print("  study MTP estimates:", list(r2.estimates))
run("Study MTP 3 shifts unsorted: curve", lambda: P.curve(r2))

# per-level means of a multi-arm treatment given out of level order
mf, _ = make_multi_arm(n=600, seed=0)
print("  multi-arm columns", mf.columns.tolist()[:8], sorted(mf["A"].unique()))
levels = sorted(mf["A"].unique())
reg = {str(l): l for l in reversed(levels)}
try:
    adj = [c for c in mf.columns if c.startswith("W")]
    rm = CausalStudy(mf, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj)).identify(
        RegimeMean(reg)).estimate(outcome_learner=LR, treatment_learner=LG, cross_fit=False, random_state=0)
    print("  per-level estimates:", list(rm.estimates))
    run("per-level means, regimens reversed: curve", lambda: P.curve(rm))
    run("per-level means: forest", lambda: P.forest(rm))
except Exception as e:
    print("per-level fit RAISED", type(e).__name__, str(e)[:200])

# dose response with doses given unsorted
rng = np.random.default_rng(0); n = 600
w = rng.normal(size=n); dose = rng.normal(2.5 + 0.6 * w, 1.2)
y = rng.binomial(1, expit(-1 + 0.5 * dose - 0.08 * dose * dose + 0.4 * w))
df = pd.DataFrame({"Y": y, "A": dose, "W": w})
for doses in [(3.0, 1.0, 2.0, 4.0, 1.5)]:
    try:
        dr = DoseResponseTMLE(DoseResponse(doses=doses, bandwidths=(0.8,), support=(1.0, 4.0)),
                              outcome_learner=LG, treatment_learner=LG, random_state=0, n_folds=2
                              ).fit(df, outcome="Y", treatment="A", covariates=["W"])
        run(f"dose-response doses {doses}: curve", lambda: P.curve(dr))
    except Exception as e:
        print("dose fit RAISED", type(e).__name__, str(e)[:200])

# continuous-time survival, horizons unsorted
rng = np.random.default_rng(0); n = 500
x = rng.normal(size=n); tr = rng.binomial(1, expit(x))
et = rng.exponential(1 / np.exp(-1.5 + 0.5 * x - tr)); drop = rng.exponential(1 / 0.15, size=n)
sf = pd.DataFrame({"time": np.minimum(et, drop), "event": (et <= drop).astype(int), "treated": tr, "x": x})
for hz in [(3, 1, 2), (2.5, 0.5, 1.5, 1.0)]:
    try:
        cs = CausalStudy(sf, design=TimeToEvent(time="time", event="event", treatment="treated", baseline=("x",), grid="continuous")
                         ).estimate(RegimeContrast({"treated": 1, "control": 0}, reference="control", horizons=hz), random_state=0)
        print("  horizons", getattr(cs, "horizons", None))
        run(f"continuous survival horizons {hz}: curve", lambda: P.curve(cs))
        run(f"continuous survival horizons {hz}: rmst", lambda: P.curve(cs, measure="rmst"))
    except Exception as e:
        print("cont surv RAISED", type(e).__name__, str(e)[:200])
