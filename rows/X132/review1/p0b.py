import numpy as np
from sklearn.linear_model import LogisticRegression
rng=np.random.default_rng(5); N=400000; n=2000
W=rng.normal(size=(N,2)); pi=1/(1+np.exp(-(-1+.8*W[:,0]+.8*W[:,1]+.8*W[:,0]*W[:,1]))); A=(rng.random(N)<pi)*1.
pb=LogisticRegression(C=np.inf,max_iter=2000).fit(W,A).predict_proba(W)[:,1]
q=np.quantile(pb,np.linspace(0,1,11))
b=np.clip(np.searchsorted(q[1:-1],pb,side='left'),0,9)
cum1=cum0=0; start=0
for k in range(10):
    m=b==k; e1=m.mean()*n*pb[m].mean(); e0=m.mean()*n*(1-pb[m]).mean(); cum1+=e1; cum0+=e0
    print(k, "mean s %.4f"%pb[m].mean(), "E[pi0/s-1|bin] %.3f"%(pi[m]/pb[m]-1).mean(), "ratio-of-means %.3f"%(pi[m].mean()/pb[m].mean()-1), "exp events@n %.1f cum %.1f"%(e1,cum1))
    if cum1>=10 and cum0>=10: print("  -> group closes"); cum1=cum0=0
