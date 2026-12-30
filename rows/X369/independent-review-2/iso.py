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
    plans = scripted_regimens({"p": (1,(arm,)*5),"a":(0,0)})
    r=LTMLE(plans, n_folds=5, random_state=0, isotonic=True,
            reference="a", restricted_horizons=[2], simultaneous=False,
            outcome_learner=LogisticRegression(), pseudo_learner=DummyRegressor(),
            treatment_learner=LogisticRegression()).fit(f, **(FITTED_COLUMNS|{"outcome":["E1","E2"]}))
    print(arm, r.isotonic_moves)
    for n,x in r.estimates.items():
        print(n,round(x.psi,6),x.supplies_inference,x.support.reason.count(POLICY_TIE))
