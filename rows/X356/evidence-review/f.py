import warnings,numpy as np,canon as C,size as S
from sklearn.dummy import DummyRegressor
warnings.simplefilter("ignore")

def fit(f,B,kind="tree",guard=("Q","g"),mode="canon",
        intercept=True,repeat=False,**kw):
    C.CFG.update(BASIS=mode,DIGITS=10,B=B)
    l=S.learners(kind)
    if kind in ("mono","quantile"):
        learner=(S.DecisionTreeRegressor(
            min_samples_leaf=40,monotonic_cst=[1])
            if kind=="mono" else
            DummyRegressor(strategy="quantile",quantile=.75))
        l=dict(S.learners("linear"),reduced_outcome_learner=learner)
    cols=["V","W"][:len(B)-int(intercept)]
    opts=dict(cross_fit=False)
    if repeat:
        opts=dict(cross_fit=True,n_folds=3,repeats=3)
    z=S.DRTMLE(
        outcome_learner=S.LinearRegression(),
        treatment_learner=S.LogisticRegression(C=np.inf),
        simultaneous=False,q_bounds=(-15.,35.),random_state=0,
        guard=guard,effect_modification=S.EffectModification(
            S.Linear(cols,intercept=intercept),
            S.Modifiers(cols),"difference"),
        **opts,**l,**kw).fit(
            f,outcome="Y",treatment="A",
            covariates=["V","W"]).single()
    return z

def report(z):
    a=list(z.estimates.values())
    T=C.LAST["T"]
    ic=np.column_stack([e.influence_curve for e in a])@T.T
    x=next(iter(z.fluctuations.values()))
    print(T@[e.psi for e in a],ic.std(0,ddof=1)/np.sqrt(len(ic)),
          x.reduction.exit_reason if x.reduction else "-",x.score)

f=S.frame(19,600,"q_wrong","normal")
f.pop("G")
for B in (np.eye(3),np.array([[1,3,-2],[0,2,.5],[0,.3,1]])):
    report(fit(f,B))

f.V=np.arange(600)%2
for k in ("tree","quantile","mono"):
    for B in (np.eye(2),np.array([[1,1],[0,-1]])):
        report(fit(f,B,k,("Q",)))

f.W=1-f.V
for mode in ("raw","canon"):
    try:
        report(fit(f,np.eye(2),"linear",("Q",),mode,
                   intercept=False,target_weights=True))
    except Exception as e:
        print(mode,str(e)[:280])
