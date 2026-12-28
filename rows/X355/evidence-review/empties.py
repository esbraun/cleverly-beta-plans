"""The registered draws of sdr_policy_k5 in which some treatment path has no uncensored unit. argv: part of 4."""
import sys,numpy as np
from tests.studies.evidence import replication as R
from tests.studies.evidence.registry import registered
p=int(sys.argv[1])
class Done(BaseException): pass
def rep(keys,fit_one,*,cell_of,replicate_of,draw=None,**k):
    ks=[x for x in keys if str(cell_of(x))=="sdr_policy_k5"]
    for x in ks[p::4]:
        f=draw(x); ok=np.ones(len(f),bool); h=np.zeros(len(f),int); miss=0
        for t in range(1,6):
            ok&=f[f"C{t}"].to_numpy()==1; h=h*3+np.nan_to_num(f[f"A{t}"].to_numpy()).astype(int)
            miss+=3**t-len(np.unique(h[ok]))
        if miss: print(replicate_of(x),miss,flush=True)
    raise Done
R.fit_replicates=rep
r=[x for x in registered() if x.slug=="long-horizon-sdr"][0]
try: r.runner().draw_and_fit(replicates=r.replicates,n=r.n,n_jobs=1)
except Done: pass
