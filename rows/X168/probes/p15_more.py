"""X168 probe 15: cross-fitting edge cases (n below folds, rare level in a fold), hazard MTP on a dose,
isotonic projection keeps standard errors, the simultaneous band, the summary versus numbers,
global state (NumPy RNG, warning filters)."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeMean, RegimeContrast, TimeToEvent
from cleverly.interventions import Shift
from cleverly.datasets import make_point_survival
LR = LogisticRegression(max_iter=1000)
IM = dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LR, censoring_learner=LR)
HZ = dict(outcome_learner=LR, treatment_learner=LR, censoring_learner=LR, survival_model="hazard", targeting="one_step")
D = dict(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4))
def go(label, fn):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try: out = fn()
        except Exception as exc: out = f"{type(exc).__name__}: {str(exc)[:250]}"
    print(f"[{label}] {out}")
    cats = sorted({x.category.__name__ for x in w})
    if cats: print("    warnings:", cats)
small, _ = make_point_survival(n=12, seed=1, n_times=4)
go("n=12 default 10 folds", lambda: CausalStudy(small, design=TimeToEvent(**D)).estimate(RegimeMean({"a": 1}, horizons=(4,)), **IM)["risk_regimen[a @ t=4]"].psi)
f, _ = make_point_survival(n=400, seed=1, n_times=4); f["A"] = 0.0; f.loc[:2, "A"] = 1.0
go("3 treated, cross-fit", lambda: CausalStudy(f, design=TimeToEvent(**D)).estimate(RegimeMean({"a": 1}, horizons=(4,)), **IM)["risk_regimen[a @ t=4]"].psi)
# MTP on a dose
dose, dtruth = make_point_survival(n=2000, seed=2, n_times=4, dose="continuous")
print("dose cols", list(dose.columns), {k: v for k, v in list(dtruth.items())[:3]})
Dd = dict(D, treatment="D", continuous_treatment=True)
for model, kw in (("im", IM), ("hazard", HZ)):
    def fit_mtp(kw=kw):
        r = CausalStudy(dose, design=TimeToEvent(**Dd)).estimate(RegimeMean({"shift": Shift(0.5, cap=None)}, horizons=(1, 2, 3, 4)), cross_fit=False, **kw)
        return {k: (round(e.psi, 4), e.support.label) for k, e in r.estimates.items()}
    go(f"MTP shift 0.5 {model}", fit_mtp)
# isotonic keeps SE; band
r0 = CausalStudy(f := make_point_survival(n=600, seed=11, n_times=6)[0], design=TimeToEvent(**{**D, "grid": tuple(range(1, 7))})).estimate(RegimeMean({"arm1": 1, "arm0": 0}), cross_fit=False, **IM)
r1 = CausalStudy(f, design=TimeToEvent(**{**D, "grid": tuple(range(1, 7))})).estimate(RegimeMean({"arm1": 1, "arm0": 0}), cross_fit=False, isotonic=True, **IM)
print("isotonic moves", r1.isotonic_moves)
print("max SE diff", max(abs(r0[k].std_error - r1[k].std_error) for k in r0.estimates), "max psi diff", max(abs(r0[k].psi - r1[k].psi) for k in r0.estimates))
c = r0.curve(); mono = {arm: bool(np.all(np.diff(c[c.regimen == arm].psi) >= -1e-12)) for arm in ("arm1", "arm0")}
print("iterated-mean curve monotone?", mono, "isotonic monotone?", {arm: bool(np.all(np.diff(r1.curve()[r1.curve().regimen == arm].psi) >= -1e-12)) for arm in ("arm1", "arm0")})
print([a for a in dir(r0) if "band" in a.lower()])
# global state
state = np.random.get_state()[1][:3].copy(); filters = list(warnings.filters)
CausalStudy(f, design=TimeToEvent(**{**D, "grid": tuple(range(1, 7))})).estimate(RegimeMean({"arm1": 1}), cross_fit=False, **HZ)
print("numpy global RNG untouched:", np.array_equal(state, np.random.get_state()[1][:3]), "warning filters untouched:", filters == list(warnings.filters))
