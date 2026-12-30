from base import *
from cleverly.estimators._strata import refuse_empty_stratum_folds
ix=fold(0)
s=np.arange(n)%2
for col in ("strata","id"):
    z=d.assign(s=s if col=="strata" else np.arange(n))
    for how in ("cell","arm"):
        try:
            b=TMLE(n_folds=5,random_state=0,estimands=("ate",),simultaneous=False,
                outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),
                cv_evaluation=True,q_bounds=(0.,20.)).fit(z,outcome="y",treatment="a",
                    covariates=["x"],weights="w",**{col:"s"})
            b=b.single() if hasattr(b,"single") else b
            ix=next(iter(b.nuisance.folds))[1]
            w=np.ones(n)
            w[ix]=a[ix] if col=="strata" and how=="arm" else s[ix] if col=="strata" else 0.
            if col=="id": w[ix[:1]]=1
            data=b.data.with_weights(w,estimated=False)
            try:
                refuse_empty_stratum_folds(data,(b.nuisance.folds,))
                b.estimator._preflight_cluster_validation_folds(data,(b.nuisance.folds,))
            except Exception as e: print("fix",type(e).__name__,str(e)[:158])
            v=b.estimator.retarget(data,b.nuisance,estimands=("ate",))[0]["ate"]
            print(col,how,v.psi,v.std_error,v.inference)
        except Exception as e: print(col,how,type(e).__name__,str(e)[:150])
        if col=="id": break
z=d.copy()
z.loc[fold(0),"y"]=np.nan
z.loc[1:10,"y"]=np.nan
z["obs"]=z.y.notna().astype(int)
for cv in (True,False):
    try:
        b=TMLE(n_folds=5,random_state=0,estimands=("ate",),simultaneous=False,
            outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),
            missingness_learner=DummyClassifier(),targeting_scheme="fold",
            cv_evaluation=cv,q_bounds=(0.,20.)).fit(z,outcome="y",treatment="a",
                covariates=["x"],weights="w",missingness="obs")
        b=b.single() if hasattr(b,"single") else b
        print(cv,b.estimates["ate"].psi,b.fluctuations["mean"].folds[0].converged)
    except Exception as e: print(cv,type(e).__name__,str(e)[:180])
