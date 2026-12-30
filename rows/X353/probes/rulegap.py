"""A rule (no draw) with a level on which no follower is left. rulegap.py K: treat when V=1 (10% of 1,000 rows); 4% of them were treated; treated hazard .4 a visit, untreated .1; 10% dropout a visit."""
import sys; K=int(sys.argv[1]); sys.argv=['x']; from laws7 import *
from cleverly.interventions import *
def f1(s):
    rng=np.random.default_rng([s,77]); n=1000; v=rng.binomial(1,.1,n); a=rng.binomial(1,np.where(v==1,.04,.3)); d={"V":v*1.,"A":a}; alive=np.ones(n,bool); left={}
    for k in (1,2,3):
        left[k]=int((alive&(v==1)&(a==1)).sum()); y=rng.random(n)<np.where((a==1)&(v==1),.4,.1); C=rng.random(n)>.1; d[f"C{k}"]=np.where(alive,C,np.nan); o=alive&C; d[f"Y{k}"]=np.where(o,y,np.nan); alive=o&~y
    rule=DynamicRegimen("treatV",(lambda h:np.asarray(h["V"]).astype(int),),rule_kind="known")
    P.hz.HazardInputs.boundary_cells=P._bc; P.use("ship")
    try: r=LTMLE({"r":rule,"never":0},reference="never",n_folds=1,simultaneous=False,survival_model="hazard",targeting="iterative",random_state=0,g_bounds=1e-3,outcome_learner=LR(),treatment_learner=LR(),censoring_learner=LR()).fit(pd.DataFrame(d),treatment="A",outcome=["Y1","Y2","Y3"],censoring=["C1","C2","C3"],baseline=["V"])
    except Exception as x: return [dict(err=type(x).__name__+str(x)[:120])]
    out=[]
    for t in (1,2,3):
        e=[e for k,e in r.estimates.items() if k.startswith("risk") and "never" not in k and k.endswith(f"t={t}]")][0]; T=.9*surv([.1]*3,t)+.1*surv([.4]*3,t); s=e.psi*(1-e.psi)
        out.append(dict(t=t,left=min(left[k] for k in range(1,t+1)),status=e.inference,label=e.support.label,node=e.node is not None,cov=e.supplies_inference and abs(L(e.psi)-L(T))*s<=1.96*e.plugin_std_error))
    return out
D=pd.DataFrame(sum(Parallel(4)(delayed(f1)(i) for i in range(K)),[]))
if "err" in D: print(D.err.value_counts().head(3).to_string()); D=D[D.err.isna()]
D["left"]=D.left.clip(upper=3); print(D.groupby(["t","left","status","label"]).agg(n=("cov","size"),cov=("cov","mean"),node=("node","mean")).round(3).to_string())
