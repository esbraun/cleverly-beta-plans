"""Reversible in-process mutations. Require a failing test for each."""

from pathlib import Path
from unittest.mock import patch
from importlib import import_module
import warnings, cleverly, pytest
from tests.unit import test_longitudinal_parameter_names as t
from cleverly.longitudinal.estimator import _SequentialEstimator

warnings.simplefilter("ignore")
print(Path(cleverly.__file__).relative_to(Path.cwd()).as_posix())
panel = t.panel.__wrapped__()


def kill(name, change, case, *args):
    case(*args)
    with change:
        try:
            case(*args)
        except (Exception, pytest.fail.Exception) as err:
            print(name, case.__name__, "killed", type(err).__name__, str(err)[:110])
        else:
            raise AssertionError(name)
    case(*args)


for case, args in (
    (t.test_before_learning, (panel, False)),
    (t.test_separable_and_causes, ()),
    (t.test_final_fold_label, (panel, "never")),
    (t.test_tuned_before_fit, ()),
):
    kill(
        "remove guard",
        patch.object(_SequentialEstimator, "_check_grid_names", lambda *a: None),
        case,
        *args,
    )
mod = import_module("cleverly.longitudinal._target_descriptors")
original = mod._regimen_roles


def wrong(role):
    def mutate(labels, reference):
        rows = original(labels, reference)
        for scale, key in list(rows):
            if scale != role and (role, key) in rows:
                rows[scale, key] = rows[role, key]
        return rows

    return patch.object(
        import_module("cleverly.study") if role == "level" else mod, "_regimen_roles", mutate
    )


kill("prefer level", wrong("level"), t.test_without_restrictions, panel, False)
for case, args in ((t.test_generated_truth, (t.LABEL,)), (t.test_ipsi, (panel,))):
    kill("prefer difference", wrong("difference"), case, *args)
print("all restored")
