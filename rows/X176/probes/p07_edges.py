"""X176 probe p07: C3/C4/C7 edge cases for evalue, marginal_bounds, missingness, tipping_gamma.

Small n and p, linear learners. Each check prints OK or a short description of what happened.
"""
import random, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly.sensitivity import marginal_sensitivity_bounds, evalue, evalue_from_rr, missingness_tilt, tipping_gamma


def show(name, fn):
    try:
        out = fn()
        print(f"{name}: OK -> {out!r}"[:400])
    except Exception as exc:
        print(f"{name}: {type(exc).__module__}.{type(exc).__name__}: {str(exc)[:260]}")


ex = lambda x: 1 / (1 + np.exp(-x))
rng = np.random.default_rng(1)
n = 1500
w = rng.standard_normal((n, 3))
a = rng.binomial(1, ex(0.5 * w[:, 0]))
yc = a + w[:, 0] + rng.standard_normal(n)
yb = rng.binomial(1, ex(-0.5 + 0.7 * a + 0.5 * w[:, 1])).astype(float)
obs = rng.binomial(1, ex(1.2 + 0.4 * w[:, 2]))
df = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "W3": w[:, 2], "A": a, "Yc": yc, "Yb": yb, "R": obs})
df["Ym"] = np.where(obs == 1, yb, np.nan)
df["As"] = np.where(a == 1, "treated", "control")
orig = df.copy(deep=True)
adj = ("W1", "W2", "W3")


def fit(outcome, treatment="A", **kw):
    design = cleverly.PointTreatment(outcome=outcome, treatment=treatment, adjustment=adj,
                                     missingness="R" if outcome == "Ym" else None)
    binary = outcome != "Yc"
    extra = {} if binary else {"q_bounds": (float(yc.min()) - 1, float(yc.max()) + 1)}
    if outcome == "Ym":
        extra["missingness_learner"] = LogisticRegression()
    est = kw.pop("estimand", cleverly.ATE())
    return cleverly.CausalStudy(df, design=design).estimate(
        est, outcome_learner=LogisticRegression() if binary else LinearRegression(),
        treatment_learner=LogisticRegression(), random_state=0, **extra, **kw)


rc, rb, rm = fit("Yc"), fit("Yb"), fit("Ym")
# gamma inputs
show("marginal gamma=np.int64(2)", lambda: marginal_sensitivity_bounds(rb, gamma=np.int64(2)).rows[0].upper)
show("marginal gamma=np.array([1,2])", lambda: [r.upper for r in marginal_sensitivity_bounds(rb, gamma=np.array([1.0, 2.0])).rows])
show("marginal gamma=np.float64(2)", lambda: marginal_sensitivity_bounds(rb, gamma=np.float64(2)).rows[0].upper)
show("marginal gamma=0.5", lambda: marginal_sensitivity_bounds(rb, gamma=0.5))
show("marginal gamma=nan", lambda: marginal_sensitivity_bounds(rb, gamma=float("nan")))
show("marginal gamma=[]", lambda: marginal_sensitivity_bounds(rb, gamma=[]))
show("marginal gamma='2'", lambda: marginal_sensitivity_bounds(rb, gamma="2"))
show("marginal level=1.2", lambda: marginal_sensitivity_bounds(rb, level=1.2))
show("marginal estimand='nope'", lambda: marginal_sensitivity_bounds(rb, estimand="nope"))
show("marginal estimand=ey1", lambda: [(r.lower, r.upper) for r in marginal_sensitivity_bounds(rb, gamma=(1, 2), estimand="ey1").rows])
show("marginal estimand=rr", lambda: [(r.lower, r.upper) for r in marginal_sensitivity_bounds(rb, gamma=(1, 2), estimand="rr").rows])
show("marginal estimand=or", lambda: [(r.lower, r.upper) for r in marginal_sensitivity_bounds(rb, gamma=(1, 2), estimand="or").rows])
show("marginal estimand=att", lambda: [(r.lower, r.upper) for r in marginal_sensitivity_bounds(rb, gamma=(1, 2), estimand="att").rows])
# determinism and n_jobs on the continuous branch
b1 = marginal_sensitivity_bounds(rc, gamma=(1.5,))
b2 = marginal_sensitivity_bounds(rc, gamma=(1.5,))
print("continuous repeat bit-identical:", (b1.rows[0].lower, b1.rows[0].upper) == (b2.rows[0].lower, b2.rows[0].upper))
rc4 = fit("Yc", n_jobs=4)
b4 = marginal_sensitivity_bounds(rc4, gamma=(1.5,))
print("n_jobs=4 bit-identical to n_jobs=1:", (b1.rows[0].lower, b1.rows[0].upper) == (b4.rows[0].lower, b4.rows[0].upper),
      (b1.rows[0].lower, b4.rows[0].lower))
