"""One pass per draw: main, no correction, and the second rule at some caps, from proto2's own functions. Stores the shares, so the limit on them is applied on reading.

python sw2.py PREFIX CAPS FIT DESIGN SIZES CLUSTERS FROM TO        FIT "point:<fit>:<option>" reads the few-cluster point study."""
import sys,os,math,pickle; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["OMP_NUM_THREADS"]="1"
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'.']
import numpy as np
from joblib import Parallel, delayed
OUT=[]; CAPS=[]
def setup():
    import warnings; warnings.simplefilter("ignore")
    import proto2 as P,cand; from cleverly.inference import influence as I; from cleverly import effect_curves as EC
    L=P.L
    def se(c,k): return np.sqrt(np.clip(np.diag(np.atleast_2d(L._reported(c.curve,k.get("cluster"),k.get("centring"),k.get("replicates")))),0,None))
    def wrapped(pieces,jac,n,**k):
        a=(list(pieces),jac,n); first=P.REAL(*a,**k); E=np.eye(first.curve.shape[1])
        o={"main":(se(first,k),first.design.unestimable_shares(E),None),"none":(se(P._run(cand.none,a,k),k),None,None),"df":first.design.deciding_dfs(E)}
        for c in CAPS:
            P.CAP=c; one=P._run(P.held,a,k); two=P._run(P.alone,a,k); d=P.dc.replace(two.design); object.__setattr__(d,"capped",one.design.lost[-1] if one.design.lost else None)
            o[c]=(se(one,k),two.design.unestimable_shares(E),P.shares(d,E))
        OUT.append(o); return first
    for m in (L,I,EC):
        if hasattr(m,"correct"): m.correct=wrapped
def run(caps,fit,name,sizes,J,x):
    global CAPS; CAPS=caps
    if not getattr(run,"ready",0) and "proto2" not in sys.modules: setup()
    OUT.clear()
    try:
        if fit.startswith("point:"):
            from tests.studies import few_cluster_point_estimands as S; _,f,o=fit.split(":")
            r=S.fit_result(f,o,name,S.draw(name,J,o,S.draw_seed(name,o,J,x,"property")),J); e=[r.estimates[q] for q in S.truths(o,S.law(name))]
        else:
          from tests.studies import clustered_panel_laws as law, few_cluster_longitudinal_designs as D, few_cluster_longitudinal_msm as msm
          d=law.DESIGNS_BY_NAME[name]; r=msm.fit_draw(fit,d,J,law.draw(d,J,sizes,D.draw_seed(name,sizes,J,x,"property",msm.SEED),latent="scaled")); e=[r.estimates[q.name] for q in msm.estimands(name)]
    except Exception as e: return x,repr(e)[:80]
    g=lambda q,a: float(getattr(q,a,math.nan) if getattr(q,a,None) is not None else math.nan)
    return x,np.array([g(q,"psi") for q in e]),np.array([g(q,"reference_df") for q in e]),list(OUT)
if __name__=="__main__":
    from sw2 import run  # by name, so that a worker keeps one copy of OUT
    pre,caps,fit,name,sizes,J,a,b=sys.argv[1:]; caps=[float(c) for c in caps.split(",")]
    out=Parallel(n_jobs=4,batch_size=8)(delayed(run)(caps,fit,name,sizes,int(J),x) for x in range(int(a),int(b)))
    pickle.dump(out,open(f"/tmp/x380/{pre}~{fit}~{name}~{sizes}~{J}~{a}.pkl","wb"))
