import sys,warnings; warnings.simplefilter("ignore")
from pathlib import Path
P=Path(__file__).resolve().parents[2]; sys.path[:0]=[f"{P}/X428/independent-plan-review"]
import inspect,numpy as np,pandas as pd,clus
src=inspect.getsource(clus.added)
a="            if kind == \"par\": continue\n"; assert src.count(a)==1
src=src.replace("def added(","def exact(").replace(a,"""            if kind == "par":
                for j in np.flatnonzero(np.isnan(v)):
                    for T in (0., 1.):
                        B1 = B - s[1][j] + T * s[3][j]; O1 = O - s[2][j] + T * s[4][j]
                        best = max(best, np.sqrt(max(0., (abs((O1 - B1) - (O - B)) + s0)**2 - s0**2)))
                continue
""").replace("if lin and (e0","if False and (e0")
exec("from __future__ import annotations\n"+src,clus.__dict__)
nm,a,b,cf=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=="1"; R=[]
for i in range(a,b):
    d,cov,t0,o=clus.draw(nm,i); mk=clus.c.ix if cov==["W"] else clus.LR
    f=clus.c.TMLE(outcome_learner=mk(),treatment_learner=clus.LR(),missingness_learner=mk(),cross_fit=cf,n_folds=5,simultaneous=False,random_state=i,estimands=("ey0","ey_obs","par")).fit(d,outcome="Y",treatment="A",delta="R",covariates=cov).single()
    m=int(d.R[(d.A==int(nm!="ref_p2"))&(d.W==1)].sum()) if cov==["W"] else -1
    t=o-t0; e=f["par"]; z=np.arange(len(d)); V=e.variance; mult=(e.ci[1]-e.ci[0])/2/e.std_error; r=[nm,m]
    for A in (0.,e._added,clus.exact(f,"par",z),clus.added(f,"par",z,lin=True)):
        h=mult*np.sqrt(V+A); r+=[abs(e.psi-t)<=h,np.sqrt(1+A/V)]
    R.append(r)
d=pd.DataFrame(R,columns="law m main wm built wb exact we floor wf".split())
for lab,x in (("all",d),("empty",d[d.m==0])):
    if len(x): print(nm,cf,lab,len(x),{k:int(x[k].sum()) for k in("main","built","exact","floor")},"median",[round(x[k].median(),2) for k in("wb","we","wf")],"q95",[round(x[k].quantile(.95),2) for k in("wb","we","wf")])
