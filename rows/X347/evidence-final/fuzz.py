"""usage: fuzz.py seed0 seed1 ; prints one json line per fit."""
import sys, json, warnings
import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.interventions import Stochastic, ModifiedPolicy
from cleverly.exceptions import CapabilityError, LongitudinalError
warnings.simplefilter("ignore")
def make(seed):
    g=np.random.default_rng(seed); o={}
    n=int(g.integers(150,400)); T=int(g.integers(1,4)); J=int(g.integers(1,3)); K=int(g.choice([1,T]))
    later=bool(K==1 and T>1 and g.random()<.25)
    W=g.integers(0,2,n); A=g.integers(0,2,(n,K))
    rate=g.choice([.0,.002,.02,.2,1.],size=(T,2,2,J),p=[.35,.1,.1,.2,.25])
    alive=np.ones(n,bool); cens=(not later) and g.random()<.3; un=np.ones(n,bool)
    Y=np.zeros((n,T,J)); C=np.ones((n,T))
    for k in range(T):
        foll=(A[:,:min(k+1,K)]==W[:,None]).all(1).astype(int)
        if cens:
            c=un&(alive|(C[:,k-1]==1 if k else True))&(g.random(n)<.05)&alive
            un=un&~c
        C[:,k]=un
        if k: Y[:,k]=Y[:,k-1]
        for j in range(J):
            e=alive&un&(g.random(n)<rate[k,W,foll,j]); Y[e,k,j]=1; alive&=~e
    d=pd.DataFrame({"W":W}); 
    for k in range(K): 
        d[f"A{k+1}"]=A[:,k].astype(float)
        if k: d.loc[(Y[:,k-1].sum(1)>0)|(C[:,k-1]==0),f"A{k+1}"]=np.nan
    for k in range(T):
        d[f"C{k+1}"]=C[:,k]
        for j in range(J): d[f"Y{j}{k+1}"]=np.where((C[:,k]==1)|(Y[:,k,j]==1)|(Y[:,k].sum(1)>0),Y[:,k,j],np.nan)
    if later:
        L=g.integers(0,2,n).astype(float); L[(Y[:,0].sum(1)>0)|(C[:,0]==0)]=np.nan; d["L"]=L
    mode=g.choice(["none","pos","zero"]); d["wt"]=1.0
    if mode!="none": d["wt"]=g.uniform(.2,2,n)
    if mode=="zero": d.loc[g.random(n)<.3,"wt"]=0
    d["cl"]=np.arange(n)//3
    o=dict(T=T,J=J,K=K,later=later,cens=cens,mode=mode,cluster=bool(g.random()<.3),
      alg="one_step" if later or g.random()<.5 else "iterative",
      folds=int(g.choice([1,1,2])),iso=bool(g.random()<.25),reps=int(g.choice([1,1,1,2])))
    if o["folds"]==1: o["reps"]=1
    b=None
    if g.random()<.4:
        b={}
        for k in range(1,T+1):
            if g.random()<.6:
                lo=g.choice([0,.002,.01],size=J); up=g.choice([.4,.5],size=J) if J==2 else g.choice([.5,.9,1.],size=1)
                b[k]=[(float(l),float(u)) for l,u in zip(lo,up)]
        b=b or None
    o["b"]=b; o["reg"]=str(g.choice(["rule","static","stoch","mtp"] if K==1 else ["rule","static","stoch"]))
    o["learner"]=str(g.choice(["glm","tree","dummy"]))
    return d,o
def q(o):
    """policy probability of arm 1 given W"""
    return {"rule":[0,1],"static":[1,1],"stoch":[.3,1],"mtp":[0,1]}[o["reg"]]
def oracle(d,o):
    n=len(d);T,J,K=o["T"],o["J"],o["K"]; p1=np.array(q(o),float)[d.W]
    out={}; ne=[0]*J; full=[None]*J; anyfoll=[]; info=[]
    f=(d.wt>0).to_numpy()
    cnt=[];cas=[]
    for k in range(T):
        risk=f&(d[f"C{k+1}"]==1).to_numpy()
        if k: risk&=(d[[f"Y{j}{k}" for j in range(J)]].fillna(0).sum(axis=1)==0).to_numpy()
        for m in range(min(k+1,K)):
            a=d[f"A{m+1}"].to_numpy(); risk&=np.where(a==1,p1>0,np.where(a==0,p1<1,False))
        cnt.append(int(risk.sum())); cas.append([int(((d[f"Y{j}{k+1}"]==1)&risk).sum()) for j in range(J)])
    b=o["b"] or {}
    for t in range(1,T+1):
        for j in range(J):
            key=(j,t)
            if min(cnt[:t])==0: out[key]="refuse"; continue
            own=sum(cas[k][j] for k in range(t)); oth=sum(sum(cas[k]) for k in range(t))-own
            if own==0:
                ex=any(k+1 in b and b[k+1][j][0]>0 for k in range(t)); out[key]="0x" if ex else "0"
            elif oth==0 and any(cas[k][j]==cnt[k] for k in range(t)):
                ok=False
                for k in range(t):
                    if cas[k][j]==cnt[k] and not(k+1 in b and b[k+1][j][1]<1) and not any(m+1 in b and b[m+1][i][0]>0 for m in range(k+1) for i in range(J) if i!=j): ok=True
                out[key]="1" if ok else "1x"
            else: out[key]="-"
    return out
