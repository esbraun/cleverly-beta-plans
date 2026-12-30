"""cmp2.py new|proto out: node variance, decision variance and status of many fits, for a comparison across versions."""
import sys,os; mode,out=sys.argv[1:3]
sys.path[:0]=(["/tmp/x353/stub","CHECKOUT/src"] if mode=="new" else ["/tmp/x353/pr2" if mode=="proto2" else "/tmp/x353/pr","/tmp/x353/base/src"])+["/tmp/x353"]
from laws7c import *; import cleverly; assert cleverly.__file__.startswith(sys.path[1]),cleverly.__file__
from cleverly.longitudinal import LongitudinalData
def rec(tag,r):
    o=[]
    for nm,e in r.estimates.items():
        if e.node is None: o.append((tag,nm,e.psi,np.nan,np.nan,e.inference)); continue
        d=e.node.decision_variance if mode=="new" else P.SHIPPED.bound(e.node.gradient)
        o.append((tag,nm,e.psi,e.node.node_variance,d,e.inference))
    return o
CELLS=dict(light=(.5,.05,.05,.004,.004,.3,.3),rare=(.5,.2,.2,.003,.003,.4,.4),unequal=(.5,.3,.003,.004,.06,.3,.002),swapped=(.5,.6,.15,.3,.004,0,.4),wide=(.5,.3,.02,.02,.0006,.05,.6))
def job(j):
    kind,s=j; tag=f"{kind}{s}"
    for x in (P.INFO,P.CELL,P.STATE,P.RAW,P.RAWINV,P.KEEP): x.clear()
    try:
        if kind in CELLS: return rec(tag,fit(s,2000,*CELLS[kind]))
        if kind=="static": return rec(tag,fit(s,2000,.5,1,1,.3,.004,"0.15,0,0","0.02,.4,.4",static=True))
        if kind.startswith("mix"):
            rng=np.random.default_rng(s); n=1500; w=rng.integers(0,2,n); d={"W":w*1.}; alive=np.ones(n,bool)
            for k in (1,2,3):
                g=np.where(w==1,.5,.03) if k==2 else np.full(n,.5); A=rng.random(n)<g; y=rng.random(n)<np.where((A&(k>=2)),.01,.15); C=rng.random(n)>.03
                d[f"A{k}"]=np.where(alive,A,np.nan); d[f"C{k}"]=np.where(alive,C,np.nan); o=alive&C; d[f"Y{k}"]=np.where(o,y,np.nan); alive=o&~y
            half=Stochastic(lambda h:np.full((len(h["W"]),2),.5),"half",density_kind="known"); reg={"mix":DynamicRegimen("mix",(half,1,1)),"always":1}
            st=dict(n_folds=1,random_state=0,outcome_learner=LR(),treatment_learner=LR(),censoring_learner=LR())
            if "iter" in kind:
                from sklearn.linear_model import LinearRegression; st["pseudo_learner"]=LinearRegression()
            else: st.update(survival_model="hazard",targeting="one_step")
            return rec(tag,LTMLE(reg,**st).fit(pd.DataFrame(d),treatment=["A1","A2","A3"],outcome=["Y1","Y2","Y3"],censoring=["C1","C2","C3"],baseline=["W"]))
        rng=np.random.default_rng(s); n=900; w=rng.integers(0,2,n); K=3 if "held" in kind else 2
        p=np.where(w[:,None]==1,[[.5,.47,.03]],[[.3,.6,.1]]) if K==3 else np.where(w[:,None]==1,[[.5,.5]],[[.96,.04]])
        a=(rng.random(n)[:,None]>p.cumsum(1)).sum(1); t=np.ones(n)*4.; ev=np.zeros(n,int)
        for k in (4,3,2,1):
            hit=rng.random(n)<np.where((a==K-1)&(k>=2),.02,.15); t=np.where(hit,k,t); ev=np.where(hit,1,ev)
        c=rng.random(n)<.1; ev=np.where(c,0,ev); t=np.where(c,rng.integers(1,5,n),t).astype(float)
        if "cause" in kind: ev=ev*rng.integers(1,3,n)
        D=pd.DataFrame(dict(time=t,event=ev,A=a,W=w)); kw={}
        if "clus" in kind: D["id"]=np.where(np.arange(n)<400,np.arange(n)//20,np.arange(n)); kw["id"]="id"
        if "wt" in kind: D["wt"]=rng.uniform(.3,3,n)*(rng.random(n)>.03); kw["weights"]="wt"
        if "cause" in kind: kw["causes"]={1:"c1",2:"c2"}
        data=LongitudinalData.from_time_to_event(D,time="time",event="event",treatment="A",baseline=["W"],grid=[1,2,3,4],**kw)
        pol=lambda h:(lambda x:np.column_stack([1-x]+[x*0]*(K-2)+[x]))(np.where(np.asarray(h["W"])==1,.2,.6))
        regs={"top":K-1,"rule":DynamicRegimen("rule",(lambda h:np.where(np.asarray(h["W"])==1,K-1,0),),rule_kind="known"),"pol":Stochastic(pol,"pol",density_kind="known")}
        st=dict(n_folds=2 if "cf" in kind else 1,random_state=0,outcome_learner=LR(),treatment_learner=LR(),censoring_learner=LR())
        if "iter" in kind:
            from sklearn.linear_model import LinearRegression; st["pseudo_learner"]=LinearRegression()
        else: st.update(survival_model="hazard",targeting="one_step" if "one" in kind else "iterative")
        if "trim" in kind: st["ratio_trim"]=.98
        return rec(tag,LTMLE(regs,**st).fit(data))
    except Exception as x: return [(tag,type(x).__name__+str(x)[:120],0,0,0,"")]
if __name__=="__main__":
    jobs=[(k,s) for k in [*CELLS,"static"] for s in range(5)]+[(k,s) for k in ("mix_haz","mix_iter","held","held_one","held_wt","held_clus","held_cause","held_cf","held_trim","bin_iter","bin_iter_wt","bin_iter_clus","bin_iter_cf","held_iter","bin_iter_trim","bin_one_clus_wt") for s in range(4)]
    R=sum(Parallel(3)(delayed(job)(j) for j in jobs),[]); pd.DataFrame(R,columns=["tag","name","psi","node","dec","status"]).to_pickle(out)
