"""Run each negative control in memory and repeat its witness after restoring the code."""
from dataclasses import replace
from unittest.mock import patch
from pathlib import Path
import cleverly
from cleverly.longitudinal import regimen
from tests.unit import test_cluster_jackknife_fitted as j, test_fitted_policy as f

assert Path(cleverly.__file__).resolve().parents[2] == Path.cwd()
original = regimen.Plan._with_fold_tilts


def mutate(mode):
    def altered(self, data, nodes):
        plan = original(self, data, nodes)
        child, *rest = plan.fold_plans
        if mode == "omit":
            child = self.fold_plans[0]
        elif mode == "swap":
            q = list(child.policy)
            q[1] = q[1][:, ::-1]
            child = replace(child, policy=tuple(q))
        elif mode == "copy":
            child = rest[0]
        return replace(plan, fold_plans=(child, *rest))
    return patch.object(regimen.Plan, "_with_fold_tilts", altered)


def check(name, change, witness):
    with change:
        try:
            witness()
        except (ValueError, AssertionError) as error:
            print(name, type(error).__name__, " ".join(str(error).split())[:400])
        else:
            raise AssertionError(name + " escaped")
    witness()
    print(name, "restored PASS")


def forward():
    j.test_tilt_with_fitted_policy(False, None)


def reverse():
    j.test_tilt_with_fitted_policy(True, None)


check("omit child 0", mutate("omit"), forward)
check("wrong q child 0 fitted first", mutate("swap"), reverse)
check("copy next arm", mutate("copy"), forward)
def uncollapsed(self, data, nodes):
    with patch.object(regimen, "_is_point_mass", lambda q: False):
        return original(self, data, nodes)


check("no collapse", patch.object(regimen.Plan, "_with_fold_tilts",
      uncollapsed), lambda: f.test_tilt_densities("exact"))

import pytest
for case in ("fitted", "separate"):
    with pytest.MonkeyPatch.context() as mp:
        check("late refusal " + case, patch("cleverly.longitudinal.estimator._tuned_tilt_refusal", return_value=None),
              lambda: f.test_tilt_refuses_before_any_policy(mp, "fit", False, False, case))

