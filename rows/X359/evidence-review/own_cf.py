"""Own check of the shift form, written from section 2 of the plan, not from fixed.py.
Laws: conf(ounded) g=expit(.6V-.4W); rct p1 = constant P. basis (1,V,W); Q-bar = linear main effects without VW.
learner: tree<leaf> or cubic or mean. python own.py draws n law learner [bound]"""
import sys, numpy as np, warnings
from multiprocessing import Pool
from scipy.special import expit
from sklearn.tree import DecisionTreeRegressor
def fitq(kind,x,y,xs):
    if kind.startswith("tree"): return DecisionTreeRegressor(min_samples_leaf=int(kind[4:])).fit(x[:,None],y).predict(xs[:,None])
    if kind=="nn1":
        o=np.argsort(x); return y[o][np.clip(np.searchsorted(x[o],xs),0,len(x)-1)]
    m=x.mean(); s=x.std() or 1.; F=lambda z:np.vander((z-m)/s,4 if kind=="cubic" else 1); return F(xs)@np.linalg.lstsq(F(x),y,rcond=None)[0]
K=5
def cfq(kind,ga,m,y,n):
    o=np.empty(n); f=np.arange(n)%K
    for k in range(K): t=f==k; o[t]=fitq(kind,ga[m&~t],y[m&~t],ga[t])
    return o
def one(t):
    n,law,kind,lo,s=t; r=np.random.default_rng([359,n,s]); V,W=r.normal(size=(2,n))
    g0=expit(.6*V-.4*W) if law=="conf" else expit(1.5*V-1.*W) if law=="strong" else np.full(n,float(law)); A=(r.random(n)<g0)*1.
    Y=V+W+1.5*V*W+A*(1+V+.5*W)+r.normal(size=n)
    X=lambda a:np.column_stack([np.ones(n),np.broadcast_to(a,n),V,W]); b=np.linalg.lstsq(X(A),Y,rcond=None)[0]
    q=[X(0.)@b,X(1.)@b]; phi=np.column_stack([np.ones(n),V,W]); g=np.clip(g0,lo,1-lo); H=[-phi/(1-g)[:,None],phi/g[:,None]]; h=np.where(A[:,None]==1,H[1],H[0])
    obs=lambda q:np.where(A==1,q[1],q[0])
    # linear fluctuation: the same score, no outcome bound
    def fl(q,goal): e=np.linalg.solve(h.T@h/n,h.T@(Y-obs(q))/n-goal); return [q[a]+H[a]@e for a in(0,1)]
    q1=fl(q,0.); Mi=np.linalg.inv(phi.T@phi/n); out={}
    C=np.zeros((n,3))
    for a,sg,ga,gd in((0,-1,1-g0,1-g),(1,1,g0,g)):
        m=A==a
        for j in range(3): C[:,j]+=sg*cfq(kind,ga,m,phi[:,j]*(Y-q1[a]),n)/gd*(m-ga)
    for nm,qq,c in(("tmle",q1,0*C),("shift",fl(q1,C.mean(0)),C)):
        t=qq[1]-qq[0]; be=Mi@(phi.T@t)/n; D=(phi*(t-phi@be)[:,None]+h*(Y-obs(qq))[:,None]-c)@Mi; out[nm]=(be,D.std(0,ddof=1)/np.sqrt(n))
    return out
if __name__=="__main__":
    m=int(sys.argv[1]); n=int(sys.argv[2]); law,kind=sys.argv[3:5]; lo=float(sys.argv[5]) if len(sys.argv)>5 else 1e-9; T=np.array([1,1,.5]); warnings.simplefilter("ignore")
    with Pool(2) as p: R=p.map(one,[(n,law,kind,lo,s) for s in range(m)],chunksize=8)
    z=lambda v:" ".join(f"{x:.3f}" for x in v); S=None
    for nm in("tmle","shift"):
        b=np.array([x[nm][0] for x in R]);se=np.array([x[nm][1] for x in R]);sd=b.std(0);S=sd if S is None else S
        print(f"{law} n={n} {kind} {nm:5s} draws {m} cover {z((abs(b-T)<1.96*se).mean(0))} | bias/sd {z((b-T).mean(0)/sd)} | spread/tmle {z(sd/S)} | SE/spread {z(se.mean(0)/sd)}",flush=True)
