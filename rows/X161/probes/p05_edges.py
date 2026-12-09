"""C3 edge cases on the learned-rule value (FE plug-in, stacked where noted)."""
import warnings
from base import *
from cleverly.interventions import LearnedRule
from sklearn.linear_model import LogisticRegression, LinearRegression
base_df, _ = synth(n=800, seed=4)
LR = lambda: LogisticRegression(max_iter=2000)
def m(fe=True, nf=5, q=None): return smethod(n_folds=nf, fold_evaluation=fe, q=q if q is not None else LR())
def go(label, df, adj=("W1","W2"), fe=True, nf=5, est=None, design=None, q=None, **kw):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            st = CausalStudy(df, design=design) if design is not None else sstudy(df, adj=adj, **kw)
            r = st.estimate(est or LearnedRuleValue(), method=m(fe, nf, q))
            k = list(r.keys())[0]; e = r[k]
            out = f"psi={e.psi:.4f} se={e.std_error:.4f} {e.support.label}"
        except Exception as ex:
            out = f"{type(ex).__name__}: {str(ex)[:230]}"
    wn = sorted({f"{type(x.message).__name__}" for x in w if not issubclass(type(x.message), (DeprecationWarning, FutureWarning))})
    print(f"{label:30s} {out}  warns={wn}")
d = base_df.copy()
go("n=4 < folds", d.iloc[:4])
go("n=12 FE 5 folds", d.iloc[:12])
dd = d.copy(); dd["A"] = 0.0; dd.loc[dd.index[:8], "A"] = 1.0
go("1% treated FE", dd); go("1% treated stacked", dd, fe=False)
dd = d.copy(); dd["W3"] = 1.0; go("constant covariate", dd, adj=("W1","W2","W3"))
dd = d.copy(); dd["W3"] = dd.W1; go("duplicated covariate", dd, adj=("W1","W2","W3"))
dd = d.copy(); dd.loc[3, "W1"] = np.nan; go("NaN covariate", dd)
dd = d.copy(); dd.loc[3, "W1"] = np.inf; go("inf covariate", dd)
dd = d.copy(); dd.loc[3, "A"] = np.nan; go("NaN treatment", dd)
dd = d.copy(); dd["A"] = np.where(d.A == 1, "treat", "control"); go("string treatment", dd)
dd = d.copy(); dd["A"] = d.A == 1; go("bool treatment", dd)
dd = d.copy(); dd["A"] = np.where(d.A == 1, "treat", "control"); go("string treat stacked", dd, fe=False)
dd = d.copy(); dd["c"] = pd.Categorical(np.where(d.W2 > 0, "hi", "lo")); go("categorical covariate", dd, adj=("W1","W2","c"))
dd = d.copy(); dd["c"] = pd.array(np.where(d.W2 > 0, 1, 0), dtype="Int64"); go("Int64 covariate", dd, adj=("W1","W2","c"))
dd = d.rename(columns={"W1": "w.1", "W2": "w 2"}); go("dotted names", dd, adj=("w.1","w 2"))
dd = d.copy(); dd["Y"] = 1.0; go("constant outcome", dd)
dd = d.copy(); dd["Y"] = 0.0; go("all-zero outcome", dd)
dd = d.copy(); dd["wt"] = 1.0; dd.loc[:5, "wt"] = 0.0; go("zero weights", dd, weights="wt")
dd = d.copy(); dd["wt"] = 1.0; dd.loc[3, "wt"] = -1.0; go("negative weight", dd, weights="wt")
dd = d.copy(); dd["cid"] = np.arange(len(dd)); go("clusters size 1", dd, cluster="cid")
dd = d.copy(); dd["cid"] = np.where(np.arange(len(dd)) < 400, 0, np.arange(len(dd))); go("one giant cluster", dd, cluster="cid")
dd = d.copy(); dd["Yc"] = d.Y + 0.1*d.W1; go("continuous Y no q_bounds", dd.drop(columns="Y").rename(columns={"Yc":"Y"}), q=LinearRegression())
for j in range(900): pass
dd = d.iloc[:300].copy(); X = np.random.default_rng(0).normal(size=(300, 400)); xcols = [f"X{j}" for j in range(400)]
dd = pd.concat([dd.reset_index(drop=True), pd.DataFrame(X, columns=xcols)], axis=1)
go("p>n (p=402,n=300)", dd, adj=("W1","W2",*xcols))
try:
    import polars as pl; go("polars frame", pl.from_pandas(d))
except ImportError: print("polars not installed")
try:
    import pyarrow as pa; go("pyarrow Table", pa.Table.from_pandas(d)); go("arrow-backed pandas", d.convert_dtypes(dtype_backend="pyarrow"))
except ImportError: print("pyarrow not installed")
dd = d.copy(); dd.index = dd.index * 7 + 3; go("non-default index", dd)
dd = d.copy(); dd["W1"] = dd.W1.astype("float32"); go("float32 covariate", dd)
dd = d.copy(); dd["A"] = d.A.astype(int); go("int treatment", dd)
