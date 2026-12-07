"""X177 probe 06: the three surfaces and node weights across the harness compositions (C4).

For each composition (L0 learners, n = 1500): support(), truncation_curve() (default; and an
explicit grid on longitudinal fits with include of the fitted pair), covariate_balance and
node_weights fit or refuse with a named CleverlyError; a curve's fitted row has delta 0; the
capability row's availability agrees with what the call did. Also the ATT-only fit's
PositivityWarning against its own conditional bound (P7, P8).
Run from the audit folder: python ../../rows/X177/probes/p06_families.py
"""
from __future__ import annotations

import warnings

import numpy as np

from cleverly.exceptions import CleverlyError
from cleverly.sensitivity import covariate_balance
from harness import compositions as C
from harness.learners import learner_set

warnings.simplefilter("ignore")
L = learner_set("L0", instrumented=False)


def outcome(call):
    try:
        v = call()
        return "ok", v
    except CleverlyError as e:
        return f"refused {type(e).__name__}: {str(e)[:110]}", None
    except Exception as e:  # noqa: BLE001
        return f"CRASH {type(e).__name__}: {str(e)[:160]}", None


def avail(res, facade, op):
    try:
        return getattr(res, facade).capability(op).available
    except Exception as e:  # noqa: BLE001
        return f"? {type(e).__name__}"


for comp in C.COMPOSITIONS:
    st, res = outcome(lambda: C.fit(comp, L, n=1500))
    if res is None:
        print(f"{comp.name:28s} FIT {st}")
        continue
    if hasattr(res, "single") and not hasattr(res, "estimates"):
        res = res.single()
    longi = "longitudinal" in comp.name or "survival" in comp.name
    lines = []
    s, rep = outcome(lambda: res.diagnostics.support())
    lines.append(f"support[{avail(res, 'diagnostics', 'support')}]={s if rep is None else type(rep).__name__}")
    kw = {"bounds": [0.005, 0.02]} if longi else {}
    s, cur = outcome(lambda: res.diagnostics.truncation_curve(**kw))
    extra = ""
    if cur is not None:
        fr = cur.to_frame()
        if "is_fitted_bound" in fr and fr["is_fitted_bound"].any():
            extra = f" fittedmax|d|={float(fr.loc[fr.is_fitted_bound, 'delta_from_fitted'].abs().max()):.2e}"
        try:
            str(cur.summary())
        except Exception as e:  # noqa: BLE001
            extra += f" SUMMARY-CRASH {type(e).__name__}: {str(e)[:100]}"
    lines.append(f"curve[{avail(res, 'diagnostics', 'truncation_curve')}]={s}{extra}")
    s, bal = outcome(lambda: covariate_balance(res, random_state=0))
    if bal is not None:
        s2, _ = outcome(lambda: str(bal.summary()))
        s = f"{type(bal).__name__} summary {s2}"
    lines.append(f"balance={s}")
    if longi:
        from cleverly.longitudinal import node_weights
        s, nw = outcome(lambda: node_weights(res))
        lines.append(f"node_weights={s}")
    s, ra = outcome(lambda: res.sensitivity.run_all())
    lines.append(f"sens.run_all={s if ra is None else 'ok'}")
    print(f"{comp.name:28s} " + "\n" + "\n".join("    " + x for x in lines))

# ATT-only: the fit's own bound versus the bound the warning and report read
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import positivity_report

rng = np.random.default_rng(11)
n = 20000
w = rng.normal(size=n)
g = 1 / (1 + np.exp(-(-1.0 + 1.6 * w)))
a = (rng.random(n) < g).astype(float)
f = pd.DataFrame({"W": w, "A": a, "Y": a + w + rng.normal(size=n)})
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    r = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), estimands=("att",),
             q_bounds=(-30.0, 30.0), random_state=0).fit(f, outcome="Y", treatment="A").single()
print("ATT-only g_bounds", r.config.g_bounds, "conditional", r.config.g_bounds_conditional)
gh = r.nuisance.propensity.arm(1.0)
for name, (lo, hi) in (("g_bounds", r.config.g_bounds), ("conditional", r.config.g_bounds_conditional)):
    print(f"  share outside {name}: {float(((gh < lo) | (gh > hi)).mean()):.4f}")
print("  PositivityWarnings:", [str(x.message)[:90] for x in caught if "Positivity" in type(x.message).__name__])
rep = positivity_report(r)
print("  report truncated", rep.truncated, "bounds", rep.bounds)
print("  group rows", {k: (v.get("lower_bound"), v.get("upper_bound"), v.get("clipped_fraction")) if isinstance(v, dict) else v for k, v in (rep.group_score_load or {}).items()})
print(rep.summary())
