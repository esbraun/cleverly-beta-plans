"""Run in separate interpreters with each checkout's PYTHONPATH."""

import hashlib, warnings, sys, json
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier as D
from sklearn.linear_model import LogisticRegression as L, LinearRegression as LR
from cleverly import CaseControl
from cleverly.estimators import TMLE, CTMLE, DRTMLE, AdaptiveIPTW
from cleverly.estimators.serialize import loads, dumps
from cleverly.riesz import DirectRiesz
from cleverly.riesz.engine import RieszTMLE
from cleverly.interventions import Incremental
from tests.unit import _two_phase_support as law

rng = np.random.default_rng([419170936, 84, 62, 5])
n = 500
df = pd.DataFrame(
    dict(
        X=rng.normal(size=n), A=rng.binomial(1, 0.2, n), Y=rng.binomial(1, 0.5, n) * 1.0
    )
)
prefix = "The fitted probability of arm "


def digest(a):
    return hashlib.sha256(np.asarray(a).tobytes()).hexdigest()


def snapshot(est):
    return [
        (
            k,
            digest([v.psi, *v.ci] if v.supplies_inference else [v.psi]),
            digest(v.influence_curve),
            v.inference,
            str(v.support),
        )
        for k, v in est.items()
    ]


def check(tag, frame=df, cls=TMLE, design=None, **kw):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        opts = dict(
            random_state=419170936,
            outcome_learner=D(),
            treatment_learner=D(strategy="most_frequent"),
            n_folds=5,
            estimands=("ate",),
        )
        opts.update(kw)
        if opts["estimands"] is None:
            del opts["estimands"]
        if opts["treatment_learner"] is None:
            del opts["treatment_learner"]
        stage = "fit"
        try:
            fit = (
                cls(**opts)
                .fit(
                    frame,
                    treatment="A",
                    outcome="Y",
                    covariates=["X", "S"]
                    if "S" in frame
                    else ["X"]
                    if "X" in frame
                    else ["W1", "W2"],
                    **(design or {}),
                )
                .single()
            )
            stage = "read"
            records = [
                (r.category, r.message, r.count)
                for r in fit.fit_warnings
                if prefix not in r.message
            ]
            hits = [r.count for r in fit.fit_warnings if prefix in r.message]
            assert hits in ([], [1])
            out = [snapshot(fit.estimates), digest(fit.covariance()), records]
            if fit.bootstrap:
                out.append(
                    [
                        fit.bootstrap.n_failed,
                        {k: digest(v) for k, v in fit.bootstrap.draws.items()},
                    ]
                )
            if len(sys.argv) > 1:
                stage = "saved"
                saved = loads(dumps(fit))
                assert (
                    snapshot(saved.estimates) == out[0]
                    and saved.fit_warnings == fit.fit_warnings
                )
                saved.summary()
                stage = "sweep"
                try:
                    curve = saved.diagnostics.truncation_curve()
                    out.append(
                        curve.to_dicts()
                        if hasattr(curve, "to_dicts")
                        else curve.to_dict()
                    )
                except (ValueError, NotImplementedError) as e:
                    out.append(str(e))
                    print(tag, stage, type(e).__name__, str(e)[:90])
                stage = "retarget"
                try:
                    est, _ = saved.estimator.retarget(
                        saved.data,
                        saved.nuisance,
                        estimands=opts["estimands"],
                        conditions=saved.config.support_conditions,
                    )
                    out.append(snapshot(est))
                except (ValueError, NotImplementedError) as e:
                    out.append(str(e))
                    print(tag, stage, type(e).__name__, str(e)[:90])
            stage = "warnings"
            assert sum(prefix in str(x.message) for x in w) == len(hits)
            out.append(
                [
                    (x.category.__name__, str(x.message))
                    for x in w
                    if prefix not in str(x.message)
                ]
            )
            print(
                tag,
                hashlib.sha256(json.dumps(out, default=str).encode()).hexdigest(),
                hits,
                flush=True,
            )
        except Exception as e:
            print(tag, stage, type(e).__name__, str(e)[:220], flush=True)


