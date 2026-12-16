"""Coverage gaps from the findings review: direct-engine agreement, frame mutation on every route and backend,
asymptotic invariances, ratio symmetry, bounded outcomes, zero-weight row, extra C3 inputs."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, polars as pl, pyarrow as pa
from sklearn.linear_model import LogisticRegression, LinearRegression
import cleverly as cv
from cleverly import ATE, CausalStudy, PointTreatment, RiskRatio, OddsRatio
from cleverly.estimators import TMLE
from _common import law, fit, run, LEARN
df = law()
ADJ = ("W1","W2","W3","W4")
base = fit(df).to_frame()["psi"].tolist()
# 1 direct engine vs study API
run("direct TMLE engine == study API", lambda: TMLE(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000), random_state=3).fit(df, outcome="Y", treatment="A", covariates=list(ADJ)).single()["ate"].psi, base)
# 2 frame mutation on every backend and route
def snapshot(f):
    if isinstance(f, pa.Table): return f.to_pandas()
    if isinstance(f, pl.DataFrame): return f.clone()
    return f.copy(deep=True)
def same(a, b):
    if isinstance(a, pa.Table): return a.to_pandas().equals(b)
    if isinstance(a, pl.DataFrame): return a.equals(b)
    return a.equals(b) and list(a.dtypes) == list(b.dtypes) and a.index.equals(b.index)
frames = {"pandas": df.copy(), "pandas nullable": df.convert_dtypes(), "arrow-backed pandas": df.convert_dtypes(dtype_backend="pyarrow"), "polars": pl.from_pandas(df), "pyarrow.Table": pa.Table.from_pandas(df)}
for name, f in frames.items():
    snap = snapshot(f)
    s = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
    e = s.identify(ATE()); e.available_methods(); e.planned_fits(**LEARN, random_state=3)
    r = e.estimate(**LEARN, random_state=3)
    r.assess(); r.sensitivity.benchmark(covariates=["W1"]); r.diagnostics.support()
    try: r.diagnostics.refute(random_state=0)
    except Exception as ex: print("   refute:", type(ex).__name__, str(ex)[:100])
    print(f"mutation {name}: unchanged={same(f, snap)}")
# 4 asymptotic invariances (in sample, deterministic learners): outcome shift/scale on a continuous outcome, added noise column, duplicated column
cont = law(); rng = np.random.default_rng(9); cont["Yc"] = cont.W1 + 0.5 * cont.A + rng.normal(size=len(cont))
L2 = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=3)
d0 = CausalStudy(cont, design=PointTreatment(outcome="Yc", treatment="A", adjustment=ADJ)).estimate(ATE(), **L2).to_frame()["psi"].iloc[0]
d1 = CausalStudy(cont.assign(Yc=cont.Yc * 3 + 10), design=PointTreatment(outcome="Yc", treatment="A", adjustment=ADJ)).estimate(ATE(), **L2).to_frame()["psi"].iloc[0]
print("outcome scale x3 shift +10: psi ratio", d1 / d0, "(expect 3)")
d2 = CausalStudy(cont.assign(N=rng.normal(size=len(cont))), design=PointTreatment(outcome="Yc", treatment="A", adjustment=ADJ + ("N",))).estimate(ATE(), **L2).to_frame()["psi"].iloc[0]
print("added noise covariate: psi", d2, "vs", d0)
# 5 ratio symmetry
rr0 = fit(df, estimand=RiskRatio(reference=0)).to_frame(); rr1 = fit(df, estimand=RiskRatio(reference=1)).to_frame()
print("RR(ref 0) * RR(ref 1) =", rr0["psi"].iloc[0] * rr1["psi"].iloc[0], "CI invert:", np.allclose([rr0.ci_lower.iloc[0], rr0.ci_upper.iloc[0]], [1/rr1.ci_upper.iloc[0], 1/rr1.ci_lower.iloc[0]]))
or0 = fit(df, estimand=OddsRatio(reference=0)).to_frame(); or1 = fit(df, estimand=OddsRatio(reference=1)).to_frame()
print("OR(ref 0) * OR(ref 1) =", or0["psi"].iloc[0] * or1["psi"].iloc[0])
# 6 bounded outcome: fractional in [0,1] with q_bounds, values at the bounds
fr = df.copy(); fr["Yf"] = np.clip(0.3 + 0.2 * fr.A + 0.1 * fr.W1 + rng.normal(scale=0.2, size=len(fr)), 0, 1)
run("fractional outcome with mass at 0 and 1, q_bounds=(0,1), cross-fit", lambda: CausalStudy(fr, design=PointTreatment(outcome="Yf", treatment="A", adjustment=ADJ)).estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), q_bounds=(0.0, 1.0), random_state=3).to_frame()[["psi","ci_lower","ci_upper","support"]].values.tolist())
run("outcome outside q_bounds", lambda: CausalStudy(fr.assign(Yf=fr.Yf + 0.5), design=PointTreatment(outcome="Yf", treatment="A", adjustment=ADJ)).estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), q_bounds=(0.0, 1.0), random_state=3))
# 7 zero-weight row == dropped row (in sample)
w = df.assign(wt=1.0); w.loc[7, "wt"] = 0.0
L3 = dict(LEARN, cross_fit=False, random_state=3)
a = CausalStudy(w, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ, weights="wt")).estimate(ATE(), **L3).to_frame()[["psi","std_err"]].values.ravel()
b = CausalStudy(df.drop(index=7), design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ)).estimate(ATE(), **L3).to_frame()[["psi","std_err"]].values.ravel()
print("zero-weight row vs dropped row: psi, se", a, b, "max diff", np.abs(a - b).max())
# 11 extra C3 inputs
run("0-row frame", lambda: CausalStudy(df.iloc[:0], design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ)))
run("polars LazyFrame", lambda: fit(pl.from_pandas(df).lazy()).to_frame()["psi"].to_list(), base)
mi = df.copy(); mi.columns = pd.MultiIndex.from_tuples([("w", c) for c in mi.columns])
run("pandas MultiIndex columns", lambda: CausalStudy(mi, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ)))
run("outcome 'yes'/'no' strings", lambda: fit(df.assign(Y=np.where(df.Y == 1, "yes", "no"))))
ct = df.copy(); ct["A"] = pd.Categorical(np.where(df.A == 1, "t", "c"), categories=["c", "t", "unused"])
run("categorical treatment with an unused category", lambda: fit(ct, estimand=ATE(reference="c")).to_frame()[["estimand","psi"]].values.tolist(), None)
run("unused extra columns holding NaN and objects", lambda: fit(df.assign(junk=np.nan, obj=[{"a": 1}] * len(df))).to_frame()["psi"].tolist(), base)
run("user column named like the reserved randomized intercept, randomized=True", lambda: CausalStudy(df.assign(__cleverly_randomized_intercept__=1.0), design=PointTreatment(outcome="Y", treatment="A", randomized=True)))
cw = df.assign(wt=np.random.default_rng(2).uniform(0.5, 2, len(df)), c=np.arange(len(df)) % 60)
run("weights with a cluster", lambda: fit(cw, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ, weights="wt", cluster="c")).to_frame()[["psi","std_err","support"]].values.tolist())
s = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
first = s.estimate(ATE(), **LEARN, random_state=3).to_frame()["psi"].tolist()
for est in [cv.ATT(), RiskRatio(), cv.CounterfactualMean(), cv.ATC()]:
    s.estimate(est, **LEARN, random_state=3)
run("one study reused across estimands: ATE again", lambda: s.estimate(ATE(), **LEARN, random_state=3).to_frame()["psi"].tolist(), first)
run("bare-string treatment_adjustment", lambda: CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ, treatment_adjustment="W1")).data.treatment_covariate_names)
# matplotlib state
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
rc = dict(matplotlib.rcParams); n0 = len(plt.get_fignums())
r = fit(df); r.assess(); r.summary()
print("rcParams unchanged:", rc == dict(matplotlib.rcParams), "open figures:", len(plt.get_fignums()) - n0)
