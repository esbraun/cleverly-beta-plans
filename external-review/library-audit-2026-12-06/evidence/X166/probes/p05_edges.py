"""X166 p05: C3 input edge cases on the three baselines (n = 600 unless noted)."""
import sys, os, warnings
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from _common import COLS, frame, fit, attempt

base, _ = frame(600, 0)
rng = np.random.default_rng(0)

def case(label, data, cols=None, est_kw=None, **fk):
    for kind in ("gcomp", "ipw", "gformula"):
        ek = dict(est_kw or {})
        if kind == "gformula" and cols and cols.get("time_varying") != COLS["time_varying"]:
            pass
        r, w = attempt(f"{label} [{kind}]", lambda: fit(kind, data, cols=cols, est_kw=ek, **fk))
        if not isinstance(r, Exception):
            f = r.to_frame()
            psi = f["psi"].to_numpy(dtype=float)
            print(f"  {label} [{kind}]: fitted psi={np.round(psi, 4)} finite={np.isfinite(psi).all()} warns={sorted(set(w))}")

d = base.copy(); d.loc[d.index[:5], "W1"] = np.nan; case("NaN in baseline W1", d)
d = base.copy(); d.loc[d.index[:5], "W1"] = np.inf; case("inf in baseline W1", d)
d = base.copy(); d.loc[d.index[:5], "L2"] = np.nan; case("NaN in time-varying L2 (uncensored rows?)", d)
d = base.copy(); d["W1"] = pd.array(d["W1"].astype(float)); d.loc[d.index[:3], "W1"] = pd.NA
d["W1"] = d["W1"].astype("Float64"); case("pd.NA in W1 (Float64)", d)
d = base.copy(); d.loc[d.index[:5], "A1"] = np.nan; case("NaN in treatment A1", d)
d = base.copy(); d.loc[d.index[:5], "Y"] = np.nan; case("NaN in outcome Y (uncensored)", d)
d = base.copy(); d["W1"] = 1.0; case("constant baseline W1", d)
d = base.copy(); d["W3"] = d["W1"]; case("duplicated covariate", d, cols=dict(COLS, baseline=["W1", "W2", "W3"]))
d = base.copy(); d["Y"] = 0; case("all-zero outcome", d)
d = base.copy(); d["A1"] = d["A1"].map({0: "no", 1: "yes"}); d["A2"] = d["A2"].map({0: "no", 1: "yes"})
for kind in ("gcomp",):
    pass
print("-- string treatment labels with regimens {'always':'yes','never':'no'}")
from cleverly.longitudinal import SequentialGComputation, SequentialIPW, ParametricGFormula
for name, est in [("gcomp", SequentialGComputation({"always": "yes", "never": "no"}, reference="never")),
                  ("ipw", SequentialIPW({"always": "yes", "never": "no"}, reference="never")),
                  ("gformula", ParametricGFormula({"always": "yes", "never": "no"}, reference="never", covariate_types={"L2": "normal"}, random_state=0))]:
    r, _ = attempt(name, lambda: est.fit(d, **COLS))
    if not isinstance(r, Exception):
        print(f"  {name}: psi={np.round(r.to_frame()['psi'].to_numpy(dtype=float), 4)}")
d = base.copy(); d["A1"] = d["A1"].astype(bool); d["A2"] = d["A2"].astype(bool); case("boolean treatment, int regimens", d)
d = base.copy(); d["W2"] = rng.choice(["a", "b", "c"], len(d)); case("string baseline category", d)
d = base.copy(); d["W2"] = pd.Categorical(rng.choice(["a", "b", "c"], len(d))); case("pandas categorical baseline", d)
d = base.copy(); d["W2"] = rng.integers(0, 1000, len(d)).astype(str); case("1000-level string baseline", d)
d = base.copy(); d["wt"] = rng.uniform(0.5, 2, len(d)); d.loc[d.index[:10], "wt"] = 0.0; case("weights with zeros", d, weights="wt")
d = base.copy(); d["wt"] = 1.0; d.loc[d.index[0], "wt"] = -1.0; case("negative weight", d, weights="wt")
d = base.copy(); d["wt"] = 1.0; d.loc[d.index[0], "wt"] = 1e6; case("extreme weight", d, weights="wt")
d = base.copy(); d["cl"] = np.arange(len(d)); case("clusters of size one", d, id="cl")
d = base.copy(); d["cl"] = 0; case("a single giant cluster", d, id="cl")
small, _ = frame(30, 1); case("n = 30", small)
d = base.copy(); d["A1"] = 1; case("A1 constant (no never-follower at node 1)", d)
d = base.copy(); d["C1"] = 0; d["C2"] = 0; case("no censoring", d)
wide = pd.concat([base, pd.DataFrame(rng.normal(size=(len(base), 700)), columns=[f"X{j}" for j in range(700)], index=base.index)], axis=1)
case("p > n (700 baseline columns, n = 600)", wide, cols=dict(COLS, baseline=["W1", "W2"] + [f"X{j}" for j in range(700)]))
