"""Exploratory pilot for X238 on main: coverage of the clustered in-sample ATE by site design."""
import os, sys, time, json, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","POLARS_MAX_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from multiprocessing import Pool
BLOCK=(140,70)+(30,)*5+(31,)*6
CELLS={}
for J in (26,52,104):
    for sz,z in (("eq",(42,)*J),("un",BLOCK*(J//13))):
        for ty,p,eff in (("rare",.10,.60),("common",.50,.60),("const",1.,.06)):
            CELLS[f"{sz}{J}{ty}"]=(z,p,eff)
CELLS["cv_un26rare"]=(BLOCK*2,.10,.60)
def job(a):
    cell,lo,hi=a
    from sklearn.linear_model import LogisticRegression
    from cleverly.estimators import TMLE
    sizes,p,eff=CELLS[cell]; s=np.repeat(np.arange(len(sizes)),sizes); n=len(s); out=[]
    ci=list(CELLS).index(cell)
    for i in range(lo,hi):
        r=np.random.default_rng([20261222,239,ci,i])
        b=r.binomial(1,p,len(sizes)); w=r.normal(size=n); t=r.binomial(1,.5,n)
        y=(r.random(n)<.10+t*eff*b[s]).astype(int)
        with warnings.catch_warnings(record=True) as log:
            warnings.simplefilter("always")
            try:
                e=TMLE(outcome_learner=LogisticRegression(max_iter=1000,tol=1e-10),
                  treatment_learner=LogisticRegression(max_iter=1000,tol=1e-10),estimands=("ate","ey1","ey0"),reference=0,
                  random_state=i,simultaneous=False,cross_fit=cell.startswith('cv'),n_jobs=1).fit(
                  pd.DataFrame(dict(W=w,A=t,Y=y,site=s)),outcome="Y",treatment="A",covariates=["W"],id="site").single()
                rec=[]
                for k in ("ate","ey1","ey0"):
                    q=e[k]; c=q.influence_curve; lo_,hi_=q.ci
                    rec.append((q.psi,q.std_error,lo_,hi_,int(b.sum()),q.support.label=="supported",q.support.row,q.inference,c.std(ddof=1)/n**.5,sum(x.category.__name__!="OutcomeTailWarning" for x in log)))
                out.append(rec)
            except Exception as x: out.append(repr(x)[:200])
    return cell,out
if __name__=="__main__":
    t0=time.time(); job(("un26rare",10**6,10**6+3)); per=(time.time()-t0); reps=int(sys.argv[1]); ch=50
    jobs=[(c,k,min(k+ch,reps)) for k in range(0,reps,ch) for c in CELLS]
    res={c:[] for c in CELLS}
    with Pool(4) as P:
        for c,o in P.imap_unordered(job,jobs): res[c]+=o
    for c,o in res.items():
        bad=[x for x in o if isinstance(x,str)]; g=[x for x in o if not isinstance(x,str)]
        sizes,p,eff=CELLS[c]
        for k,name,truth in ((0,"ate",p*eff),(1,"ey1",.1+p*eff),(2,"ey0",.1)):
            A=[x[k] for x in g]; psi,se,l,h,b,iid=(np.array([x[j] for x in A],float) for j in (0,1,2,3,4,8)); cov=(l<=truth)&(truth<=h); z=b==0
            print(c,name,"m",len(g),"fail",len(bad),"cov",round(cov.mean(),4),"SEr",round((se**2).mean()**.5/psi.std(),3),"bias/sd",round((psi.mean()-truth)/psi.std(),3),"iid/cl",round(iid.mean()/se.mean(),3),"none",round(z.mean(),3),"cov|none",round(cov[z].mean(),3) if z.any() else None,"supp",round(np.mean([x[5] for x in A]),3),sorted({str(x[6])+"/"+x[7] for x in A}),"warn",sum(x[9]>0 for x in A),flush=True)
        if bad: print(bad[:2])
    print("seconds",round(time.time()-t0))
