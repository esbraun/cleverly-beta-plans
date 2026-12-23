import sys; sys.path.insert(0,'/tmp/x322-review')
from proto import *
from dataclasses import replace
from cleverly.validation import refute
from cleverly.validation._interpretation import fit_configuration, resolve, VERDICT_EVIDENCE
from cleverly.interventions import *
from cleverly.interventions import Shift, Static, Stochastic
from cleverly.msm import MSM
import tests.studies.ovb_limit_coverage as O
import tests.unit.test_longitudinal_verdict_scope as V
import tests.studies.refuter_calibration_longitudinal as L
from cleverly.longitudinal import *
from cleverly.learners import GLM
from cleverly.sensitivity.omitted_variable import omitted_variable_bounds
case=sys.argv[1]
def lim(tag,r,name):
    try:
        b=omitted_variable_bounds(r,name,cf_y=.3,cf_d=.2,rho=1.); print(tag,name,"features",b.features,"route",fit_configuration(r,name).ratio_route,{k:getattr(b,k) for k in dir(b) if k.startswith('limit') and not callable(getattr(b,k)) and k!='limit_reading'}, b.limit_reading and b.limit_reading.rung)
    except Exception as e: print(tag,type(e).__name__,str(e)[:260])
com=dict(outcome="Y",treatment="A",covariates=["W1","W2"]); law=O.shift_law
if case=="static":
    f=L.draw_end_of_study(1500,7)
    print(L.CELLS["S1"], L.REGIMENS)
    for plans,ref in (({"always":1,"never":0},"never"),({"first":(1,0),"never":(0,0)},"never"),({"always":(1,1),"first":(1,0)},"first"),({"a":(1,0),"b":(0,1)},"b")):
        r=SDR(plans,reference=ref,outcome_learner=GLM(family="gaussian"),pseudo_learner=GLM(family="gaussian"),treatment_learner=GLM(),n_folds=5,q_bounds=(-12.,12.),simultaneous=False,random_state=3).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]])
        e=[x for x in r.estimates if x.startswith("ate_regimen")][0]; import warnings; warnings.simplefilter("ignore")
        p=refute(r,estimand=e,tests=("placebo",),n_replicates=20,random_state=11)["placebo"]; print(plans,e,fit_configuration(r,e).regimens,p.rung,p.passed)
if case=="o5":
    f,_=O.draw_from_seed("O5",2600,5); pol=[Shift(0.,cap=3.,name="natural course"),Shift(1.,cap=3.,name="+1")]
    lim("measured",O.fit("O5",f),"ey_policy[+1]")
    from sklearn.linear_model import LogisticRegression
    try: r=O._estimator(policies=pol,ratio="classifier").fit(f,dose_atoms=law.DOSES,**com).single(); lim("classifier route",r,"ey_policy[+1]"); print(fit_configuration(r,"ey_policy[+1]").ratio_route)
    except Exception as e: print("classifier",type(e).__name__,str(e)[:300])
    g=f.copy(); rng=np.random.default_rng(1); g["A"]=np.clip(g.A+rng.uniform(-.5,.5,len(g)),0,3.4)
    for b in (4,20):
        try: r=O._estimator(policies=pol,density_bins=b).fit(g,**com).single(); lim(f"continuous dose, no atoms, bins={b}",r,"ey_policy[+1]"); print([point(r,p) for p in r.estimator.policies])
        except Exception as e: print("noatoms",type(e).__name__,str(e)[:300])
    try: r=O._estimator(policies=pol,ratio="classifier").fit(g,**com).single(); lim("continuous dose, classifier",r,"ey_policy[+1]")
    except Exception as e: print("noatoms-classifier",type(e).__name__,str(e)[:300])
if case=="msm":
    f,_=O.draw_from_seed("O4",2600,5)
    m=MSM.linear(modifiers=("W2",)); swapped=replace(m,terms=("(intercept)","W2","a","a:W2"))
    lim("measured",O.fit("O4",f),"msm[W2]")
    r=O._estimator(msm=swapped).fit(f,**com).single(); lim("terms swapped",r,"msm[W2]"); print(type(r.estimator.msm.design).__name__,r.estimator.msm.terms, r["msm[W2]"].psi, O.fit("O4",f)["msm[a]"].psi)
if case=="o3":
    f,_=O.draw_from_seed("O3",2600,5)
    lim("measured",O.fit("O3",f),"ey_regime[coin]")
    # regime with declared reference etc
if case=="guard":
    from tests.studies import canonical_point_survival_hazard as H, evalue_limit_coverage as E
    import cleverly.longitudinal as LL, inspect
    from cleverly.validation import _interpretation as I
    a=inspect.signature(LL.SurvivalDRTMLE.__init__).parameters; b=inspect.signature(LL.LTMLE.__init__).parameters
    print("default diffs",{k:(a[k].default,b[k].default) for k in a if k in b and a[k].default!=b[k].default and a[k].default is not inspect._empty}); print("only DR",{k:a[k].default for k in a if k not in b}); print("only LTMLE",[k for k in b if k not in a])
    f,_=E.draw_from_seed("E4",2000,5); d=H.SCENARIOS[E.SURVIVAL_SCENARIO].container(f)
    base=LL.LTMLE(H.REGIMENS,reference=H.REFERENCE,survival_model="hazard",n_folds=1,simultaneous=False,random_state=0,max_iter=H.MAX_ITER,**H.primary_learners()).fit(d)
    rows=[r for r in VERDICT_EVIDENCE if r.scope.methods and "LTMLE" in r.scope.methods]
    print("LTMLE rows",[(r.instrument,r.rule,r.study[0],r.scope.survival_models) for r in rows])
    for kw in ({},{"max_iter":100},{"max_iter":20},{"max_iter":5},{"max_iter":100,"step_bound":.01},{"max_iter":20,"tol":1e-3},{"targeting":"one_step"},{"reduced_learner":GLM()}):
        try: q=LL.SurvivalDRTMLE(H.REGIMENS,reference=H.REFERENCE,guard=(),n_folds=1,simultaneous=False,random_state=0,**H.primary_learners(),**kw).fit(d)
        except Exception as x: print(kw,type(x).__name__,str(x)[:200]); continue
        c=I.fit_configuration(q,E.NUMERATOR); print(kw,c.method,c.procedure,c.targeting,"inference",c.inference,"conv",q.converged,"dpsi",q[E.NUMERATOR].psi-base[E.NUMERATOR].psi,"dse",q[E.NUMERATOR].std_error-base[E.NUMERATOR].std_error,"mism with method LTMLE & no proc fix:",[r.scope.mismatches(replace(c,method="LTMLE",procedure="hazards by node")) for r in rows if r.instrument=="evalue_limit"], q.estimator.max_iter,q.estimator.tol)
