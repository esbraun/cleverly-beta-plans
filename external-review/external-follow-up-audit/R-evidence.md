# R evidence scope

## Findings

### R-102: The inference reference says clustered ATT has never been measured with individual treatment

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Clustered average treatment effect among the treated (ATT)
- **Location:** [Arm leverage correction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L341-L342), `docs/technical-reference/inference.md:341–342`, says “No registered study measures it where the treatment varies within clusters”.

**What is wrong.** The library has measured that configuration. One primary comparison failed its standard-error criterion. Readers need the failure to understand why the interval remains experimental.

**Why it is wrong.** [Few-cluster point estimands, The X151 regeneration and Accuracy against known truth](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/few-cluster-point-estimands.md#the-x151-regeneration) reports the updated study. `tests/studies/few_cluster_point_estimands.py:1406–1418` selects stacked TMLE with estimated propensity, ATT and ten clusters. The unequal-share law in `tests/studies/few_cluster_point_laws.py:198–199,323–345` draws an independent uniform per row for treatment. The shared cluster variable does not force common treatment.

**Reproduction.** Run this deterministic evidence check from the pinned library root with Python. It reads committed records only.

~~~python
import csv, random
from pathlib import Path
random.seed(151)
root = Path("tests/canonical")
for file in ("summary.csv", "performance-tests.csv"):
    with (root / "few_cluster_point_estimands" / file).open() as f:
        row, = [r for r in csv.DictReader(f)
                if r["scenario"] == "point_estimands_unequal_share_j10"
                and r["implementation"] == "cleverly" and r["estimand"] == "att"]
    print(row["replicates"], row["coverage"], row["se_ratio"], row.get("se_calibrated"))
for line in (root / "sparse_arm_support/registered-report.txt").read_text().splitlines():
    if "cell=iid_equal100 est=att errors=" in line:
        print(line)
~~~

If the reference were accurate, there would be no matching measurement. Both CSVs at line 2 report 3,000 replicates, coverage .98067 (reported MCSE .00251) and SE ratio 1.77955 (99% interval [1.70959, 1.85041], allowed [.8, 1.2]). The calibration flag is false. A second study measured ATT under individual treatment with cluster IDs in `tests/studies/sparse_arm_support.py:376–390`. The registered report at line 111 gives .961 on 7,903 selected fits out of 8,000. Its eligibility mask differs from the public support label. This is descriptive evidence. The original study failed a mutation gate. The amended gate passed.

**Impact.** An analyst could mistake a measured excess in reported uncertainty for a complete absence of data. Neither study warrants a general upgrade to supported. The [independent review](reviews/X151.md) distinguishes the study gates from the [additional audit comparisons](R-primary-results.md).

**Suggested fix.** Keep the label experimental, state which designs were measured and where calibration failed, and distinguish that evidence from validation in the inference guide and F44.

**Related.** X151-F4 concerns calibration with few reweighted controls. This finding concerns a separate statement about what the studies measured. X151-F5 and F15–F18 retain their existing owners.
