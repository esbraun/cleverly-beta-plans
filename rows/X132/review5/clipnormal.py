# review 5: bignormal.py with an optional fixed bound (argv[5]); prints the centre's size
# Null-form normal reference centred at the plug-in H0 mean (A_i -> s_i in the Hajek sums),
# L0 oracle, clipped weights at the automatic bound; rows W1,W2,W1*W2,W1^2 (m=4) or
# those plus 16 null covariates (m=20). Any-row finding rate at Bonferroni 0.05/m.
import sys, numpy as np
from scipy.stats import norm
R=int(sys.argv[1]); n=int(sys.argv[2]); m_t=int(sys.argv[3]); rng=np.random.default_rng(int(sys.argv[4]))
lo=float(sys.argv[5]) if len(sys.argv)>5 else 5/(np.sqrt(n)*np.log(n)); hit=0; hit0=0; cmax=0; csh=0
for r in range(R):
    W=rng.normal(size=(n,2+(16 if m_t==20 else 0))); s=1/(1+np.exp(-(-1+.8*W[:,0]+.8*W[:,1]))); A=rng.random(n)<s
    sc=np.clip(s,lo,1-lo); w1=1/sc; w0=1/(1-sc); G=A.astype(float); Rr=1-G
    X=np.column_stack([W[:,0],W[:,1],W[:,0]*W[:,1],W[:,0]**2]+[W[:,j] for j in range(2,W.shape[1])])
    m=X.shape[1]; z=norm.ppf(1-0.05/(2*m))
    SG=(w1*G).sum(); SR=(w0*Rr).sum(); N1=G.sum(); N0=Rr.sum()
    mG=(w1*G)@X/SG; mR=(w0*Rr)@X/SR; m1=G@X/N1; m0=Rr@X/N0
    v1=G@(X*X)/N1-m1**2; v0=Rr@(X*X)/N0-m0**2; sX=np.sqrt((v1+v0)/2); d=(mG-mR)/sX
    cen=((w1*s)@X/(w1*s).sum()-(w0*(1-s))@X/(w0*(1-s)).sum())/sX
    I1=(n*w1[:,None]*(X-mG)/SG)/sX-d*(n*((X-m1)**2-v1)/N1)/2/(2*sX)/sX
    I0=(-n*w0[:,None]*(X-mR)/SR)/sX-d*(n*((X-m0)**2-v0)/N0)/2/(2*sX)/sX
    c=s[:,None]*I1+(1-s[:,None])*I0; se=np.sqrt((s[:,None]*(I1-c)**2+(1-s[:,None])*(I0-c)**2).sum(0))/n
    cmax=max(cmax,float(np.abs(cen/se).max())); csh+=np.mean((s<lo)|(s>1-lo))/R
    hit+=np.any(np.abs(d-cen)>z*se); hit0+=np.any(np.abs(d)>z*se)
a=hit/R; print(f"n={n} m={m} R={R}: centred-at-plug-in any finding {a:.4f} (se {np.sqrt(a*(1-a)/R):.4f}); centred at 0 {hit0/R:.4f}; max|centre/se| {cmax:.3f}; clipped share {csh:.4f}; lo {lo:.4g}")
