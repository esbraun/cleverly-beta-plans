import time, sys, numpy as np, pandas as pd
exec(open(sys.argv[1]).read().split("n=int(")[0])
from cleverly import GComputationMethod, SDRMethod
f0 = sample_c(5000, 1000, cens=False)
d0 = LongitudinalTreatment(outcome="Y", treatment=[f"A{t}" for t in range(1,TAU+1)], baseline=["W1"],
   time_varying=[[f"L{t}"] for t in range(1,TAU+1)],
   continuous_treatment={f"A{t}": P.support(t) for t in range(1,TAU+1)})
plans = P.regimens(P.LABELS, TAU)
clf = make_pipeline(PolynomialFeatures(2, include_bias=False), StandardScaler(), LogisticRegression(C=1e6, max_iter=2000))
logit = LogisticRegression(max_iter=1000)
eff0 = CausalStudy(f0, design=d0).identify(RegimeContrast(plans, reference="natural_prices"))
m = TMLEMethod(models=ModelSpec(outcome_learner=logit, pseudo_learner=LinearRegression(), treatment_learner=clf, ratio="classifier"),
    cross_fitting=CrossFitting(enabled=False), runtime=Runtime(random_state=1, n_jobs=1))
t0=time.time(); r=eff0.estimate(method=m); print("ltmle complete s", time.time()-t0); print(r.summary().split("\n\n")[1]); print(r.summary().split("\n\n")[2][:300])
try:
    sd = SDRMethod(models=m.models, cross_fitting=m.cross_fitting, runtime=m.runtime)
    t0=time.time(); r2=eff0.estimate(method=sd); print("sdr s", time.time()-t0); print(r2.summary().split("\n\n")[1]); 
except Exception as e: print("SDR ERR", type(e).__name__, str(e)[:400])
try:
    g = GComputationMethod(models=ModelSpec(outcome_learner=logit, pseudo_learner=LinearRegression()))
    t0=time.time(); r3=eff0.estimate(method=g); print("gcomp s", time.time()-t0); print(r3.summary().split("\n\n")[1]); print(r3.summary().split("\n\n")[2][:300])
except Exception as e: print("GCOMP ERR", type(e).__name__, str(e)[:600])
try:
    t0=time.time(); a = r.assess(include_refits=True, arguments={"truncation_curve": {"bounds":[0.01,0.05,0.1]}}); print("assess s", time.time()-t0)
    led=a.to_frame(); print(led[["surface","check","status"]].to_string())
    print(a.report("support").to_frame().round(3).to_string())
except Exception as e: print("ASSESS ERR", type(e).__name__, str(e)[:600])
