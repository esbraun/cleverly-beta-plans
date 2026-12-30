from base import *
from sklearn.linear_model import Ridge
from cleverly.learners.crossfit import Folds
labels=random_partition(n,5,seed=0).assignment
z=d.assign(w=r.uniform(.5,2,n))
z.loc[labels==0,"w"]=0.
for learner in (LinearRegression(),Ridge(alpha=100)):
    for t in ("ate","att","atc","par","ey_obs"):
        for j in (0,1):
            keep=labels>=j
            e=TMLE(estimands=(t,),n_folds=5-j,random_state=0,simultaneous=False,
                   q_bounds=(0.,20.),g_bounds=(.05,.95),targeting_scheme="fold",
                   outcome_learner=learner,treatment_learner=DummyClassifier())
            e._frozen_folds=(Folds(labels[keep]-j,5-j),)
            try:
                b=e.fit(z[keep].reset_index(drop=True),outcome="y",treatment="a",
                        covariates=["x"],weights="w").single()
                v=b.estimates[t]
                print(t,j,round(v.psi,9),round(v.std_error,8),
                      None if b.cv_targeting is None else list(b.cv_targeting.fold_evaluated))
            except Exception as err: print(type(err).__name__,str(err)[:78])
    print()
