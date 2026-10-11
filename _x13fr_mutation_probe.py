"""Mutation probe for PR #274: does the witness fail under each mutation? Monkeypatch only."""

from __future__ import annotations

import sys
import warnings

import pytest

import cleverly
from cleverly._inference_status import precedent_status
from cleverly.inference import results as results_module
from cleverly.longitudinal import estimator as estimator_module
from cleverly.longitudinal import sequential as sequential_module

assert "beta-x13" in cleverly.__file__
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
from tests.unit import test_event_free_node as witness  # noqa: E402

warnings.simplefilter("ignore", RuntimeWarning)


def run(label: str, patches) -> None:
    with pytest.MonkeyPatch.context() as mp:
        for owner, name, value in patches:
            mp.setattr(owner, name, value)
        try:
            witness.test_a_constant_node_parameter_reports_no_interval()
        except BaseException as error:  # noqa: BLE001
            print(f"{label}: witness FAILS ({type(error).__name__}: {str(error)[:160]})")
            return
    print(f"{label}: witness PASSES (mutation survives)")


real_parameter_status = estimator_module._parameter_status

run("baseline (no mutation)", [])
run(
    "M1 no parameter status",
    [(estimator_module, "_parameter_status", lambda inference, *read: inference)],
)


def first_only(inference, *read):
    return real_parameter_status(inference, *read[:1])


def last_only(inference, *read):
    return real_parameter_status(inference, *read[-1:])


run("M2 contrast reads only its own arm (drops base)", [(estimator_module, "_parameter_status", first_only)])
run("M3 contrast reads only base", [(estimator_module, "_parameter_status", last_only)])
run("M4 no warning", [(estimator_module, "_warn_constant_nodes", lambda estimates: None)])


def no_propagation(estimates, names):
    statuses = {estimates[name].inference for name in names}
    fit_level = {s for s in statuses if s != "constant_node_plugin"}
    return fit_level.pop() if fit_level else statuses.pop()


run("M5 derived estimates do not inherit", [(results_module, "inference_status", no_propagation)])

real_bands = estimator_module.LTMLE._bands


def bands_unfiltered(self, estimates, prepared, status):
    from cleverly._inference_status import supplies_inference
    from cleverly.inference.multiplier import simultaneous_bands

    if not self.simultaneous or len(estimates) < 2 or not supplies_inference(status):
        return None
    try:
        return simultaneous_bands(estimates, alpha=self.alpha_sig)
    except Exception:  # noqa: BLE001
        raise


run("M6 band not filtered", [(estimator_module.LTMLE, "_bands", bands_unfiltered)])
