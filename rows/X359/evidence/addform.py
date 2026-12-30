"""X359 rev 4: the additive form, beta = beta_TMLE - M^-1 P_n C with curve M^-1 (D* - C) at the TMLE fit, under four ways to read Q_r outside its training rows.
 raw: as predicted. y: clipped to the range of its own targets in arm a. x: read at the index clamped to the range of the index in arm a. xy: both. n: read at the nearest index among the training rows of arm a (the rule of the plan).
HOW=n runs only the named forms. msite5: sites .49 .50 .51 .80 and a 1% site at .65, inside the range; rsite is the 4:1 site at its end.
FOLDS=5 cross-fits the outcome regression and Q_r. recode: largest move, in SE, of the fitted projection when the basis (1, v1, v2) becomes (1, v1+v2, v1-3 v2).
python addform.py draws first_seed laws outcomes learners sizes  (PYTHONPATH = library and ../evidence-check)"""
import os,sys,warnings,numpy as np
from multiprocessing import Pool
from scipy.special import expit
import additive as D,fixed as F,measure as M
HOW=os.environ.get("HOW","raw,y,x,n").split(",")
def Cof(A,y,Q,phi,G,k,how):
    n=len(A);fo=F.FO(n);C=0.
    for a,s in((0,-1),(1,1)):
        m=A==a;R=phi*(y-Q[a])[:,None];P=np.zeros_like(phi)
        for f in range(F.FOLDS):
            t=fo==f;u=m&(~t if F.FOLDS>1 else True);x=G[a][t]
            if "x" in how: x=x.clip(G[a][u].min(),G[a][u].max())
            if "n" in how: z=np.unique(G[a][u]);i=np.searchsorted(z,x).clip(1,len(z)-1) if len(z)>1 else np.zeros(len(x),int);x=np.where(x-z[i-1]<=z[i]-x,z[i-1],z[i]) if len(z)>1 else np.full(len(x),z[0])
            for j in range(phi.shape[1]):
                v=M.reduced(k)["reduced_outcome_learner"].fit(G[a][u,None],R[u,j]).predict(x[:,None]);P[t,j]=v.clip(R[u,j].min(),R[u,j].max()) if "y" in how else v
        C=C+s*P/G[a][:,None]*(m-G[a])[:,None]
    return C
def go(t):
    law,out,k,n,s=t;warnings.simplefilter("ignore");r=np.random.default_rng([s,n])
    if law=="msite5":
        g=r.choice([.49,.50,.51,.65,.80],n,p=[.33,.33,.23,.01,.10]);phi=np.c_[np.ones(n),r.random(n)<.05]*1.;A=(r.random(n)<g)*1.;y=(r.random(n)<.5)*1.;span=1.;T=np.eye(2);q=[np.full(n,np.log(y.mean()/(1-y.mean())))]*2
    elif law in("rsite","msite","rare"): A,y,span,phi,q,g,T=D.sites(law,out,n,r)
    else: f,_=M.draw(law,out,n,r);A,y,span,phi,q,g,T=F.prep(f,law,out)
    G=[1-g,g];h=[-phi/G[0][:,None],phi/G[1][:,None]];pick=lambda u:np.where((A==1)[:,None] if u[0].ndim==2 else A==1,u[1],u[0]);H=pick(h);Mi=np.linalg.inv(phi.T@phi/n)
    e,S=D.solve(y,pick(q),H,np.zeros(phi.shape[1]))
    if abs(S/np.sqrt((H**2).mean(0))).max()>1e-9 or abs(e@H.T).max()>30: return t[:4],None
    Q=[expit(q[a]+h[a]@e) for a in(0,1)];tau=Q[1]-Q[0];b0=Mi@(phi.T@tau/n);o={}
    def rep(C): b=b0-Mi@C.mean(0);E=(phi*(tau-phi@b)[:,None]+H*(y-pick(Q))[:,None]-C)@Mi.T;return T@b*span,(E@T.T).std(0,ddof=1)/np.sqrt(n)*span,b,E
    try:
        o["tmle"]=rep(np.zeros_like(phi))[:2]
        B=np.eye(phi.shape[1])
        if len(B)==3: B[1:,1:]=[[1,1],[1,-3]]
        else: B[0,1]=2.
        for w in HOW:
            C=Cof(A,y,Q,phi,G,k,w);r1=rep(C);C2=Cof(A,y,Q,phi@B,G,k,w)@np.linalg.inv(B);r2=rep(C2);o[w]=r1[:2]+(abs((r1[0]-r2[0])/r1[1]).max(),)
    except ValueError: return t[:4],None
    return t[:4],o
if __name__=="__main__":
    m,s0=map(int,sys.argv[1:3]);L=[x.split(",") for x in sys.argv[3:7]];z=lambda v:" ".join(f"{x:.3f}" for x in v)
    with Pool(4) as p:
        for l in L[0]:
            for out in L[1]:
                tr=np.zeros(2) if l in("rsite","msite","rare","msite5") else M.truth(out,l)
                for k in L[2]:
                    for n in map(int,L[3]):
                        X=[b for _,b in p.imap_unordered(go,[(l,out,k,n,s0+s) for s in range(m)],8) if b];print(f"\n{l} {out} {k} {n} folds {F.FOLDS}: fits {len(X)}/{m}",flush=True)
                        for a in X[0]:
                            b=np.array([x[a][0] for x in X]);se=np.array([x[a][1] for x in X]);sd=b.std(0) if a=="tmle" else sd
                            print(f"  {a:4s} cover",z((abs(b-tr)<1.96*se).mean(0)),"| bias/sd",z((b-tr).mean(0)/b.std(0)),"| spread/tmle",z(b.std(0)/sd),"| SE/spread",z(se.mean(0)/b.std(0)),"" if a=="tmle" else f"| recode {max(x[a][2] for x in X):.0e}",flush=True)
