"""Coverage of the plan's interval on exact linear maps, Gaussian rows. JKn/BRR identical for pairs: sum_h (T1-T2)^2."""
import numpy as np
from scipy import stats
from cleverly.inference._projection_leverage import correct, ScorePiece, PooledCovariance
def run(J,per,thin,label,H=2,R=200000):
    psu=np.repeat(np.arange(J),per); n=psu.size; st=np.arange(J)//H
    v=np.isin(psu,thin).astype(float); X=np.column_stack([np.ones(n),v]); G=X.T@X/n
    M=np.eye(n)-X@np.linalg.solve(X.T@X,X.T); b=(np.linalg.inv(X.T@X)@X.T)[1]
    U=np.zeros((J,n)); F=np.zeros((J,n)); Z=(psu[:,None]==np.arange(J)).astype(float)
    for i in range(n):
        c=correct([ScorePiece(X[:,None,:],np.ones((n,1)),np.ones((n,1)),M[:,i][:,None],PooledCovariance(np.eye(1)),np.eye(2))],G,n,cluster=psu,divided=False)
        U[:,i]=Z.T@c.curve[:,1]/n; F[:,i]=Z.T@((M[:,i][:,None]*X@np.linalg.inv(G))[:,1])/n
    K1=float(c.design.deciding_dfs(np.array([[0,1.]]))[0]); d=J-J//H
    rng=np.random.default_rng(0); tot=np.zeros(4); s2=np.zeros(3)
    Dm=np.eye(J)-(st[:,None]==st)/H; f=np.sqrt(H/(H-1))
    A=f*Dm@U; B=f*Dm@F
    # exact Satterthwaite df of the corrected form under the working law
    S=A@A.T; sat=np.trace(S)**2/np.sum(S*S); Sf=B@B.T; satf=np.trace(Sf)**2/np.sum(Sf*Sf)
    cov=np.zeros(3)
    for _ in range(R//10000):
        y=rng.normal(size=(n,10000)); e=np.abs(b@y); vc=np.sum((A@y)**2,0); vf=np.sum((B@y)**2,0)
        cov+= [np.sum(e<=stats.t.ppf(.975,min(d,K1))*np.sqrt(vc)),np.sum(e<=stats.t.ppf(.975,min(d,K1))*np.sqrt(vf)),np.sum(e<=stats.t.ppf(.975,d)*np.sqrt(vf))]
    print(f"{label}: K-1={K1:.2f}, design df {d}; true df of the corrected form {sat:.2f}; SE ratio corrected {np.sqrt(np.trace(S)/(b@b)):.3f}, first-order {np.sqrt(np.trace(Sf)/(b@b)):.3f}; coverage: plan {cov[0]/R:.4f}, cap only {cov[1]/R:.4f}, main {cov[2]/R:.4f}")
run(80,3,np.arange(0,80,11)[:7],"7 thin units, each alone in its pair")
run(80,3,np.arange(4),"4 thin units filling 2 pairs")
run(80,3,np.arange(6),"6 thin units filling 3 pairs")
run(80,3,np.arange(8),"8 thin units filling 4 pairs")
run(80,3,np.arange(14),"14 thin units filling 7 pairs")
run(80,3,np.arange(8),"8 thin units, two strata of 4",H=4)
run(80,3,np.arange(4),"4 thin units, one stratum of 4",H=4)
