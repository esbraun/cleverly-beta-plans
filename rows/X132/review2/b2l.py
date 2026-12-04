# B2L/C3b: rate at which any W1, W2 Bonferroni interval of the clipped IPW SMD excludes 0,
# on 10-fold cross-fitted unpenalized logistic fits (L0: p=2; LH: 2 informative + 16 null).
import sys, numpy as np
from scipy.stats import norm, beta, binom
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold
def ub(k,R,c=0.99): return np.where(k==R,1.0,beta.ppf(c,k+1,R-k))
def pu(R,ceil,p):
    k=np.arange(R+1); return binom.pmf(k,R,p)[ub(k,R)<=ceil].sum()
print("B2L pass prob R=2000 ceil .075:",[(p,round(pu(2000,.075,p),4)) for p in (.05,.055,.06)])
print("B2  pass prob R=3200 ceil .075:",[(p,round(pu(3200,.075,p),4)) for p in (.05,.055,.06)])
R=int(sys.argv[1]); extra=int(sys.argv[2]); n=2000; rng=np.random.default_rng(int(sys.argv[3]))
lo=5/(np.sqrt(n)*np.log(n)); z=norm.ppf(1-0.05/4); hits=0; oracle_hits=0
for r in range(R):
    W=rng.normal(size=(n,2+extra)); pi=1/(1+np.exp(-(-1+.8*W[:,0]+.8*W[:,1]))); A=(rng.random(n)<pi)
    s=np.empty(n)
    for tr,te in KFold(10,shuffle=True,random_state=r).split(W):
        s[te]=LogisticRegression(C=np.inf,max_iter=1000).fit(W[tr],A[tr]).predict_proba(W[te])[:,1]
    for score,tag in ((s,"fit"),(pi,"oracle")):
        sc=np.clip(score,lo,1-lo); w=np.where(A,1/sc,1/(1-sc)); G=A.astype(float); Rr=1-G
        excl=False
        for j in (0,1):
            x=W[:,j]; mG=(w*G*x).sum()/(w*G).sum(); mR=(w*Rr*x).sum()/(w*Rr).sum()
            m1,m0=x[A].mean(),x[~A].mean(); v1,v0=x[A].var(),x[~A].var(); sX=np.sqrt((v1+v0)/2)
            smd=(mG-mR)/sX
            phiG=n*w*G*(x-mG)/(w*G).sum(); phiR=n*w*Rr*(x-mR)/(w*Rr).sum()
            psi1=n*G*((x-m1)**2-v1)/G.sum(); psi0=n*Rr*((x-m0)**2-v0)/Rr.sum()
            IFs=(psi1+psi0)/2/(2*sX); IF=(phiG-phiR)/sX-smd*IFs/sX
            se=np.sqrt(np.var(IF,ddof=1)/n)
            excl|= abs(smd)>z*se
        if tag=="fit": hits+=excl
        else: oracle_hits+=excl
print(f"extra={extra} R={R}: learned any-excludes-0 rate {hits/R:.4f}; oracle {oracle_hits/R:.4f}")
