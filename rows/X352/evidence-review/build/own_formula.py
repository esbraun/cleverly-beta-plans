"""Own one-node implementation from the plan's text; brute force over cuts, no library helpers."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.stats import norm, t as T_
from sklearn.linear_model import LogisticRegression as LR
from cleverly.estimators import TMLE
from cleverly.interventions import Stochastic
z=norm.ppf(.975)
def reach(order,mass,y,want=None):
    best=0
    for c in np.unique(np.round(order,12)):
        S=order>=c-1e-9*abs(c); o=y[S];o=o[np.isfinite(o)]
        if len(o) and (o.min()!=o.max() or (want is not None and o[0]!=want)): continue
        q=1-.025**(1/len(o)) if len(o) else 1.
        best=max(best,q*mass[S].sum())
    return best
def allcuts(ws,raws,mass,y,q): return max(reach(ws,mass,y),reach(raws,mass,y),reach(-q,mass,y,0),reach(q,mass,y,1))
def added(p1,p0,g,gr,a,y,Q,res,b1,b0):
    n=len(a);tot=0
    for l in range(2):
        d=p1[:,l]-p0[:,l]
        for grp in (d>1e-12,d<-1e-12,abs(d)<=1e-12):
            M=abs(b1*p1[:,l]+b0*p0[:,l])*grp;u=M>1e-15
            if not u.any(): continue
            f=u&(a==l);o=np.where(f,y,np.nan)
            r=allcuts((M/g[:,l])[u],(M/gr[:,l])[u],M[u],o[u],Q[u,l])
            tot+=max(0,(r/n/z)**2-((M/g[:,l]*res)[f]**2).sum()/n**2)
    return tot
rng=np.random.default_rng(3521);worst=0;pos=0;k=0
for i in range(40):
    n=int(rng.integers(300,1500));ps=rng.uniform(.02,.2)
    s=rng.binomial(1,ps,n);ga=rng.uniform(.03,.5,2);a=rng.binomial(1,ga[s]);r=rng.uniform(.01,.3,(2,2));y=rng.binomial(1,r[s,a])
    P=[rng.choice([0,.3,.7,1,.5],2) for _ in range(2)]
    if (P[0]==P[1]).all(): continue
    pol=[Stochastic(lambda W,v=v:np.column_stack([1-v[np.asarray(W["S"],int)],v[np.asarray(W["S"],int)]]),name=f"p{j}",density_kind="known") for j,v in enumerate(P)]
    try:
        fit=TMLE(outcome_learner=LR(C=1e6),treatment_learner=LR(C=1e6),cross_fit=False,simultaneous=False,estimands=None,random_state=0,interventions=pol).fit(pd.DataFrame(dict(Y=y,A=a,S=s)),outcome="Y",treatment="A",covariates=["S"]).single()
        e=fit.ratio("ey_regime[p0]","ey_regime[p1]")
    except Exception as ex: print(str(ex)[:90]);continue
    if not e.supplies_inference: continue
    R=[fit[f"ey_regime[p{j}]"] for j in (0,1)];rec=R[0]._record;nd=rec.population.nodes[0]
    # rebuild chances from the true policies, nuisances from the record
    p=[np.column_stack([1-v[s],v[s]]) for v in P]
    resid=rec.residuals[0]
    T=added(p[0],p[1],nd.bounded,nd.raw,a,y,rec.predictions[0],resid,1/R[0].psi,-1/R[1].psi)
    worst=max(worst,abs(T-e._added));pos+=T>0;k+=1
    # limits by hand
    ic=R[0].influence_curve/R[0].psi-R[1].influence_curve/R[1].psi
    if abs(e.variance-ic.var(ddof=0)/n)/e.variance>2e-2: print("var",e.variance,ic.var()/n)
    sd=np.sqrt(e.variance+T);tq=T_.ppf(.975,e.effective_df);K=2*z*z+1;A=e.acceleration
    lo=e.psi*np.exp(-sd*max(tq,tq-A*K));hi=e.psi*np.exp(sd*max(tq,tq+A*K))
    if max(abs(lo/e.ci[0]-1),abs(hi/e.ci[1]-1))>1e-9: print("ci",lo,hi,e.ci,e.leverage is not None)
print("fits",k,"with an addition",pos,"largest gap",worst)
