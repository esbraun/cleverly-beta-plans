"""Run against the build from the workspace root. Source edits live only during one call."""

from __future__ import annotations

import inspect
import warnings
from pathlib import Path
from unittest.mock import patch

import cleverly
import pytest
from cleverly.inference import _incidence as I
from cleverly.inference import results as R
from cleverly.longitudinal import estimator as E
from tests.unit import test_longitudinal_incidence_total as t

assert Path(cleverly.__file__).resolve().is_relative_to(Path("tmle/src").resolve())
warnings.simplefilter("ignore")
tested = set()
survived = []


def check(label, test, owner, fn, old, new):
    f = getattr(owner, fn)
    src = inspect.getsource(f)
    assert src.count(old) == 1, (label, old)
    scope = {}
    exec(compile(src.replace(old, new), label, "exec"), vars(owner), scope)

    def run():
        with pytest.MonkeyPatch.context() as mp:
            eval("t.test_" + test, dict(t=t, mp=mp))

    if test not in tested:
        run()
        tested.add(test)
    target = E if owner is R else owner
    with patch.object(target, fn, scope[fn]):
        try:
            run()
        except AssertionError:
            print(label, test, "red", flush=True)
        else:
            print(label, test, "SURVIVED", flush=True)
            survived.append(label)
    assert getattr(target, fn) is f


def report(label, test, a, b):
    check(label, test, E, "_with_incidence", a, b)


def decision(label, test, a, b):
    check(label, test, I, "withhold", a, b)


law = "t1_saturated(False,'PQ')"
report("sign", law, "else -1.0", "else 1.0")
report(
    "cause",
    law,
    "if f.regimen.label in paths\n            )",
    "if f.regimen.label in paths and f.cause!='P'\n            )",
)
report("reference", law, "enumerate(parts)", "enumerate(parts[:1])")
report(
    "curve",
    law,
    "replace(estimates[name], _incidence=leaves)\n    return",
    "replace(estimates[name], _incidence=leaves,influence_curve=-estimates[name].influence_curve)\n    return",
)
for label, expr in [
    ("trained", "node.trained_on"),
    ("clever", "(node.clever != 0)"),
    ("weight", "(data.weights > 0)"),
    ("observed", "data.uncensored_through(t)"),
    ("cumulative", "data.event_by(t - 1) == 0"),
    ("union", "masks[t] |= rows"),
]:
    check(
        label,
        "t2_mask()",
        E,
        "_incidence_path",
        expr,
        "masks[t] = rows" if label == "union" else "True",
    )
decision("tie", "t3_span()", "(1 - _TIE)", "1")
decision("absolute", "t3_span()", "_TIE * fsum(map(abs, values))", "_TIE")
decision("old", "t3_combinations()", "gap > 0 and width < (1 - _TIE) * gap", "gap > 0")
decision(
    "zero",
    "t3_zero_only_on_selected_terminal()",
    "            zero",
    "            False",
)
decision("maximum", "t3_span()", "width += high - low", "width = max(width, high-low)")
decision("no-cancellation", "t3_span()", "fsum(values)", "fsum(map(abs,values))")
check(
    "refit",
    "t4_refits_and_isotonic(mp)",
    E,
    "_with_incidence",
    "if len(data.cause_labels) < 2:",
    "if any(frame.function=='refit' for frame in __import__('inspect').stack()):",
)
check(
    "replay",
    "t4_stored_and_replayed(1)",
    E,
    "_refit_bound",
    "reported = _with_incidence(result.data, reported, msm_fits)",
    "pass",
)
check(
    "reversed-derived",
    "t4_numerical_bytes()",
    R,
    "smooth_contrast",
    "estimate = replace(estimate, _incidence=leaves)",
    "estimate = replace(estimate, _incidence=leaves,influence_curve=-estimate.influence_curve)",
)
report("read-column", "t5_saturated_terms()", "loads[:, :, k]", "loads[:, :, -1-k]")
report("pooled", "t5_saturated_terms()", "loads[:, :, k]", "loads.sum(axis=2)")
report(
    "no-msm",
    "t5_saturated_terms()",
    "if msm_fits:",
    "if msm_fits: return report\n    if msm_fits:",
)
check(
    "scale",
    "t6_rows('repeat')",
    E,
    "_incidence_loadings",
    "_loadings(d, h, w) / scale",
    "_loadings(d, h, w)",
)
report("plan-index", "t6_rows('time')", "zip(model.fits,", "zip(model.fits[::-1],")
report("zero-cell", "t6_rows('extra')", "if v != 0", "if v != 0 and abs(u.sum())>1e-8")
for link in ("logit", "log"):
    check(
        link,
        "t6_projection('" + link + "')",
        E,
        "_incidence_loadings",
        'if model.link == "identity":',
        "if True:",
    )
check(
    "one-repeat",
    "t2_mixed_repeats()",
    R,
    "median_derived",
    "enumerate(per_draw, start=1)",
    "enumerate(per_draw[:1], start=1)",
)
decision(
    "sign-shortcut",
    "t6_projection('identity')",
    "gap = width = 0.0",
    "if min(v.value for v in leaves)<0<max(v.value for v in leaves): return False\n    gap = width = 0.0",
)
report(
    "reported-only",
    "t6_rows('vary')",
    "(u[u > 0].sum(dtype=float), u[u < 0].sum(dtype=float))",
    "(u.sum(),)",
)
check(
    "marginal",
    "t6_rows('vary')",
    E,
    "_incidence_loadings",
    "return _loadings(d, h, w) / scale",
    "return (w/w.sum())[:,None,None] * (_loadings(d,h,w)/scale).sum(axis=0)",
)
check(
    "truncated",
    "t6_truncated_direction()",
    E,
    "_incidence_loadings",
    "if singular[-1] > 1e-15 * singular[0]:",
    "if True:",
)
for defect, old, new in [
    ("mass", " and cell.mass is not None", ""),
    ("row", "covered[terminal].all()", "covered[terminal].any()"),
    ("survivor", "np.all(events[rows] == 1)", "True"),
]:
    check(
        "ignore-" + defect,
        "t7_coverage(mp,'" + defect + "')",
        E,
        "_covered_terminal",
        old,
        new,
    )
for defect in ("node", "loading", "gradient"):
    report(
        "ignore-" + defect,
        "t7_coverage(mp,'" + defect + "')",
        "and loaded(report.estimates[levels[id(f)]], levels[id(f)], horizon, unit=True)",
        "and True",
    )
for defect in ("mass", "row", "loading", "gradient", "node", "survivor"):
    with pytest.MonkeyPatch.context() as mp:
        t.test_t7_coverage(mp, defect)
    print("missing", defect, "t7_coverage paid total now withheld", flush=True)
decision(
    "paid-width", "t7_variance('both')", "if not leaf.path.supplemented:", "if True:"
)
check("lost-node", "t7_paid(2,'PQ')", I, "combine", "missing.add(path.label)", "pass")
check(
    "nested-node",
    "t7_nested_variance_copy()",
    I,
    "combine",
    "leaf.path.label in paid",
    "leaf.path.supplemented",
)
assert not survived, survived
print("All restored", len(tested), "unmutated controls")
