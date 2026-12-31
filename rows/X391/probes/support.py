from law import *
for m in (2,3,4,5,10):
 for ts in [('att','atc'),('ate','ey1')]:
    z=sample(m,391)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        b=TMLE(estimands=ts,outcome_learner=Exact(),treatment_learner=DummyClassifier(),
             n_folds=10,random_state=0,q_bounds=(0.,20.),cv_evaluation=True,simultaneous=False
             ).fit(z,outcome='y',treatment='a',covariates=['x']).single()
        ref=trial(m)
        for k,v in b.estimates.items():
            print(m,k,v.psi,v.ci,v.inference,v.support.label,v.support.row,len(caught),
                np.allclose(v.ci,ref.estimates[k].ci),np.allclose(b.cv_targeting.pooled[k].ci,ref.cv_targeting.pooled[k].ci))
    a=np.random.default_rng([391,m,98]).integers(2,size=(10000,10,m))
    print('iid occupied both, any single treated',np.sum((a.min(2)!=a.max(2)).all(1)),np.sum((a.min(2)!=a.max(2)).all(1)&(a.sum(2)==1).any(1)))
