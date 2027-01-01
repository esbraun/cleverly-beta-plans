"""Select tests near the modified fit and its warning consumers."""

import ast, re
from pathlib import Path

folder = Path(__file__).parent
whole = (
    "zero_arm_probability",
    "point_memory_guard",
    "ctmle_search_memory",
    "fit_warnings",
    "shared_nuisances",
    "positivity_conditional_bounds",
    "fold_evaluated_strata_refusals",
    "learner_refit_warnings",
)
nodes = [f"tests/unit/test_{s}.py" for s in whole]
nodes.extend(
    [
        "tests/unit/test_two_phase.py::TestFillInvariance",
        "tests/unit/test_two_phase.py::TestDeclaredBounds",
        "tests/unit/test_two_phase.py::TestPreview",
    ]
)
for p in (folder / "direct.txt").read_text().splitlines() + [
    "tests/unit/test_case_control.py",
    "tests/unit/test_riesz_memory_guard.py",
]:
    if p in nodes or not p.startswith("tests/unit/"):
        continue
    source = Path(p).read_text()
    tree = ast.parse(source)
    pattern = r"PositivityWarning|\b_fit_single\b|fit_two_phase\b|_warn_on_positivity"
    if p.endswith("test_case_control.py"):
        pattern = "truncation_curve|second_bound|warning"
    if p.endswith("test_riesz_memory_guard.py"):
        pattern = "the_point_|wide_direct_fit"
    for parent in [tree] + [
        n
        for n in tree.body
        if isinstance(n, ast.ClassDef) and n.name.startswith("Test")
    ]:
        for f in parent.body:
            if (
                isinstance(f, ast.FunctionDef)
                and f.name.startswith("test_")
                and re.search(pattern, ast.unparse(f))
            ):
                nodes.append(
                    p + "::" + (parent.name + "::" if parent != tree else "") + f.name
                )
(folder / "selected.txt").write_text("\n".join(nodes) + "\n")
print(len(nodes), len(set(n.split("::")[0] for n in nodes)))
