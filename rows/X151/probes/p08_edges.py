"""C3/C4 edge cases on the X151 surface: each input should fit or refuse with a named CleverlyError
that names the column. Prints the outcome class and the first line of each error."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.linalg import hadamard
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly import ATE, CausalStudy, PointTreatment, CaseControl, ReplicateDesign
from cleverly.datasets import make_binary_outcome
import cleverly
LR = lambda: LogisticRegression(max_iter=1000)
base, _ = make_binary_outcome(n=800, seed=2)
def run(name, frame, est_kw=None, **design):
    try:
        st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), **design))
        r = st.estimate(ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=False, random_state=0, **(est_kw or {}))
        e = r["ate"]; out = f"fits psi {e.psi:.4f} se {e.std_error:.4f} {e.support.label}"
    except cleverly.CleverlyError as ex:
        out = f"{type(ex).__name__}: {str(ex).splitlines()[0][:170]}"
    except Exception as ex:
        out = f"RAW {type(ex).__name__}: {str(ex).splitlines()[0][:170]}"
    print(f"{name:45s} {out}")
f = base.copy()
for label, vals in (("weights NaN", np.where(np.arange(800) == 3, np.nan, 1.0)), ("weights negative", np.where(np.arange(800) == 3, -1.0, 1.0)),
                    ("weights inf", np.where(np.arange(800) == 3, np.inf, 1.0)), ("weights all zero", np.zeros(800)),
                    ("weights pd.NA Float64", pd.array(np.where(np.arange(800) == 3, np.nan, 1.0), dtype="Float64")),
                    ("weights int", np.ones(800, int)), ("weights bool", np.ones(800, bool)), ("weights 1e-300", np.full(800, 1e-300)),
                    ("weights 1e300", np.full(800, 1e300)), ("weights string", np.array(["1"] * 800))):
    g = f.copy(); g["w"] = vals; run(label, g, weights="w")
for label, vals in (("cluster strings", np.array([f"c{i%50}" for i in range(800)])), ("cluster categorical", pd.Categorical([f"c{i%50}" for i in range(800)])),
                    ("cluster one cluster", np.zeros(800, int)), ("cluster all singletons", np.arange(800)), ("cluster float ids", (np.arange(800) % 50) + 0.5),
                    ("cluster bool", np.arange(800) % 2 == 0), ("cluster dotted name", np.arange(800) % 50)):
    g = f.copy(); col = "cl.id" if "dotted" in label else "cl"; g[col] = vals; run(label, g, cluster=col)
# two-phase
rng = np.random.default_rng(2)
def tp(mod=None, **kw):
    g = f.copy(); g["pi"] = np.where(g.Y == 1, 0.8, 0.3); g["C"] = (rng.random(800) < g.pi).astype(float)
    if mod: mod(g)
    g.loc[g.C == 0, "W3"] = np.nan
    d = dict(phase_two="C", phase_one=("W1", "W2", "Y", "A"), sampling_probability="pi"); d.update(kw)
    return g, d
for label, mod, kw in (("2ph all C=1", lambda g: g.__setitem__("C", 1.0), {}), ("2ph C has 2", lambda g: g.loc.__setitem__((g.index[:3], "C"), 2.0), {}),
                       ("2ph pi = 0 on a phase-two row", lambda g: g.loc.__setitem__((g.index[g.C == 1][:1], "pi"), 0.0), {}),
                       ("2ph pi > 1", lambda g: g.loc.__setitem__((g.index[:1], "pi"), 1.5), {}), ("2ph pi NaN", lambda g: g.loc.__setitem__((g.index[:1], "pi"), np.nan), {}),
                       ("2ph phase-one col missing on a row", lambda g: g.loc.__setitem__((g.index[:1], "W1"), np.nan), {}),
                       ("2ph C boolean", lambda g: g.__setitem__("C", g.C.astype(bool)), {}),
                       ("2ph no phase two rows", lambda g: g.__setitem__("C", 0.0), {}),
                       ("2ph phase_one without sampling prob, no learner", None, {"sampling_probability": None})):
    g, d = tp(mod, **kw); d = {k: v for k, v in d.items() if v is not None}
    run(label, g, est_kw=dict(sampling_learner=LR(), phase_one_learner=LinearRegression()), **d)
# case-control
cc = f.copy()
for label, kw, g in (("cc prevalence 0", dict(prevalence=0.0), cc), ("cc prevalence 1", dict(prevalence=1.0), cc), ("cc prevalence NaN", dict(prevalence=float("nan")), cc),
                     ("cc prevalence 0.5 all cases", dict(prevalence=0.5), cc.assign(Y=1.0)), ("cc bool outcome", dict(prevalence=0.3), cc.assign(Y=cc.Y.astype(bool))),
                     ("cc string outcome", dict(prevalence=0.3), cc.assign(Y=cc.Y.map({0.0: "no", 1.0: "yes"}))), ("cc prevalence_se negative", dict(prevalence=0.3, prevalence_se=-0.1), cc),
                     ("cc one control", dict(prevalence=0.3), pd.concat([cc[cc.Y == 1], cc[cc.Y == 0].iloc[:1]]))):
    try:
        spec = CaseControl(**kw)
    except Exception as ex:
        print(f"{label:45s} {'RAW ' if not isinstance(ex, cleverly.CleverlyError) else ''}{type(ex).__name__} at CaseControl(): {str(ex).splitlines()[0][:150]}"); continue
    run(label, g, case_control=spec)
# replicates
psu = np.arange(800) % 32
h = hadamard(32)[:, 1:17][:, psu // 2].T > 0
def rep(kind):
    g = f.copy(); g["w"] = 1.0; g["psu"] = psu; g["st"] = psu // 2; cols = []
    for r in range(32):
        g[f"r{r}"] = np.where((psu % 2 == 0) == h[:, r], 2.0, 0.0); cols.append(f"r{r}")
    if kind == "zero col": g["r0"] = 0.0
    if kind == "neg": g.loc[0, "r1"] = -1.0
    if kind == "nan": g.loc[0, "r1"] = np.nan
    if kind == "jk1 declared for brr": return g, ReplicateDesign(columns=tuple(cols), type="JK1")
    if kind == "fay no rho": return g, ReplicateDesign(columns=tuple(cols), type="Fay", strata="st")
    return g, ReplicateDesign(columns=tuple(cols), type="BRR", strata="st")
for k in ("ok", "zero col", "neg", "nan", "jk1 declared for brr", "fay no rho"):
    try:
        g, spec = rep(k)
    except Exception as ex:
        print(f"rep {k:41s} {type(ex).__name__} at ReplicateDesign(): {str(ex)[:150]}"); continue
    run(f"rep {k}", g, weights="w", cluster="psu", replicates=spec, est_kw=dict(outcome_by_arm=True))
