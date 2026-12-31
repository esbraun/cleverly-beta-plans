"""Each test is collected once per defect and fails on the changed function in memory."""
import inspect
from pathlib import Path
import sys

import cleverly
import pytest
from tests.studies import thin_node_supplement as thin
from tests.studies import thin_node_supplement_pilot as pilot
from tests.studies import learned_rule_in_sample_properties as tree
from tests.studies.evidence import schema, simultaneous as joint, properties as prop

assert Path(cleverly.__file__).is_relative_to(Path.cwd() / "src")

band = joint.joint_coverage_rows
def changes(item):
    name = item.originalname
    if name == "test_only_declared_diagnostics_read_retained_tests":
        yield "hidden-limits", schema.reported_inference, "if held and not diagnostic:", "if False:"
        yield "hidden-test", schema.reported_pvalue, "if not diagnostic and", "if False and"
        yield "lose-diagnostic", prop.replicate_row, "diagnostic=diagnostic", "diagnostic=False"
    elif name == "test_withheld_guard_refuses_other_status_and_nonfinite_inputs":
        yield "skip-finiteness", schema.reported_inference, "if (strict or held) and", "if False and"
        yield "other-status", schema.reported_inference, "estimate.ci if strict", "estimate.plugin_interval if strict"
    elif name == "test_constant_draws_keep_each_arms_width":
        yield "rule-for-every-arm", thin.key_records, "version.plugin_std_error", "estimate.plugin_std_error if constant else version.plugin_std_error"
        yield "drop-constant", thin._arm, "| constant", "| False"
        yield "discard-pilot", pilot.table, 'int(measured["withheld"].sum())', "0"
    elif name == "test_constant_primary_draws_miss_without_spending_the_failure_bound":
        yield "count-as-failure", pilot.primary_probability, ' + line.get("constant", 0)', ''
    elif name == "test_interpolating_gate_uses_retained_spreads":
        yield "shown-only",tree.summarize_properties, "summary, rates = apply_shared_verdicts(", 'rows = rows.loc[rows["withheld"].eq(0)]\n    summary, rates = apply_shared_verdicts('
    elif name == "test_constant_nodes_cost_only_the_band":
        remaining = item.callspec.params["remaining"]
        if remaining == 2:
            yield "use-subset-hit",band,"if bands is None or incomplete:","if bands is None:"
            yield "subset-critical",band,"refused_critical_value(result, family)","bands.critical_value"
            yield "miss-control",band,"_pointwise_reading(estimates, truth, pointwise_critical)","(pointwise_critical + 1, False)"
            yield "forget-subset",band,"subset_hit = band","subset_hit = False"
            yield "accept-missing",band,"if set(bands.bands) !=", "available = {k:v for k,v in available.items() if k in bands.bands}\n        if set(bands.bands) !="
        if remaining == 1:
            yield "refuse-singleton",band,"len(available) >= 2","len(available) >= 1"
        if remaining == 0:
            yield "admit-nonfinite",band,"if incomplete and any(","if False and any("
    elif name == "test_a_band_skipped_over_a_constant_arm_cell_is_a_miss":
        yield "refuse-skipped-arm",band,"and not constant and (not nodes", "and (not nodes"
    elif name == "test_the_in_sample_pilot_arm_carries_the_joint_band":
        yield "require-full",band,"set(bands.bands) != set(available)", "set(bands.bands) != set(names)"
    elif name == "test_the_primary_row_is_the_shipped_interval_of_the_primary_cell":
        if 0 in item.callspec.params.values():
            yield "primary-hit",schema.reported_inference,"return se, math.nan, math.nan","return se, estimate.psi, estimate.psi"


def pytest_collection_modifyitems(items):
    selected = []
    for item in items:
        for label, fn, before, after in changes(item):
            source = inspect.getsource(fn)
            assert before in source, label
            namespace = {}
            exec(compile(source.replace(before,after), fn.__code__.co_filename, "exec"), fn.__globals__, namespace)
            case = pytest.Function.from_parent(
                item.parent, name=item.name + "-" + label, originalname=item.originalname,
                callspec=getattr(item, "callspec", None), fixtureinfo=item._fixtureinfo,
            )
            case._nodeid = item.nodeid + "-" + label
            case.defect = fn, namespace[fn.__name__].__code__
            selected.append(case)
    items[:] = selected


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    fn, code = item.defect
    original = fn.__code__
    try:
        fn.__code__ = code
        return (yield)
    finally:
        fn.__code__ = original


if __name__ == "__main__":
    sys.exit(pytest.main(sys.argv[1:], plugins=[sys.modules[__name__]]))
