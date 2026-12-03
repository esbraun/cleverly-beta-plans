# On out-of-fold learned scores, compare the redraw (randomization) reference with the null-form
# normal reference on the same fits: per-row rejection at 0.05/(2m) and any-row finding.
# law L0: logit -1+.8W1+.8W2, rows W1,W2,W1*W2,W1^2 (m=4), main-terms logistic (size).
# law L2c: logit .3W1+.3W2+c W1W2, rows W1,W2,W1*W2 (m=3), main-terms logistic (detection).
import sys, numpy as np
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
law=sys.argv[1]; R=int(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3])); c=float(sys.argv[4]) if len(sys.argv)>4 else 0
n=2000; lo=5/(np.sqrt(n)*np.log(n))
def smd(Am,X,w1,w0):
    G=Am; Rr=1-Am
    SG=G@w1; SR=Rr@w0; mG=(G*w1)@X/SG[:,None]; mR=(Rr*w0)@X/SR[:,None]
    N1=G.sum(1); N0=Rr.sum(1)
    m1=G@X/N1[:,None]; m0=Rr@X/N0[:,None]; v1=G@(X*X)/N1[:,None]-m1**2; v0=Rr@(X*X)/N0[:,None]-m0**2
    return (mG-mR)/np.sqrt((v1+v0)/2)
rr=None; ra=0; nr=None; na=0
for r in range(R):
    W=rng.normal(size=(n,2))
    lp=(-1+.8*W[:,0]+.8*W[:,1]) if law=="L0" else (.3*W[:,0]+.3*W[:,1]+c*W[:,0]*W[:,1])
    A=rng.random(n)<1/(1+np.exp(-lp))
    s=np.empty(n); f=rng.permutation(n)%10
    for k in range(10):
        tr=f!=k; s[~tr]=LogisticRegression(C=np.inf,max_iter=2000).fit(W[tr],A[tr]).predict_proba(W[~tr])[:,1]
    cols=[W[:,0],W[:,1],W[:,0]*W[:,1]]+([W[:,0]**2] if law=="L0" else [])
    X=np.column_stack(cols); m=X.shape[1]; z=norm.ppf(1-0.05/(2*m))
    sc=np.clip(s,lo,1-lo); w1=1/sc; w0=1/(1-sc); Af=A.astype(float)
    obs=smd(Af[None,:],X,w1,w0)[0]
    B=max(2000,int(np.ceil(40*m/0.05))); khi=np.zeros(m); klo=np.zeros(m)
    for b0 in range(0,B,500):
        bb=min(500,B-b0); As=(rng.random((bb,n))<s).astype(float); st=smd(As,X,w1,w0)
        khi+=(st>=obs).sum(0); klo+=(st<=obs).sum(0)
    p=np.minimum(1,2*np.minimum((1+khi)/(B+1),(1+klo)/(B+1))); rj=p<0.05/m
    # null-form normal
    G=Af; Rr=1-G; SG=(w1*G).sum(); SR=(w0*Rr).sum(); N1=G.sum(); N0=Rr.sum(); nj=np.zeros(m,bool)
    for j in range(m):
        x=X[:,j]; mG=(w1*G*x).sum()/SG; mR=(w0*Rr*x).sum()/SR
        m1,m0=x[A].mean(),x[~A].mean(); v1,v0=x[A].var(),x[~A].var(); sX=np.sqrt((v1+v0)/2); d=(mG-mR)/sX
        I1=(n*w1*(x-mG)/SG)/sX-d*(n*((x-m1)**2-v1)/N1)/2/(2*sX)/sX
        I0=(-n*w0*(x-mR)/SR)/sX-d*(n*((x-m0)**2-v0)/N0)/2/(2*sX)/sX
        cc=s*I1+(1-s)*I0; se=np.sqrt(np.sum(s*(I1-cc)**2+(1-s)*(I0-cc)**2))/n; nj[j]=abs(d)>z*se
    rr=rj.astype(int) if rr is None else rr+rj; ra+=rj.any()
    nr=nj.astype(int) if nr is None else nr+nj; na+=nj.any()
print(f"{law} c={c} R={R} m={m}: redraw per-row {np.round(rr/R,4)} any {ra/R:.4f} | null-form normal per-row {np.round(nr/R,4)} any {na/R:.4f}")
