"""Equal clusters, first arm random by site or by person."""
from pathlib import Path
import sys, warnings, time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from few import draw, X, np, IPSI, LTMLE, roles, plan, base, GLM
from collections import Counter
from cleverly.inference.cluster import effective_clusters
warnings.resetwarnings()
seed=44426271
base["random_state"]=seed
def sample(mode,k,i):
    rng=np.random.default_rng([seed,71,mode,k,i])
    d=draw(rng,24,k)
    if mode:
        d=d.iloc[rng.permutation(len(d))].reset_index(drop=True)
        d["g"]=np.arange(len(d))//30
    return d
def fit(cls,d):
    g=np.column_stack([np.full(len(d),d.A.mean()),X(-.4+.8*d.L)])
    with warnings.catch_warnings(record=True) as w:
        r=cls(plan,n_folds=1,pseudo_learner=GLM(),**base).fit(
            d,**roles,**(dict(treatment_probabilities=g) if cls is LTMLE else {}))
    return r.estimates["ey_regimen[p]"],tuple(sorted(set(x.category.__name__ for x in w)))
if __name__=="__main__":
    start=time.process_time()
    for mode in (0,1):
        for cls in (IPSI,LTMLE):
            c=Counter()
            for i in range(30):
                d=sample(mode,8,i)
                e,w=fit(cls,d)
                k=effective_clusters(d.g,arms=[d.A==1]*2).effective
                c[e.effective_clusters!=k,e.supplies_inference,e.inference,e.support.label,w]+=1
                if not i: print("example",e.psi,e.ci,e.reference_df,e.effective_clusters,k)
            print("site person".split()[mode],cls.__name__,c,flush=True)
    print("CPU seconds",time.process_time()-start)
