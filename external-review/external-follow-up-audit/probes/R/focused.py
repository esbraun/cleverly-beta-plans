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
cases = """X159-F4 tests/unit/test_conditional_contrast.py::test_a_modifier_named_like_a_generated_term_is_refused
X159-F6 tests/unit/test_drtmle_projection.py::TestTheOpenedPaths::test_repeats_with_a_withheld_interval_report_their_frame_and_summary
X173-F1 tests/unit/test_generated_outcome_refutation.py::TestCalibratedBands::test_ten_default_band_draws_give_no_verdict
X173-F1 tests/unit/test_generated_outcome_refutation.py::TestCalibratedBands::test_other_bands_give_no_verdict
X169-F1 tests/unit/test_survival_ctmle_planned_work.py::test_r0_price_states_its_extrapolation
X178-F2 tests/unit/test_assessment_audit_x178.py::test_the_default_run_defers_a_refitting_evalue_and_fits_nothing
X182-F10 tests/unit/test_longitudinal_score_label.py::test_a_walk_held_short_by_its_step_bound_reads_experimental
X182-F13 tests/unit/test_cluster_limits.py
X182-F18 tests/unit/test_score_assessment_tmle.py::test_x182_f18_unequal_clusters_stay_experimental
X182-F18 tests/unit/test_score_assessment_tmle.py::test_x182_f18_cluster_weight_mass_counts
X156-F8 tests/unit/test_policy_map_label.py""".splitlines()
targets = sorted({case.split()[1] for case in cases})
assert all((source / item.split("::")[0]).is_file() for item in targets)
# Only these selectors. Exclude the study, verification and slow tiers.
out = ROOT / "runs/R/focused.tsv"
out.parent.mkdir(parents=True, exist_ok=True)

class Record:
    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(self, items):
        # Keep distinct scenarios while limiting repeated parameter grids.
        seen = {}
        selected = []
        for item in items:
            case = item.nodeid.split("[")[0]
            seen[case] = seen.get(case, 0) + 1
            if seen[case] <= 1:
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
