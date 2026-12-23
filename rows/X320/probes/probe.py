import sys, warnings, time, os
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
from cleverly.datasets import make_longitudinal_survival, make_point_survival
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE, LongitudinalData
from cleverly.validation import refute
from cleverly.validation._interpretation import fit_configuration, resolve
case = sys.argv[1]; t0 = time.time()
model = "hazard" if "haz" in case else "iterated_mean"
g = dict(outcome_learner=GLM(), pseudo_learner=GLM(), treatment_learner=GLM(), censoring_learner=GLM(),
         simultaneous=False, random_state=3, survival_model=model)
if model == "hazard": g.pop("pseudo_learner")
if "two" in case:
    f, _ = make_longitudinal_survival(2000, seed=11)
    r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=5, **g).fit(
        f, outcome=["Y1","Y2"], treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"])
else:
    k = 5 if "ev" in case else 2
    f, _ = make_point_survival(2000, seed=11, n_times=k)
    d = LongitudinalData.from_time_to_event(f, time="time", event="event", treatment="A", baseline=["W1","W2"])
    r = LTMLE({"a1": 1, "a0": 0}, reference="a0", n_folds=1 if "ev" in case else 5, **g).fit(d)
names = [e for e in r.estimates]
def cfg(e):
    c = fit_configuration(r, e); return dict(method=c.method, nodes=c.nodes, kind=c.estimand_kind, folds=c.cross_fitting, inf=c.inference, ev=c.min_event_count, cens=c.coarsened, n=c.n)
if "ev" in case:
    e = [x for x in names if x.startswith("risk_regimen")]; print(case, e)
    for x in e:
        if "a1" in x:
            z = resolve("evalue_limit", "time_to_event", fit_configuration(r, x)); print(case, x, cfg(x), z.rung, z.licensed)
    from cleverly import sensitivity
    import inspect
    ats=[a for a in e if "a1" in a]
    try:
        v = r.sensitivity.e_value(ats[-1]) if hasattr(r,"sensitivity") else None; print(v)
    except Exception as x: print("evalue call", type(x), str(x)[:300])
else:
    e = [x for x in names if x.startswith("ate_regimen")][-1]
    rep = refute(r, estimand=e, tests=("placebo",), n_replicates=20, random_state=11)["placebo"]
    print(case, e, cfg(e), "RUNG", rep.rung, "passed", rep.passed, "p", rep.statistic_pvalue)
    print("   ", rep.scope_sentence if hasattr(rep,"scope_sentence") else "")
print(case, "sec", round(time.time()-t0,1))
