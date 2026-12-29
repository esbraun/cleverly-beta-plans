"""The added variance of an arm difference from a direct Riesz fit, plan section 3 item 6. Run it in a checkout of the build of X334 (written
against cleverly-tmle 5e758358). The mass of a unit is w, the order is the size of its representer at the arm ("signed": the signed value instead), and the third set orders by the
initial predictions. The laws have a strong covariate, so that r passes .3, and a part S where arm 1 is rare. Printed per law: fits, their
median r, the share with r above .3; then the coverage of MOVER, of the skew-widened t with nothing added, with the predictions alone, with the
signed order, and with the rule, and the median SE factor of the rule. Arguments: draws, seed."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path[:0]=["src",".",sys.path[0]]
import numpy as np,pandas as pd
from multiprocessing import get_context
from cand import candidates
from hidden_variance import added,reach,Z
LAWS={ # n, share of S, chance of arm 1 in S, risks in S (arm 1, arm 0), slope of W1 on the logit, chance to be observed
 "rare arm in S, few events":(2000,.1,.12,(.03,.4),6.,1.),"rare arm in S, many events":(2000,.1,.12,(.5,.4),6.,1.),
 "few events in both arms":(2000,.15,.08,(.02,.02),6.,1.),"outcome missing":(2000,.1,.15,(.03,.3),6.,.7)}
def one(a):
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures
    from cleverly import ATE,CausalStudy,PointTreatment
    nm,i,seed=a;n,ps,gs,q,k,pi=LAWS[nm];rng=np.random.default_rng([seed,i,list(LAWS).index(nm)]);x=rng.uniform(-1,1,n);S=(rng.random(n)<ps).astype(float);g=np.where(S==1,gs,.5);A=(rng.random(n)<g).astype(float)
    base=lambda t,b:1/(1+np.exp(-(k*t+.3*b)));risk=lambda b:np.where(S==1,q[0] if b else q[1],base(x,b));Y=(rng.random(n)<np.where(A==1,risk(1),risk(0))).astype(float)
    grid=(np.arange(20000)+.5)/10000-1;truth=ps*(q[0]-q[1])+(1-ps)*(base(grid,1)-base(grid,0)).mean();F=pd.DataFrame(dict(W1=x,S=S,A=A,Y=Y));D=dict(outcome="Y",treatment="A",adjustment=("W1","S"))
    if pi<1: F["R"]=(rng.random(n)<pi).astype(float);F.loc[F.R==0,"Y"]=np.nan;D["missingness"]="R"
    try:
        f=CausalStudy(F,design=PointTreatment(**D)).identify(ATE()).estimate(method="riesz_tmle",outcome_learner=make_pipeline(PolynomialFeatures(3,interaction_only=False),LogisticRegression(C=100,max_iter=2000)),random_state=i,n_folds=5)
        e=f["ate"]
    except Exception as x_: return nm,repr(x_)[:200]
    o,z=e.components;V,a1,a0=e.variance,o.variance,z.variance;r=(a1+a0-V)/2/np.sqrt(a1*a0);obs=np.isfinite(F.Y.to_numpy());T=f.fluctuations["mean"].targeted;res=np.where(obs,np.nan_to_num(F.Y.to_numpy())-T.observed,0);G=[];AL=[];only=0.
    for l,m in enumerate(f.nuisance.riesz.members):
        al=np.asarray(m.alpha_star);at=(A==l)&obs;y=np.where(at,F.Y.to_numpy(),np.nan);Q=f.nuisance.outcome.arms[float(l)];ee=np.where(at,al*res,0)
        with np.errstate(divide="ignore"): G.append(dict(node=0,sign=2*l-1,e=ee,mass=np.ones(n),g=1/np.abs(al),y=y,Q=Q));AL.append(al)
        only+=max(0.,(max(reach(-Q,np.ones(n),y,n,0),reach(Q,np.ones(n),y,n,1))/Z)**2-(ee**2).sum()/n**2)
    ic=np.asarray(e.influence_curve);plug=T.arms[1.]-T.arms[0.];err=abs(sum(q_["sign"]*q_["e"] for q_ in G)+plug-plug.mean()-ic).max();ad=added(G,n);sg=added([{**q_,"g":1/a_} for q_,a_ in zip(G,AL)],n);c=ic-ic.mean();s2=(c**2).sum();v=s2/n/n;acc=(c**3).sum()/(6*s2**1.5);nu=2/max((c**4).sum()/s2**2-1/n,1e-12)
    from cleverly.inference.delta import mover_ci
    from cleverly.inference.influence import _range_logit_limits
    L=[_range_logit_limits(t.psi,np.sqrt(t.variance),.05,df=None) for t in(o,z)];hit=[(lambda u:u[0]<=truth<=u[1])(mover_ci(o.psi,L[0],z.psi,L[1],correlation=r))]
    for t in(0.,only,sg,ad): hit.append((lambda u:u[0]<=truth<=u[1])(candidates(e.psi,np.sqrt(v+t),.5,.1,.5,.1,0,acc,nu)["skew_t"]))
    return nm,(r,*hit,np.sqrt(1+ad/v),err,min(m.alpha_star.min() for m in f.nuisance.riesz.members),e.interval_scale=="mover")
if __name__=="__main__":
    R,seed=map(int,sys.argv[1:3])
    with get_context("spawn").Pool(4) as p: O=p.map(one,[(nm,i,seed) for nm in LAWS for i in range(R)],chunksize=4)
    for nm in LAWS:
        x=[o for m,o in O if m==nm];bad=[o for o in x if isinstance(o,str)];x=np.array([o for o in x if not isinstance(o,str)],float)
        if len(x): print("%-27s %d fits, r %.2f, above .3 %.2f | MOVER %.3f, nothing added %.3f, predictions alone %.3f, signed %.3f, rule %.3f | SE factor %.2f | curve off by %.0e, lowest weight %.2f, reads MOVER %.2f"%(nm,len(x),np.median(x[:,0]),(x[:,0]>.3).mean(),*x[:,1:6].mean(0),np.median(x[:,6]),x[:,7].max(),x[:,8].min(),x[:,9].mean()))
        if bad: print("  lost",len(bad),bad[0])
