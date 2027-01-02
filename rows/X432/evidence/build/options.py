"""Exercise excluded extremes on the same rows and folds, including refits."""

from pairs import *
from cleverly.estimators.serialize import loads, dumps
from cleverly.longitudinal.estimator import longitudinal_truncation_curve

warnings.simplefilter("ignore")


def run(kind, opt, extreme):
    data = draw(2)
    data["unit"] = np.arange(len(data)) // 2
    data["S"] = (data.W > 0).astype(int)
    data.loc[0:39, "wt"] = 0.0
    if extreme:
        data.loc[0:39, ["A", "B"]] = np.linspace(-9, 14, 40)[:, None] * np.ones((1, 2))
    learner = LogisticRegression(C=np.inf, solver="newton-cholesky", max_iter=200, tol=1e-12)
    args = dict(
        outcome_learner=learner, treatment_learner=learner, random_state=432091, simultaneous=False
    )
    cols = dict(outcome="Y", weights="wt")
    if opt in ("cluster", "repeat", "boot"):
        cols.update(id="unit")
    if opt == "repeat":
        args.update(n_folds=5, repeats=3)
    if opt == "boot":
        args.update(n_bootstrap=4)
    if opt == "variance":
        args.update(variance="policy_weighted")
    if opt == "missing":
        data["seen"] = (data.index % 8 != 0).astype(int)
        data.loc[data.seen == 0, "Y"] = np.nan
        if kind == "P":
            args.update(missingness_learner=learner)
            cols.update(delta="seen")
        else:
            data["first"] = 1
            cols.update(censoring=["first", "seen"])
            args.update(censoring_learner=learner)
    if opt == "strata":
        cols.update(strata=["S"])
    pol = [Shift(0.0, cap=None), Shift(0.3, cap=None)]
    if kind == "P":
        engine = TMLE(policies=pol, cross_fit=opt == "repeat", **args)
        out = engine.fit(
            data, treatment="A", treatment_kind="continuous", covariates=["W", "S"], **cols
        )
        results = list(out.values())
    else:
        if opt != "repeat":
            args.update(n_folds=1)
        engine = (LTMLE if kind == "L" else SDR)(
            {"natural": pol[0], "up": pol[1]},
            reference="natural",
            pseudo_learner=LinearRegression(),
            **args,
        )
        results = [
            engine.fit(
                data,
                treatment=["A", "B"],
                baseline=["W", "S"],
                time_varying=[[], []],
                continuous_treatment=["A", "B"],
                **cols,
            )
        ]
    values = []
    for result in results:
        saved = loads(dumps(result))
        assert sig(saved) == sig(result)
        if opt == "boot":
            for k, v in result.bootstrap.draws.items():
                np.testing.assert_array_equal(saved.bootstrap.draws[k], v)
                values.extend(v)
        values.extend(x.psi for x in saved.estimates.values())
        for x in saved.estimates.values():
            if opt == "boot":
                assert x.bootstrap is not None
                values.append(x.bootstrap.std_error)
        try:
            if kind == "P":
                for nuisance in result.nuisances:
                    estimates, _ = engine.retarget(
                        result.data, nuisance, estimands=result.config.estimands
                    )
                    values.extend(x.psi for x in estimates.values())
                    if opt != "repeat":
                        for k, x in estimates.items():
                            np.testing.assert_allclose(result.estimates[k].psi, x.psi, atol=1e-12)
            else:
                curve = longitudinal_truncation_curve(
                    result,
                    ["auto", 0.05] if opt == "missing" else [None, 0.95],
                    estimands=["ey_regimen[up]"],
                )
                assert (curve.loc[curve.is_fitted_bound, "delta_from_fitted"] == 0.0).all()
                print(kind, opt, extreme, "replay", curve.delta_from_fitted.tolist(), flush=True)
                if opt == "missing":
                    values.extend(curve.delta_from_fitted)
        except Exception as ex:
            if extreme:
                print(kind, opt, "second", type(ex).__name__, str(ex)[:205], flush=True)
    return np.array(values)


if __name__ == "__main__":
    for kind in "PLS":
        for opt in (
            "plain",
            "cluster",
            "repeat",
            "missing",
            "boot",
            "strata" if kind == "P" else "variance",
        ):
            try:
                a = run(kind, opt, True)
                b = run(kind, opt, False)
                print(kind, opt, "saved", len(a), "max change", np.max(abs(a - b)), flush=True)
            except Exception as ex:
                print(kind, opt, "error", type(ex).__name__, str(ex)[:210], flush=True)
