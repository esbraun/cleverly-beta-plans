"""Recheck mutation probe for PR #274 at a2ef161b. Monkeypatch only; nothing is edited."""

from __future__ import annotations

import sys
import warnings

import pytest

import cleverly

assert "beta-x13" in cleverly.__file__
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
from cleverly import study as study_module  # noqa: E402
from cleverly.longitudinal import estimator as estimator_module  # noqa: E402
from cleverly.longitudinal import sequential  # noqa: E402
from tests.e2e import test_ltmle as e2e  # noqa: E402
from tests.e2e import test_point_survival as ps  # noqa: E402
from tests.unit import test_event_free_node as efn  # noqa: E402

warnings.simplefilter("ignore", RuntimeWarning)


def run(label, fn, patches):
    with pytest.MonkeyPatch.context() as mp:
        for owner, name, value in patches:
            mp.setattr(owner, name, value)
        try:
            fn()
        except BaseException as error:  # noqa: BLE001
            print(f"{label}: witness FAILS ({type(error).__name__}: {str(error)[:200]})")
            return
    print(f"{label}: witness PASSES")


# 1. _narrow_bands: the PR's own body with the supplies_inference filter removed.
def narrow_unfiltered(result, retained, method):
    bands = result.simultaneous
    if bands is None:
        return None
    family = dict(retained)
    if set(family) == set(bands.bands):
        return bands
    if len(family) < 2:
        return None
    return study_module.simultaneous_bands(
        family, alpha=bands.alpha, n_replicates=bands.n_replicates, kind=bands.kind,
        random_state=getattr(method, "runtime", study_module.Runtime()).random_state,
        cluster=result.data.cluster,
    )


# 1b. the old (pre-remediation) _narrow_bands body
def narrow_old(result, retained, method):
    bands = result.simultaneous
    if bands is None or len(retained) == len(result.estimates):
        return bands
    if len(retained) < 2:
        return None
    return study_module.simultaneous_bands(
        retained, alpha=bands.alpha, n_replicates=bands.n_replicates, kind=bands.kind,
        random_state=getattr(method, "runtime", study_module.Runtime()).random_state,
        cluster=result.data.cluster,
    )


for target in ("mean", "contrast"):
    run(f"baseline study witness [{target}]",
        lambda: ps.test_the_study_path_reports_constant_node_parameters(target), [])
    run(f"M-a filter removed [{target}]",
        lambda: ps.test_the_study_path_reports_constant_node_parameters(target),
        [(study_module, "_narrow_bands", narrow_unfiltered)])
    run(f"M-b pre-remediation _narrow_bands [{target}]",
        lambda: ps.test_the_study_path_reports_constant_node_parameters(target),
        [(study_module, "_narrow_bands", narrow_old)])

# 2. incidence_total: the per-row status replaced by the fit status.
run("baseline incidence_total witness",
    efn.test_a_total_of_constant_node_incidences_reports_no_standard_error, [])
run("M-c per-row status = fit status",
    efn.test_a_total_of_constant_node_incidences_reports_no_standard_error,
    [(estimator_module, "inference_status", lambda estimates, names: "influence_curve")])

# 3. reference-arm witness under M2 (drop base).
real_ps = estimator_module._parameter_status
run("baseline reference-arm witness", efn.test_a_flagged_reference_arm_flags_every_contrast_against_it, [])
run("M2 drop base", efn.test_a_flagged_reference_arm_flags_every_contrast_against_it,
    [(estimator_module, "_parameter_status", lambda inference, *read: real_ps(inference, read[0]))])

# 4. assess note removed: per-estimate loop returns nothing (fit status only).
run("baseline assess witness", efn.test_the_assessment_names_the_constant_node_parameters, [])

# 5. fold-level witness under the reviewer's every-fold mutation.
real_si = sequential.StitchedInitial


def every_fold(**kwargs):
    kwargs["constant_folds"] = {time: (1, 2) for time in kwargs["initial"]}
    return real_si(**kwargs)


suite = e2e.TestCompetingRisks()
run("baseline fold witness", suite.test_a_rare_cause_fits_at_one_fold_and_at_two, [])
run("M-d every fold flagged", suite.test_a_rare_cause_fits_at_one_fold_and_at_two,
    [(sequential, "StitchedInitial", every_fold)])
