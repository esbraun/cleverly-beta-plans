import numpy as np, pandas as pd, warnings, sys
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen, Separable
from cleverly.interventions import Stochastic, ModifiedPolicy
lr=LogisticRegression(C=100,max_iter=500)
def data(seed,held,surv,cens,comp=False,n=1500):
    r=np.random.default_rng(seed);W=r.binomial(1,.4,n);A=r.binomial(1,.3+.3*W);L=r.binomial(1,.3+.3*A)
    B=A if held else r.binomial(1,.3+.3*L)
    s=lambda x:1/(1+np.exp(-x))
    ev=lambda b,a,l:r.binomial(1,s(b+.5*W+.6*a+.4*l))
    C1=r.binomial(1,.93,n) if cens else np.ones(n,int);C2=C1*(r.binomial(1,.93-.05*A) if cens else 1)
    D={"W":W,"A":A*1.}
    if surv:
        Y1=ev(-2.5,A,0)*1.;Y1[C1==0]=np.nan
        Y2=np.where(Y1==1,1.,ev(-2.,B,L));Y2=np.where((C2==1)|(Y1==1),Y2,np.nan);Y2[C1==0]=np.nan
        if comp:
            c=r.binomial(1,.5,n)
            for nm,v in(("dth",1),("rel",0)):
                y1=np.where(np.isnan(Y1),np.nan,(Y1==1)&(c==v));y2=np.where(np.isnan(Y2),np.nan,(Y2==1)&(c==v));D[nm+"1"]=y1;D[nm+"2"]=y2
        else: D["Y1"]=Y1;D["Y2"]=Y2
        alive=(C1==1)&(Y1==0); D["L"]=np.where(alive,L,np.nan);D["B"]=np.where(alive,B,np.nan); D["C1"]=C1;D["C2"]=np.where(alive,C2,np.nan if False else np.where(Y1==1,1,0))
    else:
        D["Y"]=np.where(C2==1,ev(-1.,B,L),np.nan);D["L"]=np.where(C1==1,L,np.nan);D["B"]=np.where(C1==1,B,np.nan);D["C1"]=C1;D["C2"]=C2
    f=pd.DataFrame(D); f["w"]=r.uniform(.5,2,n); return f
S=lambda q,nm:Stochastic(lambda h:np.tile([1-q,q],(len(h),1)),nm,density_kind="known")
def check(name,R,f,wt):
    n=len(f);W=f.W.to_numpy();out=[]
    for k,e in R.estimates.items():
        r=e._record
        if r is None or e.components: continue
        if len(set(r.factor_levels))>1: continue
        P=r.population;H=P.weights.copy().astype(float);t=np.zeros(n)
        for j,nd in enumerate(P.nodes):
            c=r.chances[j][np.arange(n),nd.taken]/nd.bounded[np.arange(n),nd.taken]
            H=H*np.where(nd.active,c,1.); t+=np.where(nd.active,H*r.residuals[j],0)
        rem=(e.influence_curve-t)/P.weights
        F=np.zeros(n,int)
        fo=getattr(R.repeats[0],'folds',None)
        if 'cf' in name: F=np.asarray(fo.assignment)
        hist=pd.DataFrame({"W":W,"F":F})
        for j,nd in enumerate(P.nodes):
            if j==1:
                hist["A"]=f.A; hist["L"]=f.L if "L" in f and "held" not in name else 0; 
            key=hist.astype(float).fillna(-9).apply(tuple,axis=1)
            for a in range(nd.bounded.shape[1]):
                u=nd.active&(P.weights>0)&(r.chances[j][:,a]>0)
                if j: u&=(r.chances[0][np.arange(n),P.nodes[0].taken]>0)
                for lab,x in (("pred",r.predictions[j]),("ordb",r.orders[j][0]),("ordr",r.orders[j][1])):
                    if x.shape[1]==1 and a: continue
                    q=pd.Series(x[u,min(a,x.shape[1]-1)]).groupby(key[u].to_numpy()).agg(np.ptp).max()
                    if q>1e-8: print("   READS THE TREATMENT",name,k,"node",j,"level",a,lab,round(q,4),"omitted",r.orders[j][2])
        out.append((k,max(np.ptp(rem[(W==v)&(F==q)]) for v in(0,1) for q in np.unique(F)),np.abs(t).max()))
    print(name,len(out),"max err %.1e"%max(o[1] for o in out),"scale %.2f"%max(o[2] for o in out), [o[0] for o in out if o[1]>1e-6][:3],flush=True)
def go(name):
    held="held" in name;surv="surv" in name or "comp" in name;comp="comp" in name;cens="cens" in name;wt="wt" in name
    f=data(5,held,surv,cens,comp)
    if held:
        pl={"one":1,"zero":0}
        if "stoch" in name: pl["mix"]=DynamicRegimen("mix",(S(.3,"m"),),rule_kind="known") 
    else:
        pl={"one":(1,1),"zero":(0,0),"mix":DynamicRegimen("mix",(S(.3,"m"),S(.6,"q")),rule_kind="known"),"rule":DynamicRegimen("rule",(1,lambda h:np.asarray(h["L"])*1.),rule_kind="known")}
    if "mtp" in name:
        up=ModifiedPolicy("up",apply=lambda a,h:np.ones_like(a),policy_kind="known");flip=ModifiedPolicy("flip",apply=lambda a,h:1-np.asarray(a,float),policy_kind="known");st=ModifiedPolicy("stay",apply=lambda a,h:a,policy_kind="known")
        pl={"up":DynamicRegimen("up",(up,up)),"flip":DynamicRegimen("flip",(flip,flip)),"zero":DynamicRegimen("zero",(st,st))}
    kw=dict(reference="zero",n_folds=2 if "cf" in name else 1,simultaneous=False,random_state=0,outcome_learner=lr,treatment_learner=lr)
    if "haz" in name and held: kw.pop("pseudo_learner",None)
    if "haz" in name:
        kw["survival_model"]="hazard"
        if not held: kw["targeting"]="one_step"
    kw["pseudo_learner"]=LinearRegression()
    if "haz" in name and held: kw.pop("pseudo_learner")
    if cens: kw["censoring_learner"]=lr
    out=[["dth1","rel1"],["dth2","rel2"]] if comp else (["Y1","Y2"] if surv else "Y")
    if comp: out={"dth":["dth1","dth2"],"rel":["rel1","rel2"]}
    E=SDR if "sdr" in name else LTMLE
    kf=dict(outcome=out,treatment="A" if held else ("A","B"),baseline=("W",),time_varying=((),("L",)) if not held else None)
    if held: kf.pop("time_varying")
    if surv: kf["times"]=None; kf.pop("times")
    if cens: kf["censoring"]=("C1","C2")
    if wt: kf["weights"]="w"
    try: check(name,E(pl,**kw).fit(f,**kf),f,wt)
    except Exception as ex: print(name,type(ex).__name__,str(ex)[:300],flush=True)
if __name__=="__main__":
    import multiprocessing as mp
    N=["haz held surv cens cf","held stoch surv cens","haz held stoch surv cens","haz held comp cens wt cf"]
    with mp.Pool(4) as p:p.map(go,N,chunksize=1)
