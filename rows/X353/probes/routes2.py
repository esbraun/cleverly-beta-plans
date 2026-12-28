"""routes2.py route reps seed key=value...: today's interval, the prototype's, and no supplement, by the smallest cell."""
import os,sys; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1"); sys.path.insert(0,'/tmp/x353')
import warnings; warnings.simplefilter("ignore")
import numpy as np,pandas as pd,proto
from joblib import Parallel,delayed
from sklearn.linear_model import LogisticRegression,LinearRegression
from cleverly.longitudinal import LTMLE,DynamicRegimen,LongitudinalData
from cleverly.interventions import Stochastic
LR=lambda: LogisticRegression(C=1e6,max_iter=2000)
def panel(cur_fn,haz_fn,n,rng,K=3,c=.03,base=None,held=False):
    d=dict(base); alive=np.ones(n,bool); cur=None
    for k in range(1,K+1):
        cur=cur_fn(k,cur); C=rng.random(n)>c; y=rng.random(n)<haz_fn(k,cur)
        if not held: d[f"A{k}"]=np.where(alive,cur,np.nan)
        elif k==1: d["A"]=cur
        d[f"C{k}"]=np.where(alive,C,np.nan); o=alive&C; d[f"Y{k}"]=np.where(o,y,np.nan); alive=o&~y
    return pd.DataFrame(d)
risk=lambda h,t:1-(1-h)**t
def one(route,seed,P):
    rng=np.random.default_rng([seed,11]); n=int(P.get("n",2000)); q=P.get("q",.2); p=P.get("p",.01); h1=P.get("h",.5); h0=P.get("h0",.1); K=3
    w=rng.binomial(1,.5,n).astype(float); s={}; fk={}; hazard=True
    if "gb" in P: s["g_bounds"]=P["gb"]
    A=["A1","A2","A3"]
    if route=="three":
        a=np.where(rng.random(n)<p,2,rng.binomial(1,.4,n)); fr=panel(lambda k,c:a,lambda k,c:np.where(c==2,h1,h0),n,rng,base={"W":w},held=True)
        pol=DynamicRegimen("x",(Stochastic(lambda h:np.tile([.6,.4-q,q],(len(h),1)),"q",density_kind="known"),)*1); reg={"x":pol,"ref":0}; A="A"; s["targeting"]="one_step"
        T=lambda t:q*risk(h1,t)+(1-q)*risk(h0,t); T0=lambda t:risk(h0,t)
    elif route=="rule":
        v=rng.binomial(1,q,n).astype(float); a=np.where(v==1,rng.binomial(1,p,n),rng.binomial(1,.4,n)); w=v
        fr=panel(lambda k,c:a if k==1 else c,lambda k,c:np.where((c==1)&(v==1),h1,h0),n,rng,base={"W":v},held=True)
        reg={"x":DynamicRegimen("x",(lambda h:np.asarray(h["W"]).astype(int),),rule_kind="known"),"ref":0}; A="A"; s["targeting"]="one_step"
        T=lambda t:q*risk(h1,t)+(1-q)*risk(h0,t); T0=lambda t:risk(h0,t)
    elif route in("static_it","static_hz","cluster"):
        hazard=route!="static_it"; b0=None
        if route=="cluster":
            J=int(P.get("J",60)); cl=np.arange(n)%J; ac=(rng.permutation(J)%2)[cl]; fr_=rng.normal(size=J)[cl]*P.get("s",3.); a=ac
            hz=lambda k,c:1/(1+np.exp(-(fr_+np.log(h1/(1-h1))))); base={"W":w,"id":cl}; fk["id"]="id"
            g=np.random.default_rng(0).normal(size=200000)*P.get("s",3.); hh=1/(1+np.exp(-(g+np.log(h1/(1-h1))))); T=T0=lambda t:float(np.mean(1-(1-hh)**t))
        else:
            a=rng.binomial(1,p,n); hz=lambda k,c:np.where(c==1,h1,h0); base={"W":w}; T=lambda t:risk(h1,t);T0=lambda t:risk(h0,t)
        fr=panel(lambda k,c:a,hz,n,rng,base=base,held=True); reg={"x":1,"ref":0}; A="A"
    if hazard: s["survival_model"]="hazard"
    else: s["pseudo_learner"]=LinearRegression()
    proto.INFO.clear(); proto.SHIPPED=None; proto.use("new")
    try: r=LTMLE(reg,reference="ref",n_folds=1,simultaneous=False,random_state=0,outcome_learner=LR(),treatment_learner=LR(),censoring_learner=LR(),**s).fit(fr,treatment=A,outcome=["Y1","Y2","Y3"],censoring=["C1","C2","C3"],baseline=["W"],**fk)
    except Exception as x: return [dict(seed=seed,err=type(x).__name__+str(x)[:110])]
    out=[]
    for t in (1,2,3):
        for nm,tr in ((f"risk_regimen[x @ t={t}]",T(t)),(f"ate_regimen[x vs ref @ t={t}]",T(t)-T0(t))):
            e=r.estimates[nm]; node=0. if e.node is None else e.node.node_variance; ship=0. if e.node is None else proto.SHIPPED.bound(e.node.gradient)
            ms=[i[2] for i in proto.INFO if i[0]==f"risk_regimen[x @ t={t}]"]
            out.append(dict(seed=seed,t=t,kind=nm[:4],psi=e.psi,truth=tr,V=(e.std_error if e.supplies_inference else np.nan)**2-node,new=node,ship=ship,m=min(ms,default=99),label=e.support.label,inf=e.inference))
    return out
if __name__=="__main__":
    route,R,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); P={k:float(v) for k,v in (x.split("=") for x in sys.argv[4:])}
    D=pd.DataFrame(sum(Parallel(4)(delayed(one)(route,seed*100000+i,P) for i in range(R)),[]))
    print("==",*sys.argv[1:])
    if "err" in D: print(D.err.value_counts().head(3).to_string()); D=D[D.err.isna()]
    if "psi" not in D: sys.exit()
    print(D.groupby(["kind","label","inf"]).size().to_string())
    D=D[~D.inf.isin(["out_of_range_plugin","constant_node_plugin"])]
    D["thin"]=pd.cut(D.m,[-1,0,1,2,3,5,20,98,99],labels=["0","1","2","3","4-5","6-20","21+","none"])
    for nm,v in dict(none=0,today=D.ship,new=D.new).items():
        se=np.sqrt(D.V+v); D["c_"+nm]=(D.psi-D.truth).abs()<=1.96*se; D["w_"+nm]=se
    print(D.groupby(["kind","thin"],observed=True)[["c_none","c_today","c_new","w_today","w_new"]].mean().round(3).join(D.groupby(["kind","thin"],observed=True).size().rename("n")).to_string())
