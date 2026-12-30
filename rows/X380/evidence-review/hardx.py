"""Review run: the six designs that failed rules 1 and 2, fresh draws from 120000, the plan's guard and a sqrt-weight variant."""
import sys,warnings,pickle,os
import numpy as np
from cleverly.exceptions import CleverlyError
import guard as G, oracle as O
from guard import L
E="ltmle_cross_fitted_estimated_";K="ltmle_cross_fitted_known_"
CASES=[(E+"identity","k2_l2_none_survival","unequal40",11),(E+"identity","k3_l2_censored_survival","unequal40",30),(E+"identity","k3_l2_censored_survival","unequal40",12),(K+"identity","k3_l3_none_survival","equal40",18),
 (E+"log","k3_l3_censored_end","unequal40",10),(K+"identity","k2_l3_censored_survival","equal40",10),
 (E+"identity","k3_l2_none_survival","unequal40",14),(E+"identity","k2_l2_censored_competing","unequal40",12)]
sd=lambda c:np.sqrt(np.maximum(np.diag(c),0))
def draw(t,x):
    _,fit,names=O.prepare(t,x); calls=[]
    def w(p,j,n,**k):
        a=G.REAL(p,j,n,**k); raw=L.first_order_curve(p,j,n,k.get("fixed")); b,f,T,al=G.stats(a,raw,k)
        calls.append((np.array([sd(b),sd(f),sd(G.cov(G.apply(a,raw,k,al).curve,k)),sd(G.cov(G.apply(a,raw,k,al**.5).curve,k)),sd(T)]),al,
                      a.design.deciding_dfs(np.eye(len(b)))))
        return a
    G.install(w)
    try: r=fit()
    except (CleverlyError,ValueError,RuntimeError,np.linalg.LinAlgError) as e: return x,type(e).__name__
    if not calls: return x,"nocorr"
    def read(r):
        e=[r.estimates[q] for q in names]; s=np.array([z.supplies_inference for z in e])
        return np.array([z.psi for z in e]),s,np.array([(z.ci[1]-z.ci[0])/2 if z.supplies_inference else np.nan for z in e]),[z.support.label for z in e]
    psi,s,h,lab=read(r); al=min(c[1] for c in calls); se=np.concatenate([c[0] for c in calls],1); g=(s,h,lab)
    if al<1: G.install(); g=read(fit())[1:]
    return x,psi,s,h,lab,g,se,al,np.concatenate([c[2] for c in calls])
if __name__=="__main__":
    warnings.simplefilter("ignore"); i,lo,hi=map(int,sys.argv[1:]); f=f"/tmp/r/out/x{i}-{lo}.pkl"
    if not os.path.exists(f):
        o=[draw(CASES[i],x) for x in range(lo,hi)]; pickle.dump(o,open(f+"t","wb")); os.replace(f+"t",f)
