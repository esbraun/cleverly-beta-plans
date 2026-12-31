"""Probe the two tests added by the merge with faults in memory."""

from unittest.mock import patch
from cleverly.longitudinal import estimator as m
from tests.unit import test_constant_level as t

project = m._msm_estimates


def skip(*args, **kw):
    if "level_plans" in kw and kw["level_plans"] and skip.once:
        kw["level_plans"] = ()
    skip.once = True
    return project(*args, **kw)


skip.once = False
with patch.object(m, "_msm_estimates", skip):
    try:
        t.test_projection_replay()
    except Exception as exc:
        print("skipped replay", type(exc).__name__, str(exc)[:170])
    else:
        raise AssertionError("missed replay mutation")

jack = m._SequentialEstimator._jackknife


def restore(*args, **kw):
    estimates = jack(*args, **kw)

    class Wrong(dict):
        def update(self, *args, **kwargs):
            pass

    return Wrong(estimates)


with patch.object(m._SequentialEstimator, "_jackknife", restore):
    for projected in (False, True):
        try:
            t.test_jackknife_keeps_level_withheld(projected)
        except AssertionError:
            print("restored intervals detected", projected)
        else:
            raise AssertionError("missed jackknife mutation")
