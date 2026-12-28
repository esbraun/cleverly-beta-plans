"""Apply each X334 fold-weight mutation in memory and restore the reader."""
import inspect
import sys
import textwrap
import warnings
from importlib import import_module

import pytest

sys.path.insert(0, ".")
from tests.unit import test_fold_average_record as checks
from cleverly.inference._hidden import PolicyRecord
from cleverly.longitudinal import estimator

tmle = import_module("cleverly.estimators.tmle")
warnings.simplefilter("ignore")


def mutate(label, module, name, old, new, route):
    original = getattr(module, name)
    source = textwrap.dedent(inspect.getsource(original))
    assert source.count(old) == 1, old
    namespace = {}
    exec("from __future__ import annotations\n" + source.replace(old, new),
         original.__globals__, namespace)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(module, name, namespace[name])
        checks.folds.__wrapped__(mp)
        try:
            if isinstance(route, int):
                checks.test_longitudinal_parts(None, True, route, True)
            else:
                checks.test_point_parts(None, mp, True, route)
        except AssertionError:
            print(label, route, "FAIL as expected")
        else:
            raise AssertionError(label)
    assert getattr(module, name) is original


mutate("all maps", tmle, "_point_records", "mask = context.policy_rows", "mask = None", "levels")
mutate("count rows instead of weights", tmle, "_point_records", "shares = w.sum() / masses",
       "shares = 1 / mask.mean(axis=0)", "levels")
mutate("omit r", tmle, "_point_records", "chances = induced @ mixing.T",
       "chances = (induced @ mixing.T) / (mask @ mixing.T)[:, None, :]", "levels")
mutate("divide dose by V", tmle, "_point_records", "mixing = context.policy_mixing * shares",
       "mixing = context.policy_mixing", "dose")
mutate("other folds' predictions", tmle, "_point_records", "np.flatnonzero(mask[:, component])",
       "np.arange(n)", "levels")
mutate("omit longitudinal r", estimator, "_regimen_record", "chance = chance * scale[:, None]",
       "chance = chance", 1)
mutate("every node", estimator, "_regimen_record", "if k == 0 and plan is not None and plan.fold_average:",
       "if plan is not None and plan.fold_average:", 2)
mutate("compare scaled policies", PolicyRecord, "_policy", "return chance / self.fold_scale[:, None]",
       "return chance", "copy")

