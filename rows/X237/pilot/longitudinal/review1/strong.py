"""Loss at .02 column per follower when the binary risk is uneven. K=2 randomized visits, index SD `sd`, intercept b0.
Usage: strong.py REPS WORKERS NAMEFILTER"""
import sys, zlib, time, warnings, os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE
z,w=np.polynomial.hermite_e.hermegauss(150); w=w/w.sum()
def tr(c,s): return float((w*expit(c["b0"]+c["sd"]*z+.4*s)).sum())
def kv(c):
    p=expit(c["b0"]+c["sd"]*z+.8); v=p*(1-p); return (w@v)**2/(w@v**2)
def one(a):
    c,i=a; rng=np.random.default_rng([99,zlib.crc32(c["name"].encode()),i]); n,p=c["n"],c["p"]
    W=rng.normal(size=(n,p)); A=rng.binomial(1,.5,(n,2)); y=rng.binomial(1,expit(c["b0"]+c["sd"]*W.sum(1)/np.sqrt(p)+.4*A.sum(1))).astype(float)
    f=pd.DataFrame({**{f"W{j}":W[:,j] for j in range(p)},"A1":A[:,0],"A2":A[:,1],"Y":y})
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            r=LTMLE({"always":(1,1),"never":(0,0)},reference="never",outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=DummyClassifier(strategy="prior"),n_folds=1,simultaneous=False,random_state=i).fit(f,outcome="Y",treatment=["A1","A2"],baseline=[f"W{j}" for j in range(p)],time_varying=[[],[]])
            o=[]
            for k,t in (("ey_regimen[always]",tr(c,2)),([k for k in r.estimates if " vs " in k][0],tr(c,2)-tr(c,0))):
                e=r.estimates[k]; o+=[e.psi-t,e.std_error,e.ci[0]<=t<=e.ci[1]]
            return o+[y[A.sum(1)==2].sum()]
        except Exception as x: return repr(x)[:200]
C=[]
for b0,sd in ((-.5,1.),(-3.5,1.5),(-5.,2.5)):
    for p in (2,40): C.append(dict(name=f"b{b0}-sd{sd}-d{p}",b0=b0,sd=sd,p=p,n=8000))
if __name__=="__main__":
    R=int(sys.argv[1])
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:
        for c in C:
            if len(sys.argv)>3 and sys.argv[3] not in c["name"]: continue
            t=time.time(); L=list(ex.map(one,[(c,i) for i in range(R)],chunksize=5)); g=np.array([x for x in L if not isinstance(x,str)],float); b=[x for x in L if isinstance(x,str)]
            q=lambda j:(np.sqrt((g[:,j+1]**2).mean())/g[:,j].std(ddof=1), g[:,j].mean()/g[:,j].std(ddof=1), g[:,j+2].mean())
            print(c["name"],"events/plan %.0f"%g[:,6].mean(),"KishV/m %.2f"%kv(c),"formula %.3f"%(1-.75*(c["p"]/(c["n"]/4))/kv(c)),"level SE/SD %.3f bias/SD %.2f cov %.3f"%q(0),"| contrast SE/SD %.3f bias/SD %.2f cov %.3f"%q(3),"R",len(g),"fail",len(b),b[:1],"%.0fs"%(time.time()-t),flush=True)
