"""Compare the only edited implementation against its committed source, in memory."""

from __future__ import annotations
import json, subprocess, warnings
from pathlib import Path
from cleverly.longitudinal import estimator as m
from tests.unit.test_constant_level import warning_fit, test_projection_warning

cases = ("pooled", "part", "both")
path = "src/cleverly/longitudinal/estimator.py"
original = (
    subprocess.check_output(["git", "show", "dd0a4261:" + path])
    .decode()
    .replace("\r\n", "\n")
)
current = Path(path).read_text(encoding="utf8")


def body(source):
    return source[
        source.index("def _msm_estimates(") : source.index("#: Only joint targeting")
    ]


assert current.replace(body(current), body(original)) == original


def collect(source):
    exec(body(source), vars(m))
    rows = {}
    for case in cases:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            fit = warning_fit(case)
        print(
            case,
            sum(
                str(w.message).count("r at horizon 1, visit 1, level 1,")
                for w in caught
            ),
        )
        for name, e in fit.estimates.items():
            values = [e.psi, e.plugin_std_error, *e.plugin_interval]
            if e.supplies_inference:
                values.extend([e.std_error, *e.ci])
            rows[case + " " + name] = (
                [float(x).hex() for x in values],
                e.supplies_inference,
                e.inference,
                e.support.label,
                e.support.reason,
                e.estimand_floor,
            )
    return rows


before = collect(original)
after = collect(current)
assert before == after
print("equal", len(after), "shown", sum(v[1] for v in after.values()))
print(json.dumps(after, sort_keys=True))

for name, a, b, case in (
    (
        "duplicate",
        "if block is None:\n                                    break",
        "if False:\n                                    break",
        "both",
    ),
    ("skip parts", "[None, *np.unique(blocks[rows])]", "[None]", "part"),
    (
        "skip pooled",
        "[None, *np.unique(blocks[rows])]",
        "np.unique(blocks[rows])",
        "pooled",
    ),
    ("number", '"one separate part of the model"', 'f"block {block}"', "part"),
):
    assert a in body(current)
    exec(body(current).replace(a, b), vars(m))
    try:
        test_projection_warning(case)
    except (AssertionError, __import__("pytest").fail.Exception):
        print(name, "detected")
    else:
        raise AssertionError(name)
exec(body(current), vars(m))
print("PASS")
