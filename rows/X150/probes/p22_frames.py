"""C3: polars, pyarrow.Table and Arrow-backed pandas inputs give the pandas answer; clusters of
size one and one giant cluster; zero, negative and extreme weights."""
import warnings, numpy as np, pandas as pd, polars as pl, pyarrow as pa
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from cleverly.exceptions import CleverlyError
from _law import *
LR=lambda: LogisticRegression(max_iter=1000)
df=draw(1200,81)
def fit(d,**dk):
    return CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV,**dk)).identify(ATE(reference=0)).estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=1)
base=fit(df).to_frame()[["psi","std_err","ci_lower","ci_upper"]].to_numpy()
for name,d in [("polars",pl.from_pandas(df)),("pyarrow.Table",pa.Table.from_pandas(df,preserve_index=False)),("arrow-backed pandas",df.convert_dtypes(dtype_backend="pyarrow"))]:
    try:
        v=fit(d).to_frame()[["psi","std_err","ci_lower","ci_upper"]].to_numpy(); print(name,"maxdiff",np.abs(v-base).max())
    except Exception as e: print(name,type(e).__name__,str(e)[:200])
def case(name,d,**dk):
    try:
        f=fit(d,**dk).to_frame(); print(f"FIT    {name}: "+"; ".join(f"{e}={p:.4g}[{l:.3g},{u:.3g}] {s}" for e,p,l,u,s in f[["estimand","psi","ci_lower","ci_upper","support"]].values))
    except CleverlyError as e: print(f"REFUSE {name}: {type(e).__name__}: {str(e)[:200]}")
    except Exception as e: print(f"CRASH  {name}: {type(e).__name__}: {str(e)[:200]}")
d=df.copy(); d["cl"]=np.arange(len(d)); case("clusters all size one",d,cluster="cl")
d=df.copy(); d["cl"]=0; d.loc[d.index[:100],"cl"]=np.arange(1,101); case("one giant cluster + 100 singletons",d,cluster="cl")
d=df.copy(); d["wt"]=1.0; d.loc[d.index[:10],"wt"]=0.0; case("ten zero weights",d,weights="wt")
d=df.copy(); d["wt"]=1.0; d.loc[d.index[:1],"wt"]=-1.0; case("negative weight",d,weights="wt")
d=df.copy(); d["wt"]=1.0; d.loc[d.index[:1],"wt"]=1e6; case("one extreme weight 1e6",d,weights="wt")
d=df.copy(); d["wt"]=1.0; d.loc[d.index[:1],"wt"]=np.nan; case("NaN weight",d,weights="wt")
d=df.copy(); d["wt"]=0.0; case("all-zero weights",d,weights="wt")
