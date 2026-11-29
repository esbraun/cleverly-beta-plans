# Law NA, treated arm: relative L2(g) error of alpha_hat (riesz_proto.py) against alpha0 = 1/g
# under CNS tuning variants, one training sample of 0.9 n rows, evaluated on the quadrature grid.
import numpy as np
exec(open('riesz_proto.py').read())
exec(open('dense.py').read().split("for law,(lg,lq)")[0].replace("def bs(","def bs_q(").replace("def dense(","def dense_q("))
lg,lq=LAWS["NA"]; g1=ex(lg()); Wq=np.column_stack([W1,W2,W3]); rng=np.random.default_rng(3)
def fit2(B,Bstar,c1,add,center):
    s=np.sqrt(np.mean(B**2,0)); s[s==0]=1; B=B/s; Bstar=Bstar/s
    n,p=B.shape; G=B.T@B/n; M=Bstar.mean(0); rho=np.zeros(p); rho[0]=M[0]/G[0,0]
    r=c1/np.sqrt(n)*norm.ppf(1-0.1/(2*p))
    for _ in range(10):
        D=np.sqrt(np.mean((B*(B@rho)[:,None]-Bstar)**2,0))+add; pen=r*D; pen[0]*=0.1
        rho=lasso(G,M,pen,rho)
    return rho/s, np.mean(rho!=0)
for n in (1000,4000):
    m=int(0.9*n); W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)])
    g=ex(0.2+0.5*W[:,0]-0.4*W[:,1]+1.6*W[:,0]*W[:,1]*(2*W[:,2]-1)); A=rng.binomial(1,g); k=max(1,int(m**0.2))
    Bs=dense(W,W,k); Bq=dense(Wq,W,k)
    for c1,add in ((1,0.2),(0.5,0.2),(0.25,0.2),(0.1,0.2),(0.5,0.0)):
        rho,act=fit2(Bs*(A==1)[:,None],Bs,c1,add,False); ah=Bq@rho
        print(f"n={n} c1={c1} +{add}: rel err={np.sqrt(np.sum(pw*g1*(ah-1/g1)**2)/np.sum(pw/g1)):.3f} active share={act:.2f}")
