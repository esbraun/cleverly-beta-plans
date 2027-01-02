"""24 clusters, 8 with the fixed first arm: plan (1, tilt) and (1, policy). df and effective count by estimator."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "X440" / "review"))
from bound import *
f=panel().sample(frac=1,random_state=1).reset_index(drop=True); n=len(f)
f["g"]=np.where(f.A==1,np.arange(n)%8,8+np.arange(n)%16)
pl={"ft":DynamicRegimen("ft",(1,Incremental(2.))),"fp":DynamicRegimen("fp",(1,Q)),"tt":DynamicRegimen("tt",T)}
g=np.column_stack([np.full(n,1/3),(1+f.L)/3])
for c,k,fk in ((ParametricGFormula,dict(n_draws=20),{}),(LTMLE,dict(n_folds=1,pseudo_learner=GLM()),dict(treatment_probabilities=g)),(IPSI,dict(n_folds=1,pseudo_learner=GLM()),{})):
    try: r=c(pl,**k,**o).fit(f,id="g",**roles,**fk)
    except Exception as e: print(c.__name__,type(e).__name__,str(e)[:150]); continue
    for a in pl:
        e=r.estimates[f"ey_regimen[{a}]"]; print(c.__name__,a,"df",e.reference_df,"se %.4f"%e.std_error,np.round(e.ci,3),e.inference)