def fit(d,o,model="hazard",hz=None,extra=None,**kw):
    T,J,K=o["T"],o["J"],o["K"]
    p=q(o)
    if o["reg"]=="rule": reg=DynamicRegimen("r",tuple((lambda h:np.asarray(h["W"],int)) for _ in range(K)),rule_kind="known")
    elif o["reg"]=="static": reg=1 if K==1 else (1,)*K
    elif o["reg"]=="mtp": reg=ModifiedPolicy("r",apply=lambda a,h:np.asarray(h["W"],float),policy_kind="known")
    else:
        dens=lambda h:np.column_stack([1-np.array(p)[np.asarray(h["W"],int)],np.array(p)[np.asarray(h["W"],int)]])
        reg=Stochastic(dens,"r",density_kind="known") if K==1 else DynamicRegimen("r",tuple(Stochastic(dens,f"s{i}",density_kind="known") for i in range(K)),rule_kind="known")
    L={"glm":LogisticRegression(C=100.),"tree":DecisionTreeClassifier(max_depth=2),"dummy":DummyClassifier(strategy="prior")}
    regs={"r":reg}; regs.update(extra or {})
    a=dict(n_folds=o["folds"],random_state=0,simultaneous=False,outcome_learner=L[o["learner"]],treatment_learner=LogisticRegression(),horizons=hz or list(range(1,T+1)))
    if o["reps"]>1:a["repeats"]=o["reps"]
    if model=="hazard":
        a.update(survival_model="hazard",targeting=o["alg"],step_size=.01)
        if o["later"]: a["pseudo_learner"]=LinearRegression()
        if o["b"]: a["node_bounds"]={k:v[0] for k,v in o["b"].items()} if J==1 else {f"c{j}":{k:v[j] for k,v in o["b"].items()} for j in range(J)}
    else: a.update(survival_model="iterated_mean",pseudo_learner=LinearRegression())
    if o["iso"]: a["isotonic"]=True
    if o["cens"]: a["censoring_learner"]=DummyClassifier(strategy="prior")
    a.update(kw)
    y=[f"Y0{k+1}" for k in range(T)] if J==1 else {f"c{j}":[f"Y{j}{k+1}" for k in range(T)] for j in range(J)}
    return LTMLE(regs,reference="r",**a).fit(d.reset_index(drop=True),outcome=y,treatment="A1" if K==1 else [f"A{k+1}" for k in range(K)],baseline=["W"],
      weights="wt" if o["mode"]!="none" else None,id="cl" if o["cluster"] else None,
      censoring=[f"C{k+1}" for k in range(T)] if o["cens"] else None,time_varying=[[],["L"]]+[[]]*(T-2) if o["later"] else None)
def cells(r,o):
    out={}
    for (f) in r.fits.values():
        if f.regimen.label!="r": continue
        j=0 if f.cause is None else int(f.cause[1]); nm=[k for k in r.estimates if k.startswith(("risk_regimen[r","cif_regimen[r")) and k.endswith(f"t={f.horizon}]") and (f.cause is None or f.cause in k)][0]
        e=r.estimates[nm]
        try: ci=[float(x).hex() for x in e.ci]
        except CapabilityError: ci=None
        out[j,f.horizon]=(float(e.psi),e.inference,ci,float(e.plugin_std_error).hex())
    return out
if __name__=="__main__":
    for s in range(int(sys.argv[1]),int(sys.argv[2])):
        d,o=make(s)
        try: c=cells(fit(d,o),o); c={f"{a},{b}":v for (a,b),v in c.items()}
        except (LongitudinalError,CapabilityError) as e: c="REF "+str(e)[:230]
        except Exception as e: c="ERR "+type(e).__name__+str(e)[:300]
        print(json.dumps({"s":s,"o":o,"or":{f"{a},{b}":v for (a,b),v in oracle(d,o).items()},"c":c}),flush=True)
