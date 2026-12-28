"""laws4.py R seed n q1 q0 p1 p0 h1 h0 [drop]: policy share, treated share and treated hazard by W; hazard .1 untreated."""
import os,sys; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1"); sys.path.insert(0,'/tmp/x353')
import warnings; warnings.simplefilter("ignore")
import numpy as np,pandas as pd,proto4 as P
from joblib import Parallel,delayed
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
STATIC=bool(os.environ.get("STATIC")); GB=float(os.environ.get("GB","1e-3")); INT=bool(os.environ.get("INT")); TL=os.environ.get("TL")
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
LR=lambda: LogisticRegression(C=1e6,max_iter=3000)
R_=lambda h,t:1-(1-h)**t
def one(seed,n,q1,q0,p1,p0,h1,h0,sw=.1):
    rng=np.random.default_rng([seed,3]); n=int(n); w=rng.binomial(1,.5,n); cur=rng.binomial(1,np.where(w==1,p1,p0)); d={"W":w*1.}; alive=np.ones(n,bool)
    for k in (1,2,3):
        if k>1: cur=np.where(rng.random(n)<sw,1-cur,cur)
        y=rng.random(n)<np.where(cur==1,np.where(w==1,h1,h0),.1); C=rng.random(n)>.03
        d[f"A{k}"]=np.where(alive,cur,np.nan); d[f"C{k}"]=np.where(alive,C,np.nan); o=alive&C; d[f"Y{k}"]=np.where(o,y,np.nan); alive=o&~y
    f1=lambda h:(lambda q:np.column_stack([1-q,q]))(np.where(np.asarray(h["W"])==1,q1,q0))
    keep=lambda k:(lambda h:np.column_stack([1.-h[f"A{k-1}"],1.*h[f"A{k-1}"]]))
    pol=DynamicRegimen("stay",(Stochastic(f1,"q",density_kind="known"),)+tuple(Stochastic(keep(k),f"s{k}",density_kind="known") for k in (2,3)))
    if STATIC: pol=1; q1=q0=1.
    P.INFO.clear(); P.CELL.clear(); P.STATE.clear(); P.RAW.clear(); P.RAWINV.clear()
    try: r=LTMLE({"stay":pol,"never":0},reference="never",n_folds=1,simultaneous=False,survival_model="hazard",targeting="iterative",random_state=0,g_bounds=GB,outcome_learner=make_pipeline(PolynomialFeatures(2,interaction_only=True,include_bias=False),LR()) if INT else LR(),treatment_learner=DummyClassifier(strategy="prior") if TL else LR(),censoring_learner=LR()).fit(pd.DataFrame(d),treatment=["A1","A2","A3"],outcome=["Y1","Y2","Y3"],censoring=["C1","C2","C3"],baseline=["W"])
    except Exception as x: return [dict(seed=seed,err=type(x).__name__+str(x)[:90])]
    out=[]
    for t in (1,2,3):
        nm=f"risk_regimen[stay @ t={t}]"; e=r.estimates[nm];
        if not e.supplies_inference: out.append(dict(seed=seed,t=t,label="withheld",psi=e.psi,T=0.)); continue
        T=np.mean([q1*R_(h1,t)+(1-q1)*R_(.1,t),q0*R_(h0,t)+(1-q0)*R_(.1,t)])
        new=0. if e.node is None else e.node.node_variance; old=0. if e.node is None else P.SHIPPED.bound(e.node.gradient); I=[i for i in P.INFO if i[0]==nm]
        out.append(dict(seed=seed,t=t,psi=e.psi,T=T,V=e.std_error**2-new,new=new,old=old,cell=any(i[3]>0 for i in I),absent=any(i[3]==0 for i in I),m=min([i[2] for i in I],default=99),label=e.support.label,kish=r.fits[f"stay @ t={t}"].effective_n))
    return out
L=lambda p:np.log(p/(1-p))
def table(D,by):
    s=D.psi*(1-D.psi)
    for nm,v in dict(none=0*D.old,today=D.old,rule=D.new).items():
        se=np.sqrt(D.V+v); D["c_"+nm]=(L(D.psi)-L(D["T"])).abs()<=1.96*se/s; D["se_"+nm]=se
    g=D.groupby(by); return g[["c_none","c_today","c_rule","se_today","se_rule"]].mean().round(3).join(g.psi.std().rename("sd").round(3)).join(g.size().rename("n"))
if __name__=="__main__":
    R,seed=int(sys.argv[1]),int(sys.argv[2]); a=[float(x) for x in sys.argv[3:]]
    D=pd.DataFrame(sum(Parallel(4)(delayed(one)(seed*10000+i,*a) for i in range(R)),[])); print("==",*sys.argv[1:])
    if "err" in D: print(D.err.value_counts().head(2).to_string()); D=D[D.err.isna()]
    print("withheld",(D.label=="withheld").groupby(D.t).mean().round(3).to_dict()); D=D[D.label!="withheld"].copy(); D["kind"]=np.where(D.absent.astype(bool),"absent path",np.where(D.cell.astype(bool),"cell","none")); D.to_pickle("/tmp/x353/l4_"+("static_" if STATIC else "")+("gb_" if GB!=1e-3 else "")+("const_" if TL else "")+"_".join(sys.argv[1:])+".pkl")
    print(table(D[D.label=="supported"].copy(),["t","kind"]).to_string()); print(table(D.copy(),["t"]).to_string())
