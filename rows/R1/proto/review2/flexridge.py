# Population limit of FLEX as the plan declares it (logistic on the tensor cubic B-spline basis of
# the ECDF-transformed W1, W2, crossed with W3 cells and with the arm, k(n)=max(3,floor(n^(1/5))+1)
# interior knots, ridge penalty 1e-3 n, i.e. 1e-3 per observation) on DL-point and NA:
# ||Qbar-Q0|| per arm, plug-in arm bias, and the Cauchy-Schwarz cap on the direct remainder with a
# representer error of 0.17 relative, in SD units at n.
import os, numpy as np
os.chdir('/home/user/cleverly-beta-plans/rows/R1/proto/rev2')
exec(open('dense.py').read().split("for law,(lg,lq)")[0])
def ridge(B,y,w,lam):
    beta=np.zeros(B.shape[1])
    for _ in range(60):
        p=ex(B@beta); H=(B*(w*p*(1-p))[:,None]).T@B+2*lam*np.eye(B.shape[1]); s=B.T@(w*(y-p))-2*lam*beta
        st=np.linalg.solve(H,s); beta+=st
        if np.max(np.abs(st))<1e-10: break
    return ex(B@beta)
for law in ("DL","NA"):
    lg,lq=LAWS[law]; g1=ex(lg()); Q=lambda A: ex(lq(A)); Q1,Q0=Q(1),Q(0); ate=np.sum(pw*(Q1-Q0))
    V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
    for n in (1000,2000,4000):
        k=max(3,int(n**0.2)+1); D=dense(k)
        for lamname,lam in (("1e-3/2 (sum-loss form lam*n*|b|^2 as in cost4)",0.5e-3),):
            out=[]; plug=0; cap=0
            for A,pa in ((1,g1),(0,1-g1)):
                w=pw*pa; Qb=ridge(D,Q(A),w,lam); e=np.sqrt(np.sum(w*(Qb-Q(A))**2)); a0n=np.sqrt(np.sum(w/pa**2))
                pb=np.sum(pw*(Qb-Q(A))); plug+= pb if A==1 else -pb; cap+=0.17*a0n*e; out.append(f"arm{A} ||Qbar-Q0||={e:.4f} plug-in bias={pb:+.4f}")
            sd=np.sqrt(V/n)
            print(f"{law} n={n} k={k} p/arm={D.shape[1]}: "+"; ".join(out)+f" | ATE plug-in bias={plug/sd:+.2f} SD; CS cap on direct remainder={cap/sd:.2f} SD")