# string treatment labels and arm relabeling
rs = fit("Yb", treatment="As")
show("marginal string arms", lambda: [(r.lower, r.upper) for r in marginal_sensitivity_bounds(rs, gamma=(1, 2)).rows])
show("evalue string arms", lambda: (evalue(rs).point, evalue(rb).point))
show("evalue continuous", lambda: (evalue(rc).risk_ratio, evalue(rc).point, evalue(rc).limit))
show("evalue binary missing", lambda: (evalue(rm).risk_ratio, evalue(rm).point))
show("evalue estimand=or", lambda: evalue(fit("Yb", estimand=cleverly.OddsRatio()), "or").point)
show("evalue_from_rr(3.9), limit 1.8", lambda: (round(evalue_from_rr(3.9), 4), round(evalue_from_rr(1.8), 4)))
show("evalue_from_rr(np.inf)", lambda: evalue_from_rr(np.inf))
show("evalue_from_rr(-1)", lambda: evalue_from_rr(-1))
# missingness
show("tilt arm_gamma missing an arm", lambda: missingness_tilt(rm, gamma=(1.0,), arm_gamma={1: 1.0}))
show("tilt arm_gamma both", lambda: missingness_tilt(rm, gamma=(1.0,), arm_gamma={0: -1.0, 1: 1.0}).to_frame())
show("tilt gamma=np.array", lambda: missingness_tilt(rm, gamma=np.array([0.0, 1.0])).to_frame().shape)
show("tilt gamma=1.0 scalar", lambda: missingness_tilt(rm, gamma=1.0).to_frame().shape)
show("tilt gamma=nan", lambda: missingness_tilt(rm, gamma=(float("nan"),)).to_frame())
show("tilt gamma=1e6", lambda: missingness_tilt(rm, gamma=(1e6,), estimands=["ate"]).to_frame())
show("tilt on complete fit", lambda: missingness_tilt(rb))
show("tipping search no zero", lambda: tipping_gamma(rm, search=(1.0, 2.0)))
show("tipping null=0.1", lambda: tipping_gamma(rm, null_hypothesis=0.1))
show("tipping use_ci null=0.1", lambda: tipping_gamma(rm, null_hypothesis=0.1, use_ci=True))
show("tipping estimand=ey1 null 0.5", lambda: tipping_gamma(rm, estimand="ey1", null_hypothesis=0.5))
show("tipping estimand='nope'", lambda: tipping_gamma(rm, estimand="nope"))
show("facade tipping bare", lambda: rm.sensitivity.tipping_gamma())
# global state and frame mutation
np.random.seed(5); st = np.random.get_state()[1][:3].copy(); random.seed(5); rs0 = random.random()
filters = list(warnings.filters)
marginal_sensitivity_bounds(rc, gamma=(1.5,)); missingness_tilt(rm); tipping_gamma(rm); evalue(rb)
print("numpy global RNG untouched:", bool((np.random.get_state()[1][:3] == st).all()))
print("warning filters untouched:", warnings.filters == filters)
print("frame unchanged:", df.equals(orig))
