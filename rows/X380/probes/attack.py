"""Synthetic checks of the postprocessing on inputs with known first-order curve."""
from dataclasses import replace
import pickle
import numpy as np
import guard as G
from guard import L
from tests.unit.test_replicate_projection_leverage import replicates


def trial(kind,eps,turn,mult=1):
    rng=np.random.default_rng(380)
    psu=np.repeat(np.arange(40),6)
    n=len(psu)
    single=kind=="row"
    z=np.arange(n) if single else psu
    f=np.arange(n)%2 if kind=="crossed" else np.zeros(n,dtype=int)
    w=np.where(psu==39,0.,rng.uniform(.5,1.5,n))
    if kind=="JK1": w=np.ones(n)
    u=np.where(z==3,1.,eps*rng.standard_normal(n))
    x=np.column_stack((np.ones(n),u))@turn.T
    y=rng.normal(size=n)
    # Largest discrepancy on the small rows, keeping weighted fitted scores at zero.
    s=np.where(z==3,1.,.002)
    for b in np.unique(f):
        at=f==b
        h=x[at]
        y[at]-=h@np.linalg.lstsq(h*np.sqrt(w[at,None]),y[at]*np.sqrt(w[at]),rcond=None)[0]
    pc=L.ScorePiece(x[:,None,:],w[:,None],np.ones((n,1)),y[:,None]*mult,
                    L.PooledCovariance(np.eye(1),s[:,None]*abs(mult)),np.eye(2),fold=f)
    J=x.T@(x*w[:,None])/n
    kw=dict(cluster=None if single else psu,centring=None if single else w,
            replicates=replicates(kind,psu) if kind=="JK1" else None)
    first=G.REAL([pc],J,n,**kw)
    raw=L.first_order_curve([pc],J,n)
    b,r,t,a=G.stats(first,raw,kw)
    one=G.correct([pc],J,n,**kw)
    assert np.all(one.curve[w==0]==0)
    assert np.array_equal(pickle.loads(pickle.dumps(one)).curve,one.curve)
    assert np.array_equal(one.keeping(raw,kw["replicates"]).curve,raw)
    assert np.allclose(first.design.deciding_dfs(np.eye(2)),one.design.deciding_dfs(np.eye(2)))
    h=G.cov(one.curve,kw)
    error=np.linalg.eigvalsh(turn.T@(h-G.K*r-t)@turn)[-1]
    assert error<1e-8*max(np.linalg.norm(turn.T@h@turn),1e-12)
    c=turn@np.array([1.,.5])
    vals=np.sqrt(np.clip([c@m@c for m in (b,r,t,h)],0,None))
    return a,one.curve@turn/mult,vals/abs(mult),one.design.deciding_dfs([c])[0]


if __name__=="__main__":
    for kind in ("row","cluster","crossed","JK1"):
        for eps in (0.,.0001,.01,.2):
            a,y,v,d=trial(kind,eps,np.eye(2))
            err=0.
            for tr in (np.array([[1.,0.],[.4,2.]]),np.diag([1.e-4,1.e3])):
                g,z,u,e=trial(kind,eps,tr,100)
                err=max(err,np.linalg.norm(y-z)/np.linalg.norm(y),abs(a-g))
            print(kind,eps,"alpha",round(a,6),"se",v.round(6),"df",round(d,3),
                  "change",f"{err:.3g}",flush=True)
