# Law NA: analytic both-wrong limit bias (main-terms logistic g and Q), and the plug-in-only SE ratio.
import numpy as np
exec(open('dense.py').read().split("for law,(lg,lq)")[0])
lg,lq=LAWS["NA"]; g1=ex(lg()); Q=lambda A: ex(lq(A))
Q1,Q0=Q(1),Q(0); ate=np.sum(pw*(Q1-Q0))
V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
V1=np.sum(pw*((Q1-np.sum(pw*Q1))**2+Q1*(1-Q1)/g1)); V0=np.sum(pw*((Q0-np.sum(pw*Q0))**2+Q0*(1-Q0)/(1-g1)))
Xg=np.column_stack([np.ones_like(W1),W1,W2,W3])
b=np.zeros(4)
for _ in range(50):
    p=ex(Xg@b); H=(Xg*(pw*p*(1-p))[:,None]).T@Xg; b+=np.linalg.solve(H,Xg.T@(pw*(g1-p)))
gb=ex(Xg@b)
from scipy.optimize import minimize
X=lambda A: np.column_stack([np.ones_like(W1),np.full_like(W1,A),W1,W2,W3])
def nll(beta):
    s=0
    for A,pa in ((1,g1),(0,1-g1)):
        p=ex(X(A)@beta);y=Q(A); s-=np.sum(pw*pa*(y*np.log(p)+(1-y)*np.log(1-p)))
    return s
beta=minimize(nll,np.zeros(5),method='BFGS').x
b1=np.sum(pw*g1*(1/gb-1/g1)*(Q1-ex(X(1)@beta))); b0=np.sum(pw*(1-g1)*(1/(1-gb)-1/(1-g1))*(Q0-ex(X(0)@beta)))
for n in (2000,4000):
    print(f"n={n}: analytic both-wrong ate/SD={(b1-b0)/np.sqrt(V/n):+.3f} ey1/SD={b1/np.sqrt(V1/n):+.3f} ey0/SD={b0/np.sqrt(V0/n):+.3f}")
vplug=np.sum(pw*(Q1-Q0-ate)**2); print("plug-in-only SE ratio (ATE):",np.sqrt(vplug/V).round(3), "gbar range",gb.min().round(3),gb.max().round(3))
