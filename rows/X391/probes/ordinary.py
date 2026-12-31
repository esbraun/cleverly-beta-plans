from law import *
for m in [1,2,3,4,5,10,20,30]:
 for scheme in ['pooled','fold']:
    z=sample(m,391)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            b=TMLE(estimands=('ate','ey1','ey_obs')+(('att',) if m>1 else ()),outcome_learner=Exact(),
                treatment_learner=DummyClassifier(),n_folds=10,random_state=0,
                q_bounds=(0.,20.),targeting_scheme=scheme,cv_evaluation=True,simultaneous=False
                ).fit(z,outcome='y',treatment='a',covariates=['x']).single()
            for k,v in b.estimates.items():
                print(m,scheme,k,v.psi,v.ci,v.inference,v.support.label,v.support.row)
        except Exception as e:print(m,scheme,type(e).__name__,str(e)[:120])
        print(set(str(w.message)[:100] for w in caught))
