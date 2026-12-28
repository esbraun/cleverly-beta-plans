"""A policy that draws treatment at every visit, T visits: how often is the supplement on, and how wide. long.py out R seed n T q p h [het]"""
import sys; A=sys.argv; from laws5 import *
def one(seed,n,T,q,p,h,sw=0):
    rng=np.random.default_rng([seed,9]); n=int(n);T=int(T); w=rng.binomial(1,.5,n); d={"W":w*1.}; alive=np.ones(n,bool)
    for k in range(1,T+1):
        a=rng.binomial(1,p,n); y=rng.random(n)<np.where(a==1,h,h*1.5)
        d[f"A{k}"]=np.where(alive,a,np.nan); d[f"Y{k}"]=np.where(alive,y,np.nan); alive=alive&~y
    pol=DynamicRegimen("draw",tuple(Stochastic((lambda z:np.column_stack([np.full(len(np.asarray(z["W"])),1-q),np.full(len(np.asarray(z["W"])),q)])),f"s{k}",density_kind="known") for k in range(T)))
    for x in (P.INFO,P.CELL,P.STATE,P.RAW,P.RAWINV,P.KEEP): x.clear()
    try: r=LTMLE({"draw":pol,"never":0},reference="never",n_folds=1,simultaneous=False,survival_model="hazard",targeting="iterative",random_state=0,outcome_learner=LR(),treatment_learner=LR()).fit(pd.DataFrame(d),treatment=[f"A{k}" for k in range(1,T+1)],outcome=[f"Y{k}" for k in range(1,T+1)],baseline=["W"])
    except Exception as x: return [dict(seed=seed,err=type(x).__name__+str(x)[:200])]
    out=[]
    for t in range(1,T+1):
        nm=f"risk_regimen[draw @ t={t}]"; e=r.estimates[nm]; hb=q*h+(1-q)*h*1.5
        if not e.supplies_inference: out.append(dict(seed=seed,t=t,label="withheld",psi=e.psi,T=1-(1-hb)**t)); continue
        new=0. if e.node is None else e.node.node_variance; old=0. if e.node is None else P.SHIPPED.bound(e.node.gradient); I=[i for i in P.INFO if i[0]==nm]
        out.append(dict(seed=seed,t=t,psi=e.psi,T=1-(1-hb)**t,V=e.std_error**2-new,new=new,old=old,cell=any(i[3]>0 for i in I),absent=any(i[3]==0 for i in I),shipped=old>0,cells=len(I),label=e.support.label))
    return out
if __name__=="__main__":
    a=[float(x) for x in A[4:]]; D=pd.DataFrame(sum(Parallel(2)(delayed(one)(int(A[3])*10000+i,*a) for i in range(int(A[2]))),[])); D.to_pickle(A[1])
    if "err" in D: print(D.err.dropna().value_counts().head(3).to_string()); D=D[D.err.isna()]
    print(A[1:],D.groupby("t").label.value_counts().unstack().to_string()); D=read(D); g=D.groupby("t"); T=g[["flag","shipped","only_empty","absent","cells","c_old","c_new"]].mean().round(3); T["sd"]=g.e.std(); T["se/sd old"]=g.se_old.mean()/T.sd; T["se/sd new"]=g.se_new.mean()/T.sd; print(T.round(3).to_string())
