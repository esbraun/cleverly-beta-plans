"""Run from tmle with tmle/src and tmle first on PYTHONPATH. Each edit is in memory."""

from pathlib import Path
import importlib, warnings, inspect
import pytest
from cleverly import msm, effect_modification as em
from cleverly.longitudinal import blip
from cleverly.inference import results
from tests.unit._source_mutation import mutate
from tests.unit import test_projection_units as p, test_longitudinal_projection_units as l
from tests.unit import test_blip_projection_prefix as prefix

reader = importlib.import_module("cleverly.validation.refute")
out = Path(__file__).with_suffix(".txt")
log = []
warnings.simplefilter("ignore")


def run(label, module, name, old, new, test, owner=None):
    owner = owner or module
    original = inspect.getattr_static(owner, name)
    with pytest.MonkeyPatch.context() as control:
        test(control)
    with pytest.MonkeyPatch.context() as patch:
        mutate(patch, module, owner, name, [(old, new)])
        try:
            with pytest.MonkeyPatch.context() as trial:
                test(trial)
        except (AssertionError, pytest.fail.Exception) as exc:
            result = f"FAIL {type(exc).__name__} " + " ".join(str(exc).split())[:165]
        except Exception as exc:
            result = f"ERROR {type(exc).__name__} " + " ".join(str(exc).split())[:165]
        else:
            result = "SURVIVED"
    assert inspect.getattr_static(owner, name) is original
    log.append(f"{label} {name} control PASS mutant {result} restored")
    print(log[-1], flush=True)
    out.write_text("\n".join(log) + "\n", encoding="utf8", newline="\n")


hard = lambda patch: p.test_four_atoms(60000, False, 45000.13, 1)
run(
    "T1 raw",
    msm,
    "solve_projection_tiles",
    "_refine_projection(gram, beta, lambda b: _projection_state(tiles, mass, spec, b, p)[0])",
    "pass",
    hard,
)
run(
    "T1 stored moment",
    msm,
    "solve_projection_tiles",
    "lambda b: _projection_state(tiles, mass, spec, b, p)[0]",
    "lambda b: moment - gram @ b",
    hard,
)
run("T1 omit translation", p, "test_four_atoms", "[[1, m], [0, s]]", "[[1, 0], [0, s]]", hard)
run("T1 transpose", p, "test_four_atoms", "curve @ transform.T", "curve @ transform", hard)
run(
    "T2 no Cholesky",
    msm,
    "_check_rank",
    "np.linalg.cholesky(normalized)",
    "pass",
    p.test_rank_boundaries,
)
run(
    "T2 ignore zero weights",
    em,
    "evaluate",
    "np.asarray(data.weights, dtype=float)[:, None]",
    "np.ones((data.n,1))",
    lambda _: p.test_weight_mask(),
    em.EffectModificationSet,
)
ratio = lambda _: p.test_link("ratio", 310, 0.5)
run("T3 wrong sign", em, "_newton_log_ratio", "total * e - qt", "qt - total * e", ratio)
run("T3 omit total", em, "_newton_log_ratio", "w * total * e *", "w * e *", ratio)
tiles = lambda patch: p.test_quadrature_tiles(patch, False)
run(
    "T4 skip first tile",
    msm,
    "projection_tiles",
    "range(0, index.size, step)",
    "range(step if step < index.size else 0, index.size, step)",
    tiles,
)
run(
    "T4 fine mass",
    msm,
    "projection_tiles",
    "msm.weights_tile(chunk, slice(None) if fine else arms, kind=kind)",
    "np.ones_like(msm.weights_tile(chunk, kind=kind)) if fine else msm.weights_tile(chunk, arms)",
    tiles,
)
run(
    "T4 initial residual",
    msm,
    "solve_projection_tiles",
    "lambda b: _projection_state(tiles, mass, spec, b, p)[0]",
    "lambda b: _projection_state(tiles, mass, spec, np.zeros_like(b), p)[0]",
    tiles,
)


run(
    "T4 stale first solve residual",
    msm,
    "solve_projection_tiles",
    "lambda b: _projection_state(tiles, mass, spec, b, p)[0]",
    "lambda b, initial=beta.copy(): _projection_state(tiles, mass, spec, initial, p)[0]",
    lambda _: p.test_four_atoms(60000, True, 45000.13, 1),
)
from tests.unit import test_projection_fold_rank as folds

