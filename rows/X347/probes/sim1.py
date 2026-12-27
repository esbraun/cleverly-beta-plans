from common import *
import os,time,json
from a import rule
from cleverly.longitudinal import LTMLE
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier,DecisionTreeRegressor
from sklearn.linear_model import LinearRegression
law,n,learner,seed0,reps=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
T=4
# hazard per visit by (A,W), times exp(.5 X)
H={"rare":{(0,0):.006,(1,1):.006,(0,1):.05,(1,0):.05},
   "lev":{(0,0):.04,(1,1):.004,(0,1):.05,(1,0):.05},
   "mid":{(0,0):.02,(1,1):.02,(0,1):.05,(1,0):.05},
   "early":{(0,0):.03,(1,1):.03,(0,1):.05,(1,0):.05}}[law]
def hz(a,w,x,k):
    b=np.vectorize(lambda i,j:H[(i,j)])(a,w)*np.exp(.5*x)
    if law=="early": b=b*(.05 if k<2 else 1)
    return np.minimum(b,.9)
xg=np.linspace(-1,1,2001)
def truth(d,t):
    out=0
    for w in (0,1):
        a=np.full(xg.size,d(w)); s=np.ones(xg.size)
        for k in range(t): s=s*(1-hz(a,np.full(xg.size,w),xg,k))
        out+=.5*np.mean(1-s)
    return out
TR={("rule",t):truth(lambda w:w,t) for t in (1,2,4)}|{("ctl",t):truth(lambda w:0,t) for t in (1,2,4)}
L={"tree":lambda:DecisionTreeClassifier(max_depth=4,min_samples_leaf=10),"logit":lambda:LogisticRegression(C=1e3,max_iter=500)}[learner]
for s in range(seed0,seed0+reps):
    g=np.random.default_rng(s); w=g.integers(0,2,n); x=g.uniform(-1,1,n); a=(g.random(n)<ex(.4*x+.3*w-.15)).astype(int)
    y=np.zeros((n,T),int); alive=np.ones(n,bool); cell={}
    ev=np.zeros((T,2),int)
    for k in range(T):
        e=alive&(g.random(n)<hz(a,w,x,k)); alive&=~e; y[:,k]=~alive
        for l in (0,1): ev[k,l]=(e&(a==w)&(a==l)).sum()
    d=pd.DataFrame(dict(W=w,X=x,A=a,**{f"Y{k+1}":y[:,k] for k in range(T)}))
    for m in (sys.argv[6].split(",") if len(sys.argv)>6 else ("off","node","prefix","iter")):
        os.environ["X347"]=m if m!="iter" else "off"
        try:
            t0=time.time()
            r=LTMLE({"rule":rule,"ctl":0},reference="ctl",horizons=[1,2,4],simultaneous=False,random_state=0,n_folds=2,outcome_learner=L(),treatment_learner=LogisticRegression(C=1e3),**(dict(pseudo_learner=(DecisionTreeRegressor(max_depth=4,min_samples_leaf=10) if learner=="tree" else LinearRegression())) if m=="iter" else dict(survival_model="hazard",targeting="one_step",step_size=.01))).fit(d,outcome=[f"Y{k+1}" for k in range(T)],treatment="A",baseline=["W","X"])
        except Exception as q:
            print(json.dumps(dict(s=s,m=m,err=repr(q)[:200])),flush=True); continue
        for (nm,e),t in zip(r.estimates.items(),[1,2,4]*3):
            reg=("rule" if "risk_regimen[rule" in nm else "ctl" if "risk_regimen[ctl" in nm else "diff")
            t=int(nm.split("t=")[1].split("]")[0])
            tr=TR[(reg,t)] if reg!="diff" else TR[("rule",t)]-TR[("ctl",t)]
            try: ci=tuple(map(float,e.ci))
            except Exception: ci=(np.nan,np.nan)
            print(json.dumps(dict(s=s,m=m,p=reg,t=t,psi=float(e.psi),se=float(e.plugin_std_error),lo=ci[0],hi=ci[1],tr=float(tr),ev=ev[:t].tolist(),st=e.inference,conv=all(bool(f.hazard.converged) for f in r.fits.values() if f.hazard is not None and f.horizon==t),sec=time.time()-t0)),flush=True)
