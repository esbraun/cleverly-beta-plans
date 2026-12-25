import os; os.environ["OMP_NUM_THREADS"]="1"
import sys; sys.path.insert(0,"/tmp/x336")
import numpy as np
from types import SimpleNamespace as NS
from scipy import stats
from cleverly.inference._projection_leverage import correct, ScorePiece, PooledCovariance, UNESTIMABLE_SHARE, DecidingCombination
from cov3 import mult
J=80
def go(name,X,w,psu,kind,H,rs=None,cov=True,fold=None,free=None,icc=0,mse=True):
    rng=np.random.default_rng(5); n,p=X.shape; WX=w[:,None]*X; G=X.T@WX/n
    P=np.linalg.solve(X.T@WX,WX.T); Mr=np.eye(n)-X@P
    M,sc=mult(kind,J,H,rng); R=M.shape[1]; rs=np.ones(R) if rs is None else rs
    rw=NS(multipliers=M[psu],scale=sc,rscales=rs,mse=mse)
    def pc(D,res): return ScorePiece(D[:,None,:],w[:,None],np.ones((n,1)),res[:,None],PooledCovariance(np.eye(1)),np.eye(p))
    ones=np.ones(n)
    c=correct([pc(X,ones)],G,n,cluster=psu,replicates=rw)
    # curve_i = K_i * res_i exactly ; sandwich
    K=c.curve; L=(M-(1 if mse else M.mean(1,keepdims=True)))*np.sqrt(sc*rs)
    Z=(psu[:,None]==np.arange(J)).astype(float); K1=np.linalg.solve(G,WX.T).T
    # true V_A
    a=np.sum(L**2,1)[psu]; VA=(K1*(a[:,None])).T@K1/n**2
    F=[ (L.T@Z.T)*K[:,j]/n@Mr for j in range(p)]
    E=np.array([[np.sum(F[i]*F[j]) for j in range(p)] for i in range(p)])
    F1=[ (L.T@Z.T)*K1[:,j]/n@Mr for j in range(p)]
    print(f"\n{name} [{kind}] eig={np.round(c.design.form.eigen,5)} maxerr={np.abs(E-VA).max()/np.abs(VA).max():.1e}")
    for j in range(p):
        u=np.eye(p)[j]; dc=DecidingCombination(c.design,u); S=F[j]@F[j].T
        nu=np.trace(S)**2/np.sum(S*S)
        s=f" b{j}: E/V={E[j,j]/VA[j,j]:.4f} df={dc.deciding_df:.2f} mydf={nu:.2f} firstorder={np.trace(F1[j]@F1[j].T)/VA[j,j]:.3f} lostshare={c.design.unestimable_shares(u)[0]:.4f}"
        if cov:
            y=rng.normal(size=(n,40000)); 
            if icc: y=y*np.sqrt(1-icc)+np.sqrt(icc)*rng.normal(size=(J,40000))[psu]
            e=P[j]@y*np.sqrt(VA[j,j]/np.sum(P[j]**2))
            for lab,Q,d in (("new",F[j],min(dc.deciding_df,40) if dc.deciding_df>0 else 1),("main",F1[j],40)):
                v=np.sum((Q@y)**2,0); s+=f" {lab}: cov={np.mean(np.abs(e)<=stats.t.ppf(.975,d)*np.sqrt(v)):.3f} se/sd={np.sqrt(v.mean()/e.var()):.3f}"
        print(s)
    return c
if __name__=="__main__":
    rng=np.random.default_rng(1); per=rng.integers(3,12,J); psu=np.repeat(np.arange(J),per); n=psu.size
    w=np.exp(rng.normal(0,.5,n)); x=rng.normal(size=n)+.5*rng.normal(size=J)[psu]
    v1=np.isin(psu,np.arange(0,7)).astype(float); v2=np.isin(psu,np.arange(3,11)).astype(float)
    B=np.column_stack([np.ones(n),x,v1,v2]); 
    for k,H in (("JK1",2),("JKn",2),("JKn",4),("BRR",2),("boot",4)): go("two overlapping thin",B,w,psu,k,H)
    go("icc .2",B,w,psu,"JKn",2,icc=.2); go("mse False",B,w,psu,"boot",4,mse=False,cov=False)
    f=np.repeat(1-rng.uniform(0,.6,J//2),2); go("fpc by stratum",B,w,psu,"JKn",2,rs=f)
    v3=np.isin(psu,[4,5]).astype(float); go("two thin in one pair",np.column_stack([np.ones(n),x,v3]),w,psu,"JKn",2)
    v4=(psu==9).astype(float); go("one unit, weights",np.column_stack([np.ones(n),x,v4]),w,psu,"JKn",2)
    # nearly lost: v5 in unit 9 plus one row of unit 20; crossed with interaction
    v5=v4.copy(); v5[np.flatnonzero(psu==20)[0]]=1; go("near lost",np.column_stack([np.ones(n),x,v5]),w,psu,"JKn",2)
    v6=v5*x; go("near lost inter",np.column_stack([np.ones(n),x,v5,v6]),w,psu,"JKn",2)
    z=v2+.05*rng.normal(size=n)*(psu<12); go("collinear thin",np.column_stack([np.ones(n),x,v2,z]),w,psu,"JKn",2)
    # dense g correlated with thin
    g=np.where(np.isin(psu,np.arange(8)),1,rng.binomial(1,.3,n)).astype(float); v=np.isin(psu,np.arange(8))*1.
    go("dense g correlated w thin filling pairs",np.column_stack([np.ones(n),g,v]),w,psu,"JKn",2)
