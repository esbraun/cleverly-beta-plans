"""X176 probe p12: C2 invariances and path agreement, C3 inputs, C4 planned_fits and warnings, C7
column names, for evalue / marginal_bounds / missingness / tipping_gamma.

Fits use fixed explicit folds keyed to unit ids where row order changes (split_plan from a fold
column is not public here, so row-order checks compare a fit on permuted rows with explicit
`random_state` and report the difference rather than demand equality), deterministic GLM learners.
"""
import io, pickle, tempfile, warnings, os
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly.sensitivity import evalue, marginal_sensitivity_bounds as mb, missingness_tilt as mt, tipping_gamma as tg


def show(name, fn):
    try:
        print(f"{name}: {fn()!r}"[:420])
    except Exception as exc:
        print(f"{name}: RAISES {type(exc).__module__}.{type(exc).__name__}: {str(exc)[:240]}")


ex = lambda x: 1 / (1 + np.exp(-x))
rng = np.random.default_rng(7)
n = 2000
w = rng.standard_normal((n, 3))
a = rng.binomial(1, ex(0.5 * w[:, 0]))
yb = rng.binomial(1, ex(-0.4 + 0.7 * a + 0.5 * w[:, 1])).astype(float)
yc = a + w[:, 0] + rng.standard_normal(n)
r = rng.binomial(1, ex(1.2 + 0.4 * w[:, 2]))
df = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "W3": w[:, 2], "A": a, "Yb": yb, "Yc": yc, "R": r,
                   "Ym": np.where(r == 1, yb, np.nan)})
adj = ("W1", "W2", "W3")


def fit(frame, outcome="Yb", treatment="A", covs=adj, cross_fit=False, **kw):
    binary = outcome != "Yc"
    extra = {}
    if not binary:
        extra["q_bounds"] = (float(frame[outcome].min()) - 1, float(frame[outcome].max()) + 1)
    if outcome == "Ym":
        extra["missingness_learner"] = LogisticRegression(C=1e6)
    design = cleverly.PointTreatment(outcome=outcome, treatment=treatment, adjustment=tuple(covs),
                                     missingness="R" if outcome == "Ym" else None)
    est = kw.pop("estimand", cleverly.ATE())
    return cleverly.CausalStudy(frame, design=design).estimate(
        est, outcome_learner=LogisticRegression(C=1e6) if binary else LinearRegression(),
        treatment_learner=LogisticRegression(C=1e6), cross_fit=cross_fit, random_state=0, **extra, **kw)


def ends(b):
    return [(round(x.lower, 10), round(x.upper, 10), round(x.lower_limit, 10), round(x.upper_limit, 10)) for x in b.rows]


G = (1.0, 1.5, 2.0)
base_b = fit(df)
base_c = fit(df, "Yc")
base_m = fit(df, "Ym")
ref = {"mb_b": ends(mb(base_b, G)), "ev_b": evalue(base_b).point, "mt": mt(base_m, gamma=(0, 1)).to_frame().psi.round(10).tolist(),
       "mb_c": ends(mb(base_c, (1.5,)))}
# invariances, in-sample fits (exact up to solver tolerance)
perm = rng.permutation(n)
dfp = df.iloc[perm]
cases = {
    "row order": dfp,
    "non-default index": df.set_index(pd.Index(np.arange(n) * 3 + 11)),
    "float32 covariates": df.astype({c: "float32" for c in adj}),
}
for name, frame in cases.items():
    print(name, "| marginal binary max abs diff:",
          float(np.max(np.abs(np.array(ends(mb(fit(frame), G))) - np.array(ref["mb_b"])))),
          "| evalue diff:", abs(evalue(fit(frame)).point - ref["ev_b"]),
          "| tilt diff:", float(np.max(np.abs(np.array(mt(fit(frame, "Ym"), gamma=(0, 1)).to_frame().psi) - np.array(ref["mt"])))))
dotted = df.rename(columns={"W1": "w.1", "W2": "w 2", "W3": 3})
show("dotted / int column names (marginal, evalue, tilt)", lambda: (ends(mb(fit(dotted, covs=("w.1", "w 2", 3)), G)) == ref["mb_b"],
     evalue(fit(dotted, covs=("w.1", "w 2", 3))).point == ref["ev_b"]))
show("boolean treatment", lambda: ends(mb(fit(df.assign(A=df.A.astype(bool))), G)) == ref["mb_b"])
show("column order", lambda: ends(mb(fit(df[df.columns[::-1]]), G)) == ref["mb_b"])
# ATE(a,b) vs ATE(b,a): swapped and negated ends
flip = fit(df.assign(B=1 - df.A), treatment="B")
fb = ends(mb(flip, G))
print("arm swap: ends negate and swap:", all(abs(x[0] + y[1]) < 1e-6 and abs(x[1] + y[0]) < 1e-6 for x, y in zip(ref["mb_b"], fb)))
rr1 = mb(fit(df, estimand=cleverly.RiskRatio()), G, estimand="rr")
rr2 = mb(fit(df.assign(B=1 - df.A), treatment="B", estimand=cleverly.RiskRatio()), G, estimand="rr")
print("ratio inversion:", [(round(x.lower * y.upper, 6), round(x.upper * y.lower, 6)) for x, y in zip(rr1.rows, rr2.rows)])
# outcome affine (continuous)
sc = fit(df.assign(Yc=3 * df.Yc + 10), "Yc")
print("outcome 3Y+10 scales ends by 3:", [round((x[0]) / y[0], 6) for x, y in zip(ends(mb(sc, (1.5,))), ref["mb_c"])],
      "(lower ends; expect (3 L + 0) / L since ATE scales by 3)")
