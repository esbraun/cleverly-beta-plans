from part2_probes import *
for scale in (1.,5000.,1e-5):
    v=np.random.default_rng(0).normal(size=N)*scale; v[FOLDS[0]]*=10
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        d=frame([0]).assign(V=v)
        TMLE(outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),n_folds=5,random_state=0,simultaneous=False,q_bounds=(0.,20.),targeting_scheme="fold",**msm(additive=True)).fit(d,outcome="Y",treatment="A",covariates=["V","W"])
    print(scale,[str(m.message)[:260] for m in w if "omitted" in str(m.message)])
