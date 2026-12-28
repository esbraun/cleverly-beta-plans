"""X359: the repair on the law, learners and cells of the registered study projection-methods, in numpy. known: the shift form; the others: the one-pass form, plug-in SE.
python study_law.py draws cell:n ...   (cells known, both, glm, slow)"""
import sys;import fixed as F,est as E,measure as M,numpy as np,warnings
from multiprocessing import Pool
from scipy.special import expit,logit
from sklearn.linear_model import LogisticRegression
from tests.studies import projection_methods_law as W
def go(t):
    c,n,s=t;warnings.simplefilter("ignore");f=W.sample(n,np.random.default_rng([31,s,n]));A,Y,w1,w2=[f[k].to_numpy(float) for k in("A","Y","W1","W2")]
    D=(lambda a:np.column_stack([a,w1,w2,a*w1])) if c=="both" else (lambda a:np.column_stack([a,w1]));m=LogisticRegression(C=np.inf,max_iter=2000,tol=1e-8).fit(D(A),Y)
    q=[logit(m.predict_proba(D(np.full(n,a)))[:,1]) for a in(0.,1.)];phi=np.column_stack([np.ones(n),w1]);T=np.eye(2)
    if c=="known":
        o=F.fits(A,Y,1.,phi,q,f.p1.to_numpy(float),T,"cubic",("tmle","shift"));return t[:2],{k:(b,C.std(0,ddof=1)/np.sqrt(n)) for k,(b,C) in o.items()}
    X=np.column_stack([w1,w2]);g=LogisticRegression(C=np.inf,max_iter=2000,tol=1e-8).fit(X,A).predict_proba(X)[:,1]
    if c=="slow": g=expit(logit(g)+W.slow_offset(w1,w2,n))
    return t[:2],{"pass":E.one(A,Y,1.,phi,q,g,T,"cubic",se=True,g_lo=.01)}
if __name__=="__main__":
    m=int(sys.argv[1]);G=W.Grid();t=G.phi;x=np.array([G.mean(W.qbar0(1,G.w1,G.w2)-W.qbar0(0,G.w1,G.w2)),G.mean(G.w1*(W.qbar0(1,G.w1,G.w2)-W.qbar0(0,G.w1,G.w2)))]);print("truth",x)
    R={}
    with Pool(4) as p:
        for k,o in p.imap_unordered(go,[(c.split(":")[0],int(c.split(":")[1]),s) for c in sys.argv[2:] for s in range(m)],4):
            for a,v in o.items(): R.setdefault((*k,a),[]).append(v)
    for k,v in sorted(R.items()): b=np.array([a for a,_ in v]);se=np.array([a for _,a in v]);print(*k,f"n={len(v)} cover",(abs(b-x)<1.96*se).mean(0).round(3),"bias/sd",((b-x).mean(0)/b.std(0)).round(3),"SD",b.std(0).round(5),"SE ratio",(se.mean(0)/b.std(0)).round(3),flush=True)
