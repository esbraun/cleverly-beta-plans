"""T8, T9: top-fraction thresholds (<50 no interval and no band anywhere; 50-199 experimental;
>=200 supported) and the status conditions (weights, clusters, in-sample fit, binary outcome
paired difference)."""

import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

from _tc import FIT, curve, effect_of, tc_frame

warnings.simplefilter("ignore")


def show(label, c, quantity="toc"):
    rows = c.rows(quantity)
    print(f"{label}: status={c.status} critical={c.critical_value:.3f}")
    for r in rows[:3]:
        print(f"   q={r['q']} top={r['rows_in_top']} se={r['std_error']} band={r['band_lower']} {r['status']} | {r['status_reason'][:90]}")


f = tc_frame(1000, seed=3)
show("n=1000 grid 0.04,0.1,0.25,...", curve(effect_of(f), grid=[0.04, 0.1, 0.25, 0.5, 1.0], groups=None))
show("n=1000 grid 0.049,0.05,0.199,0.2", curve(effect_of(f), grid=[0.049, 0.05, 0.199, 0.2, 1.0], groups=None))
show("n=1000 grid 0.05,0.2,0.21", curve(effect_of(f), grid=[0.05, 0.2, 0.21, 1.0], groups=None))
# in-sample fit
try:
    show("cross_fit=False", curve(effect_of(f), cross_fit=False))
except Exception as e:  # noqa: BLE001
    print("cross_fit=False:", type(e).__name__, str(e)[:200])
# binary outcome, paired difference
g = f.copy(); rng = np.random.default_rng(1)
g["Y"] = rng.binomial(1, 1 / (1 + np.exp(-(g.W2 + g.A * (0.5 + g.W1)))))
c = curve(effect_of(g), compare="R", compare_computed_from=["R"], outcome_learner=LogisticRegression(),
          q_bounds=None)
print("binary outcome + compare: status", c.status)
for name in (c.score, "S - R"):
    rr = c.rows("autoc", name)
    print("  ", name, rr[0]["status"], rr[0]["status_reason"][:140])
c = curve(effect_of(f), compare="R", compare_computed_from=["R"])
print("continuous + compare:", [c.rows("autoc", nm)[0]["status"] for nm in ("S", "S - R")])
# continuous outcome within [0,1] (T9 outcome class)
h = f.copy(); h["Y"] = (h.Y - h.Y.min()) / (h.Y.max() - h.Y.min())
c = curve(effect_of(h), compare="R", compare_computed_from=["R"], q_bounds=(0.0, 1.0))
print("continuous [0,1] outcome + compare:", [c.rows("autoc", nm)[0]["status"] for nm in ("S", "S - R")])
