"""The ratio R of every working-model coefficient, and of every blip coefficient, in the registered studies under g_bounds="auto".
python census_r.py SRC LAWS blip|hazard|thin DRAWS   (hazard fits: only the clipped share, because their omitted curve needs the code of X340)"""
import os,sys,warnings
for v in ("OMP","OPENBLAS"): os.environ[v+"_NUM_THREADS"]="1"
sys.path[:0]=sys.argv[1:3]; which,draws=sys.argv[3],int(sys.argv[4]); warnings.simplefilter("ignore")
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import cleverly.longitudinal.estimator as E
SEEN=[]; old=E._msm_estimates
def om(x):
    add=np.zeros(len(x.obs_weights))
    for st in x.steps:
        i=st.time-1; u,b=x.cumulative_unbounded[:,i],x.cumulative[:,i]; c=st.trained_on&(u!=b); add[c]+=(np.asarray(x.obs_weights)*st.clever*(b/np.where(u>0,u,1)-1)*(st.pseudo_outcome-st.targeted))[c]
    return add
def rat(D,O): return D.std(ddof=1)/np.sqrt((D+O).var(ddof=1)+len(D)*O.mean()**2)
def spy(data,fits,**k):
    for m in fits:
        sh=0.
        for x in m.fits:
            for nd in x.scored_nodes:
                q=np.asarray(nd.trained_on); u,b=x.cumulative_unbounded[q,nd.time-1],x.cumulative[q,nd.time-1]; sh=max(sh,float(np.mean(u<b-1e-12)) if q.any() else 0.)
        R=1.
        if sh>0 and m.hazard is None:
            L=np.einsum("jk,ick->icj",np.linalg.inv(m.projection.jacobian),np.asarray(m.model.weighted_design)); os_=[om(x) for x in m.fits]
            R=min(rat(m.influence_curves[:,j],sum(L[:,c,j]*os_[c] for c in range(len(os_)))) for j in range(L.shape[2]))
        SEEN.append((sh>0,R<.95,m.hazard is not None,sh))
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
RET=[]
import cleverly.longitudinal.blip as Bl
_f=Bl.fit_prefix_retention
def ret(*a,**k):
    r=_f(*a,**k); RET.append(float(np.mean(np.cumprod(r.factors,axis=1)<r.cumulative-1e-12))); return r
Bl.fit_prefix_retention=ret
def one(i):
    SEEN.clear(); RET.clear(); err=""
    try: run(KEYS[i])
    except Exception as e: err=type(e).__name__+str(e)[:120]
    return str(name(KEYS[i])),len(SEEN),sum(a for a,*_ in SEEN),sum(b for _,b,*_ in SEEN),max([x[3] for x in SEEN]+[0.]),max(RET+[0.]),err
if __name__=="__main__":
    tot={}
    with ProcessPoolExecutor(4) as x:
        for n,a,b,c,sh,rt,err in x.map(one,range(len(KEYS))):
            t=tot.setdefault(n,[0,0,0,0.,0.,Counter()]); t[0]+=a; t[1]+=b; t[2]+=c; t[3]=max(t[3],sh); t[4]=max(t[4],rt); t[5][err]+=1
    for n,t in tot.items(): print(which,n[:60],"fits",t[0],"with a clipped scored row",t[1],"with a coefficient at R<.95",t[2],"largest share %.4f, retention %.4f"%(t[3],t[4]),dict(t[5]))
