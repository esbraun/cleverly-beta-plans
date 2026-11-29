# Law NA, cell D-Qwrong: finite-sample bias term E[(alpha_hat - alpha0)(Q0 - Qbar)] of the rev-2
# dense direct representer (riesz_proto.py, c1 = 1/2, k(n) = max(0, floor(m^(1/5)) - 4), one training fold of 0.9 n rows) against the
# main-terms logistic Q limit, in SD units of the efficient ATE estimator; and alpha_hat's error.
import numpy as np, time
from scipy.optimize import minimize
exec(open('riesz_proto.py').read())
exec(open('dense.py').read().split("for law,(lg,lq)")[0].replace("def bs(","def bs_q(").replace("def dense(","def dense_q("))
lg,lq=LAWS["NA"]; g1=ex(lg()); Q=lambda A: ex(lq(A))
Q1,Q0=Q(1),Q(0); ate=np.sum(pw*(Q1-Q0)); V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
X=lambda A: np.column_stack([np.ones_like(W1),np.full_like(W1,A),W1,W2,W3])
def nll(beta):
    s=0
    for A,pa in ((1,g1),(0,1-g1)):
        p=ex(X(A)@beta);y=Q(A); s-=np.sum(pw*pa*(y*np.log(p)+(1-y)*np.log(1-p)))
    return s
beta=minimize(nll,np.zeros(5),method='BFGS').x; Qb1,Qb0=ex(X(1)@beta),ex(X(0)@beta)
Wq=np.column_stack([W1,W2,W3]); rng=np.random.default_rng(7)
for n in (500,1000,2000,4000):
    out=[];err=[];tt=[]
    for r in range(10):
        m=int(0.9*n); W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)])
        g=ex(0.2+0.5*W[:,0]-0.4*W[:,1]+1.6*W[:,0]*W[:,1]*(2*W[:,2]-1)); A=rng.binomial(1,g); k=max(0,int(m**0.2)-4)
        Bs=dense(W,W,k); Bq=dense(Wq,W,k); b=0
        for arm,pa,Qbar,Qt in ((1,g1,Qb1,Q1),(0,1-g1,Qb0,Q0)):
            t0=time.time(); rho=fit(Bs*(A==arm)[:,None],Bs,0.5); tt.append(time.time()-t0); ah=Bq@rho
            term=np.sum(pw*pa*(ah-1/pa)*(Qt-Qbar)); b+= term if arm==1 else -term
            if arm==1: err.append(np.sqrt(np.sum(pw*pa*(ah-1/pa)**2)/np.sum(pw/pa)))
        out.append(b)
    print(f"n={n} k={k} p={Bs.shape[1]}: bias term/SD={np.mean(out)/np.sqrt(V/n):+.3f} (mc se {np.std(out)/np.sqrt(len(out))/np.sqrt(V/n):.3f})  rel err alpha1={np.mean(err):.3f}  s/solve={np.mean(tt):.3f}")
