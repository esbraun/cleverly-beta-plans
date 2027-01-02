"""Read mixed plans on the unmerged checkout. No source modification."""

import traceback
from pathlib import Path
from tests.unit.test_unseen_history_share import (
    HALF,
    Incremental,
    DynamicRegimen,
    tilt_fit,
    table,
    TWO_LEVELS,
)
from tests.unit.test_parametric_gformula import fit_with, panel_b, ROLES_B

for spec in ((Incremental(2.0), HALF), (HALF, Incremental(2.0))):
    plan = DynamicRegimen("q", spec)
    for name, fn in (
        ("IPSI", lambda: tilt_fit(plan, table(TWO_LEVELS))),
        (
            "GFormula",
            lambda: fit_with(panel_b(100, seed=9), {"q": plan}, ROLES_B, n_draws=2),
        ),
    ):
        try:
            fit = fn()
            print(name, "returned", list(fit.estimates))
        except Exception as e:
            print(name, type(e).__name__, str(e)[:215])
            for f in traceback.extract_tb(e.__traceback__)[-10:]:
                print(Path(f.filename).name, f.lineno, f.name)

# Test the proposed precondition without changing either checkout.
from unittest.mock import patch
from cleverly.longitudinal import _omission

original = _omission.clipped_mass


def skip_mixed(data, fit, plan, *args, **kwargs):
    if plan.has_tilt and plan.has_policy:
        print(
            "unavailable mass",
            fit.horizon,
            [j for j in range(1, data.n_times + 1) if plan.is_tilt_node(j)],
        )
        return None
    return original(data, fit, plan, *args, **kwargs)


with patch.object(_omission, "clipped_mass", skip_mixed):
    for spec in ((Incremental(2.0), HALF), (HALF, Incremental(2.0))):
        plan = DynamicRegimen("q", spec)
        result = tilt_fit(plan, table(TWO_LEVELS))
        print("IPSI with precondition", list(result.estimates))
