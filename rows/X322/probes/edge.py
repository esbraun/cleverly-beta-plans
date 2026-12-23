import sys, warnings, time
sys.path.insert(0, "/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
import numpy as np
from cleverly.datasets import make_longitudinal_survival, make_point_survival
from cleverly.learners import GLM
from cleverly.longitudinal import *
from cleverly import longitudinal as L
from cleverly.validation import refute
from cleverly.validation._interpretation import fit_configuration, resolve
from tests.studies.refuter_calibration_longitudinal import draw_end_of_study, REGIMENS, REFERENCE
from cleverly.sensitivity import evalue
case=sys.argv[1]
def show(r, e):
    p=refute(r, estimand=e, tests=("placebo",), n_replicates=20, random_state=11)["placebo"]
    c=fit_configuration(r,e); print(case, e, c.method, "nodes",c.nodes,"weighted",c.weighted,"targeting",c.targeting,"RUNG",p.rung,p.passed); 
    if p.rung!="L2": print("  ", p.scope_sentence)
surv=dict(outcome=["Y1","Y2"], treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"])
g=dict(outcome_learner=GLM(), treatment_learner=GLM(), censoring_learner=GLM(), simultaneous=False, random_state=3, n_folds=5)
if case=="two_haz_onestep":
    f,_=make_longitudinal_survival(2000,seed=11)
    r=LTMLE({"always":1,"never":0},reference="never",survival_model="hazard",targeting="one_step",**g).fit(f,**surv); show(r,"ate_regimen[always vs never @ t=2]")
if case=="weights":
    f,_=make_longitudinal_survival(2000,seed=11); f=f.copy(); f["w"]=np.random.default_rng(1).uniform(.2,3,len(f))
    r=LTMLE({"always":1,"never":0},reference="never",pseudo_learner=GLM(),**g).fit(f,weights="w",**surv); show(r,"ate_regimen[always vs never @ t=2]")
if case.startswith("eos"):
    f=draw_end_of_study(1500,7); gg=GLM(family="gaussian")
    base=dict(reference="never",simultaneous=False,random_state=3)
    est={"eos_sdr":lambda:L.SDR({"always":1,"never":0},outcome_learner=gg,pseudo_learner=GLM(family="gaussian"),treatment_learner=GLM(),n_folds=5,q_bounds=(-12.,12.),**base),
     "eos_ipw":lambda:L.SequentialIPW({"always":1,"never":0},treatment_learner=GLM(),**base)}[case]()
    r=est.fit(f,outcome="Y",treatment="A1",baseline=["W1","W2"],time_varying=[[],["L2"]]); print("held",r.data.treatment_held); show(r,[x for x in r.estimates if x.startswith("ate_regimen")][-1])
if case=="evalue":
    from tests.studies import canonical_point_survival_hazard as S
    import tests.studies.evalue_limit_coverage as EV
    f,_=S.draw_from_seed(EV.SURVIVAL_SCENARIO,2000,5); d=S.SCENARIOS[EV.SURVIVAL_SCENARIO].container(f)
    lr=S.primary_learners(); print("ALGO",S.ALGORITHM,list(lr))
    print([n for n in dir(evalue) if "value" in n.lower() and not n.startswith("_")])
    for tag,kw in {"hazard":dict(survival_model="hazard"),"hazard_onestep":dict(survival_model="hazard",targeting="one_step"),"iterated_mean":dict(survival_model="iterated_mean")}.items():
        r=LTMLE(S.REGIMENS,reference=S.REFERENCE,n_folds=1,simultaneous=False,random_state=0,max_iter=S.MAX_ITER,**kw,**lr,**({"pseudo_learner":GLM()} if tag=="iterated_mean" else {})).fit(d)
        for t in (5,1):
          try:
            v=r.sensitivity.evalue((EV.NUMERATOR.replace("t=5",f"t={t}"),EV.DENOMINATOR.replace("t=5",f"t={t}"))) ; print(tag,t,"descriptive",v.limit_descriptive,"rung",v.limit_reading.rung,"inference",r[EV.NUMERATOR].inference,"limit",v.evalue_limit if hasattr(v,"evalue_limit") else [x for x in dir(v) if "limit" in x])
          except Exception as x: print(tag,t,type(x).__name__,str(x)[:400])

if case=="dose":
    import tests.studies.refuter_calibration_band as B
    f=B.draw_panel(2500,5) if hasattr(B,"draw_panel") else None
    if f is None: print([x for x in dir(B) if "draw" in x or "panel" in x.lower()]); raise SystemExit
    f=f[0] if isinstance(f,tuple) else f
    cell=B.CELLS["LJ1"]
    from cleverly.learners import GLM
    one={k:B.DynamicRegimen(k,(v.plan[0],)) if hasattr(v,"plan") else v for k,v in B.REGIMENS.items()}
    est=LTMLE(one,reference=B.REFERENCE,ratio="classifier",outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=__import__("sklearn.linear_model",fromlist=["x"]).LogisticRegression(max_iter=2000),n_folds=5,simultaneous=False,random_state=3)
    r=est.fit(f,outcome="Y",treatment="A1",baseline=["W"],time_varying=[[f"L{k}"] for k in (1,2,3)],continuous_treatment={"A1":B.PANEL_SUPPORTS["A1"]})
    print("held",r.data.treatment_held); show(r,[x for x in r.estimates if x.startswith("ate_regimen")][-1])
if case=="pointw":
    from cleverly.estimators import TMLE
    from sklearn.linear_model import LinearRegression, LogisticRegression
    rng=np.random.default_rng(4); import pandas as pd
    n=2500; W=rng.normal(size=n); A=rng.binomial(1,1/(1+np.exp(-.4*W))); Y=W+A+rng.normal(size=n)
    f=pd.DataFrame(dict(W=W,A=A,Y=Y,w=rng.uniform(.2,3,n)))
    r=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=5,simultaneous=False,random_state=1,q_bounds=(-12,12)).fit(f,outcome="Y",treatment="A",covariates=["W"],weights="w")
    r=r.single() if hasattr(r,"single") else r; show(r,"ate")
if case=="axes":
    f,_=make_longitudinal_survival(2000,seed=11)
    r=LTMLE({"always":1,"never":0},reference="never",pseudo_learner=GLM(),**g).fit(f,**surv)
    print(r.parameter_index); print({k:getattr(r.config,k,None) for k in ("survival_model","targeting","outcome_kind","horizons")}, r.data.n_decisions, r.data.is_weighted)
    show(r,"ate_regimen[always vs never @ t=1]")
    for t in ("one_step",):
        try: r=LTMLE({"always":1,"never":0},reference="never",pseudo_learner=GLM(),targeting=t,**g).fit(f,**surv); show(r,"ate_regimen[always vs never @ t=2]")
        except Exception as x: print("iterated one_step",str(x)[:250])
    d=draw_end_of_study(1500,7); r=L.SequentialIPW({"always":1,"never":0},reference="never",treatment_learner=GLM(),simultaneous=False).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]])
    print(r.parameter_index,{k:getattr(r.config,k,None) for k in ("survival_model","targeting","outcome_kind")})
