"""Reproduce the first two failures with the existing tests' inputs."""

from tests.unit.test_sdr_repeated_method_study import (
    test_the_control_fits_report_the_declared_estimand_names as check,
)
from cleverly.exceptions import CapabilityError

failures = []
for horizon in (2, 3):
    try:
        check(horizon)
    except CapabilityError as exc:
        failures.append((horizon, str(exc).split(" here.")[0]))
assert not failures, failures