for name, control in [
    ("stratum", lambda _: folds.test_a_stratum_recovers_identified_draws_after_scaling()),
    ("fold", folds.test_a_fold_identified_after_scaling_is_evaluated_again_on_retarget),
]:
    run(
        "T5 raw only " + name, msm, "_check_rank", "if _raw_rank(normalized):", "if False:", control
    )


def derivative(patch):
    patch.setattr(blip, "_corrected", lambda *args, **kwargs: ())
    prefix.test_b2_on_q_the_curve_is_the_derivative_of_the_functional()


run(
    "T6 drop kappa",
    blip,
    "_read_node",
    "weight * kappa * difference",
    "weight * difference",
    derivative,
)
run(
    "T6 reverse reference",
    blip,
    "_targets",
    "values[:, _level_index(node, level)] - values[:, reference]",
    "values[:, reference] - values[:, _level_index(node, level)]",
    derivative,
)
run(
    "T6 lose off-risk",
    blip,
    "_read_node",
    "(pre + post)",
    "(pre * rows[:,None] + post)",
    derivative,
)
run(
    "T6 subpanel mass",
    blip,
    "_read_node",
    "weight * kappa * difference",
    "weight * kappa * difference * rows.sum() / n",
    derivative,
)
run(
    "T6 transpose packed order",
    blip,
    "_vech",
    "np.triu_indices(p)",
    "np.tril_indices(p)",
    derivative,
)
run(
    "T6 observed Gram",
    blip,
    "_read_node",
    "gram = _unvech(stage.means[None, blocks * p :], p)[0]",
    "gram = scaled.T @ phi / n",
    derivative,
)
run(
    "T6 coded loadings",
    blip,
    "_read_node",
    "fit,\n            phi,\n            weight * kappa",
    "fit,\n            features,\n            weight * kappa",
    lambda patch: l.test_blip_units(patch, 3, 1),
)
run(
    "T7 no second score",
    msm,
    "_refine_projection",
    "range(2)",
    "range(1)",
    p.test_local_weighted_refinement,
)
for scale in (1e12, 1e-12):
    for route, test in (
        ("point", lambda _: p.test_point_reference(0, scale)),
        ("long", lambda _: l.test_longitudinal_reference(scale)),
    ):
        run(
            f"T8 {route} {scale}",
            reader,
            "_zero_projection_row",
            "if not np.all(np.isfinite(loading)):",
            "loading /= d[:,None]\n            if not np.all(np.isfinite(loading)):",
            test,
        )
import numpy as np

v = 315 + np.random.default_rng(405).normal(size=300)


def rescued(seed):
    values = v[np.random.default_rng(seed).integers(300, size=300)]
    x = np.vstack([np.column_stack((np.ones(300), np.full(300, i), values)) for i in (0, 1)])
    return 1 / np.linalg.cond(x.T @ x) < 1e-10


index = next(i for i, seed in enumerate(np.random.SeedSequence(0).spawn(60)) if rescued(seed))
print("Recovered draw omitted", index)
run(
    "T8 drop recovered",
    results,
    "derived_bootstrap",
    "for row in matrix]",
    f"for row in np.delete(matrix,{index},axis=0)]",
    lambda _: p.test_recovered_draws(405, 315, 0, -0.230999),
)
run(
    "T8 pool horizons",
    reader,
    "_longitudinal_msm_reference",
    "for horizon in np.unique(horizons)",
    "for horizon in [horizons]",
    lambda _: l.test_horizon_cancellation(),
    l,
)


def constant(_):
    try:
        p.test_constant_design()
    except msm.CapabilityError:
        pytest.fail("roundoff in an arm-only design removed working-model means")


for name, wrong, test in [
    ("absolute", "np.ptp(design,axis=0) <= 1e-12", lambda _: p.test_tiny_modifier(1e-12, True)),
    ("equality", "design == design[:1]", constant),
]:
    run(
        "T8 " + name,
        msm,
        "working_model_means",
        "np.ptp(design, axis=0) <= 1e-12 * np.max(np.abs(design), axis=0)",
        wrong,
        test,
    )
assert all("mutant FAIL" in line for line in log)
