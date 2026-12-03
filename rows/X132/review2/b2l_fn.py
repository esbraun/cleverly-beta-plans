# Learned L0 logistic (10-fold, unpenalized): rate any Bonferroni interval excludes 0 for rows
# not in the model (W1*W2, W1^2), family m=2; and a flexible learner (sklearn HistGradientBoosting) on W1, W2.
import sys, numpy as np
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import KFold
R=int(sys.argv[1]); n=2000; rng=np.random.default_rng(int(sys.argv[2])); lo=5/(np.sqrt(n)*np.log(n)); z=norm.ppf(1-0.05/4)
def anyx(score,A,cols):
    sc=np.clip(score,lo,1-lo); w=np.where(A,1/sc,1/(1-sc)); G=A.astype(float); Rr=1-G; ex=False
    for x in cols:
        mG=(w*G*x).sum()/(w*G).sum(); mR=(w*Rr*x).sum()/(w*Rr).sum()
        m1,m0=x[A].mean(),x[~A].mean(); v1,v0=x[A].var(),x[~A].var(); sX=np.sqrt((v1+v0)/2); smd=(mG-mR)/sX
        phiG=n*w*G*(x-mG)/(w*G).sum(); phiR=n*w*Rr*(x-mR)/(w*Rr).sum()
        psi1=n*G*((x-m1)**2-v1)/G.sum(); psi0=n*Rr*((x-m0)**2-v0)/Rr.sum()
        IF=(phiG-phiR)/sX-smd*((psi1+psi0)/2/(2*sX))/sX; ex|=abs(smd)>z*np.sqrt(np.var(IF,ddof=1)/n)
    return ex
h={"logit W1W2,W1^2":0,"gbm W1,W2":0}
for r in range(R):
    W=rng.normal(size=(n,2)); pi=1/(1+np.exp(-(-1+.8*W[:,0]+.8*W[:,1]))); A=(rng.random(n)<pi)
    s=np.empty(n); g=np.empty(n)
    for tr,te in KFold(10,shuffle=True,random_state=r).split(W):
        s[te]=LogisticRegression(C=np.inf,max_iter=1000).fit(W[tr],A[tr]).predict_proba(W[te])[:,1]
        if r<int(sys.argv[3]): g[te]=HistGradientBoostingClassifier(max_iter=100).fit(W[tr],A[tr]).predict_proba(W[te])[:,1]
    h["logit W1W2,W1^2"]+=anyx(s,A,(W[:,0]*W[:,1],W[:,0]**2))
    if r<int(sys.argv[3]): h["gbm W1,W2"]+=anyx(g,A,(W[:,0],W[:,1]))
print(R, {k:(v/(R if k.startswith("logit") else int(sys.argv[3]))) for k,v in h.items()})
