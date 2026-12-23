"""Treatment by row, sites (clusters) that close before visit 2's outcome, covariates by cluster, at the plan's .20 cap.
The gate the plan reads (follow indicators, uncensored through t-1) cannot see the closures. Usage: site.py REPS WORKERS"""
import sys, os, zlib, time, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE
from cleverly.inference.cluster import arms_vary_by_cluster
z,w=np.polynomial.hermite_e.hermegauss(150); w=w/w.sum()
tr=lambda s: float((w*expit(-.5+z+.4*s)).sum())
def one(a):
    c,i=a; J,m,p=c["J"],40,c["p"]; n=J*m; rng=np.random.default_rng([77,zlib.crc32(c["name"].encode()),i]); g=np.repeat(np.arange(J),m)
    W=rng.normal(size=(J,p))[g]; A=rng.binomial(1,.5,(n,2)); site=rng.random(J)<.5 if c["site"] else None
    C=(site[g] if c["site"] else rng.random(n)<.5).astype(int)
    u=np.where(rng.random(n)<.2,rng.random(J)[g],rng.random(n)); y=(u<expit(-.5+W.sum(1)/np.sqrt(p)+.4*A.sum(1))).astype(float)
    f=pd.DataFrame({**{f"W{j}":W[:,j] for j in range(p)},"A1":A[:,0],"C1":1,"A2":A[:,1],"C2":C,"Y":np.where(C==1,y,np.nan),"id":g})
    arms=[A[:,0]==1,(A==1).all(1),A[:,0]==0,(A==0).all(1)]; gate=arms_vary_by_cluster(arms,g,np.full(J,float(m)))
    pr=DummyClassifier(strategy="prior")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            r=LTMLE({"always":(1,1),"never":(0,0)},reference="never",outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=pr,censoring_learner=pr,n_folds=1,simultaneous=False,random_state=i).fit(f,outcome="Y",treatment=["A1","A2"],censoring=["C1","C2"],baseline=[f"W{j}" for j in range(p)],time_varying=[[],[]],id="id")
            o=[]
            for k,t in (("ey_regimen[always]",tr(2)),([k for k in r.estimates if " vs " in k][0],tr(2)-tr(0))):
                e=r.estimates[k]; o+=[e.psi-t,e.std_error,e.ci[0]<=t<=e.ci[1]]
            return o+[gate,((A==1).all(1)&(C==1)).sum(),len(np.unique(g[C==1])),r.estimates["ey_regimen[always]"].support.label=="supported"]
        except Exception as x: return repr(x)[:200]
C=[dict(name=f"J{J}-d{p}-{'site' if s else 'row'}",J=J,p=p,site=s) for J,p,s in ((100,10,1),(100,2,1),(100,10,0),(200,20,1))]
if __name__=="__main__":
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:
        for c in C:
            t=time.time(); L=list(ex.map(one,[(c,i) for i in range(int(sys.argv[1]))],chunksize=5)); q=np.array([x for x in L if not isinstance(x,str)],float); b=[x for x in L if isinstance(x,str)]
            s=lambda j:"SE/SD %.3f cov %.3f"%(np.sqrt((q[:,j+1]**2).mean())/q[:,j].std(ddof=1),q[:,j+2].mean())
            print(c["name"],"rows/plan %.0f clusters left %.0f col/row %.4f col/cluster %.3f gate fires %.3f"%(q[:,7].mean(),q[:,8].mean(),c["p"]/q[:,7].mean(),c["p"]/q[:,8].mean(),q[:,6].mean()),"| level",s(0),"| contrast",s(3),"| supported %.2f"%q[:,9].mean(),"R",len(q),"fail",len(b),b[:1],"%.0fs"%(time.time()-t),flush=True)
