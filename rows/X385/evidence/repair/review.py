"""Run from the library root. Inspect the original fits with level checks on."""

from unittest.mock import patch
import numpy as np
from tests.unit import (
    test_arm_leverage_compositions as a,
    test_learned_rule_fold_pairs as p,
)
from tests.unit import test_learned_rule_compositions as c, test_constant_level as l
from tests.unit import test_cluster_jackknife_fitted as j
from cleverly.longitudinal import estimator as module
from cleverly.estimators import TMLE


def read(tag, result):
    print(tag, [(k, e.inference) for k, e in result.estimates.items()])
    n = result.repeats[0].nuisance
    if n.regimes is not None:
        x = np.asarray(n.regimes.values)
        y, t = np.asarray(result.data.outcome), np.asarray(result.data.treatment)
        if "level" in tag:
            keep = a._level_frame().Z.to_numpy() == 0
        else:
            keep = np.ones(len(t), bool)
        print(
            "counts and distinct outcomes by rule and arm",
            [
                [
                    (len(v), len(np.unique(v)))
                    for arm in (0, 1)
                    for v in [y[(t == arm) & (x[:, arm, k] > 0) & keep]]
                ]
                for k in range(x.shape[2])
            ],
        )


assert TMLE._check_levels
read(
    "shared",
    a._fit(
        a._frame(300, -2.8, seed=2),
        interventions=[a._dynamic(-2.5, "most"), a._dynamic(-2.0, "nearly")],
    ),
)
for k in range(3):
    result = a._level_fit(a._treating(k))
    read(f"level {k}", result)
    if k == 1:
        engine = TMLE(**a.FAST_KWARGS, interventions=[a._treating(1)])
        print(
            "retarget",
            engine._retarget_leverage(result, result.estimates)[
                "ey_regime[rule]"
            ].inference,
        )
read(
    "level few",
    a._level_fit(a._following(12), a._following(0, "none"), a.Static(0, name="ctrl")),
)
for case in ("rows", "clusters", "arm", "arm, tree", "cases, super learner"):
    from tests.studies.fold_floor import few_folds_allowed

    with few_folds_allowed():  # same fixture as tests/conftest.py
        d, kw = p.small_fit(case)
        read(case, p.fit_columns(d, **kw))
r = (
    c.support.learned_tmle(n_folds=10)
    .fit(c._clustered_frame(30, 10, 1, 1.5), id="cluster", **c.FIT)
    .single()
)
read("30 clusters", r)
print("floor", r[c.support.NAME].estimand_floor)
with patch.object(l.LTMLE, "fit", autospec=True, side_effect=l.LTMLE.fit) as call:
    results = []
    original = call.side_effect

    def save(*args, **kw):
        results.append(original(*args, **kw))
        return results[-1]

    call.side_effect = save
    l.test_real_projection_band()
r = results[0]
with patch.object(module, "pooled_reads", wraps=module.pooled_reads) as pooled:
    replay = module._refit_bound(r, r.repeats[0], r.config.g_bounds)
    assert pooled.call_args.args[2] == r.isotonic_moves and l.held(replay) == l.held(r)
    print("bound", len(r.isotonic_moves), sorted(l.held(replay)))
frame = j.fitted_frame().copy()
frame.loc[frame.A2 == 2, "Y"] = 0.0
for check in (True, False):
    with patch.object(l.LTMLE, "_check_levels", check):
        r = j.fitted_policy_fit(
            j.scripted_regimens({"q": (0, 0), "p": j.SCRIPT["p"]}), frame=frame
        )
    print("jackknife", check, sorted(l.held(r)))
    print([(k, e.inference, e.jackknife is not None) for k, e in r.estimates.items()])
    e = r["ey_regimen[q]"]
    assert e.jackknife is not None and not e.jackknife.failures
    if check:
        assert l.held(r)
        kept = e
    else:
        assert not l.held(r) and kept.ci == e.ci
        np.testing.assert_array_equal(
            kept.jackknife.covariance.leave_one_out,
            e.jackknife.covariance.leave_one_out,
        )
print("PASS")
