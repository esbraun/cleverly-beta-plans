from base import *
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
                covariates=["x"],weights="w",delta="obs")
        b=b.single() if hasattr(b,"single") else b
        print(cv,b.estimates["ate"].psi,b.fluctuations["mean"].folds[0].converged)
    except Exception as e: print(cv,type(e).__name__,str(e)[:180])
