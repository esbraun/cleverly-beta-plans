# Rev-3 S2 law (review N4): every node binary, PSU dependence through a PSU-level binary V and the
# stratum-group indicator S, and an effect that changes sign with V and moves with S, so that the
# PSU totals of the efficient curve vary within and between strata. Oracle curves of the
# always- minus never-treat contrast; IID/stratified and cluster/stratified SE ratios at L=31,
# n_h=2, m=20, gamma=0.8. P(V=1) moves with the stratum, from 0.05 to 0.95, so strata explain part
# of V. Run: python r3_s2law.py
import numpy as np
from scipy.special import expit
rng=np.random.default_rng(3)
L=31; M=200; m=20; gam=0.8
def law(cV,cS):
    def g1(w,v,s): return expit(-0.2+0.5*w+0.4*v+0.3*s)
    def pl(a1,w,v,s): return expit(-0.3+0.5*w+0.3*v+0.3*s+a1*(0.4+cV*(2*v-1)))
    def g2(a1,l,w,v,s): return expit(-0.2+1.0*a1+0.5*l+0.3*w+0.4*v)
    def q2(a1,l,a2,w,v,s): return expit(-0.3+0.5*w+0.7*l+0.3*v+0.3*s+a1*0.4*(2*v-1)*cV/2+a2*(0.3+cV*(2*v-1)+cS*(2*s-1)))
    return g1,pl,g2,q2
def draw(cV,cS):
    g1,pl,g2,q2=law(cV,cS); P=[];Wt=[];Dd=[]
    for h in range(L):
        s=float(h>=L/2)
        for j in range(2):
            v=rng.binomial(1,0.05+0.9*h/(L-1)); W=rng.binomial(1,.5,M)
            A1=rng.binomial(1,g1(W,v,s)); L1=rng.binomial(1,pl(A1,W,v,s)); A2=rng.binomial(1,g2(A1,L1,W,v,s)); Y=rng.binomial(1,q2(A1,L1,A2,W,v,s))
            p=np.exp(gam*W); p/=p.sum(); idx=rng.choice(M,size=m,p=p); wt=0.5/(m*p[idx])
            w=W[idx]; a1=A1[idx]; l=L1[idx]; a2=A2[idx]; y=Y[idx]; D=0
            for a,sg in ((1,1),(0,-1)):
                G1=g1(w,v,s) if a else 1-g1(w,v,s)
                G2=g2(a,l,w,v,s) if a else 1-g2(a,l,w,v,s)
                Q2=q2(a,l,a,w,v,s); Q1=pl(a,w,v,s)*q2(a,1,a,w,v,s)+(1-pl(a,w,v,s))*q2(a,0,a,w,v,s)
                I1=(a1==a); I2=I1&(a2==a)
                D=D+sg*(I2/(G1*G2)*(y-Q2)+I1/G1*(Q2-Q1)+Q1)
            P.append(np.full(m,2*h+j)); Wt.append(wt); Dd.append(D)
    psu=np.concatenate(P); w=np.concatenate(Wt); D=np.concatenate(Dd)
    n=len(w); psi=np.sum(w*D)/w.sum(); IC=n*w/w.sum()*(D-psi); S=np.bincount(psu,IC); J=len(S)
    return np.var(IC,ddof=1)/n, J*np.var(S,ddof=1)/n**2, np.sum((S[0::2]-S[1::2])**2)/n**2
for cV,cS in ((1.5,0.5),(2.0,0.5),(2.0,1.0)):
    r=np.array([draw(cV,cS) for _ in range(200)])
    print(f"cV={cV} cS={cS}: iid/str {np.sqrt(r[:,0].mean()/r[:,2].mean()):.3f}  cl/str {np.sqrt(r[:,1].mean()/r[:,2].mean()):.3f}")
