"""Run selected study witnesses with a single defect per case, in memory."""

import os
from pathlib import Path
import sys
from unittest.mock import patch

import cleverly
import pytest

assert Path(cleverly.__file__).is_relative_to(Path.cwd() / "src")


def change_row(original, **changes):
    def changed(*args, **kwargs):
        return dict(original(*args, **kwargs), **changes)

    return changed


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    name = item.originalname.removeprefix("test_")
    m = item.module
    if name == "withheld_tree_draws_are_misses_without_failed_fits":

        def count_failure():
            rows = m._cached_property_rows().copy()
            rows.loc[rows.withheld == 1, "failed_replicates"] = 1
            return rows

        mutation = patch.object(m, "_property_rows", count_failure)
    elif name == "shown_tree_ratio_uses_only_shown_draws":
        original = m.properties.report_interpolation

        def include_all(summary, rows):
            original(summary, rows.assign(withheld=0))

        mutation = patch.object(m.properties, "report_interpolation", include_all)
    elif name == "withheld_value_keeps_its_point_and_diagnostic_only":
        mutation = patch.object(
            m.base, "interval", lambda e: (e.plugin_std_error, *e.plugin_interval)
        )
    elif name == "withheld_guard_refuses_other_status_and_nonfinite_inputs" and os.getenv(
        "SKIP_FINITE"
    ):
        original = m.base.interval

        def unchecked(e):
            if e.inference in m.base.CONSTANT_LEVELS:
                return e.plugin_std_error, float("nan"), float("nan")
            return original(e)

        mutation = patch.object(m.base, "interval", unchecked)
    elif name == "withheld_guard_refuses_other_status_and_nonfinite_inputs":
        mutation = patch.object(
            m.base, "CONSTANT_LEVELS", (*m.base.CONSTANT_LEVELS, "out_of_range_plugin")
        )
    elif name == "committed_in_sample_verdicts_survive_the_withheld_reader":
        original = m.properties.summarize_properties

        def flip(rows):
            out = original(rows)
            out.loc[0, "passed"] = not out.loc[0, "passed"]
            return out

        mutation = patch.object(m.properties, "summarize_properties", flip)
    elif name == "withheld_stratum_is_a_miss_in_its_own_cell":
        mutation = patch.object(
            m.base,
            "count_withheld",
            lambda summary, rows: summary.__setitem__("withheld_replicates", 0),
        )
    elif name in (
        "withheld_target_control_keeps_the_wrong_limit_fit",
        "withheld_sdr_control_cannot_cover_even_its_own_point",
    ):
        mutation = patch.object(m.properties, "_row", change_row(m.properties._row, covered=1))
    elif name == "withheld_ends_remain_in_the_coverage_denominator":
        mutation = patch.object(m.properties, "withheld", lambda rows: rows.withheld.eq(1))
    elif name == "the_primary_row_is_the_shipped_interval_of_the_primary_cell":
        original = m.declared.cleverly_rows

        def swap(*args):
            (row,) = original(*args)
            row["ci_lower"] = row["estimate"]
            return [row]

        mutation = patch.object(m.declared, "cleverly_rows", swap)
    elif name == "a_draw_whose_rule_treats_few_rows_passes_the_support_check":
        module = sys.modules[m.TMLE.__module__]
        mutation = patch.object(module, "_own_regime", lambda *args, **kwargs: None)
    elif name == "the_control_fits_report_the_declared_estimand_names":
        mutation = patch.object(m.properties, "regimen_interval", lambda e: (0, 0, 0))
    else:
        raise AssertionError(name)
    with mutation:
        return (yield)


if __name__ == "__main__":
    sys.exit(pytest.main(sys.argv[1:], plugins=[sys.modules[__name__]]))
