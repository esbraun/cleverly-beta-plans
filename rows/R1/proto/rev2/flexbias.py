# Limit bias of the rev-1 additive sieve paired with FLEX (population logistic fit on the
# tensor spline basis crossed with A and W3) on law NA, at FLEX knot counts 0 (bilinear) .. 2.
import numpy as np
exec(open('dense.py').read().split("for law,(lg,lq)")[0])
lg,lq=LAWS["NA"]; g1=ex(lg()); Q=lambda A: ex(lq(A))
Q1,Q0=Q(1),Q(0);ate=np.sum(pw*(Q1-Q0)); V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
def fitlogit(B,y,w):
    beta=np.zeros(B.shape[1])
    for _ in range(50):
        p=ex(B@beta); H=(B*(w*p*(1-p))[:,None]).T@B+1e-10*np.eye(B.shape[1]); s=B.T@(w*(y-p)); beta+=np.linalg.solve(H,s)
    return ex(B@beta)
for k in (1,2,3):
    D=dense(k); tot=0
    for A,pa in ((1,g1),(0,1-g1)):
        w=pw*pa; Qb=fitlogit(D,Q(A),w)  # arm-specific tensor fit = full crossing with A
        abar=proj(additive(8),1/pa,w); ba=np.sum(w*(abar-1/pa)*(Q(A)-Qb)); tot+= ba if A==1 else -ba
        qerr=np.sqrt(np.sum(w*(Qb-Q(A))**2))
    print(f"FLEX k={k}: ||Qbar-Q0||={qerr:.2e}  additive-sieve ATE limit bias/SD@4000={tot/np.sqrt(V/4000):+.4f}")
