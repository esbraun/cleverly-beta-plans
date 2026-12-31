"""Extra checks on fitted records, resampling and replay."""

from pathlib import Path
from dataclasses import replace
from time import process_time
import warnings
import numpy as np
import pytest
from cleverly import msm
from cleverly.estimators.serialize import dumps, loads
from cleverly.longitudinal import blip
from cleverly.validation.refute import _longitudinal_msm_reference
from tests.conftest import _first_order_curves
from tests.unit import test_hazard_msm as h, test_bootstrap_fast_path as fast
from tests.unit import test_projection_fold_rank as t, test_longitudinal_projection_units as l
from tests.unit import test_blip_projection_exact as b
from tests.unit import test_msm_node_tiles as mt

start = process_time()
log = []


def report(*values):
    line = " ".join(map(str, values))
    print(line, flush=True)
    log.append(line)
    Path(__file__).with_suffix(".txt").write_text(
        "\n".join(log) + "\n", encoding="utf8", newline="\n"
    )


warnings.simplefilter("ignore")

for engine in ("LTMLE", "SDR"):

    def design(label, horizon, frame):
        return np.tile([1.0, 1e-12 * (label == "high")], (len(frame), 1))

    model = msm.MSM(design=design, terms=("1", "high"), design_kind="known")
    with pytest.MonkeyPatch.context() as mp:

        def estimator(name, m, **settings):
            cls = fast.LTMLE if name == "LTMLE" else fast.SDR
            return cls(
                fast.plans_.regimens(fast.PLANS, fast.K, m),
                n_folds=1,
                n_bootstrap=2,
                outcome_learner=fast.GLM(),
                pseudo_learner=fast.GLM() if name == "LTMLE" else fast.LinearRegression(),
                g_bounds=(1e-8, 1.0),
                random_state=7,
                **settings,
            )

        mp.setattr(fast, "_estimator", estimator)
        fast_fit = fast._fit(mp, engine, 2, msm=model)
        materialized = fast._fit(mp, engine, 2, msm=model, fast=False)
    assert fast_fit.replicate is None
    x = fast_fit.result
    assert x.bootstrap.n_failed == 0
    for name, values in x.bootstrap.draws.items():
        np.testing.assert_array_equal(values, materialized.result.bootstrap.draws[name])
    saved = loads(dumps(x))
    assert _longitudinal_msm_reference(saved, "msm_regimen[high]").exact
    assert not _longitudinal_msm_reference(saved, "msm_regimen[1]").exact
    report(engine, "materialized refits equal, saved references correct", list(x.bootstrap.draws))

for law in (h.LAW, h.COMPETING):
    model = h._msm(False)

    def recode(*args):
        x = model.design(*args)
        x[:, 1] = 310 + 0.5 * x[:, 1]
        return x

    x = h._fit(law, replace(model, design=recode))
    saved = loads(dumps(x))
    result = h._refit_bound(saved, saved.repeats[0], saved.config.g_bounds)
    assert h._fitted_replay_matches(saved, saved.repeats[0], result)
    report("replay matched", len(result.msm_fits), "cause(s)")
    if law is h.LAW:
        wrong = h._fit(law, replace(model, design=recode), learner=h.Additive()).msm_fits[0]
        assert wrong.hazard.n_iter > 0 and wrong.converged
        target = h._fit(law, model, learner=h.Additive()).msm_fits[0]
        transform = np.array([[1, 310, 0], [0, 0.5, 0], [0, 0, 1]])
        gap = np.max(abs(transform @ wrong.beta - target.beta))
        report("wrong hazard", wrong.hazard.n_iter, "steps, mapped gap", gap)
        assert gap < 1e-8

for copies in (1, 2, 3):
    for node in (1, 3):
        with _first_order_curves(), pytest.MonkeyPatch.context() as mp:
            l.test_blip_units(mp, node, copies)
        report("first order P/Q", node, copies, "passed")

for node, law in ((1, b.laws.law_p()), (3, b.laws.law_q())):
    law = replace(law, features={node: law.features[node]})
    base = b.fit(law, copies=2)
    original = blip._phi

    def recode(*args):
        x = original(*args)
        x[:, 1] = 310 + 0.5 * x[:, 1]
        return x

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(blip, "_phi", recode)
        fit = b.fit(law, copies=2)
    saved = loads(dumps(fit))
    for key, e in fit.estimates.items():
        assert e.inference == base.estimates[key].inference
        assert e.support.label == base.estimates[key].support.label
        np.testing.assert_array_equal(e.ci, saved.estimates[key].ci)
    if node == 3:
        for field in (
            "target",
            "initial",
            "fold_initial",
            "targeted",
            "means",
            "curve",
            "lower",
            "upper",
            "constant",
            "clipped_shares",
        ):
            np.testing.assert_array_equal(
                getattr(saved.prefix_fits[0], field), getattr(fit.prefix_fits[0], field)
            )
    report(law.name, "saved records, labels and status matched")

i = np.arange(t.N) % 2
frame = t.frame([0, 1, 2, 3]).assign(S=i)
frame.V = 100 + 20 * i + (1 + 0.4 * i) * frame.V
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    x = (
        t.TMLE(
            random_state=0,
            simultaneous=False,
            cross_fit=False,
            q_bounds=(0.0, 20.0),
            n_bootstrap=60,
            outcome_learner=t.LinearRegression(),
            treatment_learner=t.DummyClassifier(),
            **t.msm(additive=True),
        )
        .fit(frame, outcome="Y", treatment="A", covariates=["V", "W", "S"], strata="S")
        .single()
    )
messages = [str(row.message) for row in caught if "18 of 60" in str(row.message)]
assert messages and x.bootstrap.n_failed == x.bootstrap.n_unidentified == 18
name = list(x.estimates)[-1]
report(
    messages[0],
    name,
    x.estimates[name].bootstrap.ci,
    x.contrast(lambda v: v[0], [name]).bootstrap.ci,
)

for budget in [2**17, 2**40]:
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(mt.node_arms, "TILE_BYTES", budget)
        for m, s in [(0, 1), (310, 0.5)]:

            def design(a, frame):
                w = np.asarray(frame["W1"])
                return np.column_stack((np.ones_like(w), np.broadcast_to(a, w.shape), m + s * w))

            model = msm.MSM(
                doses=(-1.0, 1.0), design=design, design_kind="known", terms=("1", "a", "w")
            )
            result = (
                t.TMLE(
                    msm=model,
                    outcome_learner=mt.LinearRegression(),
                    treatment_learner=mt.LogisticRegression(max_iter=1000),
                    q_bounds=(-30.0, 30.0),
                    random_state=0,
                    cross_fit=False,
                    simultaneous=False,
                )
                .fit(
                    mt._frame(700),
                    outcome="Y",
                    treatment="A",
                    treatment_kind="continuous",
                    covariates=["W0", "W1", "W2"],
                )
                .single()
            )
            e = list(result.estimates.values())[-1]
            vec = s * np.r_[e.psi, e.ci, e.influence_curve]
            if s == 1:
                ref = vec
            else:
                np.testing.assert_allclose(vec, ref, rtol=0, atol=1e-7)
                report("continuous tile bytes", budget, "maximum gap", np.max(abs(vec - ref)))
report("CPU seconds", process_time() - start)
