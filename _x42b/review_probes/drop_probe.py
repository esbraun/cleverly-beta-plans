import sys, time, warnings
sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x42b")
import os; os.environ["CLF"]="poly"
from law import *
from cleverly.interventions import ModifiedPolicy, Piece
from cleverly.longitudinal import DynamicRegimen
RS=int(sys.argv[1]) if len(sys.argv)>1 else 1000
def meth(q_bounds=None, outcome_learner=None):
    kw = dict(outcome_learner=outcome_learner or logit, pseudo_learner=LinearRegression(), treatment_learner=clf_poly(), ratio="classifier")
    t = Targeting(q_bounds=q_bounds) if q_bounds else Targeting()
    return TMLEMethod(models=ModelSpec(**kw), targeting=t, cross_fitting=CrossFitting(enabled=False), runtime=Runtime(random_state=RS, n_jobs=1))
T=time.time()
f = sample_c(10000, 1000, cens=False)
print("cols", list(f.columns), f.shape, "nan", int(f.isna().sum().sum()))
plans = P.regimens(P.LABELS, TAU)
eff = CausalStudy(f, design=design(cens=False)).identify(RegimeContrast(plans, reference="natural_prices"))
t0=time.time()
with warnings.catch_warnings(record=True) as W:
    warnings.simplefilter("always")
    r = eff.estimate(method=meth())
print("renewal fit s", round(time.time()-t0,2), [str(w.category.__name__) for w in W])
for k in ("ate_regimen[price_up vs natural_prices]","ate_regimen[price_down vs natural_prices]"):
    e=r[k]; print(k, round(e.psi,4), round(e.std_error,4), [round(x,4) for x in e.ci], e.support.label, "|", e.support.reason)
print("truths", P.truth(3,"ate[price_up]"), P.truth(3,"ate[price_down]"))
sup=r.diagnostics.support().to_frame(); print(sup.columns.tolist()); print(sup.round(3).to_string())
t0=time.time()
effR = CausalStudy(f, design=design(cens=False, outcome="R")).identify(RegimeContrast(plans, reference="natural_prices"))
with warnings.catch_warnings(record=True) as W:
    warnings.simplefilter("always")
    rr = effR.estimate(method=meth(q_bounds=(0.0,10.0), outcome_learner=LinearRegression()))
print("revenue fit s", round(time.time()-t0,2), [str(w.category.__name__)+":"+str(w.message)[:150] for w in W])
for k in ("ate_regimen[price_up vs natural_prices]","ate_regimen[price_down vs natural_prices]"):
    e=rr[k]; print(k, round(e.psi,4), round(e.std_error,4), [round(x,4) for x in e.ci], e.support.label, "|", e.support.reason)
# support step
def upf(factor, t):
    col=f"L{t}"
    knee=lambda h: np.asarray(P.upper(np.asarray(h[col],dtype=float))/factor, dtype=float)
    sc=(lambda a,h: factor*np.asarray(a,dtype=float), lambda b,h: np.asarray(b,dtype=float)/factor, lambda b,h: np.full_like(np.asarray(b,dtype=float),1/factor))
    return ModifiedPolicy(f"up{factor} at {t}", pieces=(Piece(-np.inf, knee, *sc), Piece(knee, np.inf)), policy_kind="known")
pl2 = {"natural_prices": plans["natural_prices"]}
for fct in (1.06,1.12,1.25): pl2[f"up{fct}"]=DynamicRegimen(f"up{fct}", tuple(upf(fct,t) for t in range(1,4)))
t0=time.time()
r2=CausalStudy(f, design=design(cens=False)).identify(RegimeContrast(pl2, reference="natural_prices")).estimate(method=meth())
print("support fit s", round(time.time()-t0,2))
fr=r2.to_frame(); print(fr.round(4).to_string())
for k in r2.estimates: print(k, r2[k].support.label)
s=r2.diagnostics.support().to_frame(); print(s[s.time==3].round(3).to_string())
for fct in (1.06,1.12,1.25):
    print(fct, "held share node 3", np.mean(f.A3.to_numpy()>=P.upper(f.L3.to_numpy())/fct).round(3))
# assessment
t0=time.time()
try:
    a = r.assess(include_refits=True, arguments={"truncation_curve": {"bounds":[0.01,0.5,0.7,0.8]}})
    led=a.to_frame(); print(led[["surface","check","status"]].to_string())
    try: print(a.report("truncation_curve").to_frame().round(5).to_string())
    except Exception as e: print("CURVE", type(e).__name__, str(e)[:600])
except Exception as e: print("ASSESS ERR", type(e).__name__, str(e)[:800])
print("assess s", round(time.time()-t0,2))
print("total", round(time.time()-T,1))
