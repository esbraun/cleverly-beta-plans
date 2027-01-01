# Usage: folds.py FIRST STOP. The fold-evaluated PAF addition against a count over all prefixes.
import sys,warnings; warnings.simplefilter("ignore")
import numpy as np,pandas as pd
from math import fsum; from scipy.stats import norm
from unittest.mock import patch
from sklearn.linear_model import LogisticRegression as L
from cleverly.estimators import TMLE
from cleverly.inference import results as R
def brute(calls,alpha):
    z=norm.isf(alpha/2); k=len(calls); S=0
    parts=[]
    for f,c in enumerate(calls):
        _,arm,nat,B,O=c.args; F,D=c.kwargs["surfaces"]; p=arm.population; parts.append((p,arm,nat,B,O,F,D))
    W=sum(p[0].weights.sum() for p in parts)
    for a in range(2):
        rec=[]; cred=0
        for f,(p,arm,nat,B,O,F,D) in enumerate(parts):
            nd=p.nodes[0]; G=nat.chances[0][:,a]; H=arm.chances[0][:,a]; b,c=-1/O,B/O**2; w=p.weights; u=w/fsum(w)
            l=w*b*H/nd.bounded[:,a]; r=w*c/nat.response[:,a]; m=w*abs(b*H+c*G); tk=nd.taken==a
            cred+=np.sum(((l*arm.residuals[0]+r*nat.residuals[0])[tk&np.isfinite(p.outcome)])**2)/W**2
            for i in np.flatnonzero(m>0): rec.append((abs(l[i]+r[i]),m[i]/(nd.raw[i,a] if G[i]>0 else 1),arm.predictions[0][i,a],m[i],tk[i],p.outcome[i],f,u[i]*H[i],u[i]*F[i]*H[i],u[i]*tk[i],u[i]*tk[i]*D[i]))
        X=np.array(rec,float); best=0
        for key,only in ((X[:,0],None),(X[:,1],None),(-X[:,2],0),(X[:,2],1)):
            X_=X[np.argsort(-key)]; kk=np.sort(key)[::-1]
            for e in range(1,len(X_)+1):
                if e<len(X_) and abs(kk[e]-kk[e-1])<=1e-9*max(abs(kk[e]),abs(kk[e-1])): continue
                C=X_[:e]; y=C[C[:,4]==1][:,5]
                if len(y) and (y.min()!=y.max() or (only is not None and y[0]!=only)): break
                q=1-(alpha/2)**(1/len(y)) if len(y) else 1.
                best=max(best,q*C[:,3].sum()/W)
                for T in ([0.,1.] if not len(y) else [q if y[0]==0 else 1-q]):
                    d=0;ok=True
                    for f,(p,arm,nat,B,O,F,D) in enumerate(parts):
                        Z=C[C[:,6]==f]
                        if not len(Z): continue
                        o1=O-Z[:,10].sum()+T*Z[:,9].sum(); b1=np.clip(B-Z[:,8].sum()+T*Z[:,7].sum(),0,1)
                        if o1<1e-13: ok=False;break
                        d+=B/O-b1/o1
                    if ok: best=max(best,abs(d)/k)
        S+=max(0,(best/z)**2-cred)
    return S
P_=.02
for i in range(*map(int,sys.argv[1:3])):
    g=np.random.default_rng([424,9001,i]); n=800; x=g.integers(0,2,n); a=g.binomial(1,np.where(x==1,P_,.5)); y=g.binomial(1,np.where(x==1,[.5,.05][i%2],.1))
    d=pd.DataFrame(dict(A=a,Y=y,x=x,w=g.choice([.5,1,2],n)))
    with patch.object(R,"attributable",wraps=R.attributable) as m:
        e=TMLE(outcome_learner=L(C=1e6),treatment_learner=L(C=1e6),cross_fit=True,cv_evaluation=True,n_folds=5,simultaneous=False,random_state=i,estimands=("par","paf")).fit(d,outcome="Y",treatment="A",covariates=["x"],weights="w" if i%4 else None).single()["paf"]
    C=[c for c in m.call_args_list if c.args[0].scale=="fraction" and c.kwargs.get("fold")]
    b=brute(C,.05); print(i,len(C),"lib",e._contrast.bound,"brute",b,"rel %.1e"%abs(e._contrast.bound/b-1 if b else e._contrast.bound),flush=True)
