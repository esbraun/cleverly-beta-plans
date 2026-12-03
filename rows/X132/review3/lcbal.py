# Clustered null-form normal reference for the clipped Hajek SMD on LC (200 clusters of 10, sigma_b),
# oracle marginal score; rows W1,W2 (m=2) and W1,W2,W1*W2,W1^2 (m=4). Plan 2.7 "Clusters" formula.
import sys, numpy as np
from scipy.stats import norm
R=int(sys.argv[1]); sb=float(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3]))
C,k=200,10; n=C*k; lo=5/(np.sqrt(n)*np.log(n)); cl=np.repeat(np.arange(C),k)
gx,gw=np.polynomial.hermite_e.hermegauss(40); gw=gw/gw.sum()
hit={2:0,4:0}; hitd={2:0,4:0}
for r in range(R):
    W=rng.normal(size=(n,2)); lp=-1+.8*W[:,0]+.8*W[:,1]; b=rng.normal(0,sb,C)[cl]
    A=rng.random(n)<1/(1+np.exp(-(lp+b)))
    s=(1/(1+np.exp(-(lp[:,None]+sb*gx[None,:]))))@gw
    sc=np.clip(s,lo,1-lo); w1=1/sc; w0=1/(1-sc); G=A.astype(float); Rr=1-G
    SG=(w1*G).sum(); SR=(w0*Rr).sum(); N1=G.sum(); N0=Rr.sum()
    t=[];td=[]
    for x in (W[:,0],W[:,1],W[:,0]*W[:,1],W[:,0]**2):
        mG=(w1*G*x).sum()/SG; mR=(w0*Rr*x).sum()/SR
        m1,m0=x[A].mean(),x[~A].mean(); v1,v0=x[A].var(),x[~A].var(); sX=np.sqrt((v1+v0)/2); smd=(mG-mR)/sX
        I1=(n*w1*(x-mG)/SG)/sX - smd*(n*((x-m1)**2-v1)/N1)/2/(2*sX)/sX
        I0=(-n*w0*(x-mR)/SR)/sX - smd*(n*((x-m0)**2-v0)/N0)/2/(2*sX)/sX
        c=s*I1+(1-s)*I0; e=np.where(A,I1,I0)-c
        diag=np.sum(s*(I1-c)**2+(1-s)*(I0-c)**2)
        cs=np.bincount(cl,e); cross=np.sum(cs**2)-np.sum(e**2)
        V=diag+cross
        t.append(smd/np.sqrt(V)*n if V>0 else np.nan); td.append(smd/np.sqrt(diag)*n)
    t=np.abs(np.array(t)); td=np.abs(np.array(td))
    for m in (2,4):
        z=norm.ppf(1-0.05/(2*m)); hit[m]+=np.any(t[:m]>z); hitd[m]+=np.any(td[:m]>z)
for m in (2,4):
    a=hit[m]/R; print(f"sb={sb} m={m} clustered-normal any finding {a:.4f} (se {np.sqrt(a*(1-a)/R):.4f}); diag only {hitd[m]/R:.4f}")
