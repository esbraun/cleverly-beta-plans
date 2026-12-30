"""The attributable fraction of a repeated fit (three splits, 5 folds) at a law of paf.py: today, and a trial in which each split's complete variance,
curve and added part, enters the median rule. Also the first split alone. Arguments: fits, law."""
import sys;sys.path.insert(0,__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"../../evidence"))
import warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from cleverly.estimators import TMLE
from cleverly.inference.influence import _median_adjusted_variance
from ratio_hidden import hidden
from paf import L,LR
def one(a):
    k,i=a;n,g,q0,q1=L[k];rng=np.random.default_rng([3529,k,i]);W=rng.binomial(1,.5,n);A=rng.binomial(1,np.array(g)[W]);Y=rng.binomial(1,np.where(A==1,q1,q0));g=np.mean(g);t=1-q0/(g*q1+(1-g)*q0)
    try: r=TMLE(outcome_learner=LR(),treatment_learner=LR(),n_folds=5,repeats=3,simultaneous=False,random_state=i,estimands=("ey0","ey_obs","paf","par")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W)),outcome="Y",treatment="A",covariates=["W"]).single()
    except Exception as x: return type(x).__name__+str(x)[:60],*[np.nan]*18
    get=lambda E,s:E[next(x for x in E if x.startswith(s))];out=[get(r.estimates,"paf").support.label];b=g*(q1-q0)
    lim=lambda s,psi,v:replace(s,psi=psi,scale="difference",bounds=None,skew_interval=True,variance=v,components=None,_record=None)._interval_limits(.05,0.)
    for nm,tr in(("paf",t),("par",b)):
        P=[];V=[];F=[];S=[]
        for q in r.repeats:
            E=q.estimates;d=get(E,nm);r0=E[next(x for x in E if x.startswith("ey0") or x.startswith("ey["))];rec=r0._record;nd=rec.population.nodes[0];Q=rec.predictions[0];po=E["ey_obs"].psi
            nat=replace(rec,chances=(nd.raw,),residuals=(rec.population.outcome-Q[np.arange(n),nd.taken],));sl=(-1/po,r0.psi/po**2) if nm=="paf" else (-1.,1.);P.append(d.psi);V.append(d._default_variance());F.append(V[-1]+hidden(rec,nat,*sl,natural=True));S.append(d)
        m=int(np.argsort(P)[1]);M=lambda z:(float(z[0]>tr),float(z[1]<tr));P,F=np.array(P),np.array(F);A=lim(S[m],P[m],_median_adjusted_variance(P,F));B=lim(S[0],P[0],F[0]);out+=[*M(get(r.estimates,nm).plugin_interval),*M(A),*M(B),(B[1]-B[0])/(A[1]-A[0]),abs((A[0]+A[1])-(B[0]+B[1]))/(A[1]-A[0]),0.]
    return out
if __name__=="__main__":
    with get_context("spawn").Pool(4) as p:R=p.map(one,[(int(sys.argv[2]),i) for i in range(int(sys.argv[1]))],chunksize=4)
    D=np.array([x[1:] for x in R],float);ok=~np.isnan(D[:,0]);D=D[ok];lab=np.array([x[0] for x in R])[ok]
    for j,nm in enumerate(("paf","par")):
        d=D[:,9*j:9*j+9];print(L[int(sys.argv[2])],nm,len(d)," | ".join("%s %.4f (%.4f, %.4f)"%(k,1-d[:,2*i].mean()-d[:,2*i+1].mean(),d[:,2*i].mean(),d[:,2*i+1].mean()) for i,k in enumerate(("today","median of complete variances","first split alone"))),"| supported %d, today %.3f there | first split's length over the median's: 5%% %.3f, 95%% %.3f; its centre moves by over 2%% of the length in %.2f"%((lab=="supported").sum(),1-d[lab=="supported"][:,:2].sum(1).mean(),*np.quantile(d[:,6],[.05,.95]),(d[:,7]>.04).mean()))
