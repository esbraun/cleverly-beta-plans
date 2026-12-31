"""Guard in memory, then check real rows, contrasts, and invalid inputs."""

import inspect
import warnings

import numpy as np
import pandas as pd
from cleverly._inference_status import SEPARATED_SCORE_STATUS
from tests.studies import learned_rule_fold_covariance_properties as f
from tests.studies import learned_rule_optimal_regret_properties as r
from tests.studies.evidence.replication import invalid_rows


def check(status, p, se, l, h):
    if not np.isfinite([p, se]).all() or se < 0:
        return False
    if status == SEPARATED_SCORE_STATUS:
        return np.isnan(l) and np.isnan(h)
    return np.isfinite([l, h]).all() and l <= h


nan = np.nan
for status, p, se, l, h in [
    (SEPARATED_SCORE_STATUS, 0, 1, nan, 2),
    (SEPARATED_SCORE_STATUS, 0, 1, 0, 1),
    ("influence_curve", 0, 1, nan, nan),
    ("constant_arm_cell_plugin", 0, 1, nan, nan),
    (SEPARATED_SCORE_STATUS, np.inf, 1, nan, nan),
    (SEPARATED_SCORE_STATUS, 1, nan, nan, nan),
    (SEPARATED_SCORE_STATUS, 1, -1, nan, nan),
    ("influence_curve", 0, 1, 2, 1),
]:
    assert not check(status, p, se, l, h)
assert check("influence_curve", 0, 0, 0, 0)


def exercise():
    for m in (r, f):
        src = inspect.getsource(m.law.reading)
        m.law.check = check
        exec(  # noqa: S102 - local reader prototype only
            src.replace(
                "np.isfinite([point, std_error, low, high]).all()",
                "check(estimate.inference, point, std_error, low, high)",
            ),
            vars(m.law),
        )
    for m, name, i, sample, fold in [
        (r, "small_constant_effect", 16, 252912017, 1747746424),
        (f, "no_effect_500_rows", 198, 300672315, 1573024906),
        (f, "strata", 13, 71337643, 4184906374),
        (f, "levels", 39, 2865759537, 1310217775),
        (f, "fold_targeting", 11, 3291009322, 3126096339),
    ]:
        cell = m.law.CELLS[name]
        a = m.law.measured(cell, m.law.draw(cell, sample), fold)
        rows = m.draw_rows(name, a, (i, m.study.CELL_REPLICATES[name]))
        assert len(rows) == len(m.cells_of(name))
        for row in rows:
            tag = row["cell"].split("__")[1]
            item = a.readings[tag]
            held = int(np.isnan(item.low))
            row["withheld"] = held
            if held:
                assert not row["covered"]
                if m is r:
                    assert not (
                        item.learned_covered
                        or item.covered_wrong_side
                        or item.covered_without
                    )
                row["rejected"] = 0
        x = pd.DataFrame(rows)
        assert invalid_rows(x, coverage=False) is None
        print(
            name,
            len(rows),
            x.withheld.sum(),
            x.covered.sum(),
            a.rows_checked,
            a.solver_warnings,
        )
        if name == "no_effect_500_rows":
            assert all(np.isnan(v.low) for v in a.calls.values())
            primary = {
                "estimate": item.estimate,
                "std_error": item.std_error,
                "ci_lower": nan,
                "ci_upper": nan,
                "covered": 0,
                "truth": item.truth,
            }
            assert (
                invalid_rows(pd.DataFrame([primary | {"withheld": 1}]), coverage=True)
                is None
            )
            assert invalid_rows(pd.DataFrame([primary]), coverage=True)
    for name in ("weights", "settled", "strata"):
        cell = f.law.CELLS[name]
        frame = f.law.draw(cell, 405)
        if name == "weights":
            frame.loc[0, "w"] = 0
        elif name == "strata":
            frame["W2"] = 0.0
        else:
            frame["Y"] = 1
        try:
            result = f.law.measured(cell, frame, 405)
            print(name, len(result.readings), result.rows_checked)
        except Exception as e:  # noqa: BLE001 - record the failure class
            print(name, type(e).__name__, str(e)[:120])


with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    exercise()
