# Balance-interval size on oracle (or learned) scores under four variance forms.
# emp: var(IF)/n (rev 2). hc: IF_i/(1-h_i) with h_i the row's Hajek weight share in its arm.
# nullc: conditional variance of the IF given W under A ~ Bernoulli(s), arms enumerated.
# nulle: E[IF^2 | W] under the same law (no centring).
import sys, numpy as np
from scipy.stats import norm
R=int(sys.argv[1]); n=int(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3])); pnull=int(sys.argv[4]); extra=int(sys.argv[5])
learn=sys.argv[6] if len(sys.argv)>6 else "oracle"
lo=5/(np.sqrt(n)*np.log(n)); forms=("emp","hc","nullc","nulle")
hits={f:0 for f in forms}; e1={f:0 for f in forms}; sm=[]; ses={f:[] for f in forms}
if learn!="oracle":
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
for r in range(R):
    W=rng.normal(size=(n,2+pnull)); pi=1/(1+np.exp(-(-1+.8*W[:,0]+.8*W[:,1]))); A=rng.random(n)<pi
    if learn=="oracle": s=pi
    else:
        s=np.empty(n); f=rng.permutation(n)%10
        for k in range(10):
            tr=f!=k
            mdl=LogisticRegression(C=np.inf,max_iter=2000) if learn=="logit" else HistGradientBoostingClassifier()
            s[~tr]=mdl.fit(W[tr],A[tr]).predict_proba(W[~tr])[:,1]
    sc=np.clip(s,lo,1-lo); w1=1/sc; w0=1/(1-sc); G=A.astype(float); Rr=1-G
    cols=[W[:,j] for j in range(W.shape[1])]
    if extra: cols+= [W[:,0]*W[:,1], W[:,0]**2]
    m=len(cols); z=norm.ppf(1-0.05/(2*m)); ex={f:False for f in forms}
    SG=(w1*G).sum(); SR=(w0*Rr).sum(); N1=G.sum(); N0=Rr.sum()
    for j,x in enumerate(cols):
        mG=(w1*G*x).sum()/SG; mR=(w0*Rr*x).sum()/SR
        m1,m0=x[A].mean(),x[~A].mean(); v1,v0=x[A].var(),x[~A].var(); sX=np.sqrt((v1+v0)/2); smd=(mG-mR)/sX
        I1=(n*w1*(x-mG)/SG)/sX - smd*(n*((x-m1)**2-v1)/N1)/2/(2*sX)/sX
        I0=(-n*w0*(x-mR)/SR)/sX - smd*(n*((x-m0)**2-v0)/N0)/2/(2*sX)/sX
        IF=np.where(A,I1,I0)
        h=np.where(A,w1/SG,w0/SR)
        c=s*I1+(1-s)*I0
        V={"emp":np.var(IF,ddof=1)/n,
           "hc":np.var(IF/(1-h),ddof=1)/n,
           "nullc":np.mean(s*(I1-c)**2+(1-s)*(I0-c)**2)/n,
           "nulle":np.mean(s*I1**2+(1-s)*I0**2)/n}
        for f in forms:
            se=np.sqrt(V[f]); ex[f]|=abs(smd)>z*se
            if j==0: e1[f]+=abs(smd)>1.959964*se; ses[f].append(se)
        if j==0: sm.append(smd)
    for f in forms: hits[f]+=ex[f]
sd=np.std(sm)
print(f"{learn} n={n} pnull={pnull} extra={extra} m={m} R={R}")
for f in forms:
    a=hits[f]/R
    print(f"  {f:6s} any-excludes-0 {a:.4f} (se {np.sqrt(a*(1-a)/R):.4f}); W1 at 0.05 {e1[f]/R:.4f}; SE ratio mean {np.mean(ses[f])/sd:.3f} median {np.median(ses[f])/sd:.3f}")
