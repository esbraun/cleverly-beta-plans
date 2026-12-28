"""A treated level that only rows of observation weight 0 may receive under the policy (a subset fit through weights)."""
import sys; sys.argv=['x']; from laws5 import *
def go(kind,rule,h=.0,seed=1,n=1500):
    P.hz.HazardInputs.boundary_cells=P._bc if kind=="ship" else P.boundary_cells; P.use("ship" if kind=="ship" else "new")
    for x in (P.INFO,P.CELL,P.STATE,P.RAW,P.RAWINV,P.KEEP): x.clear()
    rng=np.random.default_rng(seed); w=rng.binomial(1,.5,n); a=rng.binomial(1,np.where(w==1,.3,.02)); d={"W":w*1.,"A":a,"wt":np.where(w==1,0.,1.)}; alive=np.ones(n,bool)
    for k in (1,2): y=rng.random(n)<np.where(a==1,np.where(w==1,.2,h),.1); d[f"Y{k}"]=np.where(alive,y,np.nan); alive&=~y
    q=Stochastic(lambda z:(lambda p:np.column_stack([1-p,p]))(np.where(np.asarray(z["W"])==1,.5,0.)),"q",density_kind="known")
    r=LTMLE({"q":q,"never":0},reference="never",n_folds=1,simultaneous=False,survival_model="hazard",targeting="iterative",random_state=0,outcome_learner=LR(),treatment_learner=LR()).fit(pd.DataFrame(d),treatment="A",outcome=["Y1","Y2"],baseline=["W"],weights="wt")
    return [(k,round(e.psi,4),round(e.plugin_std_error,5),e.node is not None) for k,e in r.estimates.items() if k.startswith("risk")]
for rule in ("policy",):
    for kind in ("ship","new"):
        try: print(rule,kind,go(kind,rule))
        except Exception as x: print(rule,kind,"RAISES",type(x).__name__,str(x)[:300])
