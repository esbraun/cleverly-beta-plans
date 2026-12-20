"""Deterministic gate replay on committed data, no fits, draws or artifact writes.

At t=4, offset each Python arm CIF by +/- .0014, preserving the CI widths,
the arm difference identity and the entire reference. A larger corruption of
+/- .005 checks discrimination. Reuse the record's exact resampling seed.
The test is a decision on these fixed rows, not a sign claim about a population.
"""
import random
import sys
from pathlib import Path

import pandas as pd

random.seed(417)
root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
sys.path[:0] = [str(root), str(root / "src")]
from tests.studies.canonical_point_survival import STUDY
from tests.studies.evidence.comparison import equivalence
from tests.studies.evidence.performance import independent_performance_tests, summarize

if __name__ == "__main__":
    data = pd.read_parquet(STUDY.artifacts / "replicates.parquet")
    cell = data[(data.scenario == "competing") & data.estimand.str.endswith(", relapse @ t=4]")]
    print("resampling seed", STUDY.resampling_seed, "expected baseline pass, larger corruption fail")
    for delta in (0., -.0028, -.010):
        rows = cell.copy()
        mask = rows.implementation == "cleverly"
        assert len(rows) == 6 * 1600 and (rows.loc[mask, "inference_scale"] == "identity").all()
        for prefix, scale in (("ate_regimen", 1.), ("cif_regimen[arm0", -.5), ("cif_regimen[arm1", .5)):
            sel = mask & rows.estimand.str.startswith(prefix)
            assert sel.sum() == 1600
            for key in ("estimate", "inference_estimate", "ci_lower", "ci_upper"):
                rows.loc[sel, key] += scale * delta
        rows["covered"] = ((rows.ci_lower <= rows.truth) & (rows.truth <= rows.ci_upper)).astype(int)
        s = summarize(rows)
        perf = independent_performance_tests(rows, record=STUDY, n_jobs=1)
        pair = equivalence(rows, s, perf, record=STUDY, n_jobs=1)
        print("shift", delta, "all six accuracy and all three paired", perf.passed.all(), pair.passed.all())
        print(s[s.implementation == "cleverly"][["estimand", "truth", "mean_estimate", "bias_se", "coverage_se"]].to_string(index=False))
        print(perf[perf.implementation == "cleverly"][["estimand","bias_ci_lower","bias_ci_upper","bias_margin","coverage","coverage_ci_lower","se_ratio_ci_lower","se_ratio_ci_upper","passed"]].to_string(index=False))
        print(pair[["estimand","paired_ci_lower","paired_ci_upper","mean_margin","rmse_ratio_upper","coverage_difference_lower","calibration_excess_upper","comparison_conclusion","passed"]].to_string(index=False))
