# D-Qwrong on law NA with the default learner (cosine tensor, scalar penalty, fixed c1): per-arm and
# ATE remainder E[(alpha_hat-alpha0)(Q0-Qbar)] (raw), against one quarter of C-additive's exact
# limit raw bias per estimand (ey1 0.01060, ey0 0.02850, ate 0.03910), plus the 99% MC half-width
# of the bias estimate at R = 3,200 from the efficient SD.
import os, sys, numpy as np
from scipy.optimize import minimize
os.chdir('/home/user/cleverly-beta-plans/rows/R1/proto/rev2')
exec(open('scalarpen.py').read().split("for n in (1000,4000):")[0])
c1=float(sys.argv[1]); R=int(sys.argv[2])
Q=lambda A: ex(lq(A)); Q1,Q0=Q(1),Q(0); ate=np.sum(pw*(Q1-Q0))
V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
V1=np.sum(pw*((Q1-np.sum(pw*Q1))**2+Q1*(1-Q1)/g1)); V0=np.sum(pw*((Q0-np.sum(pw*Q0))**2+Q0*(1-Q0)/(1-g1)))
X=lambda A: np.column_stack([np.ones_like(W1),np.full_like(W1,A),W1,W2,W3])
def nll(beta):
    s=0
    for A,pa in ((1,g1),(0,1-g1)):
        p=ex(X(A)@beta);y=Q(A); s-=np.sum(pw*pa*(y*np.log(p)+(1-y)*np.log(1-p)))
    return s
beta=minimize(nll,np.zeros(5),method='BFGS').x; Qb={1:ex(X(1)@beta),0:ex(X(0)@beta)}
def add_dict(X,ref,k=8):
    a1=ecdf(ref[:,0],X[:,0]); a2=ecdf(ref[:,1],X[:,1]); w3=X[:,2]
    return np.column_stack([np.ones(len(X)),a1,a2,w3,bs(a1,k)[:,1:],bs(a2,k)[:,1:],a1*a2,a1*w3,a2*w3])
thr={'ey1':0.0106/4,'ey0':0.0285/4,'ate':0.0391/4}
for n in (1000,2000,4000):
    m=int(0.9*n); J=max(4,int(m**0.2)); out={'ey1':[],'ey0':[],'ate':[]}
    for r in range(R):
        W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)])
        g=ex(0.2+0.5*W[:,0]-0.4*W[:,1]+1.6*W[:,0]*W[:,1]*(2*W[:,2]-1)); A=rng.binomial(1,g)
        Bs=add_dict(W,W); Bq=add_dict(Wq,W); t={}
        for arm,pa in ((1,g1),(0,1-g1)):
            ah=Bq@fit_scalar(Bs*(A==arm)[:,None],Bs,c1,ell(m))
            t[arm]=np.sum(pw*pa*(ah-1/pa)*(Q(arm)-Qb[arm]))
        out['ey1'].append(t[1]); out['ey0'].append(-t[0]); out['ate'].append(t[1]-t[0])
    hw={'ey1':2.576*np.sqrt(V1/n/3200),'ey0':2.576*np.sqrt(V0/n/3200),'ate':2.576*np.sqrt(V/n/3200)}
    print(f"C-additive c1={c1} n={n} J={J}: "+"; ".join(f"{k} bias={np.mean(v):+.5f}±{np.std(v)/np.sqrt(R):.5f} UB~{abs(np.mean(v))+hw[k]:.5f} vs thr {thr[k]:.5f}" for k,v in out.items()))
