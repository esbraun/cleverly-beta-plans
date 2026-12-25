"""Exact expectation and coverage of the matched rule on a two-cell law. args none."""
import os; os.environ["OMP_NUM_THREADS"]="1"
import sys, numpy as np
from types import SimpleNamespace as NS
from scipy import stats
import cleverly.inference._projection_leverage as pl
from cleverly.inference._projection_leverage import correct, ScorePiece, PooledCovariance
from multiprocessing import Pool
def mult(kind,J,H,rng):
    st=np.arange(J)//H
    if kind=="JK1": M=np.where(np.eye(J)>0,0,J/(J-1)); return M,(J-1)/J
    if kind=="JKn": M=np.where(np.eye(J)>0,0,np.where(st[:,None]==st,H/(H-1),1.)); return M,(H-1)/H
    if kind=="BRR":
        from scipy.linalg import hadamard
        h=hadamard(64)[:,1:J//2+1]; return np.array([[2.*((g%2==0)==(h[r][g//2]>0)) for r in range(64)] for g in range(J)]),1/64
    R=200; M=np.zeros((J,R))
    for h in range(J//H): M[H*h:H*h+H]=rng.multinomial(H-1,[1/H]*H,size=R).T*H/(H-1)
    return M,1/R
def run(a):
    kind,H,thin,label,icc,uneq,flat=a
    J=80; rng=np.random.default_rng(1); per=np.full(J,6)
    if uneq: per=rng.integers(2,13,J)
    psu=np.repeat(np.arange(J),per); n=psu.size; v=np.isin(psu,thin).astype(float); X=np.column_stack([np.ones(n),v]); G=X.T@X/n
    P=np.linalg.solve(X.T@X,X.T); Mr=np.eye(n)-X@P; b=P[1]
    M,sc=mult(kind,J,H,rng); rw=NS(multipliers=M[psu],scale=sc,rscales=np.ones(M.shape[1]),mse=True)
    # unit maps are linear in residual y: T_g = map_g X_g'e_g ; the curve is linear in residuals given design
    def curve(res): return correct([ScorePiece(X[:,None,:],np.ones((n,1)),np.ones((n,1)),res[:,None],PooledCovariance(np.eye(1)),np.eye(2))],G,n,cluster=psu,replicates=rw)
    if flat:
        old=pl._unit_roots; pl._unit_roots=lambda V,Pp,T:(np.broadcast_to(np.eye(T.shape[0]),V.shape).copy(),*old(V,Pp,T)[1:])
    c=curve(np.ones(n)); W=c.curve[:,1]  # W_i = coefficient on residual i (score = X_i * res_i)
    if flat: pl._unit_roots=old
    df=float(c.design.deciding_dfs(np.array([[0,1.]]))[0])
    L=(M-1)*np.sqrt(sc); Z=(psu[:,None]==np.arange(J)).astype(float)
    F=(L.T@Z.T)*W/n@Mr
    ratio=np.sum(F*F)/(b@b); cov=0; R=60000; e2=v2=0
    for _ in range(12):
        y=rng.normal(size=(n,R//12)); 
        if icc: y=y*np.sqrt(1-icc)+np.sqrt(icc)*rng.normal(size=(J,R//12))[psu]
        e=b@y; vv=np.sum((F@y)**2,0); cov+=np.sum(np.abs(e)<=stats.t.ppf(.975,df)*np.sqrt(vv)); e2+=np.sum(e*e); v2+=vv.sum()
    return f"{kind:5s}{label:28s} icc={icc} uneq={uneq} {'flat' if flat else 'unit'} E/V={ratio:.4f} df={df:6.2f} cov={cov/R:.4f} ratio={np.sqrt(v2/e2):.3f}"
if __name__=="__main__":
    LAY=[("JKn",2,np.arange(0,80,11)[:7],"7 alone in pair"),("JKn",2,np.arange(4),"4 filling 2 pairs"),("JKn",2,np.arange(8),"8 filling 4 pairs"),("JKn",4,np.arange(8),"8 in two strata of 4"),("JKn",4,np.arange(4),"4 in one stratum of 4"),("BRR",2,np.arange(8),"8 filling 4 pairs"),("JK1",2,np.arange(7),"7"),("boot",4,np.arange(0,80,11)[:7],"7 apart, 200 draws"),("boot",4,np.arange(8),"8 in two strata"),("JKn",2,np.array([0,1,2,5,9,14,21,30]),"8 mixed"),("JK1",2,np.arange(40),"40 dense")]
    jobs=[(*l,icc,u,fl) for l in LAY for icc,u in ((0,0),(0,1),(.2,1)) for fl in (0,1)]
    with Pool(4) as p:
        for o in p.imap(run,jobs): print(o,flush=True)
