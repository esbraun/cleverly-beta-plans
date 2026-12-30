from base import *
from cleverly.estimators._strata import refuse_empty_stratum_folds
s=np.arange(n)%2
for col in ("strata","id"):
    z=d.assign(s=s if col=="strata" else np.arange(n))
    b=TMLE(n_folds=5,random_state=0,estimands=("ate",),simultaneous=False,
        outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),
        cv_evaluation=True,q_bounds=(0.,20.)).fit(z,outcome="y",treatment="a",
            covariates=["x","s"] if col=="strata" else ["x"],weights="w",**{col:"s"})
    b=b.single() if hasattr(b,"single") else b
    f=b.nuisance.folds
    ix=next(iter(f))[1]
    for how in (("cell","arm") if col=="strata" else ("one",)):
        w=np.ones(n)
        w[ix]=s[ix] if how=="cell" else a[ix] if how=="arm" else 0.
        if col=="id": w[ix[0]]=1
        data=b.data.with_weights(w,estimated=False)
        try:
            refuse_empty_stratum_folds(data,(f,))
            b.estimator._preflight_cluster_validation_folds(data,(f,))
        except Exception as e: print("fix",type(e).__name__)
        try:
            v=b.estimator.retarget(data,b.nuisance,estimands=("ate",))[0]["ate"]
            print(how,round(v.psi,6),round(v.std_error,6),v.inference)
        except Exception as e: print(how,type(e).__name__,str(e)[:62])
    for k in (20,50,240):
        hits=0
        for i in range(1000):
            w=r.permutation(np.arange(n)<k)
            sets=[j[w[j]] for _,j in f]
            if min(map(len,sets))>0:
                hits+=any(len(set(s[j]))<2 if col=="strata" else len(j)==1 for j in sets)
        print(col,k,hits)
