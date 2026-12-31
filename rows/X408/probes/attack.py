from routes import *
r=seeded(d)
N=[f"cif_regimen[rule, {c} @ t=2]" for c in "PQ"]
D=[f"ate_regimen[rule vs ctl, {c} @ t=2]" for c in "PQ"]
C=[n.replace("rule","ctl") for n in N]
F=[n.replace("t=2","t=1") for n in N]
def show(label,func,n,**kw):
    x=r.contrast(func,n,**kw)
    with proto.setting("off"): y=r.contrast(func,n,**kw)
    assert x.variance==y.variance and x.psi==y.psi
    print(label,line(y),"->",x.inference)
for a in (1e-9,1,1e9):
    show(a,lambda x:a*x.sum(),N)
show("weighted",lambda x:x[0]+.9*x[1],N)
show("mix",lambda x:x[0]-x[1],N)
show("last",lambda x:x[:2].sum()-x[2:].sum(),N+F)
show("cancel",lambda x:x.sum(),D+C)
show("complement",lambda x:1-x.sum(),N)
show("log",lambda x:np.log(x.sum()),N)
for a in (1e-9,1e-5,1):
    show(f"eps time {a}",lambda x:x[:2].sum()+a*x[2:].sum(),N+F)
    show(f"eps ctl {a}",lambda x:x[:2].sum()+a*x[2:].sum(),N+C)
show("zero derivative",lambda x:(x.sum()-1)**2,N,gradient=lambda x:np.zeros(2))
show("large offset",lambda x:1e12+x.sum(),N)
show("offset analytic",lambda x:1e12+x.sum(),N,gradient=lambda x:np.ones(2))
from cleverly.learners import GLM
for name,fn in {
"jack full":lambda:seeded(d.assign(cl=dw.cl),id="cl",cluster_variance="jackknife",outcome_learner=LogisticRegression(random_state=408016),competing_learner=LogisticRegression(random_state=408015)),
"ipw":lambda:L.SequentialIPW(REG,horizons=[1,2],n_folds=1,treatment_learner=LogisticRegression(random_state=408003),random_state=408004).fit(d,outcome=o,treatment="A",baseline=["W"]),
"gcomp":lambda:L.SequentialGComputation(REG,horizons=[1,2],n_folds=1,outcome_learner=GLM(family="binomial"),pseudo_learner=LinearRegression(),random_state=408004).fit(d,outcome=o,treatment="A",baseline=["W"]),
"gform dynamic":lambda:L.ParametricGFormula(REG,horizons=[1,2],random_state=408004).fit(d,outcome=o,treatment="A",baseline=["W"]),
"separable":lambda:seeded(ds,"hazard",regimens={**one,"split":L.Separable(arms={"P":1,"Q":0},first="P")},targeting="one_step"),
"late":lambda:seeded(d.assign(L=np.where(d.E1,np.nan,np.random.default_rng(408019).normal(size=len(d)))),time_varying=[[],["L"]]),
}.items():
    try:
        fitr=fn()
        for label in (["rule","split"] if name=="separable" else ["rule"]):
            with proto.setting("off"): x=total(fitr,label)
            print(name,label,line(x),"->",total(fitr,label).inference)
    except Exception as e: print(name,type(e).__name__,str(e)[:140])
