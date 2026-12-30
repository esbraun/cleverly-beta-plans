from cleverly.interventions import Incremental
import numpy as np, pandas as pd, cleverly as c, sys
from pathlib import Path
assert Path(c.__file__).parents[2].name == sys.argv[1]
rng=np.random.default_rng(17)
import warnings
from sklearn.linear_model import LinearRegression
warnings.simplefilter("ignore")
from scipy.special import expit,logit
from scipy.stats import t as student
for cl in (False,True):
    n=600
    records={}
    for j in range(100):
        g=np.arange(n)//(3 if cl else 1)
        w=rng.integers(0,2,n)
        p=.25+.5*w
        a=(rng.random(n)<p).astype(int)
        u=rng.random(g.max()+1)[g]
        mu=np.array([.1,.3,.5])[:,None]+.15*a+.1*w
        t=1+(u>mu).sum(0)
        f=pd.DataFrame(dict(a=a,w=w,p=p,q=1-p,t=np.minimum(t,3),e=(t<=3).astype(int),id=g))
        d=c.TimeToEvent("t","e","a",("w",),cluster="id" if cl else None,treatment_probabilities={0:"q",1:"p"})
        e=c.CausalStudy(f,design=d).identify(c.IncrementalMean((Incremental(2.),)))
        for m in (["parametric_gformula","gcomp","ipw","tmle"] if j==0 else ["ipw","tmle"]):
            opts=dict(random_state=1,cross_fit=False)
            if m=="tmle": opts.update(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression())
            if m=="parametric_gformula": opts.pop("cross_fit")
            try:
                r=e.estimate(method=m,**opts)
                rows=[]
                for k,x in enumerate(r.estimates.values()):
                    truth=.1+.2*k+.05+.15*(.4+6/7)/2
                    ratio=(1+a)/(1+p)
                    ic=ratio*((t<=k+1)-mu[k])+.1+.2*k+.15*2*p/(1+p)+.1*w-truth
                    if m=="ipw": ic=ratio*((t<=k+1)-x.psi)/ratio.mean()
                    z=np.bincount(g,weights=x.influence_curve)
                    se=z.std(ddof=1)*np.sqrt(len(z))/n
                    ci=expit(logit(x.psi)+np.array([-1,1])*student.ppf(.975,len(z)-1 if cl else np.inf)*se/(x.psi*(1-x.psi)))
                    if cl:
                        ci=x.psi+np.array([-1,1])*student.ppf(.975,len(z)-1)*se
                    rows.append([x.psi-truth,x.std_error,x.ci[0]<=truth<=x.ci[1],abs(se-x.std_error),np.max(abs(ci-x.ci)),np.std(ic-x.influence_curve)])
                    if j==0: print(m,cl,k+1,x.support.label,x.interval_scale,x.reference_df,np.round(rows[-1],6))
                records.setdefault(m,[]).append(rows)
            except Exception as ex: print(m,type(ex).__name__,str(ex)[:140])
    for m,b in records.items():
        b=np.asarray(b)
        if len(b)>1: print(cl,m,b.mean(0).round(5),b[:,:,0].std(0,ddof=1).round(4),b[:,:,3:5].max((0,1)))
