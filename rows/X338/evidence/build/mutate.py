"""Apply single changes to live functions. Always restore their bytecode before continuing."""

from __future__ import annotations
import inspect, textwrap, warnings, sys
from pathlib import Path
import cleverly
from cleverly.inference import influence as i, results as r, multiplier
from cleverly.longitudinal import _prefix as p, _omission as o, estimator as e, blip as b
from tests.unit import test_coefficient_bound as t

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.simplefilter("ignore")


def run(label, func, old, new, check):
    if len(sys.argv) > 1 and label.split(".")[0] not in sys.argv[1:]:
        return
    f = inspect.unwrap(func)
    source = textwrap.dedent(inspect.getsource(f))
    if old not in source:
        print(label, "MISSING", old)
        return
    space = {}
    exec(source[source.index("def ") :].replace(old, new, 1), f.__globals__, space)
    original = f.__code__
    try:
        f.__code__ = space[f.__name__].__code__
        check()
    except BaseException as exc:
        print(
            label,
            type(exc).__name__,
            str(exc).strip().splitlines()[0][:110] if str(exc).strip() else "",
            flush=True,
        )
    else:
        print(label, "SURVIVED", flush=True)
    finally:
        f.__code__ = original


def group(key, func, check, edits):
    for name, old, new in edits:
        run(key + "." + name, func, old, new, check)


projection = o._projection_omission
group(
    "T1",
    projection,
    lambda: t.test_weighted(t.LTMLE, 2, 0.792523),
    [
        ("sign", "+= restored[keep", "-= restored[keep"),
        ("double-w", "scale * omitted[keep]", "scale * w[keep]*omitted[keep]"),
    ],
)
group(
    "T2",
    i.bound_hides,
    t.test_cluster,
    [("R", "ratio <", "ratio <="), ("H", "reach >=", "reach >"), ("OR", "and reach", "or reach")],
)
group(
    "T2",
    i.omitted_ratio,
    t.test_cluster,
    [
        ("mean", "float(np.mean(left_out)) ** 2", "0"),
        ("iid", "cluster, centring)", "None, None)"),
        ("mass", "cluster, centring)", "cluster, None)"),
    ],
)
group(
    "T3",
    o.clipped_mass,
    t.test_policy_mass,
    [
        ("numerator", "else numerator[:, column]", "else np.ones(data.n)"),
        (
            "arm",
            "np.sum(density * _shortfall(arms, limited), axis=1)",
            "_shortfall(arms,limited)[:,0]",
        ),
        ("normalize", "denominator or data.n", "effective.sum()"),
    ],
)
group(
    "T3", o.omission_error, t.test_policy_mass, [("suffix", "np.cumsum(size[::-1])[::-1]", "size")]
)
group(
    "T4",
    p.prefix_omission,
    t.test_three_increments,
    [
        ("active", "np.where(stage.constant, 0.0, linear)", "linear"),
        ("death", "np.where(_dead_at(data, s)[:, None], 0.0, successor)", "successor"),
        ("suffix", "later +=", "later ="),
        ("early", "if read.any():", "if s==3 and read.any():"),
        ("full", "/ data.n", "/ observed.sum()"),
    ],
)
group(
    "T4",
    b._blip_omissions,
    lambda: (t.test_normal_prefix("Q"), t.test_retention(-1, None)),
    [
        ("gram", "mapping[len(betas) * p :] = -(", "mapping[len(betas) * p :] = 0*("),
        ("reference", "- values.residual[:, ref]", "+ values.residual[:, ref]"),
        ("terminal-k", "w[keep]", "w[keep]/kappa[keep]"),
        ("size", "_sizes(cell, w, loading)", "_sizes(cell,w*abs(loading))"),
    ],
)
group(
    "T5",
    projection,
    t.test_inner_rotation,
    [
        ("derivative", "_loadings(derivative, changed", "_loadings(jacobian, changed"),
        ("weight", "w, changed, design", "np.ones_like(w), changed, design"),
        ("loading", "_loadings(derivative, changed", "_loadings(derivative, weighted"),
        ("only-O", "total -= curve", "total *= 0"),
        ("B", "error += scale * omission_error", "error += 0 * omission_error"),
        ("Z", "np.mean(moved *", "0*np.mean(moved *"),
        ("S", "moved.mean() *", "0*moved.mean() *"),
    ],
)
group(
    "T6",
    b.BlipProjection.blip if hasattr(b.BlipProjection, "blip") else b.BlipProjectionResult.blip,
    lambda: t.test_retention(-1, None),
    [("limits", "estimate.ci if shown else (np.nan, np.nan)", "estimate.plugin_interval")],
)
group(
    "T7",
    e._truncation_status,
    lambda: t.test_floor_order(39),
    [
        (
            "order",
            "return precedent_status((status, TRUNCATED_CUMULATIVE_STATUS))",
            "return TRUNCATED_CUMULATIVE_STATUS",
        )
    ],
)
group("T8", i.deciding_draw, t.test_combination, [("minimum", "hidden or read", "read")])
group(
    "T8",
    r._derived_omission,
    t.test_combination,
    [
        ("corrected", "if all(item.first_order_curve", "if False and all(item.first_order_curve"),
        ("absolute", "abs(slope * item.reported_slope)", "slope * item.reported_slope"),
        (
            "zero",
            "if item.omission_error and slope * item.reported_slope != 0.0",
            "if item.omission_error",
        ),
        ("slope", "slope * item.reported_slope * item.omitted_curve", "item.omitted_curve"),
    ],
)
group(
    "T9",
    multiplier._checked_items,
    t.test_family,
    [("joint", 'refuse_inference(estimate.inference, operation="simultaneous_bands()")', "pass")],
)
group(
    "T10",
    e._refit_bound,
    lambda: t.test_retention(-1, None),
    [
        ("pair", "bounds, recipe.prefix_pair", "bounds, None"),
        ("fold", "fold_first=recipe.prefix_pair is not None", "fold_first=False"),
    ],
)

