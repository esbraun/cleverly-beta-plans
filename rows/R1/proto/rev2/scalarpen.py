# Law NA, treated arm, tensor cosine sieve J = 4/5: relative L2(g) error of alpha_hat with the
# Appendix A loadings (riesz_proto.fit) against a scalar penalty r = l(n) c1 Phi^-1(1-0.1/2p)/sqrt(n)
# on unit-second-moment columns (the theorem configuration), 8 training samples per n.
import numpy as np
src=open('cosine.py').read().split("for law in")[0]; exec(src)
lg,lq=LAWS["NA"]; g1=ex(lg()); Wq=np.column_stack([W1,W2,W3]); rng=np.random.default_rng(11)
def fit_scalar(B,Bstar,c1,ell):
    s=np.sqrt(np.mean(B**2,0)); s[s==0]=1; B=B/s; Bstar=Bstar/s
    n,p=B.shape; G=B.T@B/n; M=Bstar.mean(0)
    r=ell*c1/np.sqrt(n)*norm.ppf(1-0.1/(2*p)); return lasso(G,M,np.full(p,r),np.zeros(p))/s
ell=lambda n: max(1.0,np.log(np.log(n))/np.log(np.log(1000)))
for n in (1000,4000):
    m=int(0.9*n); res={}
    for rep in range(8):
        W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)])
        g=ex(0.2+0.5*W[:,0]-0.4*W[:,1]+1.6*W[:,0]*W[:,1]*(2*W[:,2]-1)); A=rng.binomial(1,g)
        J=max(4,int(m**0.2)); Bs=cos_dense(W,W,J); Bq=cos_dense(Wq,W,J); B=Bs*(A==1)[:,None]
        for name,f in (("loaded c1=1",lambda: fit(B,Bs,1.0)),("loaded c1=1/2",lambda: fit(B,Bs,0.5)),
                       ("scalar c1=1",lambda: fit_scalar(B,Bs,1.0,ell(m))),("scalar c1=1/2",lambda: fit_scalar(B,Bs,0.5,ell(m))),
                       ("scalar c1=1/4",lambda: fit_scalar(B,Bs,0.25,ell(m)))):
            ah=Bq@f(); res.setdefault(name,[]).append(np.sqrt(np.sum(pw*g1*(ah-1/g1)**2)/np.sum(pw/g1)))
    print(n,"J",J,"; ".join(f"{k}: {np.mean(v):.3f}" for k,v in res.items()))
