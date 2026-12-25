"""How often would the rule fire in the registered studies that fit msm= under g_bounds="auto"?
python census.py SRC LAWS blip|hazard|thin DRAWS   (any plan of the model counts, so this is an upper bound)"""
import os,sys,warnings
for v in ("OMP","OPENBLAS"): os.environ[v+"_NUM_THREADS"]="1"
sys.path[:0]=sys.argv[1:3]; which,draws=sys.argv[3],int(sys.argv[4]); warnings.simplefilter("ignore")
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import cleverly.longitudinal.estimator as E
SEEN=[]; old=E._msm_estimates
def spy(data,fits,**k):
    for m in fits:
        fl=[E._cumulative_truncation(x) for x in m.fits]
        t2=[E._truncation_status("influence_curve",m.influence_curves[:,j],fl,truncation="auto",name="x",cluster=data.cluster)!="influence_curve" for j in range(m.influence_curves.shape[1])]
        SEEN.append((any(a for a,_ in fl),any(b for _,b in fl),any(t2)))
    return old(data,fits,**k)
E._msm_estimates=spy
if which=="blip":
    from tests.studies import blip_projection_properties as B
    KEYS=B.smoke_keys(draws); name=lambda k:B.cell_of(k)
    def run(k): B.fit_keys([k])
elif which=="thin":
    from tests.studies import projection_thin_cells as Q
    CELLS={c.name:c for c in Q._cells().values() if "ltmle" in c.name or "hazard" in c.name or "competing" in c.name}
    KEYS=[(c,s) for c in CELLS for s in range(draws)]; name=lambda k:k[0]
    def run(k): Q.kept_fit(CELLS[k[0]],lambda attempt: Q.sample_rng(k[0],900000+k[1],attempt))
else:
    from tests.studies import hazard_msm_properties as Z
    KEYS=[(l,s) for l in Z.FITS for s in range(draws)]; name=lambda k:k[0]
    def run(k): Z.fit_label(k[0],Z.draw(k[0],4000,500+k[1]))
def one(i):
    SEEN.clear(); err=""
    try: run(KEYS[i])
    except Exception as e: err=type(e).__name__+str(e)[:120]
    return str(name(KEYS[i])),len(SEEN),sum(a for a,_,_ in SEEN),sum(b for _,b,_ in SEEN),sum(c for *_,c in SEEN),err
if __name__=="__main__":
    tot={}
    with ProcessPoolExecutor(4) as x:
        for n,*c,err in x.map(one,range(len(KEYS))):
            t=tot.setdefault(n,[0,0,0,0,Counter()]); [t.__setitem__(j,t[j]+c[j]) for j in range(4)]; t[4][err]+=1
    for n,t in tot.items(): print(which,n[:60],"working-model fits",t[0],"T1",t[1],"admits",t[2],"T1 or T2",t[3],dict(t[4]))
