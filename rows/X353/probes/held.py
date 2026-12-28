"""One treatment with three levels held over three visits; a policy gives 20% to level 2, which 1% took. Horizon risks."""
import sys; sys.path.insert(0,'/tmp/x353'); from laws3 import *
def h1(seed,n=1000):
    rng=np.random.default_rng([seed,9]); w=rng.binomial(1,.5,n); a=np.where(rng.random(n)<.006,2,rng.binomial(1,.4,n)); d={"W":w*1.,"A":a}; alive=np.ones(n,bool)
    for k in (1,2,3):
        C=rng.random(n)>.1; y=rng.random(n)<np.where(a==2,.4,.1); d[f"C{k}"]=np.where(alive,C,np.nan); o=alive&C; d[f"Y{k}"]=np.where(o,y,np.nan); alive=o&~y
    pol=DynamicRegimen("x",(Stochastic(lambda h:np.tile([.4,.4,.2],(len(h),1)),"q",density_kind="known"),)); P.INFO.clear(); P.CELL.clear(); P.STATE.clear()
    try: r=LTMLE({"x":pol,"ref":0},reference="ref",n_folds=1,simultaneous=False,random_state=0,survival_model="hazard",targeting="iterative",g_bounds=1e-3,outcome_learner=LR(),treatment_learner=LR(),censoring_learner=LR()).fit(pd.DataFrame(d),treatment="A",outcome=["Y1","Y2","Y3"],censoring=["C1","C2","C3"],baseline=["W"])
    except Exception as x: return [dict(seed=seed,err=type(x).__name__+str(x)[:90])]
    out=[]
    for t in (1,2,3):
        nm=f"risk_regimen[x @ t={t}]"; e=r.estimates[nm]; T=.8*R_(.1,t)+.2*R_(.4,t); new=0. if e.node is None else e.node.node_variance; old=0. if e.node is None or P.SHIPPED is None else P.SHIPPED.bound(e.node.gradient); I=[i for i in P.INFO if i[0]==nm]
        out.append(dict(seed=seed,t=t,psi=e.psi,T=T,V=e.std_error**2-new,new=new,old=old,cell=any(i[3]>0 for i in I),absent=any(i[2]==0 for i in I),label=e.support.label))
    return out
D=pd.DataFrame(sum(Parallel(3)(delayed(h1)(i) for i in range(int(sys.argv[1]))),[]))
if "err" in D: print(D.err.value_counts().head(3).to_string()); D=D[D.err.isna()]
D["kind"]=np.where(D.absent,"empty",np.where(D.cell,"cell","none")); print(D.label.value_counts().to_string()); print(table(D.copy(),["t","kind"]).to_string())
