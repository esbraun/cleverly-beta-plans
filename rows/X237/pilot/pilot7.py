"""X237 pilot 7: clustered fits the gate leaves on rows, at one column per five clusters. Usage: pilot7.py OUT REPS"""
import os, sys, json, time, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.inference.cluster import _arms_vary_by_cluster
import pilot2
# clusters of 20, cluster-level covariates: J, covariates, how treatment is assigned
C={"rows-J100-p19":(100,19,"rows"),"narrow-J100-p19":(100,19,"narrow"),"rows-J50-p9":(50,9,"rows"),"narrow-J50-p9":(50,9,"narrow")}
def one(arg):
    name,i=arg; J,p,how=C[name]; rng=np.random.default_rng([20261222,2377,list(C).index(name),i])
    ids=np.repeat(np.arange(J),20); n=J*20; x=rng.normal(size=(J,p))[ids]; w=(rng.permutation(J)%2)[ids]
    if how=="whole": a=w
    elif how=="mixed1": a=w.copy(); a[0]=1-a[0]
    elif how.startswith("switch"): a=np.where(rng.random(n)<int(how[-2:])/100,1-w,w)
    elif how=="narrow": a=(rng.random(n)<rng.uniform(.38,.62,J)[ids]).astype(int)
    elif how=="site": a=(rng.random(n)<rng.uniform(.3,.7,J)[ids]).astype(int)
    else: a=rng.binomial(1,.5,n)
    y=(rng.random(n)<rng.uniform(.15,.65,J)[ids]+.10*a).astype(int)
    fire=_arms_vary_by_cluster([a==0,a==1],ids,np.full(J,20.))
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); f["A"]=a; f["Y"]=y; f["g"]=ids
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        e=TMLE(outcome_learner=GLM(),treatment_learner=GLM(),estimands=("ate",),reference=0,random_state=i,simultaneous=False,
               cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=cov,id="g").single()["ate"]
    return dict(cell=name,i=i,n=J,p=p,fire=bool(fire),err=e.psi-.10,se=e.std_error,lab=e.support.label,row=e.support.row,
                st=e.inference,hit=bool(e.ci[0]<=.10<=e.ci[1]))
if __name__=="__main__":
    with open(sys.argv[1],"w") as fh, ProcessPoolExecutor(4) as ex:
        for c in C:
            rows=list(ex.map(one,[(c,i) for i in range(int(sys.argv[2]))],chunksize=4))
            fh.writelines(json.dumps(r)+"\n" for r in rows); print("gate fires",np.mean([r["fire"] for r in rows]),end="  "); pilot2.summary(rows)
    d=pd.read_json(sys.argv[1],lines=True); print("draws the gate leaves on rows:")
    pilot2.summary(d[~d.fire].to_dict("records"))
