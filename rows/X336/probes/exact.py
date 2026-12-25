"""Exact expectation of each replicate form of the corrected curve, working law true (iid rows, var 1).
Coefficient: difference of two cell means (saturated V). Units unequal."""
import numpy as np, sys
from scipy.linalg import hadamard
from cleverly.inference._projection_leverage import correct, ScorePiece, PooledCovariance
from cleverly.inference.cluster import influence_variance
from cleverly.data.replicates import ReplicateDesign, resolve_replicates
from cleverly.inference.replicate import replicate_variance
def run(sizes, thin, strata, kinds, label):
    J=len(sizes); psu=np.repeat(np.arange(J),sizes); n=psu.size
    v=np.isin(psu,thin).astype(float); X=np.column_stack([np.ones(n),v]); st=np.asarray(strata)[psu]
    G=X.T@X/n; Hat=X@np.linalg.solve(X.T@X,X.T); M=np.eye(n)-Hat
    def curves(div):
        out=[]
        for i in range(n):
            r=M[:,i]
            p=ScorePiece(X[:,None,:],np.ones((n,1)),np.ones((n,1)),r[:,None],PooledCovariance(np.eye(1)),np.eye(2))
            c=correct([p],G,n,cluster=psu,divided=div); out.append(c.curve[:,1])
        return out,c
    un,rec=curves(False); fac,_=curves(True); first=[(M[:,i][:,None]*X@np.linalg.inv(G))[:,1] for i in range(n)]
    truth=np.linalg.inv(X.T@X)[1,1]
    K=float(rec.design.deciding_dfs(np.array([[0,1.]]))[0])+1
    print(f"{label}: J={J}, thin units {len(thin)}, K={K:.2f}")
    print("   clustered variance, factor kept: %.4f"%(sum(influence_variance(c,psu) for c in fac)/truth))
    for kind in kinds:
        kw={}
        if kind=="JK1": W=np.column_stack([np.where(psu==g,0.,J/(J-1)) for g in range(J)])
        elif kind=="JKn":
            nh=np.bincount(strata); W=np.column_stack([np.where(psu==g,0.,np.where(st==strata[g],nh[strata[g]]/(nh[strata[g]]-1),1.)) for g in range(J)]); kw=dict(strata="s")
        else:
            H=hadamard(64)[:, 1:J//2+1]; rho=.3 if kind=="Fay" else 0.
            W=np.column_stack([np.where((psu%2==0)==(H[r][st]>0),2.-rho,rho) for r in range(64)]); kw=dict(strata="s"); 
            if kind=="Fay": kw["rho"]=rho
        for mse in (True,False):
            d=ReplicateDesign(columns=tuple(map(str,range(W.shape[1]))),type=kind,mse=mse,**kw)
            rw=resolve_replicates(W,np.ones(n),d,None,st if "strata" in kw else None)
            f=lambda cs:sum(replicate_variance(c,rw) for c in cs)/truth
            print(f"   {kind:4s} mse={mse!s:5s} E[var]/truth: first-order {f(first):.4f}  corrected {f(un):.4f}  corrected with factor {f(fac):.4f}")
rng=np.random.default_rng(1); sz=rng.integers(2,8,40); pairs=np.arange(40)//2
run(sz,np.arange(40)[::6][:7],pairs,["JK1","JKn","BRR","Fay"],"7 thin units in 7 different pairs")
run(sz,np.arange(8),pairs,["JK1","JKn","BRR","Fay"],"8 thin units filling 4 pairs")
run(np.full(40,4),np.arange(4),pairs,["JK1","JKn","BRR"],"equal units, 4 thin units filling 2 pairs")
q=np.r_[np.zeros(4,int),np.repeat(np.arange(1,10),4)]
run(np.full(40,4),np.arange(4),q,["JKn"],"equal units, strata of 4, thin level = one stratum")
run(np.full(8,4),np.arange(4),np.arange(8)//2,["JK1","JKn","BRR"],"8 equal units, 4 thin")
