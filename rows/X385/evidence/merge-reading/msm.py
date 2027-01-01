import warnings
from pathlib import Path

import cleverly
import numpy as np

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.simplefilter("ignore")

from cleverly.longitudinal import estimator as E
from tests.unit import test_coefficient_bound as b


def fit(bound, levels=True, change=True, **kw):
    d = b.law(6000, np.random.default_rng(83))
    if change:
        d.loc[(d.S == 0) & (d.A1 == 1) & (d.A2 == 1), "Y"] = 0
    m = b.MSM(design=b.strat, terms=("S0", "S1", "a0", "a1"), design_kind="known")
    est = b.LTMLE(
        b.P,
        reference=None,
        msm=m,
        n_folds=1,
        g_bounds=(bound, 1.0),
        outcome_learner=b.C(),
        pseudo_learner=b.R(),
        treatment_learner=b.C(),
        simultaneous=False,
        random_state=1,
        **kw,
    )
    est._check_levels = levels
    return est.fit(
        d,
        treatment=["A1", "A2"],
        baseline=["S", "W"],
        time_varying=[[], ["L2"]],
        outcome="Y",
    )


from unittest.mock import patch

from cleverly._inference_status import precedent_status
from cleverly.estimators.serialize import dumps, loads
from tests.unit import test_constant_level as c

constant = "constant_node_plugin"
clipped = "truncated_cumulative_plugin"
assert (
    precedent_status([constant, clipped])
    == precedent_status([clipped, constant])
    == clipped
)


def state(e):
    return (
        e.inference,
        e.design_status,
        e.reference_df,
        e.deciding_df,
        e.support,
        e.bound_ratio,
        e.omission_error,
        e.omission_reach,
        e.influence_curve.tobytes(),
        None if e.omitted_curve is None else e.omitted_curve.tobytes(),
        e.psi,
    )


def compare(where, a, b):
    for k in a:
        left, right = state(a[k]), state(b[k])
        if left != right:
            print(
                where,
                k,
                "differing indices",
                [i for i, (x, y) in enumerate(zip(left, right)) if x != y],
            )
            if left[4] != right[4]:
                print(left[4], right[4])
        assert left == right


low, high = 0.001, 0.12
fits = {x: fit(x) for x in (low, high)}
name = "msm_regimen[a0]"
for x, r in fits.items():
    target = constant if x == low else clipped
    e = r[name]
    assert e.inference == target and not e.supplies_inference
    no = fit(x, levels=False)
    if x == high:
        compare("level disabled", r.estimates, no.estimates)
    else:
        assert no[name].inference != constant
    print(
        x,
        e.inference,
        "without levels",
        no[name].inference,
        e.bound_ratio,
        e.omission_reach,
        e.support,
    )
    for g in (r, loads(dumps(r))):
        compare("saved", r.estimates, g.estimates)
        for y, other in fits.items():
            replay = E._refit_bound(g, g.repeats[0], (y, 1.0))
            compare((x, y), other.estimates, replay.estimates)
            print("replay", x, y, replay.estimates[name].inference)
print("all four coefficients match fresh fits")
# Keep the same truncation readings but defer their application, as at an inner node.
r = fits[high]
with patch.object(E, "_coefficient_status", side_effect=lambda status, *args: status):
    deferred = fit(high)
assert deferred[name].inference == constant
finished = E._finish_inner(deferred.estimates, deferred.data)
compare("late decision", r.estimates, finished)
print("deferred decision", deferred[name].inference, finished[name].inference)
# No level restriction, with and without clipping on the same design.
for x in (low, high):
    plain = fit(x, change=False)
    compare("no hits", plain.estimates, fit(x, levels=False, change=False).estimates)
    print("varying", x, plain[name].inference)
    assert plain[name].inference == ("influence_curve" if x == low else clipped)


real = E._msm_estimates
calls = []


def observe(*args, **kw):
    report = real(*args, **kw)
    calls.append((bool(kw["level_plans"]), kw["diagnostic"], report))
    return report


with patch.object(E, "_msm_estimates", observe):
    c.test_jackknife_keeps_level_withheld(True)
first, second = calls[:2]
assert first[0] and not second[0] and first[1] is not None
assert all(x is y for x, y in zip(first[1], second[1]))
assert first[2].level_details and not second[2].level_details
for k, e in first[2].estimates.items():
    old = second[2].estimates[k]
    print(k, e.inference, old.inference, e.bound_ratio)
    assert e.bound_ratio == old.bound_ratio and e.bound_ratio is not None
print("jackknife second report verified")

# Check what users see at fit time in addition to the structured support.
for x, expected, excluded in ((low, constant, clipped), (high, clipped, constant)):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        current = fit(x)
    messages = [
        str(w.message) for w in caught if "reported parameter(s)" in str(w.message)
    ]
    print("warning", x, expected, "mentions", name, sum(name in m for m in messages))
    assert any(expected in m and name in m for m in messages)
    assert not any(excluded in m for m in messages)
    compare("warning", fits[x].estimates, current.estimates)