group(
    "T4",
    b._blip_omissions,
    lambda: t.test_normal_prefix("K"),
    [("terminal-r", "ratio[keep] * extra[keep]", "extra[keep]")],
)

for link in ("log", "logit"):
    group(
        "T1",
        projection,
        lambda: t.test_partial(link),
        [
            (
                link,
                "_loadings(jacobian, weighted",
                "_loadings(np.einsum('icp,icq->pq',weighted,design)/data.n, weighted",
            )
        ],
    )
group(
    "T1",
    projection,
    lambda: t.test_partial("identity"),
    [
        ("projection", "_loadings(jacobian, weighted", "_loadings(jacobian, design"),
        ("range", "scale * omitted[keep]", "scale**2 * omitted[keep]"),
    ],
)
group(
    "T2",
    e._coefficient_status,
    t.test_ordinary_auto,
    [("auto", 'reading, (), truncation="fixed"', 'reading, (True,), truncation="auto"')],
)
group(
    "T3",
    projection,
    lambda: t.test_weighted(t.LTMLE, 2, 0.792523),
    [("absolute", "w * abs(load[:, i])", "w * load[:, i]")],
)
group(
    "T3",
    projection,
    lambda: t.test_hazard_replay(True),
    [
        (
            "horizon",
            "omitted = cell.omitted_curve_scaled",
            "omitted = cells[-1].omitted_curve_scaled",
        ),
        ("skip", "enumerate(cells)", "enumerate(cells[:-1])"),
    ],
)
group(
    "T4",
    p.prefix_omission,
    t.test_three_increments,
    [("second", "if read.any():", "if s!=2 and read.any():")],
)
group(
    "T6",
    b.BlipProjection.fit,
    lambda: (t.test_node_isolation(), t.test_retention(-1, None)),
    [
        ("warning", 'if clipped else ""', 'if False else ""'),
        ("isolation", "fit._node_inference or _node_status(fit)", "_node_status(fit)"),
    ],
)
group(
    "T6",
    e._finish_inner,
    lambda: t.test_retention(-1, None),
    [
        (
            "outer",
            "status = _coefficient_status(previous, item.first_order_curve, reading, name, data)",
            "status = TRUNCATED_CUMULATIVE_STATUS",
        )
    ],
)
group(
    "T9",
    multiplier.band_member,
    t.test_family,
    [("family", "return bool(estimate.supplies_inference)", "return True")],
)

group(
    "T3",
    e._msm_estimates,
    lambda: t.test_hazard_replay(True),
    [
        (
            "cause",
            "coefficient_omission(data, msm_fit, column",
            "coefficient_omission(data, msm_fits[-1], column",
        )
    ],
)
group(
    "T8",
    r.transform_estimate,
    t.test_combination,
    [("transform", "else slope * estimate.first_order_curve", "else estimate.first_order_curve")],
)

from cleverly.longitudinal import sequential

group(
    "T1",
    sequential.untargeted_fold_recursions,
    lambda: t.test_weighted(t.LTMLE, 2, 0.792523),
    [("held", "jobs = [(fold, train, test)", "jobs = [(fold, test, test)")],
)


def floor():
    from tests.unit.test_estimand_floors import TestTheWorkingModelScope
    from pytest import MonkeyPatch

    with MonkeyPatch.context() as patch:
        TestTheWorkingModelScope().test_a_bound_that_clips_reads_no_entry(patch, 0.2, False)


group(
    "T7",
    e._msm_estimates,
    floor,
    [
        (
            "exclusion",
            'kinds[column] if truncated == "influence_curve" else outside',
            "kinds[column]",
        )
    ],
)
group(
    "T8",
    i.median_estimates,
    t.test_combination,
    [
        (
            "pool",
            "else decider.bound_ratio",
            "else float(np.mean([item.bound_ratio for item in parts]))",
        )
    ],
)
group(
    "T8",
    r._status_before_deciding,
    t.test_combination,
    [("parent", "status = inference_status(estimates, chosen)", 'status = "influence_curve"')],
)


def corrected():
    from tests.unit.test_replicate_projection_fits import longitudinal, THIN

    f = longitudinal(t.LTMLE, THIN, g_bounds=(0.35, 1.0))
    for item in f.estimates.values():
        assert item.bound_ratio == i.omitted_ratio(
            item.first_order_curve, item.omitted_curve, f.data.cluster, item.omission_centring
        )


group(
    "T2",
    e._msm_estimates,
    corrected,
    [
        (
            "inflated",
            "data, first_order, coefficient_omission",
            "data, first_order if record is None else record.curve[:,position], coefficient_omission",
        )
    ],
)

group(
    "T6",
    b.BlipProjection._estimates,
    lambda: t.test_normal_prefix("K"),
    [("support", "support_for(classification, own, df)", "support_for(None, own, df)")],
)
