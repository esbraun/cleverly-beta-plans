"""Write a pytest response file. Exclude registered fits and study loops."""

from pathlib import Path
import re
import ast

focus = """learned_regimen_ltmle_design learned_regimen_ltmle_harness
learned_rule_compositions_design learned_rule_compositions_harness
learned_rule_study_constants learned_rule_study_harness learned_rule_ep_design
learned_rule_ep_declared_design learned_rule_fold_covariance_design
learned_rule_optimal_compositions_design learned_rule_optimal_compositions_harness
learned_rule_optimal_regret_design ltmle_repeated_method_study study_withheld
declared_run datasets_two_decisions adaptive_nuisance_support
learned_rule_in_sample_design learned_rule_strata_design learned_rule_stacked_design
study_seed_roots""".split()
skip = re.compile(
    r"\b(draw_scenario|_draw|generate_property_rows|draw_and_fit|_replication|fit_part|sample_seed|_seed_of|_shared_primary_seed|primary_sample|small_fit|pilot_rows)\(|\.draw\([^\n]*, seed\)|40827031|41263017"
)
for name in focus:
    path = Path(f"tests/unit/test_{name}.py")
    tree = ast.parse(path.read_text(encoding="utf8"))
    functions = {f.name: ast.unparse(f) for f in ast.walk(tree) if isinstance(f, ast.FunctionDef)}
    blocked = {
        n
        for n, body in functions.items()
        if (skip.search(body) or "LARGE" in body)
        and name not in {"study_withheld", "learned_rule_ep_design", "datasets_two_decisions"}
    }
    while True:
        more = {
            n
            for n, body in functions.items()
            if any(re.search(r"\b" + b + r"\(", body) for b in blocked)
        }
        if more <= blocked:
            break
        blocked |= more
    print(path.as_posix())
    for node in tree.body:
        prefix = ""
        items = [node]
        if isinstance(node, ast.ClassDef):
            prefix = node.name + "::"
            items = node.body
        for f in items:
            if isinstance(f, ast.FunctionDef) and f.name.startswith("test_") and f.name in blocked:
                print("--deselect=" + path.as_posix() + "::" + prefix + f.name)
print("tests/unit/test_sdr_repeated_method_study.py::test_the_declared_truth_table_matches_the_law")
print("tests/unit/test_sdr_repeated_pairing_gates.py::test_the_runner_restates_the_study_design")
print(
    "tests/unit/test_learned_rule_ovb_limits_design.py::test_a_withheld_row_lowers_its_cells_requested_draws"
)
print("tests/unit/test_design_width_studies.py::test_the_learned_rule_design_is_its_studies")
print("tests/unit/test_simultaneous_cells.py::test_constant_nodes_cost_only_the_band")
