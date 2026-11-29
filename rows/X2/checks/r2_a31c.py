# Config-A31 check (correct GLMs), paired with the oracle Hajek estimator of the true curve on the
# same draws: empirical SD of each and the stratified (L)-BRR SE of the fitted curve.
import warnings, sys; warnings.filterwarnings("ignore")
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.data.causal_data import CausalData
from cleverly.estimators.tmle import TMLE
seed=int(sys.argv[1]); N=int(sys.argv[2])
rng=np.random.default_rng(seed); L=31; M=200; m=20
res=[]
for _ in range(N):
    Z=np.linspace(-1.5,1.5,L); rows=[]
    for h in range(L):
        for j in range(2):
            c=rng.normal(0,1.2); W1=c+rng.normal(size=M); W2=rng.normal(size=M); W3=rng.binomial(1,.5,M)
            g=expit(-0.2+0.5*W1-0.4*W2+0.3*W3+0.3*Z[h]); A=rng.binomial(1,g)
            eff=1+2.0*Z[h]+W1; Q0=2*Z[h]+W1+0.5*W2+0.5*W3
            Y=Q0+eff*A+rng.normal(size=M)
            p=np.exp(0.8*W1); p/=p.sum(); idx=rng.choice(M,size=m,p=p)
            H=A[idx]/g[idx]-(1-A[idx])/(1-g[idx]); D=H*(Y[idx]-Q0[idx]-eff[idx]*A[idx])+eff[idx]
            rows.append(np.column_stack([np.full(m,2*h+j),0.5/(m*p[idx]),W1[idx],W2[idx],W3[idx],np.full(m,Z[h]),A[idx],Y[idx],D]))
    X=np.vstack(rows); psu=X[:,0].astype(int); w=X[:,1]
    r=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),cross_fit=False,outcome_by_arm=True).fit(CausalData.from_arrays(X[:,7],X[:,6].astype(int),X[:,2:6],weights=w,id=psu)).single()
    e=r.estimates["ate"]; ic=np.asarray(e.influence_curve); n=len(ic); T=np.bincount(psu,ic)
    res.append((e.psi,np.sum((T[0::2]-T[1::2])**2)/n**2,np.sum(w*X[:,8])/w.sum()))
a=np.array(res); np.save(f"/tmp/a31c_{seed}.npy",a)
