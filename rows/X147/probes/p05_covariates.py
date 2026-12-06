"""C3: covariate types and pathological designs on the study API."""
import numpy as np, pandas as pd, polars as pl
from _common import law, fit, run
from cleverly import ATE, PointTreatment, CausalStudy
from sklearn.linear_model import LogisticRegression

df = law()
rng = np.random.default_rng(5)
def adj(*extra): return PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4") + extra)
lv = np.array(["a", "b", "c"])[rng.integers(0, 3, len(df))]
d = df.assign(C=lv)
r_obj = run("object string covariate", lambda: fit(d, design=adj("C")).to_frame()["psi"].tolist())
run("pandas category covariate", lambda: fit(d.assign(C=pd.Categorical(lv)), design=adj("C")).to_frame()["psi"].tolist())
run("pandas category with unused level", lambda: fit(d.assign(C=pd.Categorical(lv, categories=["a","b","c","z"])), design=adj("C")).to_frame()["psi"].tolist())
run("arrow string covariate", lambda: fit(d.assign(C=pd.array(lv, dtype="string[pyarrow]")), design=adj("C")).to_frame()["psi"].tolist())
run("polars Utf8 covariate", lambda: fit(pl.from_pandas(d), design=adj("C")).to_frame()["psi"].to_list())
run("polars Categorical covariate", lambda: fit(pl.from_pandas(d).with_columns(pl.col("C").cast(pl.Categorical)), design=adj("C")).to_frame()["psi"].to_list())
run("polars Enum covariate", lambda: fit(pl.from_pandas(d).with_columns(pl.col("C").cast(pl.Enum(["c","b","a"]))), design=adj("C")).to_frame()["psi"].to_list())
run("bool covariate", lambda: fit(df.assign(B=df.W1 > 0), design=adj("B")).to_frame()["psi"].tolist())
run("nullable boolean covariate", lambda: fit(df.assign(B=pd.array(df.W1 > 0, dtype="boolean")), design=adj("B")).to_frame()["psi"].tolist())
run("Int64 covariate", lambda: fit(df.assign(B=pd.array((df.W1 > 0).astype(int), dtype="Int64")), design=adj("B")).to_frame()["psi"].tolist())
run("datetime covariate", lambda: fit(df.assign(T=pd.Timestamp("2020-01-01") + pd.to_timedelta(np.arange(len(df)), "D")), design=adj("T")))
run("timedelta covariate", lambda: fit(df.assign(T=pd.to_timedelta(np.arange(len(df)), "D")), design=adj("T")))
run("mixed int/str object covariate", lambda: fit(df.assign(M=np.where(df.W1 > 0, 1, "x").astype(object)), design=adj("M")))
run("complex covariate", lambda: fit(df.assign(Z=df.W1 + 1j), design=adj("Z")))
# category seen in a single row
lv2 = lv.copy().astype(object); lv2[7] = "rare"
run("category in one row (cross-fit)", lambda: fit(d.assign(C=lv2), design=adj("C")).to_frame()["psi"].tolist())
# 1000-level
big = rng.integers(0, 1000, len(df)).astype(str)
run("1000-level categorical, n=600", lambda: (lambda r: (r.to_frame()["psi"].tolist(), r.data.covariates.shape if hasattr(r, 'data') else None))(fit(df.assign(K=big), design=adj("K"))))
# constant / duplicate / collinear
run("constant covariate", lambda: fit(df.assign(K=1.0), design=adj("K")).to_frame()["psi"].tolist())
run("duplicated covariate", lambda: fit(df.assign(K=df.W1), design=adj("K")).to_frame()["psi"].tolist())
run("collinear covariate", lambda: fit(df.assign(K=df.W1 + 2*df.W2), design=adj("K")).to_frame()["psi"].tolist())
run("all-constant adjustment", lambda: fit(df.assign(K=1.0, L=2.0), design=PointTreatment(outcome="Y", treatment="A", adjustment=("K","L"))).to_frame()["psi"].tolist())
# size / balance
small = df.iloc[:8]
run("n=8 cross-fit (10 folds)", lambda: fit(small).to_frame()["psi"].tolist())
run("n=8 in sample", lambda: fit(small, cross_fit=False).to_frame()["psi"].tolist())
one = df.copy(); one["A"] = 0.0; one.loc[:5, "A"] = 1.0
run("6 treated of 600", lambda: fit(one).to_frame()["psi"].tolist())
one2 = df.copy(); one2["A"] = 0.0; one2.loc[:1, "A"] = 1.0
run("2 treated of 600", lambda: fit(one2).to_frame()["psi"].tolist())
one3 = df.copy(); one3["A"] = 0.0
run("no treated", lambda: fit(one3).to_frame()["psi"].tolist())
sep = df.copy(); sep["A"] = (sep.W1 > 0).astype(float)
run("perfect separation in g", lambda: fit(sep).to_frame()[["psi","ci_lower","ci_upper","support"]].values.tolist())
run("perfect separation, summary notes", lambda: str(fit(sep).summary()).split("Notes:")[-1][:600])
cy = df.copy(); cy["Y"] = 0.0
run("all-zero outcome", lambda: fit(cy).to_frame()[["psi","se","ci_lower","ci_upper"]].values.tolist())
cy2 = df.copy(); cy2["Y"] = 5.0
run("constant 5 outcome, in sample", lambda: fit(cy2, cross_fit=False, outcome_learner=__import__('sklearn.linear_model', fromlist=['x']).LinearRegression()).to_frame()[["psi","se"]].values.tolist())
wide = law(n=60, p=100)
run("p=100 > n=60", lambda: fit(wide, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(f"W{j}" for j in range(1,101)))).to_frame()["psi"].tolist())
