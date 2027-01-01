"""How often X413's poor_overlap fires, and where the rule widens. Needs the source of X413 (d78172a3) on PYTHONPATH.

Usage: cautions.py LAW[,LAW] R
"""
import sys, warnings
from mar import *
from mar import _surf
from collections import Counter
def go(a):
    nm,i=a
    d,cov,tr,m=draw(nm,i); lr=lambda:LogisticRegression(C=1e6,max_iter=500)
    mk=(lambda:c.ix()) if cov==["W"] else lr
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try: f=c.TMLE(outcome_learner=mk(),treatment_learner=lr(),missingness_learner=mk(),cross_fit=False,simultaneous=False,random_state=i,estimands=("ey0","ey1","ey_obs","ate","rr")).fit(d,outcome="Y",treatment="A",delta="R",covariates=cov).single()
        except Exception as e: return [("err",repr(e)[:80],0,0,0)]
        out=[]
        for k in ("ey1","ate","rr"):
            a=added(f,k); se=f[k].ci; codes=sorted({x.code for x in f[k].cautions})
            T=np.log if k=="rr" else (lambda v:v); s=(T(se[1])-T(se[0]))/2/1.96
            out.append((k,tuple(codes),bool(se[0]<={"ey1":tr[0],"ate":tr[0]-tr[1],"rr":tr[0]/tr[1]}[k]<=se[1]),np.sqrt(1+max(0,a[0][0])/s**2) , np.sqrt(1+max(0,a[0][4])/s**2)))
    return out
if __name__=="__main__":
    for nm in sys.argv[1].split(","):
        with ProcessPoolExecutor(1) as P: r=[z for x in P.map(go,[(nm,i) for i in range(int(sys.argv[2]))]) for z in x]
        d=pd.DataFrame(r,columns=["k","codes","hit","rule","mix"])
        if (d.k=="err").any(): print(d[d.k=="err"].codes.iloc[0])
        for k,x in d[d.k!="err"].groupby("k"):
            po=x.codes.map(lambda u:"poor_overlap" in u)
            r=lambda v: round(float(v),2)
            print(nm,k,"fits",len(x),"poor_overlap",r(po.mean()),"| width ratio cautioned",r(x.rule[po].median()),"silent",r(x.rule[~po].median()),"q95",r(x.rule[~po].quantile(.95)),"| main covers silent",int(x.hit[~po].sum()),"of",int((~po).sum()),"cautioned",int(x.hit[po].sum()),"of",int(po.sum()),flush=True)
