"""Which warnings and labels accompany the affected fits."""
import warnings, sys
from part2_probes import *
warnings.simplefilter("ignore")
def go(link,delta,shift,rare):
    d = frame(np.concatenate([t[:30] for t in (FOLDS[1:] if rare else FOLDS)])).assign(U=z+shift)
    d.loc[i,"U"]=shift+delta*z[i]; d.loc[i,"Y"]+=2*z[i]*d.A[i]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r=TMLE(outcome_learner=DummyRegressor(),treatment_learner=DummyClassifier(),n_folds=5,random_state=0,simultaneous=False,q_bounds=(0.,20.),targeting_scheme="fold",**both(link)).fit(d,outcome="Y",treatment="A",covariates=["V","W","U"]).single()
    e=list(r.estimates.values())[-1]
    print(link,delta,shift,"rare" if rare else "all folds hold V",f"{e.psi:.8f} {e.plugin_std_error:.6f}",fl(r).converged, "report",bool(r.cv_targeting.fold_evaluated), "label", next(iter(getattr(e.inference,"reasons",()) or ()),None) if hasattr(e,"inference") else [k for k in dir(e) if "stat" in k or "reason" in k])
    for m in w: print("   W:",str(m.message)[:330].replace("\n"," "))
for a in (("difference",1e-9,1,True),("log_ratio",1e-5,0,False),("log_ratio",1e-5,1,False),("log_ratio",1e-5,1,True)): 
    try: go(*a)
    except Exception as e: print(a,type(e).__name__,str(e)[:100])
