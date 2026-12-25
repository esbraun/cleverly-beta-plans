"""c1auto.py GROUP ENGINE I K N: the ratio on the declared draws I, I+K, .. < N of a default-bound cell of cumulative-bound-rate.

Only a draw that clips a row is refitted (the ratio is 1 on the others). Each refit must give the committed estimate.
A draw that is newly withheld is also fitted at 1e-6.
"""
import os,sys
for v in ("OMP","OPENBLAS","MKL"): os.environ[v+"_NUM_THREADS"]="1"
sys.path.insert(0,".")
import pandas as pd
from tests.studies import cumulative_bound_rate as B
g,e,I,K,N=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:])
D=pd.read_parquet("/home/user/cleverly-tmle/tests/canonical/cumulative_bound_rate/property-replicates.parquet")
E=D[D.cell.str.startswith(g+f"__{e}__")&D.cell.str.endswith("__auto")]; G=B.GROUPS[g]; S=B.STREAMS[G.cell]; out=[]
for r in range(I,N,K):
    q=E[E.replicate==r].set_index("record_estimand"); clip=q.record_clip.max(); res=raw=None
    if clip>0:
        F=B.draw(G.cell,r,S); seed=B.fit_seed(S,G.cell,r); res=B.fit(e,F,"auto",G.n_folds,seed)
        if any(res[k].bound_ratio<.95 and x.record_shown==1 for k,x in q.iterrows()): raw=B.fit(e,F,"auto",G.n_folds,seed,bound=(1e-6,1.0))
    for k,x in q.iterrows():
        if res is not None: assert abs(res[k].psi-x.estimate)<1e-8
        u=None
        if raw is not None: lo,hi=raw[k].plugin_interval; u=lo<=x.truth<=hi
        out.append((r,k,1. if res is None else res[k].bound_ratio,x.record_shown,x.covered,clip,u))
    if r%20==I%20: pd.DataFrame(out,columns="r k R shown cov clip open".split()).to_parquet(f"/tmp/census/c1auto/{g}_{e}_{I}.parquet")
pd.DataFrame(out,columns="r k R shown cov clip open".split()).to_parquet(f"/tmp/census/c1auto/{g}_{e}_{I}.parquet"); print("done")
