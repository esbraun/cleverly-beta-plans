from tests.unit.test_cluster_jackknife_fitted import *
from sklearn.dummy import DummyRegressor
warnings.simplefilter("ignore")
rng = np.random.default_rng(369)
f = fitted_frame(60).copy()
f["A1"] = rng.binomial(1, .5 + .35*np.sign(f.W))
f["E1"] = rng.binomial(1, .5 - .4*np.sign(f.W))
f["E2"] = np.maximum(f.E1, rng.binomial(1, .02 + .45*(f.A2==1)))
f["A2"] = f.A2.where(f.E1==0)
for arm in [0,1]:
    plans = scripted_regimens({"p": (0,(arm,)*5),"a":(1,1)})
    r=LTMLE(plans, n_folds=5, random_state=0, isotonic=True,g_bounds=(1e-9,1.),
            reference="a", restricted_horizons=[2], simultaneous=False,
            outcome_learner=LogisticRegression(), pseudo_learner=DummyRegressor(),
            treatment_learner=LogisticRegression()).fit(f, **(FITTED_COLUMNS|{"outcome":["E1","E2"]}))
    print(arm, r.isotonic_moves)
    for n,x in r.estimates.items():
        print(n,round(x.psi,6),x.inference,x.supplies_inference,x.support.reason.count(POLICY_TIE))
    early = "risk_regimen[p, fold average @ t=1]"
    late = early.replace("t=1","t=2")
    d = r.repeats[0]
    replay=estimator_module._refit_bound(r,d,r.config.g_bounds)
    for store in [r,d,replay]:
        a,b=store.estimates[early],store.estimates[late]
        print(arm,round(a.psi,6),round(b.psi,6),a.supplies_inference,b.supplies_inference,a.support.reason.count(POLICY_TIE),b.support.reason.count(POLICY_TIE))
