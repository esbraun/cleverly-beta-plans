from tests.unit.test_cluster_jackknife_fitted import *
from sklearn.dummy import DummyRegressor

warnings.simplefilter("ignore")
rng = np.random.default_rng(369)
f = fitted_frame(400).copy()
f["A1"] = rng.binomial(1, .5 + .38*np.sign(f.W))
f["E1"] = rng.binomial(1, .5 - .4*np.sign(f.W))
f["E2"] = np.maximum(f.E1, rng.binomial(1, .1 + .45*(f.V1 == 1)))
f["A2"] = f.V1.where(f.E1 == 0)
for arm in (0, 1):
    plans = scripted_regimens({"p": (0, (arm,)*5), "a": (1, 1)})
    r = LTMLE(plans, n_folds=5, random_state=0, isotonic=True,
        g_bounds=(1e-6, 1.), reference="a", restricted_horizons=[2],
        simultaneous=False, outcome_learner=LogisticRegression(),
        pseudo_learner=DummyRegressor(), treatment_learner=LogisticRegression()
    ).fit(f, **(FITTED_COLUMNS | {"outcome": ["E1", "E2"]}))
    p = "p, fold average"
    x, y = [r[f"risk_regimen[{p} @ t={i}]"] for i in (1, 2)]
    c = r[f"ate_regimen[{p} vs a @ t=1]"]
    items = [x, y, c, c.components[0], r.rmst(p, 2)]
    assert all(z.supplies_inference for z in items)
    print(arm, len(r.isotonic_moves), [round(float(z.psi), 6) for z in items],
          [z.support.reason.count(POLICY_TIE) for z in items])

    for bound in (.0001, .001, .01, .05, .20):
        replay = estimator_module._refit_bound(r, r.repeats[0], (bound, 1.0))
        e = replay.estimates
        d = e[c.name]
        checks = [e[x.name], e[y.name], d, *d.components, e["risk_regimen[a @ t=2]"]]
        print("replay", bound, arm, [round(float(z.psi),6) for z in checks],
          [z.supplies_inference for z in checks], [z.support.reason.count(POLICY_TIE) for z in checks])
