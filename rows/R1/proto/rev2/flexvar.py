# Missing influence term of the additive sieve with a consistent parametric-sieve outcome (FLEX):
# psi_hat - psi0 ~ P_n[D + phi_c], phi_c = c' I^{-1} S_Q, c = E[(abar - alpha0) dQ/dbeta].
# SE ratio of the reported (D-only) SE = sqrt(Var D / Var(D + phi_c)).
import numpy as np
exec(open('dense.py').read().split("for law,(lg,lq)")[0])
for law in ("PL","NA"):
  lg,lq=LAWS[law]; g1=ex(lg()); Q=lambda A: ex(lq(A))
  Q1,Q0=Q(1),Q(0); ate=np.sum(pw*(Q1-Q0))
  for k in (1,2):
    D=dense(k); p=D.shape[1]
    # observed-data points: (W, A, Y) with prob pw * g_A * Q^Y(1-Q)^(1-Y)
    tot_phi=[]; Dlist=[]; probs=[]
    # build c and I per arm (arm-specific fits, block diagonal)
    phis={};
    for A,pa in ((1,g1),(0,1-g1)):
        w=pw*pa; qa=Q(A); I=(D*(w*qa*(1-qa))[:,None]).T@D
        abar=proj(additive(8),1/pa,w); c=(D*(w*(abar-1/pa)*qa*(1-qa))[:,None]).sum(0)
        coef=np.linalg.solve(I+1e-12*np.eye(p),c)   # phi_c(O) = (D coef)(Y - Q) on arm A rows
        phis[A]=D@coef
    # Var of D and of D+phi for ATE, by enumeration over A,Y
    m=0; vD=0; vT=0
    for A,pa in ((1,g1),(0,1-g1)):
        qa=Q(A); sgn=1 if A==1 else -1
        for Y,py in ((1,qa),(0,1-qa)):
            pr=pw*pa*py
            Dv=(Q1-Q0-ate)+sgn*(Y-qa)/pa
            ph=sgn*phis[A]*(Y-qa)
            vD+=np.sum(pr*Dv**2); vT+=np.sum(pr*(Dv+ph)**2)
    print(f"{law} FLEX k={k} p/arm={p}: Var D={vD:.3f} Var(D+phi)={vT:.3f} SE ratio={np.sqrt(vD/vT):.3f}")
