"""Gate-silent branch at the .20 cap when the effect varies by cluster. het.py REPS CELL..."""
import os,sys,time,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.inference.cluster import _arms_vary_by_cluster as gate
# J, size, covariates, law (add: pilot 7; het: arm risks drawn independently per cluster), by_arm
C={"add-J100-p19":(100,20,19,"add",False),"het-J100-p19":(100,20,19,"het",False),"het-J100-p19-byarm":(100,20,19,"het",True),
   "het-J50-p9":(50,20,9,"het",False),"het-J50-p9-byarm":(50,20,9,"het",True),"het-J50x100-p9-byarm":(50,100,9,"het",True),"het-J100-p3-byarm":(100,20,3,"het",True)}
def one(a):
    nm,i=a; J,m,p,law,by=C[nm]; r=np.random.default_rng([20261222,2378,list(C).index(nm),i])
    ids=np.repeat(np.arange(J),m); n=J*m; x=r.normal(size=(J,p))[ids]; A=r.binomial(1,.5,n)
    if law=="add": u=r.uniform(.15,.65,J)[ids]; q0,q1,t0,t1=u,u+.1,.4,.5
    else: q0,q1,t0,t1=r.uniform(.1,.7,J)[ids],r.uniform(.2,.8,J)[ids],.4,.5
    Y=(r.random(n)<np.where(A==1,q1,q0)).astype(int)
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); f["A"]=A; f["Y"]=Y; f["g"]=ids
    fire=bool(gate([A==0,A==1],ids,np.full(J,float(m))))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        e=TMLE(outcome_learner=GLM(),treatment_learner=GLM(),estimands=("ate","ey1","ey0"),reference=0,random_state=i,simultaneous=False,cross_fit=False,n_jobs=1,outcome_by_arm=by).fit(f,outcome="Y",treatment="A",covariates=cov,id="g").single()
    return [dict(k=k,fire=fire,err=e[k].psi-t,se=e[k].std_error,lab=e[k].support.label,row=e[k].support.row,hit=e[k].ci[0]<=t<=e[k].ci[1]) for k,t in (("ate",t1-t0),("ey1",t1),("ey0",t0))]
if __name__=="__main__":
    R=int(sys.argv[1])
    with ProcessPoolExecutor(4) as ex:
        for c in (sys.argv[2:] or C):
            t0=time.time(); d=pd.DataFrame([z for y in ex.map(one,[(c,i) for i in range(R)],chunksize=8) for z in y]); d=d[~d.fire]
            for k,g in d.groupby("k",sort=False):
                h=g.hit.mean(); print(f"{c:22s} {k} m={len(g)} cover={h:.3f}({(h*(1-h)/len(g))**.5:.3f}) SE/SD={np.sqrt((g.se**2).mean())/g.err.std():.3f} bias/SD={g.err.mean()/g.err.std():+.2f} supp={(g.lab=='supported').mean():.2f} {g.row.iloc[0]}",flush=True)
            print(f"   {time.time()-t0:.0f}s")
