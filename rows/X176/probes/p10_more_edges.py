"""X176 probe p10: tipping and tilt on a fit with several tiltable parameters; evalue symmetry;
string gamma; silent drop of an untiltable explicit estimand; tilt curve monotone in gamma."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import evalue, marginal_sensitivity_bounds, missingness_tilt, tipping_gamma

warnings.simplefilter("ignore")


def show(name, fn):
    try:
        print(f"{name}: OK -> {fn()!r}"[:500])
    except Exception as exc:
        print(f"{name}: {type(exc).__module__}.{type(exc).__name__}: {str(exc)[:300]}")


ex = lambda x: 1 / (1 + np.exp(-x))
rng = np.random.default_rng(3)
n = 3000
w = rng.standard_normal((n, 2))
a = rng.binomial(1, ex(0.5 * w[:, 0]))
y = rng.binomial(1, ex(-0.5 + 0.6 * a + 0.5 * w[:, 1])).astype(float)
r = rng.binomial(1, ex(1.0 + 0.4 * w[:, 0]))
df = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": np.where(r == 1, y, np.nan), "R": r, "Yc": y})
tm = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
          missingness_learner=LogisticRegression(), random_state=0, estimands=("ate", "rr", "ey1", "ey0"))
fit = tm.fit(df, outcome="Y", treatment="A", covariates=["W1", "W2"], delta="R").single()
print("estimates:", list(fit.estimates))
show("facade bare tipping (several tiltable)", lambda: fit.sensitivity.tipping_gamma())
show("free bare tipping (several tiltable)", lambda: tipping_gamma(fit))
cap = {c.operation: (c.available, str(c.status), str(c.reason or "")[:120]) for c in fit.sensitivity.capabilities}
print("capability tipping_gamma:", cap.get("tipping_gamma"))
show("tilt estimands=['ate','nope']", lambda: missingness_tilt(fit, gamma=(0.0, 1.0), estimands=["ate", "nope"]).to_frame()["estimand"].tolist())
f = missingness_tilt(fit, estimands=["ey1", "ey0", "rr"]).to_frame()
for e in ("ey1", "ey0", "rr"):
    psi = f[f.estimand == e].sort_values("gamma").psi.to_numpy()
    print(f"tilt {e} monotone increasing in gamma:", bool(np.all(np.diff(psi) > 0)) if e != "rr" else "n/a", np.round(psi, 4).tolist())
show("tipping ey1 null 0.5", lambda: tipping_gamma(fit, estimand="ey1", null_hypothesis=0.5))
show("tipping rr null 1", lambda: tipping_gamma(fit, estimand="rr", null_hypothesis=1.0))
show("tipping rr default null (0)", lambda: tipping_gamma(fit, estimand="rr"))
# evalue symmetry under reference swap
full = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), random_state=0)
f0 = full.fit(df, outcome="Yc", treatment="A", covariates=["W1", "W2"]).single()
f1 = full.fit(df.assign(B=1 - df.A), outcome="Yc", treatment="B", covariates=["W1", "W2"]).single()
e0, e1 = evalue(f0), evalue(f1)
print("evalue relabel: rr", e0.risk_ratio, e1.risk_ratio, "E", e0.point, e1.point, "limit", e0.limit, e1.limit)
show("marginal gamma='12'", lambda: [r.gamma for r in marginal_sensitivity_bounds(f0, gamma="12").rows])
