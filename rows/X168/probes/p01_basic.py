"""X168 probe 01: point survival basics on make_point_survival (C2 exact identities, T9)."""
import warnings
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeContrast, RegimeMean, TimeToEvent
from cleverly.datasets import make_point_survival

warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=1000)
frame, truth = make_point_survival(n=4000, seed=4, n_times=5, grid=(1, 2, 4, 7, 10))
print(frame.head(), frame.event.value_counts().to_dict())
design = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 4, 7, 10))
for model in ("iterated_mean", "hazard"):
    kw = dict(outcome_learner=LR if model == "hazard" else LinearRegression(), treatment_learner=LR, censoring_learner=LR, cross_fit=False)
    if model == "hazard":
        kw.update(survival_model="hazard", targeting="one_step")
    else:
        kw.update(pseudo_learner=LinearRegression())
    r = CausalStudy(frame, design=design).estimate(RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1, 2, 4, 7, 10)), **kw)
    c = r.curve()
    print(model, c[["estimand", "time", "psi", "ci_lower", "ci_upper", "support"]].to_string())
    for k, v in truth.items():
        if k in r.estimates:
            e = r[k]; print("  truth", k, round(v, 4), round(e.psi, 4), "z=", round((e.psi - v) / e.std_error, 2))
    # RMST exact integration on non-unit grid
    for tau in (2, 4, 7, 10):
        rm = r.rmst("arm1", tau)
        risks = {g: r[f"risk_regimen[arm1 @ t={i+1}]"].psi for i, g in enumerate((1, 2, 4, 7, 10))}
        grid = [1, 2, 4, 7, 10]
        m = grid.index(tau)
        # area under step survival: S=1 on [0,g1), S(g_k) on [g_k,g_{k+1})
        hand = grid[0] * 1.0 + sum((grid[k + 1] - grid[k]) * (1 - risks[grid[k]]) for k in range(m))
        print("  rmst", tau, rm.name, round(rm.psi, 6), "hand", round(hand, 6), rm.support.label)
    sv = r.curve(scale="survival")
    print(sv[["estimand", "psi", "ci_lower", "ci_upper"]].head(3).to_string())
    rr = r.ratio("risk_regimen[arm1 @ t=5]", "risk_regimen[arm0 @ t=5]")
    print("  ratio", rr.psi, rr.ci, r["risk_regimen[arm1 @ t=5]"].psi / r["risk_regimen[arm0 @ t=5]"].psi)
