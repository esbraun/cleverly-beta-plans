"""X168 probe 02: TimeToEvent input edge cases (C3) and refusals (C4)."""
import warnings, traceback
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeContrast, RegimeMean, TimeToEvent
from cleverly.datasets import make_point_survival

warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=1000)
base, truth = make_point_survival(n=1500, seed=1, n_times=4)
GRID = (1, 2, 3, 4)
KW = dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LR, censoring_learner=LR, cross_fit=False)
HKW = dict(outcome_learner=LR, treatment_learner=LR, censoring_learner=LR, cross_fit=False, survival_model="hazard", targeting="one_step")

def run(label, frame, design_kw=None, est=None, kw=KW, show=None):
    d = dict(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=GRID)
    d.update(design_kw or {})
    before = frame.copy(deep=True)
    try:
        design = TimeToEvent(**d)
        r = CausalStudy(frame, design=design).estimate(est or RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(4,)), **kw)
        k = show or list(r.estimates)[-1]
        e = r[k]
        out = f"OK {k} psi={e.psi:.4f} se={e.std_error:.4f} {e.support.label}"
    except Exception as exc:
        out = f"{type(exc).__name__}: {str(exc)[:300]}"
    mutated = not frame.equals(before)
    print(f"[{label}] {out}{'  !!FRAME MUTATED' if mutated else ''}")

f = base.copy(); ref = None
run("baseline", f)
run("baseline hazard", f, kw=HKW)
# row order
run("shuffled rows", base.sample(frac=1, random_state=0))
run("nondefault index", base.set_index(base.index * 7 + 3))
# dtypes
g = base.copy(); g["A"] = g["A"].astype(int); run("int treatment", g)
g = base.copy(); g["A"] = g["A"].astype(bool); run("bool treatment", g, est=RegimeContrast({"arm1": True, "arm0": False}, reference="arm0", horizons=(4,)))
g = base.copy(); g["A"] = np.where(g["A"] == 1, "drug", "placebo"); run("string treatment", g, est=RegimeContrast({"arm1": "drug", "arm0": "placebo"}, reference="arm0", horizons=(4,)))
g = base.copy(); g["event"] = g["event"].astype("Int64"); run("Int64 event", g)
g = base.copy(); g["time"] = g["time"].astype("float32"); run("float32 time", g)
g = base.copy(); g["time"] = g["time"].astype(int); run("int time", g)
g = base.copy(); g["W1"] = g["W1"].astype("category"); run("categorical covariate", g)
g = base.copy(); g["W1"] = np.where(g["W1"] > 0, "hi", "lo"); run("string covariate", g)
g = base.rename(columns={"W1": "w.1", "A": "a b", "time": "t.ime"}); run("dotted names", g, {"baseline": ("w.1", "W2"), "treatment": "a b", "time": "t.ime"})
# missing / bad values
g = base.copy(); g.loc[3, "time"] = np.nan; run("NaN time", g)
g = base.copy(); g.loc[3, "time"] = np.inf; run("inf time", g)
g = base.copy(); g.loc[3, "time"] = 0.0; run("zero time", g)
g = base.copy(); g.loc[3, "time"] = -1.0; run("negative time", g)
g = base.copy(); g.loc[3, "event"] = np.nan; run("NaN event", g)
g = base.copy(); g.loc[3, "event"] = -1; run("negative event code", g)
g = base.copy(); g["event"] = g["event"].astype(float); g.loc[3, "event"] = 1.5; run("fractional event code", g)
g = base.copy(); g.loc[3, "W1"] = np.nan; run("NaN covariate", g)
g = base.copy(); g["W1"] = g["W1"].astype(float); g.loc[3, "W1"] = np.inf; run("inf covariate", g)
g = base.copy(); g["A"] = g["A"].astype(float); g.loc[3, "A"] = np.nan; run("NaN treatment", g)
g = base.copy(); g["W1"] = g["W1"].astype("Float64"); g.loc[3, "W1"] = pd.NA; run("pd.NA covariate", g)
# censoring/event timing
g = base.copy(); i = g.index[(g.event == 0) & (g.time == 2)][0]; g.loc[i, "time"] = 2.5; run("censor between grid times", g)
g = base.copy(); i = g.index[(g.event == 1) & (g.time == 2)][0]; g.loc[i, "time"] = 1.5; run("event between grid times", g)
g = base.copy(); i = g.index[g.event == 1][0]; g.loc[i, "time"] = 9.0; run("event after last grid", g)
g = base.copy(); i = g.index[g.event == 0][0]; g.loc[i, "time"] = 9.0; run("censor after last grid", g)
g = base.copy(); i = g.index[g.event == 0][0]; g.loc[i, "time"] = 0.5; run("censor before first grid", g)
g = base.copy(); g.loc[(g.A == 1), "event"] = 0; run("no events in arm1", g, show="ate_regimen[arm1 vs arm0 @ t=4]")
g = base.copy(); g["event"] = 0; run("no events at all", g)
g = base.copy(); g.loc[g.event == 0, "time"] = 4.0; g.loc[g.event == 0, "event"] = 0; run("only admin censoring", g)
g = base.copy(); g["W2"] = 1.0; run("constant covariate", g)
g = base.copy(); g["W3"] = g["W1"]; run("duplicated covariate", g, {"baseline": ("W1", "W2", "W3")})
g = base.copy(); g["A"] = (np.random.default_rng(0).random(len(g)) < 0.01).astype(float); run("1% treated", g)
g = base.copy(); g["A"] = g["W1"]; run("perfect separation", g)
g = base.copy().iloc[:3]; run("n=3", g)
run("horizon not on grid", base, est=RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(2.5,)))
run("horizon beyond grid", base, est=RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(5,)))
run("grid unsorted", base, {"grid": (3, 1, 2, 4)})
run("grid duplicated", base, {"grid": (1, 2, 2, 3, 4)})
run("grid with zero", base, {"grid": (0, 1, 2, 3, 4)})
run("grid None", base, {"grid": None})
g = base.copy(); g["time"] = g["time"] * 1.5; run("grid None non-integer times", g, {"grid": None})
run("regimen level absent", base, est=RegimeContrast({"arm1": 2, "arm0": 0}, reference="arm0", horizons=(4,)))
run("causes mapping missing code", base, {"causes": {2: "x"}})
run("eliminate without competing", base, {"eliminate": ["1"]})
run("empty baseline", base, {"baseline": ()})
run("treatment in baseline", base, {"baseline": ("W1", "A")})
run("time in baseline", base, {"baseline": ("W1", "time")})
