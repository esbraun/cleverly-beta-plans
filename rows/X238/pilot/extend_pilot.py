"""Exploratory pilot for X238 on main: coverage of the clustered in-sample ATE by site design."""
import os, sys, time, json, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","POLARS_MAX_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from multiprocessing import Pool
BLOCK=(140,70)+(30,)*5+(31,)*6
CELLS={}; REPS={}
T=(("rare",.10,.60),("common",.50,.60),("const",1.,.06))
def add(name,z,p,eff,r): CELLS[name]=(z,p,eff); REPS[name]=r
add("eq26rare",(42,)*26,.10,.60,4000); add("un104rare",BLOCK*8,.10,.60,4000)
for ty,p,eff in T:
    add("eq104"+ty,(42,)*104,p,eff,4000)
    add("cv_eq26"+ty,(42,)*26,p,eff,1000)
    if ty!="rare": add("cv_un26"+ty,BLOCK*2,p,eff,1000)
def ci99(h,m):
    from scipy.stats import beta
    return beta.ppf(.005,h,m-h+1),beta.ppf(.995,h+1,m-h)
def job(a):
    cell,lo,hi=a
    from sklearn.linear_model import LogisticRegression
    from cleverly.estimators import TMLE
    sizes,p,eff=CELLS[cell]; s=np.repeat(np.arange(len(sizes)),sizes); n=len(s); out=[]
    ci=list(CELLS).index(cell)
    for i in range(lo,hi):
        r=np.random.default_rng([20261222,240,ci,i])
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
    t0=time.time(); job(("eq26rare",10**6,10**6+3)); per=(time.time()-t0); ch=50
    jobs=[(c,k,k+ch) for k in range(0,4000,ch) for c in CELLS if k<REPS[c]]
    res={c:[] for c in CELLS}
    with Pool(4) as P:
        for c,o in P.imap_unordered(job,jobs): res[c]+=o
    for c,o in res.items():
        bad=[x for x in o if isinstance(x,str)]; g=[x for x in o if not isinstance(x,str)]
        sizes,p,eff=CELLS[c]
        for k,name,truth in ((0,"ate",p*eff),(1,"ey1",.1+p*eff),(2,"ey0",.1)):
            A=[x[k] for x in g]; psi,se,l,h,b,iid=(np.array([x[j] for x in A],float) for j in (0,1,2,3,4,8)); cov=(l<=truth)&(truth<=h); z=b==0
            print(c,name,"m",len(g),"fail",len(bad),"cov",round(cov.mean(),4),"SEr",round((se**2).mean()**.5/psi.std(),3),"bias/sd",round((psi.mean()-truth)/psi.std(),3),"iid/cl",round(iid.mean()/se.mean(),3),"none",round(z.mean(),3),"cov99",tuple(np.round(ci99(int(cov.sum()),len(cov)),4)),"bycount",{int(j):(round((b==j).mean(),3),round(cov[b==j].mean(),3)) for j in np.unique(b)[:7]} if "rare" in c else None,"supp",round(np.mean([x[5] for x in A]),3),sorted({str(x[6])+"/"+x[7] for x in A}),"warn",sum(x[9]>0 for x in A),flush=True)
        if bad: print(bad[:2])
    print("seconds",round(time.time()-t0))
