"""One-pass form with an estimated mechanism, with and without the clamped index of Q_r. Root mean square error over the TMLE projection's spread. python estclamp.py draws"""
import sys,numpy as np,warnings;import est as E,additive as D,fixed as F,measure as M
from multiprocessing import Pool
from sklearn.linear_model import LogisticRegression
from scipy.special import expit
def go(t):
    law,n,wrong,s=t;warnings.simplefilter("ignore");r=np.random.default_rng([s,n])
    if law=="rsite":
        A,y,span,phi,q,g0,T=D.sites(law,"b",n,r);g=np.empty(n)
        for v in np.unique(g0): m=g0==v;g[m]=A[m].mean()      # observed share of each site
        b=np.zeros(2)
    else:
        f,_=M.draw(law,"continuous",n,r);A,y,span,phi,q,_,T=F.prep(f,law,"continuous");X=f[["V","W"]].to_numpy(float)[:,:1 if wrong else 2];g=LogisticRegression(C=np.inf,max_iter=500).fit(X,A).predict_proba(X)[:,1];b=M.truth("continuous",law)
    o=[]
    for E.XC in(False,True):
        try: o.append(E.one(A,y,span,phi,q,g,T,"cubic")-b)
        except Exception: o.append(np.full(len(b),np.nan))
    lo=5/(np.sqrt(n)*np.log(n));g=g.clip(lo,1-lo);h=[-phi/(1-g)[:,None],phi/g[:,None]];H=np.where((A==1)[:,None],h[1],h[0]);e,_=D.solve(y,np.where(A==1,q[1],q[0]),H,np.zeros(len(b)));d=expit(q[1]+h[1]@e)-expit(q[0]+h[0]@e)
    o.append(T@np.linalg.lstsq(phi,d,rcond=None)[0]*span-b);return t[:3],o
if __name__=="__main__":
    m=int(sys.argv[1])
    with Pool(4) as p:
        for c in(("rsite",300,0),("rsite",1000,0),("two",300,0),("two",1000,0),("two",1000,1)):
            X=np.array([o for _,o in p.imap_unordered(go,[c+(s,) for s in range(m)],8)]);ok=np.isfinite(X).all((1,2));Y=X[ok];sd=Y[:,2].std(0);print(*c[:2],"wrong mechanism" if c[2] else "right mechanism",f"{ok.sum()}/{m}",*[f"| {k} rmse {np.sqrt((Y[:,i]**2).mean(0)/sd**2).round(2)} max {abs(Y[:,i]/sd).max(0).round(1)}" for i,k in enumerate(("as fitted","clamped","tmle"))],flush=True)
