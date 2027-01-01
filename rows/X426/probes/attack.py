from oracle import *
from cleverly.estimators.serialize import dumps,loads
warnings.simplefilter("ignore")
d,_=sample("extrap",4)
for route in ("plain","reverse","weights","scaled","cluster","stack","repeat","fold","zero","one"):
    frame=d.copy()
    kw={}
    if route=="reverse": frame=frame.iloc[::-1].reset_index(drop=True)
    if route in ("weights","scaled"):
        frame["wt"]=(np.arange(len(d))%13!=0)*(37. if route=="scaled" else 1.)
        kw["weights"]="wt"
    if route=="cluster":
        frame["Z"]=np.arange(len(d))//4
        kw["id"]="Z"
    if route in ("zero","one"): frame.Y=frame.Y*0+int(route=="one")
    m=c.TMLE(outcome_learner=c.ix(),treatment_learner=c.lr(),missingness_learner=c.ix(),
             cross_fit=route in ("stack","repeat","fold"),cv_evaluation=route=="fold",
             n_folds=5,repeats=3 if route=="repeat" else 1,random_state=71,
             simultaneous=False,estimands=("ey0","ey1","ey_obs","rr","or","ate"))
    try:
        f=m.fit(frame,delta="R",outcome="Y",treatment="A",covariates=["W"],**kw).single()
    except Exception as exc:
        if route not in ("zero","one","fold"): raise
        print(route,type(exc).__name__,str(exc)[:100])
        continue
    for j in (f,loads(dumps(f)),m.refit(f.data)):
        print(route,j["rr"].psi,j["rr"].ci,j.ratio("ey1","ey0",kind="rr").ci,
              j["ate"].interval_scale,len(j.repeats))
        if len(j.repeats)==1 and j["rr"].supplies_inference:
            ci,v=check(j,frame,"extrap",0,j["rr"],route=="cluster")
            print("candidate",ci[2],v[2])

from cleverly.interventions import Rule,Static
def rule(w):
    return 1-np.asarray(w["W"])
for opts in [dict(interventions=[Static(1),Rule(rule,name="rule",rule_kind="known")]),
             dict(cross_fit=True,n_folds=5,cv_evaluation=True,estimands=("ey1","ey0","ate")),
             dict(estimands=("rr","or"))]:
    try:
        z=c.TMLE(outcome_learner=c.ix(),treatment_learner=c.lr(),missingness_learner=c.ix(),
                 **({"cross_fit":False,"estimands":None}|opts),simultaneous=False,
                 random_state=71).fit(d,delta="R",outcome="Y",treatment="A",covariates=["W"]).single()
        names=[a for a in z.estimates if a.startswith("ey")]
        if names:
            e=z.ratio(*names[:2],kind="rr")
            print(names,e.psi,e.ci,e._added)
        else: print("alone",z["rr"].ci)
    except Exception as exc: print(type(exc).__name__,str(exc)[:175])