# path agreement
d = mb(base_b, G)
print("to_frame matches rows:", d.to_frame().lower.round(10).tolist() == [x[0] for x in ref["mb_b"]])
show("summary str", lambda: len(str(d.summary())) > 0)
show("evalue summary/to_dict", lambda: (len(str(evalue(base_b).summary())) > 0, evalue(base_b).to_dict()["evalue_point"] == ref["ev_b"]))
with tempfile.TemporaryDirectory() as t:
    p = os.path.join(t, "fit.clv")
    show("save/load then marginal", lambda: (base_b.save(p), ends(mb(cleverly.load(p), G)) == ref["mb_b"])[1])
    show("save/load then tilt", lambda: (base_m.save(p), mt(cleverly.load(p), gamma=(0, 1)).to_frame().psi.round(10).tolist() == ref["mt"])[1])
show("pickle marginal bounds object", lambda: ends(pickle.loads(pickle.dumps(d))) == ref["mb_b"])
show("keep_learners=False same bounds", lambda: ends(mb(fit(df, keep_learners=False), G)) == ref["mb_b"])
show("keep_learners=True same bounds", lambda: ends(mb(fit(df, keep_learners=True), G)) == ref["mb_b"])
show("max_memory_bytes small same bounds", lambda: ends(mb(fit(df, max_memory_bytes=2_000_000), G)) == ref["mb_b"])
# C3 inputs
show("1% treated", lambda: ends(mb(fit(df.assign(A=(rng.random(n) < 0.01).astype(int))), G))[1])
near = df.assign(A=rng.binomial(1, ex(6 * df.W1)))
show("near positivity violation, binary", lambda: ends(mb(fit(near), G))[1])
show("near positivity violation, tilt", lambda: mt(fit(near, "Ym"), gamma=(1,)).to_frame().psi.tolist())
show("constant outcome", lambda: ends(mb(fit(df.assign(Yc=1.0), "Yc"), (1.5,))))
show("all-zero binary outcome", lambda: ends(mb(fit(df.assign(Yb=0.0)), G)))
small = df.iloc[:8]
show("n=8 cross-fitted continuous marginal", lambda: ends(mb(fit(small, "Yc", cross_fit=True, n_folds=5), (1.5,))))
show("weights incl zero and extreme", lambda: ends(mb(cleverly.CausalStudy(df.assign(wt=np.r_[0.0, 1e4, np.ones(n - 2)]),
     design=cleverly.PointTreatment(outcome="Yb", treatment="A", adjustment=adj, weights="wt")).estimate(
     cleverly.ATE(), outcome_learner=LogisticRegression(C=1e6), treatment_learner=LogisticRegression(C=1e6), cross_fit=False, random_state=0), G))[1])
cl = df.assign(cl=np.r_[np.zeros(n // 2, int), np.arange(1, n - n // 2 + 1)])
show("one giant cluster + singletons", lambda: ends(mb(cleverly.CausalStudy(cl, design=cleverly.PointTreatment(outcome="Yb", treatment="A", adjustment=adj, cluster="cl")).estimate(
     cleverly.ATE(), outcome_learner=LogisticRegression(C=1e6), treatment_learner=LogisticRegression(C=1e6), cross_fit=False, random_state=0), G))[1])
wide = pd.concat([df.iloc[:150].reset_index(drop=True), pd.DataFrame(rng.standard_normal((150, 200)), columns=[f"Z{j}" for j in range(200)])], axis=1)
show("p > n continuous marginal (default LP)", lambda: ends(mb(fit(wide, "Yc", covs=adj + tuple(f"Z{j}" for j in range(200))), (1.5,))))
try:
    import polars as pl
    show("polars frame marginal", lambda: ends(mb(fit(pl.from_pandas(df)), G)) == ref["mb_b"])
except ImportError:
    print("polars not installed")
show("arrow-backed pandas", lambda: ends(mb(fit(df.convert_dtypes(dtype_backend="pyarrow").astype({"Ym": "float64[pyarrow]"})), G)) == ref["mb_b"])
# C4 warnings counted on a default call
with warnings.catch_warnings(record=True) as rec:
    warnings.simplefilter("always")
    mb(base_c, (1.5,)); mt(base_m); tg(base_m); evalue(base_b)
print("warnings on default calls:", len(rec), sorted({str(w.category.__name__) + ": " + str(w.message)[:80] for w in rec})[:6])
# C7 error text names the user's column and figures left open
show("error names user column (unknown estimand)", lambda: mb(base_b, G, estimand="zzz"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
before = len(plt.get_fignums()); fig = evalue(base_b).plot(); print("evalue.plot leaves figures open:", len(plt.get_fignums()) - before)
plt.close("all")
