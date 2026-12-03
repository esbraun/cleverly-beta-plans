# B2 on oracle scores: rate any of W1, W2 Bonferroni (m=2) intervals of the clipped IPW SMD excludes 0,
# and per-covariate two-sided 0.05 rate and SE ratio; L0, n=2000, auto bound.
import sys, numpy as np
from scipy.stats import norm
R=int(sys.argv[1]); n=int(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3]))
lo=5/(np.sqrt(n)*np.log(n)); z=norm.ppf(1-0.05/4)
anyx=0; e1=0; smds=[]; ses=[]
for r in range(R):
    W=rng.normal(size=(n,2)); pi=1/(1+np.exp(-(-1+.8*W[:,0]+.8*W[:,1]))); A=(rng.random(n)<pi)
    sc=np.clip(pi,lo,1-lo); w=np.where(A,1/sc,1/(1-sc)); G=A.astype(float); Rr=1-G; ex=False
    for j in (0,1):
        x=W[:,j]; mG=(w*G*x).sum()/(w*G).sum(); mR=(w*Rr*x).sum()/(w*Rr).sum()
        m1,m0=x[A].mean(),x[~A].mean(); v1,v0=x[A].var(),x[~A].var(); sX=np.sqrt((v1+v0)/2)
        smd=(mG-mR)/sX
        phiG=n*w*G*(x-mG)/(w*G).sum(); phiR=n*w*Rr*(x-mR)/(w*Rr).sum()
        psi1=n*G*((x-m1)**2-v1)/G.sum(); psi0=n*Rr*((x-m0)**2-v0)/Rr.sum()
        IF=(phiG-phiR)/sX-smd*((psi1+psi0)/2/(2*sX))/sX; se=np.sqrt(np.var(IF,ddof=1)/n)
        ex|=abs(smd)>z*se
        if j==0: e1+=abs(smd)>1.959964*se; smds.append(smd); ses.append(se)
    anyx+=ex
smds=np.array(smds); ses=np.array(ses)
print(f"n={n} R={R}: any(W1,W2) excludes 0 at m=2: {anyx/R:.4f} (se {np.sqrt(anyx/R*(1-anyx/R)/R):.4f}); W1 at 0.05: {e1/R:.4f}; W1 SE ratio mean(se)/sd(smd) {ses.mean()/smds.std():.3f}; median se/sd {np.median(ses)/smds.std():.3f}")
