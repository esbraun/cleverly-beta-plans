# Cornish-Fisher-corrected per-row null-form rejection at 0.05/(2m) two-sided, oracle L0, rows W1,W2,W1*W2,W1^2 (m=4).
import sys, numpy as np
from scipy.stats import norm
R=int(sys.argv[1]); n=int(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3])); lo=5/(np.sqrt(n)*np.log(n))
z=norm.ppf(1-0.05/8); rej=np.zeros(4); anyr=0; skew=[[] for _ in range(4)]; gs=[[] for _ in range(4)]
for r in range(R):
    W=rng.normal(size=(n,2)); s=1/(1+np.exp(-(-1+.8*W[:,0]+.8*W[:,1]))); A=rng.random(n)<s
    sc=np.clip(s,lo,1-lo); w1=1/sc; w0=1/(1-sc); G=A.astype(float); Rr=1-G
    SG=(w1*G).sum(); SR=(w0*Rr).sum(); N1=G.sum(); N0=Rr.sum(); ex=False
    for j,x in enumerate((W[:,0],W[:,1],W[:,0]*W[:,1],W[:,0]**2)):
        mG=(w1*G*x).sum()/SG; mR=(w0*Rr*x).sum()/SR
        m1,m0=x[A].mean(),x[~A].mean(); v1,v0=x[A].var(),x[~A].var(); sX=np.sqrt((v1+v0)/2); smd=(mG-mR)/sX
        I1=(n*w1*(x-mG)/SG)/sX - smd*(n*((x-m1)**2-v1)/N1)/2/(2*sX)/sX
        I0=(-n*w0*(x-mR)/SR)/sX - smd*(n*((x-m0)**2-v0)/N0)/2/(2*sX)/sX
        c=s*I1+(1-s)*I0; V=np.sum(s*(I1-c)**2+(1-s)*(I0-c)**2); se=np.sqrt(V)/n
        g=np.sum(s*(I1-c)**3+(1-s)*(I0-c)**3)/V**1.5
        qh=z+(z*z-1)*g/6; ql=-z+(z*z-1)*g/6
        t=smd/se; rr=(t>qh) or (t<ql); rej[j]+=rr; ex|=rr; skew[j].append(t); gs[j].append(g)
    anyr+=ex
print(f"n={n} R={R} per-row at 0.0125: {np.round(rej/R,4)}; any {anyr/R:.4f}")
for j in range(4):
    t=np.array(skew[j]); print(f"  row {j}: gamma {np.mean(gs[j]):.3f} mean t {t.mean():.3f} sd {t.std():.3f} skew {((t-t.mean())**3).mean()/t.std()**3:.3f} ")
