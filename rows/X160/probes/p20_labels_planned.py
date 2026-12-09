"""T5 labels and C6 plan parity for the targeting curve.

(a) Pointwise against simultaneous labels in the curve's plot (legend and axis text) and
    summary notes. (b) The curve has no preview of its own: count the learner fits of
    targeting_curve and compare with identify(ATE()).planned_fits under the same overrides
    (the curve's documented "one ATE fit"). (c) The curve's ConditionalContrast planned_fits
    with the same overrides, which the harness route used.
"""
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, LogisticRegression

from _tc import FIT, curve, effect_of, tc_frame
from cleverly import ATE, CausalStudy, PointTreatment

warnings.simplefilter("ignore")
f = tc_frame(2000, 3)
eff = effect_of(f)
c = curve(eff, "S", ("W1",))

# (a) labels
for view in (None, "gain"):
    try:
        fig = c.plot() if view is None else c.plot(view=view)
    except TypeError as e:
        print("plot(view=...) not accepted:", e); continue
    fig = fig if hasattr(fig, "axes") else fig.figure
    texts = []
    for ax in fig.axes:
        leg = ax.get_legend()
        texts += [t.get_text() for t in (leg.get_texts() if leg else [])]
        texts += [ax.get_title(), ax.get_xlabel(), ax.get_ylabel()]
        texts += [t.get_text() for t in ax.texts]
    print(f"plot view={view}: {[t for t in texts if t]}")
    plt.close("all")
s = str(c.summary())
print("summary says band holds jointly:", "jointly" in s, "| critical value printed:", f"{c.critical_value:.2f}" in s)
print("open figures after:", len(plt.get_fignums()))

# (b) fit counts against the ATE preview
calls = {"fit": 0}
orig = {k: k.fit for k in (LinearRegression, LogisticRegression)}
def wrap(cls):
    o = orig[cls]
    def fit(self, *a, **k):
        calls["fit"] += 1
        return o(self, *a, **k)
    return fit
for cls in orig:
    cls.fit = wrap(cls)
calls["fit"] = 0
curve(eff, "S", ("W1",))
counted = calls["fit"]
study = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "R")))
calls["fit"] = 0
plan = study.identify(ATE()).planned_fits(**FIT)
print(f"curve counted fits {counted}; ATE planned_fits {plan.total_fits} (plan made {calls['fit']} fits); equal: {counted == plan.total_fits}")
try:
    p2 = eff.planned_fits(**FIT)
    print("ConditionalContrast planned_fits:", p2.total_fits)
except Exception as e:
    print("ConditionalContrast planned_fits:", type(e).__name__, str(e)[:160])
