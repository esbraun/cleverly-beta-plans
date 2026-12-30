"""Own inputs: few clusters with zero weights, changed unit, a contrast of two affected estimates, one-value outcome, empty plan."""
from lib import *
from rare import law,P,N,X
def fit(d,b=.06,X=X,terms=("1",*N[1:],"W"),**kw): return LTMLE(P,reference=None,msm=MSM(design=X,terms=terms,design_kind="known"),g_bounds=(b,1.),n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]],**kw)
pr=lambda r:{k:(round(v["R"],6),round(v["H"],5),v["hold"],v["st"]) for k,v in r.items()}
g=np.random.default_rng(77); d=law(4000,g,-.9); d["Y"]=1+d.W+.8*d.L2+d.A1+g.normal(size=len(d))
a=rule(fit(d)); e=d.assign(Y=1000*d.Y-5e4); b=rule(fit(e)); print("continuous",pr(a)); print("unit max gap R",max(abs(a[k]["R"]-b[k]["R"]) for k in a),"H",max(abs(a[k]["H"]-b[k]["H"]) for k in a))
d["w"]=g.uniform(.3,1.7,len(d)); d.loc[::9,"w"]=0; d["id"]=np.arange(len(d))%12
q=rule(fit(d,weights="w",id="id")); print("12 clusters, zero weights",pr(q)); z=d[d.w>0].reset_index(drop=True); y=rule(fit(z,weights="w",id="id")); print("rows of weight 0 deleted: max gap R",max(abs(q[k]["R"]-y[k]["R"]) for k in q),"H",max(abs(q[k]["H"]-y[k]["H"]) for k in q))
f=fit(d.drop(columns=["w","id"])); 
Xb=lambda l,h,w:np.column_stack([np.ones(len(w))]+[np.full(len(w),float(str(l)==k)) for k in ("never","first","second")]+[w.W])
u=rule(fit(d.drop(columns=["w","id"]),X=Xb,terms=("1","never","first","second","W"))); print("recoded reference always: never coef",pr(u)["never"],"vs always coef",pr(rule(f))["always"]); print("always-second needs its own reading: coefficient under reference always",pr(u)["second"])
o=d.assign(Y=1.0)
try: print("one value",pr(rule(fit(o))))
except Exception as ex: print("one value",type(ex).__name__,str(ex)[:150])