if len(sys.argv) == 1:
    for target in ("att", "atc", "ate", "ey0"):
        for flip in range(2):
            check(
                target + str(flip),
                df.assign(A=1 - df.A if flip else df.A),
                estimands=(target,),
            )
    check("logistic", treatment_learner=L())
    check("constant", treatment_learner=D())
    check(
        "known",
        design=dict(treatment_probabilities=np.full(n, 0.2)),
        treatment_learner=None,
    )
    check("incremental", estimands=None, incremental=[Incremental(2.0)])
    check("natural", estimands=("ey_obs",))
    mask = df.index % 9 != 0
    check(
        "unfitted",
        df.assign(Y=df.Y.where(mask), R=mask * 1.0),
        design=dict(delta="R"),
        estimands=("ey_obs",),
        missingness_learner=L(),
    )
    from cleverly.interventions import Shift

    check(
        "shift",
        df.assign(A=df.X * 0.5 + rng.normal(size=n)),
        estimands=None,
        policies=[Shift(0.1, cap=None)],
        treatment_learner=L(),
    )
    check("direct", cls=RieszTMLE, representer=DirectRiesz(), treatment_learner=None)
    check("ctmle", cls=CTMLE)
    check(
        "drtmle",
        cls=DRTMLE,
        reduced_outcome_learner=LR(),
        reduced_treatment_learner=L(),
        reduced_mechanism_residual_learner=LR(),
    )
    check("iptw", cls=AdaptiveIPTW)
    check(
        "case",
        law.case_control_sample(400, 600, 419170938),
        design=dict(case_control=CaseControl(prevalence=law.prevalence())),
        cross_fit=False,
    )
    check(
        "sampling",
        law.cohort(1200, 419170937),
        design=dict(phase_two="C", phase_one=["W1", "Y"]),
        sampling_learner=L(),
        phase_one_learner=LR(),
        cross_fit=False,
    )
    check(
        "three",
        df.assign(A=np.where(df.A == 1, "b", np.where(df.index % 10 == 1, "c", "a"))),
        reference="c",
    )
    check("stopped", max_iter=1, step_bound=1e-8, step_search=False)
    check("refusal", df.assign(A=0))
    from tests.unit.test_longitudinal_bound_refit_warning import model, data, sample

    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        long = model().fit(data(sample(seed=419170939)[0]))
        print(
            "longitudinal",
            digest(
                json.dumps(
                    [
                        snapshot(long.estimates),
                        str(long.fit_warnings),
                        [str(x.message) for x in w],
                    ]
                )
            ),
            [],
        )
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        levels = TMLE(
            n_folds=5,
            random_state=419170936,
            outcome_learner=D(),
            treatment_learner=D(strategy="most_frequent"),
            intermediate_learner=L(),
            estimands=("ate",),
        ).fit(
            df.assign(Z=rng.binomial(1, 0.5, n)),
            treatment="A",
            outcome="Y",
            intermediate="Z",
            covariates=["X"],
        )
        for k, f in levels.items():
            print(
                "shared",
                k,
                digest(
                    json.dumps(
                        [
                            snapshot(f.estimates),
                            [str(x.message) for x in w if prefix not in str(x.message)],
                        ]
                    )
                ),
                [r.count for r in f.fit_warnings if prefix in r.message],
            )
else:
    i = df.index.to_numpy()
    full = df.assign(
        W=(i % 11 != 0) * 1.0, C=i // 5, S=(i // 5) % 2, R=(i % 7 != 0) * 1.0
    )
    for label, design in [
        ("plain", {}),
        ("strata", dict(strata=["S"])),
        ("weights", dict(weights="W")),
        ("clusters", dict(id="C")),
        ("combined", dict(strata=["S"], weights="W", id="C")),
    ]:
        check(label, full, design=design, n_bootstrap=3, cross_fit=False)
        check(label + "-repeat", full, design=design, repeats=3)
    check("fold", df, targeting_scheme="fold", repeats=3)
    check("evaluation", df, cv_evaluation=True, targeting_scheme="fold")
    check(
        "miss-y",
        full.assign(Y=full.Y.where(full.R == 1)),
        design=dict(delta="R"),
        missingness_learner=L(),
    )
    check(
        "miss-a",
        full.assign(A=full.A.where(full.R == 1)),
        design=dict(treatment_delta="R"),
        cross_fit=False,
        missingness_learner=L(),
    )
    check("refit", df, treatment_learner=L())
    check("boot-repeat", df, n_bootstrap=3, repeats=3)
    check("iptw", cls=AdaptiveIPTW)
    check(
        "drtmle",
        cls=DRTMLE,
        reduced_outcome_learner=LR(),
        reduced_treatment_learner=L(),
        reduced_mechanism_residual_learner=LR(),
    )
    check(
        "case",
        law.case_control_sample(400, 600, 419170938),
        design=dict(case_control=CaseControl(prevalence=law.prevalence())),
        cross_fit=False,
    )
    check(
        "sampling",
        law.cohort(1200, 419170937),
        design=dict(phase_two="C", phase_one=["W1", "Y"]),
        sampling_learner=L(),
        phase_one_learner=LR(),
        cross_fit=False,
    )
    from sklearn.base import BaseEstimator, ClassifierMixin

    class Partial(ClassifierMixin, BaseEstimator):
        def fit(self, X, y, sample_weight=None):
            self.classes_ = np.array([0.0, 1.0])
            return self

        def predict_proba(self, X):
            p = np.where(np.asarray(X)[:, 1] > 0.5, 0.0, 0.2)
            return np.column_stack([1 - p, p])

    check(
        "partial",
        full,
        design=dict(weights="W", id="C", strata=["S"]),
        treatment_learner=Partial(),
        repeats=3,
        targeting_scheme="fold",
    )
    check(
        "partial-boot",
        full,
        design=dict(weights="W", id="C", strata=["S"]),
        treatment_learner=Partial(),
        cross_fit=False,
        n_bootstrap=3,
    )
    check(
        "missing-boot",
        full.assign(Y=full.Y.where(full.R == 1)),
        design=dict(delta="R"),
        missingness_learner=L(),
        cross_fit=False,
        n_bootstrap=3,
    )
