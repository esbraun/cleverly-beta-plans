"""One fit of laws4.py's design with everything the check reads. laws5.py R seed n pw q1 q0 p1 p0 h1 h0 [static]
h is one hazard or three joined by commas, for visits 1, 2, 3. Fits are the seeds of laws4.py when pw is .5."""
import os,sys,warnings; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",PYTHONWARNINGS="ignore"); warnings.simplefilter("ignore"); sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd; from joblib import Parallel,delayed
import proto7 as P
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from cleverly.inference.multiplier import band_member
LR=lambda: LogisticRegression(C=1e6,max_iter=3000)
def haz(h): h=[float(x) for x in str(h).split(",")]; return h*3 if len(h)==1 else h
def surv(h,t): return 1-np.prod([1-x for x in h[:t]])
def fit(seed,n,pw,q1,q0,p1,p0,h1,h0,static=False,sw=.1,band=False,edit=None):
    h1,h0=haz(h1),haz(h0); rng=np.random.default_rng([seed,3]); n=int(n); w=rng.binomial(1,pw,n); cur=rng.binomial(1,np.where(w==1,p1,p0)); d={"W":w*1.}; alive=np.ones(n,bool)
    for k in (1,2,3):
        if k>1: cur=np.where(rng.random(n)<sw,1-cur,cur)
        y=rng.random(n)<np.where(cur==1,np.where(w==1,h1[k-1],h0[k-1]),.1); C=rng.random(n)>.03
        d[f"A{k}"]=np.where(alive,cur,np.nan); d[f"C{k}"]=np.where(alive,C,np.nan); o=alive&C; d[f"Y{k}"]=np.where(o,y,np.nan); alive=o&~y
    if edit: edit(d)
    f1=lambda h:(lambda q:np.column_stack([1-q,q]))(np.where(np.asarray(h["W"])==1,q1,q0))
    keep=lambda k:(lambda h:np.column_stack([1.-h[f"A{k-1}"],1.*h[f"A{k-1}"]]))
    pol=1 if static else DynamicRegimen("stay",(Stochastic(f1,"q",density_kind="known"),)+tuple(Stochastic(keep(k),f"s{k}",density_kind="known") for k in (2,3)))
    for x in (P.INFO,P.CELL,P.STATE,P.RAW,P.RAWINV,P.KEEP): x.clear()
    return LTMLE({"stay":pol,"never":0},reference="never",n_folds=1,simultaneous=band,survival_model="hazard",targeting="iterative",random_state=0,g_bounds=1e-3,outcome_learner=LR(),treatment_learner=LR(),censoring_learner=LR()).fit(pd.DataFrame(d),treatment=["A1","A2","A3"],outcome=["Y1","Y2","Y3"],censoring=["C1","C2","C3"],baseline=["W"])
def one(seed,n,pw,q1,q0,p1,p0,h1,h0,static=False):
    try: r=fit(seed,n,pw,q1,q0,p1,p0,h1,h0,static)
    except Exception as x: return [dict(seed=seed,err=type(x).__name__+str(x)[:90])]
    if static: q1=q0=1.
    H1,H0,out=haz(h1),haz(h0),[]; ref=[.1]*3
    for t in (1,2,3):
        nm=f"risk_regimen[stay @ t={t}]"; e=r.estimates[nm]; T=pw*(q1*surv(H1,t)+(1-q1)*surv(ref,t))+(1-pw)*(q0*surv(H0,t)+(1-q0)*surv(ref,t))
        if not e.supplies_inference: out.append(dict(seed=seed,t=t,label="withheld",status=e.inference,psi=e.psi,T=T)); continue
        new=0. if e.node is None else e.node.node_variance; old=0. if e.node is None else P.SHIPPED.bound(e.node.gradient); I=[i for i in P.INFO if i[0]==nm]
        out.append(dict(seed=seed,t=t,psi=e.psi,T=T,V=e.std_error**2-new,new=new,old=old,cell=any(i[3]>0 for i in I),absent=any(i[3]==0 for i in I),shipped=old>0,m=min([i[2] for i in I],default=99),label=e.support.label,shift=0. if e.unseen is None else e.unseen.shift))
    return out
L=lambda p:np.log(p/(1-p))
def read(D):
    D=D[D.label!="withheld"].copy(); s=D.psi*(1-D.psi); D["e"]=L(D.psi)-L(D["T"])
    for k in ("old","new"): D["se_"+k]=np.sqrt(D.V+D[k])/s; D["c_"+k]=D.e.abs()<=1.959964*D["se_"+k]
    D["flag"]=D.cell.astype(bool)|D.absent.astype(bool); D["only_empty"]=D.flag&~D.shipped.astype(bool); D["ratio"]=D.se_new/D.se_old; return D
if __name__=="__main__":
    out=sys.argv[1]; R,seed=int(sys.argv[2]),int(sys.argv[3]); st="static" in sys.argv; a=[x for x in sys.argv[4:] if x!="static"]; a=[float(x) for x in a[:6]]+a[6:]
    D=pd.DataFrame(sum(Parallel(4)(delayed(one)(seed*10000+i,*a,st) for i in range(R)),[])); lost=0
    if "err" in D: lost=int(D.err.notna().sum()); print(D.err.dropna().value_counts().head(3).to_string()); D=D[D.err.isna()]
    D.to_pickle(out); w=(D.label=="withheld").groupby(D.t).mean().round(3).to_dict(); D=read(D); g=D.groupby(["t","flag"])
    print(out,"lost",lost,"withheld",w); T=g[["c_old","c_new"]].mean().round(3); T["n"]=g.size(); T["only empty path"]=g.only_empty.sum(); T["ratio"]=g.ratio.median().round(2); print(T.to_string()); print(D.groupby("t")[["c_old","c_new"]].mean().round(3).to_string())
