import inspect, textwrap, sys, warnings

warnings.simplefilter("ignore")
sys.path.insert(0, ".")
import tests.unit.test_correlated_contrast_interval as t
import cleverly.inference._hidden as h
import cleverly.inference.influence as i
import cleverly.inference.delta as d
import cleverly.inference.multiplier as b
import cleverly.inference.results as r

C = i.ParameterEstimate


def mutate(label, cls, fn, old, new, *checks):
    f = getattr(cls, fn)
    src = textwrap.dedent(inspect.getsource(f))
    assert old in src, old
    ns = {}
    exec("from __future__ import annotations\n" + src.replace(old, new, 1), f.__globals__, ns)
    m = ns[fn]
    if label == "outcome only":
        exec(
            "from __future__ import annotations\n"
            + src.replace(old, new, 1).replace(
                "in groups:\n        parts", "in original:\n        parts"
            ),
            f.__globals__,
            ns,
        )
        m = ns[fn]
    refs = [(cls, fn)] + ([(t, fn)] if fn in ("hidden_variance", "interval_reference") else [])
    if cls == h and fn in ("_reach", "_cuts"):
        refs.append((t, fn))
    if cls == h and fn == "hidden_variance":
        refs.append((i, fn))
    if cls == d:
        refs = [(i, fn)]
    if cls == r:
        refs.append((t, fn))
    try:
        for owner, key in refs:
            setattr(owner, key, m)
        for check in checks:
            try:
                check()
            except AssertionError:
                print(label, check.__name__, "FAIL")
                return
            except Exception as e:
                print(label, type(e).__name__, str(e)[:80])
                return
        print(label, "SURVIVED")
    finally:
        for owner, key in refs:
            setattr(owner, key, f)


def choice(name, old, new, *checks):
    mutate(name, C, "_mover_arms", old, new, *checks)


def var(name, old, new, *checks):
    fn = "hidden_variance" if old in inspect.getsource(h.hidden_variance) else "_groups"
    mutate(name, h, fn, old, new, *checks)


mutate(
    "position",
    h.PolicyRecord,
    "shared",
    "p.rows[live]",
    "np.arange(len(live))[live]",
    t.test_indexed_rows,
)
mutate("skew", d, "skew_widened_ci", "float(acceleration) *", "-float(acceleration) *", t.test_sign)
choice("share", "if one.shared(zero):", "if False:", t.test_indexed_rows)
choice("r", "r <= MOVER_MAX_CORRELATION", "True", t.test_choice)
choice("reverse", "r <= MOVER_MAX_CORRELATION", "r >= MOVER_MAX_CORRELATION", t.test_choice)
choice("same arm", "self._arm_variance(arms[1])", "self._arm_variance(arms[0])", t.test_choice)
choice("variance", "one.identical(zero)", "variance == 0", t.test_no_gap)
mutate("label", C, "__post_init__", "if reason and", "if False and", t.test_no_gap)
var("credit", "credit * e**2", "e**2", t.test_cancellation)
var(
    "outcome only",
    "squares = np.sum",
    "original = groups\n    from dataclasses import replace\n    def final(r):return replace(r,residuals=(np.zeros_like(r.residuals[0]),r.residuals[1]))\n    groups = _groups(final(one),final(zero),alpha)\n    squares = np.sum",
    t.test_first_regression_residual,
)
var("node sum", "np.sqrt(parts).sum() ** 2", "parts.sum()", t.test_cancellation)
var("bounded", "c[use], mass[use],", "mass[use]*0, mass[use],", t.test_both_orders)
var("unbounded", "if not np.array_equal", "if False and not np.array_equal", t.test_before_bound)
var(
    "cell means",
    "policy.predictions[k][use, level]",
    "np.full_like(c[use], policy.predictions[k][use, level].mean())",
    lambda: t.test_prediction_direction(False),
)
var("sign", "((1, one), (-1, zero))", "((1, one),)", t.test_cancellation)
var(
    "all rows",
    "y = np.where(f, p.outcome, np.nan)",
    "y=p.outcome",
    t.test_three_levels_missing,
    t.test_before_bound,
)
var("observed", "use = mass > 0", "use=(mass>0)&(node.taken==level)", t.test_three_levels_missing)
mutate("whole", h, "_reach", "keep = end &", "keep=(np.arange(len(y))==len(y)-1) &", t.test_cuts)
var(
    "gap",
    "c[use], mass[use],",
    "np.abs(gap[use]), mass[use],",
    lambda: t.test_constant(3, 0.0),
    t.test_before_bound,
)
var("V", "bound - np.sum(credit * e**2) / total**2", "bound", t.test_first_regression_residual)
for tag, old in [
    (
        "prediction",
        "_reach(-prediction, mass, y, alpha, 0),\n        _reach(prediction, mass, y, alpha, 1)",
    ),
    ("up", "_reach(-prediction, mass, y, alpha, 0)"),
    ("down", "_reach(prediction, mass, y, alpha, 1)"),
]:
    mutate(tag, h, "_cuts", old, "0.", lambda: t.test_prediction_direction(False))
var("last", "last[f]", "policy.predictions[k][f,level]", t.test_last_prediction_and_stopped)
var("share prefix", "share * np.maximum(sign * gap", "np.maximum(sign * gap", t.test_cancellation)
var(
    "full",
    "if omitted or node.continuous or k + 1 < len(p.nodes):",
    "if False:",
    t.test_last_prediction_and_stopped,
)
var(
    "stopped",
    "h = h * np.where(later.active, ratio, 1.0)",
    "h=h*np.where(later.active,ratio,0.)",
    t.test_last_prediction_and_stopped,
)
mutate("MOVER", C, "__post_init__", "elif skew and self.supplies_inference:", "elif self.supplies_inference:", t.test_choice)
mutate("band", b, "_critical_std_error", "if estimate._added else", "if False else", t.test_bands)
mutate("covariance", r, "estimate_covariance", "+= estimates[name]._added", "+= 0", t.test_bands)
mutate("both", C, "__post_init__", "bound - existing", "bound", t.test_supplements)
mutate("end", i, "interval_reference", " + estimate._added", " + 0", t.test_endpoints)


import cleverly.longitudinal.estimator as longitudinal
from importlib import import_module

point = import_module("cleverly.estimators.tmle")
mutate(
    "observed retention",
    longitudinal,
    "_regimen_record",
    "by_plan[label][:, None]",
    "mechanism.censoring_observed[k][:,None]",
    t.test_retention_by_assigned_level,
)
mutate(
    "point observed response",
    point,
    "_point_records",
    "raw * raw_response[rows]",
    "raw * raw_response[rows,taken,None]",
    lambda: t.test_response_order_and_tilt("in sample"),
)
var(
    "omitted retention set 2",
    "if omitted or node.continuous",
    "if node.continuous",
    t.test_stochastic_last_node_uses_follower_weights,
)
mutate(
    "first split",
    h,
    "split_record",
    "return replace(records[0], splits=records)",
    "return records[0]",
    t.test_learned_average_uses_all_splits,
)

mutate(
    "trimmed diagnostic", C, "__post_init__", "elif skew and self.supplies_inference:",
    "elif skew:", t.test_trimmed_hazard_keeps_records_and_curve_only_diagnostics,
)
