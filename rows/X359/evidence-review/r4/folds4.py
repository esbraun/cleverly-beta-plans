"""Law inside / inside2 (inside3: the .65 site holds 0.3%) of own4.py through the plan's own prototype (addform.py, forms x and raw), in sample or FOLDS=5. near = own fix added beside x. python folds4.py law draws n"""
import sys,numpy as np,additive as D,addform as X,fixed as F
from multiprocessing import Pool
from scipy.special import logit
from sklearn.linear_model import LogisticRegression
import measure as M
P={"inside":([.49,.50,.51,.80,.65],[.30,.30,.30,.09,.01]),"inside2":([.60,.62,.64,.20,.40],[.30,.30,.30,.09,.01]),"inside3":([.49,.50,.51,.80,.65],[.30,.30,.30,.097,.003])}
LAW=sys.argv[1]
def sites(law,out,n,r):
    v,p=P[LAW];g=r.choice(v,n,p=p);w=r.normal(size=n);z=(r.random(n)<.3)*1.;A=(r.random(n)<g)*1.;Y=(r.random(n)<.5)*1.
    m=LogisticRegression(C=np.inf,max_iter=500).fit(np.c_[w,z,A],Y);q=[logit(np.clip(m.predict_proba(np.c_[w,z,np.full(n,a)])[:,1],1e-6,1-1e-6)) for a in(0.,1.)]
    return A,Y,1.,np.c_[np.ones(n),z],q,g,np.eye(2)
D.sites=sites;old=X.Cof
def Cof(A,y,Q,phi,G,k,how):
    if how!="xy": return old(A,y,Q,phi,G,k,how)
    n=len(A);fo=F.FO(n);C=0.                      # slot xy is reused for: near
    for a,s in((0,-1),(1,1)):
        m=A==a;R=phi*(y-Q[a])[:,None];Z=np.zeros_like(phi)
        for f in range(F.FOLDS):
            t=fo==f;u=m&(~t if F.FOLDS>1 else True);v=np.unique(G[a][u]);x=v[abs(G[a][t][:,None]-v).argmin(1)]
            for j in range(phi.shape[1]): Z[t,j]=M.reduced(k)["reduced_outcome_learner"].fit(G[a][u,None],R[u,j]).predict(x[:,None])
        C=C+s*Z/G[a][:,None]*(m-G[a])[:,None]
    return C
X.Cof=Cof
if __name__=="__main__":
    m,n=int(sys.argv[2]),int(sys.argv[3]);z=lambda v:" ".join(f"{x:.3f}" for x in v)
    with Pool(3) as p: R=[o for _,o in p.imap_unordered(X.go,[("rsite","b","cubic",n,s) for s in range(m)],8) if o]
    print(LAW,n,"folds",F.FOLDS,"fits",len(R))
    for a in("tmle","x","xy"):
        b=np.array([o[a][0] for o in R]);se=np.array([o[a][1] for o in R]);sd=b.std(0) if a=="tmle" else sd
        print("  ",{"xy":"near"}.get(a,a),"cover",z((abs(b)<1.96*se).mean(0)),"| spread/tmle",z(b.std(0)/sd),"| largest |b| in tmle sd",z(abs(b).max(0)/sd),"" if a=="tmle" else f"| recode {max(o[a][2] for o in R):.0e}")
