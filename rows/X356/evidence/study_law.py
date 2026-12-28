"""X356 on the law and settings of the registered projection-methods study: the slope by coding of the basis (times B), and by a perturbation of the
mechanism of 1e-6 on the logit. python study_law.py [seeds]. Needs the cleverly-tmle checkout as PYTHONPATH."""
import sys,warnings,numpy as np
from multiprocessing import Pool
import canon as C
from scipy.special import expit,logit
from tests.studies import projection_methods as P
BS={"own":np.eye(2),"50+10V":np.array([[1.,50],[0,10]]),"V/100":np.diag([1.,.01])}
def slope(g,f,s,basis,B):
    C.CFG.update(BASIS=basis,B=B,DIGITS=10)
    r=P.fit(g,f,0);es=list(r.estimates.values());T=C.LAST["T"];Ti=np.linalg.inv(B);A=T   # back to the own coding
    b=A@np.array([e.psi for e in es]);ic=np.column_stack([e.influence_curve for e in es])@A.T
    x=next(iter(r.fluctuations.values())).reduction;return b[-1],ic[:,-1].std(ddof=1)/np.sqrt(len(ic)),x.exit_reason
def go(t):
    lab,s=t;g=P.GROUP_BY_LABEL[lab];f,_=P.draw_from_seed(lab,g.n,1000+s);warnings.simplefilter("ignore");o={}
    try:
        for k,B in BS.items(): o["user "+k]=slope(g,f,s,"mix",B)
        for k,B in BS.items(): o["canon "+k]=slope(g,f,s,"canon",B)
        if g.mechanism=="known":
            h=f.copy();p=expit(logit(h["p1"])+1e-6*np.random.default_rng(1).normal(size=len(h)));h["p1"]=p;h["p0"]=1-p;o["user jitter"]=slope(g,h,s,"mix",np.eye(2));o["canon jitter"]=slope(g,h,s,"canon",np.eye(2))
    except Exception as e: return t,type(e).__name__+str(e)[:200]
    return t,o
if __name__=="__main__":
    n=int(sys.argv[1]);L=[g.label for g in P.GROUPS if g.method=="drtmle" and g.n<=4000];print(L);R={}
    with Pool(4) as p:
        for t,o in p.imap(go,[(l,s) for l in L for s in range(n)]): R.setdefault(t[0],[]).append(o)
    for l,v in R.items():
        bad=[o for o in v if isinstance(o,str)]
        if bad: print(l,bad[0]);continue
        for w in ("user","canon"):
            m=[np.ptp([o[f"{w} {k}"][0] for k in BS])/o["user own"][1] for o in v];j=[abs(o[f"{w} jitter"][0]-o[f"{w} own"][0])/o["user own"][1] for o in v if f"{w} jitter" in o]
            print(l,w,f"coding moves, SE: median {np.median(m):.1e} max {max(m):.1e}",f"| jitter median {np.median(j):.1e} max {max(j):.1e}" if j else "",sorted({o[f'{w} own'][2] for o in v}),flush=True)
        d=[abs(o["user own"][0]-o["canon own"][0])/o["user own"][1] for o in v];print(l,f"canonical against the study's coding, SE: median {np.median(d):.1e} max {max(d):.1e}")
