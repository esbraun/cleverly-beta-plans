# Limit bias of a logistic TMLE with main-terms Q on law NA, per arm, for representer alpha-bar
# (projection of alpha0 onto a dictionary): (a) the dense.py first-order formula E[(abar-a0)(Q0-Qbar)]
# that ignores the fluctuation, (b) the exact limit with the limiting epsilon solved from the score.
import os, numpy as np
from scipy.optimize import minimize, brentq
os.chdir('/home/user/cleverly-beta-plans/rows/R1/proto/rev2')
exec(open('cosine.py').read().split("for law in")[0])
lg,lq=LAWS["NA"]; g1=ex(lg()); Q=lambda A: ex(lq(A)); Q1,Q0=Q(1),Q(0); ate=np.sum(pw*(Q1-Q0))
V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
X=lambda A: np.column_stack([np.ones_like(W1),np.full_like(W1,A),W1,W2,W3])
def nll(beta):
    s=0
    for A,pa in ((1,g1),(0,1-g1)):
        p=ex(X(A)@beta);y=Q(A); s-=np.sum(pw*pa*(y*np.log(p)+(1-y)*np.log(1-p)))
    return s
beta=minimize(nll,np.zeros(5),method='BFGS').x
lgt=lambda p: np.log(p/(1-p))
def cosq(J):
    T=np.einsum('ni,nj->nij',cosb(u1,J),cosb(u2,J)).reshape(len(u1),-1); return np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
sd=np.sqrt(V/4000)
for name,q in (("additive k=8",additive(8)),("cosine J=4",cosq(4)),("cosine J=5",cosq(5)),("alpha0 (analytic)",None)):
    first=0; exact=0; line=[]
    for A,pa in ((1,g1),(0,1-g1)):
        a0=1/pa; ab=a0 if q is None else proj(q,a0,pw*pa); Qa=Q(A); Qb=ex(X(A)@beta)
        f=np.sum(pw*pa*(ab-a0)*(Qa-Qb))   # first-order, no fluctuation
        sc=lambda e: np.sum(pw*pa*ab*(Qa-ex(lgt(Qb)+e*ab)))
        e=brentq(sc,-5,5); bias=np.sum(pw*(ex(lgt(Qb)+e*ab)-Qa))
        s=1 if A==1 else -1; first+=s*f; exact+=s*bias; line.append(f"arm{A}: first={f:+.5f} exact={bias:+.5f} eps={e:+.3f}")
    print(f"{name:18s} ATE first-order raw={first:+.5f} ({first/sd:+.2f} SD@4000)  exact raw={exact:+.5f} ({exact/sd:+.2f} SD) | "+"; ".join(line))
