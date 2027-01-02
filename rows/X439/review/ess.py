"""Support report of the mixed fit beside LTMLE given the same natural probabilities, a bootstrap, a refuter."""
from three import *
from cleverly.validation import refute
dd=d.iloc[:1500].copy(); glm=GLM()
o=dict(random_state=1,simultaneous=False,outcome_learner=glm,treatment_learner=glm)
pl={k:plans[k] for k in ("PTT","TPT","TTP","T0P")}
r=ParametricGFormula(pl,n_draws=20,n_bootstrap=2,**o).fit(dd,**roles)
g=np.column_stack([m[:,1] for m in r.mechanism.treatment_observed])
l=LTMLE(pl,n_folds=1,**o).fit(dd,treatment_probabilities=g,**roles)
pd.set_option("display.width",250,"display.max_columns",40)
a,b=r.diagnostics.support(),l.diagnostics.support()
for x in (a,b): print(x.to_frame() if hasattr(x,'to_frame') else x)
for t in ("subset","placebo_treatment","random_common_cause"):
    try: print(t,refute(r,tests=[t],estimand="ey_regimen[TPT]",n_replicates=2,random_state=1))
    except Exception as e: print(t,type(e).__name__,str(e)[:200])
