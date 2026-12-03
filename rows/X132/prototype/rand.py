# Conditional randomization reference for the weighted SMD: given W, draw A* ~ Bernoulli(s) B times,
# recompute the clipped-weight Hajek SMD (spread recomputed), equal-tailed two-sided Monte Carlo
# p = min(1, 2 min((1+k_hi)/(B+1), (1+k_lo)/(B+1))); finding when p < 0.05/m. Reports any-row rate.
import sys, numpy as np
R=int(sys.argv[1]); n=int(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3])); pnull=int(sys.argv[4]); extra=int(sys.argv[5])
learn=sys.argv[6] if len(sys.argv)>6 else "oracle"; Bd=int(sys.argv[7]) if len(sys.argv)>7 else 2000
lo=5/(np.sqrt(n)*np.log(n))
if learn!="oracle":
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
def smd(Am, X, w1, w0):
    # Am: (B,n) 0/1 float; X: (n,p)
    G=Am; Rr=1-Am
    SG=G@w1; SR=Rr@w0; mG=(G*w1)@X/SG[:,None]; mR=(Rr*w0)@X/SR[:,None]
    N1=G.sum(1); N0=Rr.sum(1)
    m1=G@X/N1[:,None]; m0=Rr@X/N0[:,None]; v1=G@(X*X)/N1[:,None]-m1**2; v0=Rr@(X*X)/N0[:,None]-m0**2
    return (mG-mR)/np.sqrt((v1+v0)/2)
hits=0; t0=0
for r in range(R):
    W=rng.normal(size=(n,2+pnull)); pi=1/(1+np.exp(-(-1+.8*W[:,0]+.8*W[:,1]))); A=rng.random(n)<pi
    if learn=="oracle": s=pi
    else:
        s=np.empty(n); f=rng.permutation(n)%10
        for k in range(10):
            tr=f!=k
            mdl=LogisticRegression(C=np.inf,max_iter=2000) if learn=="logit" else HistGradientBoostingClassifier()
            s[~tr]=mdl.fit(W[tr],A[tr]).predict_proba(W[~tr])[:,1]
    cols=[W[:,j] for j in range(W.shape[1])]
    if extra: cols+=[W[:,0]*W[:,1],W[:,0]**2]
    X=np.column_stack(cols); m=X.shape[1]
    sc=np.clip(s,lo,1-lo); w1=1/sc; w0=1/(1-sc)
    B=max(Bd,int(np.ceil(40*m/0.05)))
    obs=smd(A[None,:].astype(float),X,w1,w0)[0]
    khi=np.zeros(m); klo=np.zeros(m)
    for b0 in range(0,B,500):
        bb=min(500,B-b0); As=(rng.random((bb,n))<s).astype(float)
        st=smd(As,X,w1,w0); khi+=(st>=obs).sum(0); klo+=(st<=obs).sum(0)
    p=np.minimum(1,2*np.minimum((1+khi)/(B+1),(1+klo)/(B+1)))
    hits+=(p<0.05/m).any(); t0+=p[0]<0.05
a=hits/R
print(f"rand {learn} n={n} pnull={pnull} extra={extra} m={m} R={R} B>={Bd}: any finding {a:.4f} (se {np.sqrt(a*(1-a)/R):.4f}); W1 at 0.05 {t0/R:.4f}")
