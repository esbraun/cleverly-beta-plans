# c1cap.py GROUP ENGINE N0 N1
import sys; sys.path[:0]=['.','/tmp/ev']; import warnings; warnings.simplefilter('ignore')
import os,pandas as pd; from cap import caps; from zlib_ import zstat; from tests.studies import cumulative_bound_rate as B
g,e,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
D=pd.read_parquet("/home/user/cleverly-tmle/tests/canonical/cumulative_bound_rate/property-replicates.parquet")
E=D[D.cell.str.startswith(g+f"__{e}__")&D.cell.str.endswith("__auto")]; G=B.GROUPS[g]; S=B.STREAMS[G.cell]; out=[]
for r in range(a,b):
    q=E[E.replicate==r].set_index("record_estimand"); clip=q.record_clip.max(); K={}; res=raw=None
    if clip>0:
        F=B.draw(G.cell,r,S); seed=B.fit_seed(S,G.cell,r); res=B.fit(e,F,"auto",G.n_folds,seed); K=caps(res)
        if any(x.bound_ratio<.95 for x in res.estimates.values()): raw=B.fit(e,F,"auto",G.n_folds,seed,bound=(1e-6,1.0))
    for k,x in q.iterrows():
        u=int(x.covered)
        if raw is not None: lo,hi=raw[k].plugin_interval; u=int(lo<=x.truth<=hi)
        c=K.get(k,dict(rms=0,max=0,mass=0)); out.append(dict(i=r,est=k,R=1. if res is None else res[k].bound_ratio,shown=x.record_shown,cov=int(x.covered),z=0. if res is None else zstat(res[k].influence_curve,res[k].omitted_curve)[1],open=u,clip=clip,cap=c['rms'],capmax=c['max'],mass=c['mass'],miss=k not in K))
os.makedirs('/tmp/ev/capadv',exist_ok=True); pd.DataFrame(out).to_parquet(f'/tmp/ev/capadv/auto-{g}_{e}_{a}_a.parquet')
