"""Replay selected regression witnesses from the pinned unit tests. No study runs."""
from pathlib import Path
import os
import random
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
source = Path(sys.argv[1]).resolve()
pin = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
assert subprocess.check_output(["git", "-C", source, "rev-parse", "HEAD"], text=True).strip() == pin
for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[key] = "1"
os.environ["MPLBACKEND"] = "Agg"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
os.chdir(source)
random.seed(20261219)
import numpy as np
np.random.seed(20261219)
import cleverly
import pytest

assert Path(cleverly.__file__).resolve().is_relative_to(source)
cases = """X146-F2 tests/unit/test_two_class_labels.py
X146-F8 tests/unit/test_two_class_labels.py
X147-F1 tests/unit/test_treatment_covariates.py::test_the_biased_law_of_x147_f1_reads_the_same_effect_through_the_copy
X151-F12 tests/unit/test_two_phase_weight_label.py
X151-F2 tests/unit/test_replicate_weights.py::test_t8e_delete_one_columns_declared_brr_refuse
X151-F2 tests/unit/test_replicate_weights.py::test_t8e_mutation_without_the_check_the_variance_collapses
X155-F1 tests/unit/test_riesz_direct.py::test_a_wide_default_dictionary_is_sized_without_naming_its_terms
X155-F2 tests/unit/test_riesz_direct.py::test_an_oversized_declared_dictionary_is_refused_before_any_learner
X155-F2 tests/unit/test_riesz_longitudinal.py::test_an_oversized_declared_regimen_dictionary_is_refused_before_any_learner
X155-F4 tests/unit/test_riesz_direct.py::test_a_fixed_penalty_fit_reads_experimental
X155-F4 tests/unit/test_riesz_longitudinal.py::test_a_declared_regimen_sieve_keys_apart_from_the_default
X155-F5 tests/unit/test_riesz_direct.py::test_the_default_codes_are_the_sorted_joint_levels_of_the_training_rows
X156-F1 tests/unit/test_policy_request_refusals.py
X157-F1 tests/unit/test_policy_request_refusals.py
X157-F2 tests/unit/test_stochastic_frame_density.py
X160-F2 tests/unit/test_rank_exposures_retention.py
X161-F5 tests/unit/test_refute_learned_rule.py::TestAFrozenRuleBindsToItsData
X166-F9 tests/unit/test_sequential_baselines.py::test_a_mechanism_factor_term_is_the_projected_score_product
X172-F11 tests/unit/test_refute_checkpoint.py
X173-F5 tests/unit/test_reassignment.py::TestExpansionBound
X175-F2 tests/unit/test_simulated_confounding_missing_laws.py::test_a_missing_treatment_stays_missing_and_the_swap_reads_recorded_rows
X176-F3 tests/unit/test_tipping_null.py
X176-F4 tests/unit/test_tipping_search.py
X178-F3 tests/unit/test_score_check_units.py
X182-F5 tests/unit/test_score_assessment_tmle.py::test_a_narrow_bound_makes_the_assessment_experimental
X182-F5 tests/unit/test_truncation_label.py
X182-F7 tests/unit/test_truncation_label.py""".splitlines()
targets = sorted({case.split()[1] for case in cases})
assert all((source / item.split("::")[0]).is_file() for item in targets)
# Only these selectors. Exclude the study, verification and slow tiers.
out = ROOT / "runs/R/tail.tsv"
out.parent.mkdir(parents=True, exist_ok=True)

class Record:
    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(self, items):
        # Keep distinct scenarios while limiting repeated parameter grids.
        seen = {}
        selected = []
        per_file = {}
        for item in items:
            case = item.nodeid.split("[")[0]
            seen[case] = seen.get(case, 0) + 1
            path = case.split("::")[0]
            per_file.setdefault(path,0)
            if seen[case] <= 1 and (per_file[path] < 4 or "reorder" in case or "bound_reads_experimental" in case):
                per_file[path] += 1
                selected.append(item)
        items[:] = selected

    def pytest_runtest_logreport(self, report):
        if report.when == "call" or report.outcome != "passed":
            name = report.nodeid.replace(chr(92), "/")
            ids = sorted({i for i, target in map(str.split, cases)
                          if name.startswith(target)})
            with out.open("a", encoding="utf-8") as stream:
                print(",".join(ids), name, report.outcome, sep="\t", file=stream)
            if report.failed:
                print(report.longreprtext[-1200:], flush=True)

out.write_text("related\tnode\toutcome\n", encoding="utf-8")
print(f"Expected no failures across {len(targets)} selected regression paths", flush=True)
raise SystemExit(pytest.main(["-q", "-p", "no:cacheprovider", "-m",
    "not slow and not study and not verification and not torch", *targets],
    plugins=[Record()]))
