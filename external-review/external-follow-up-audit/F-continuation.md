# F continuation · Registered evidence replay

- Auditor: Codex, 2026-12-19. Workstream F, evidence chain.
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e, source 0.2.11. Wheel handled by A.
- [GCP worker](runs/wave-evidence.txt): Debian 12 x86_64, 8 vCPUs, 31 GiB, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, one native thread.
- [Brief](briefs/evidence.md) and results at plans commit 13bd561fe12. Both processes exited 0 in [3.31 s](runs/evidence/laws.time) and [11.45 s](runs/evidence/verdicts.time). These checks used fixed records. No estimator refits or new Monte Carlo samples.

[Independent review](reviews/F-evidence.md) retained all three findings with the scope below.

## Summary

This closes the pending checks in [F-evidence](F-evidence.md). The primary targets match across eight studies. The largest absolute discrepancy among 92 primary values was 0.00000231 on an odds ratio. Of 62 deliberate controls, 61 distinguished the committed mutation from its unmutated counterpart under the control rule. One simultaneous coverage rule accepts the positive band's own results as its negative control. A separate fixed-record replay found that both the accuracy and paired comparisons can pass with a shift equal to 83% of a small relapse effect. The unmodified estimate averages in the correct direction. None of these checks establishes a new error in the shipped estimators.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| F-001 | S3 | confirmed | validity | STUDY | The survival evidence table omits a bias tolerance larger than the relapse effect |
| F-002 | S3 | confirmed | seam | DOCS | Four survival pages mark calibration thresholds as unused despite a binding failure |
| F-003 | S3 | confirmed | validity | STUDY | The joint-coverage control can pass with zero gain from the band |

## Findings

### F-001: The survival evidence table omits a bias tolerance larger than the relapse effect

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** STUDY
- **Component:** Held point-treatment survival, competing events, relapse at visit four
- **Location:** `tests/studies/evidence/document.py:35–45,193–210`, `tests/studies/evidence/inference.py:272–296`, `tests/studies/evidence/performance.py:171–236`, `tests/studies/evidence/comparison.py:218–239,365–376`. [Accuracy against known truth](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#accuracy-against-known-truth), lines 55–67.

**What is wrong.** The accuracy table prints `_interval(row.bias_ci_lower, row.bias_ci_upper)` and a pass without the truth or the absolute margin. For the difference in relapse incidence the allowed bias is ±.005129 against an effect of +.003378. A reader cannot see from the table that the tolerance exceeds the entire effect.

**Why it is wrong.** [How to read these studies](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/how-to-read.md#the-verdict-rules) defines the SD-based rules honestly. The page lists 0.25 empirical SD for bias and 0.15 pooled SD for agreement. Neither value tells a reader the resolution for this specific contrast. The [benchmarking guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/development/method-benchmarking.md#independent-statistical-evidence) asks for a practical equivalence margin. A change of .0028 fits inside both margins. The paired margin .003077 is smaller than the target. The stated rules do not promise relative accuracy or establish the sign of the effect.

**Reproduction.** Run `python -B probes/F/evidence_replay.py "$SRC"` from this directory with the pinned checkout at `$SRC`. [Full probe](probes/F/evidence_replay.py) and [gate output](runs/evidence/verdicts.jsonl). The core operation on the six committed implementation-by-estimand rows per draw for visit-four relapse is

```python
# STUDY.resampling_seed = 2026106001. Start each shift from the same records.
for delta in (0., -.0028, -.010):
    rows = cell.copy()
    for prefix, k in (("ate_regimen", 1.), ("cif_regimen[arm0", -.5), ("cif_regimen[arm1", .5)):
        sel = (rows.implementation == "cleverly") & rows.estimand.str.startswith(prefix)
        for key in ("estimate", "inference_estimate", "ci_lower", "ci_upper"):
            rows.loc[sel, key] += k * delta
    rows["covered"] = ((rows.ci_lower <= rows.truth) & (rows.truth <= rows.ci_upper)).astype(int)
    perf = independent_performance_tests(rows, record=STUDY, n_jobs=1)
    pair = equivalence(rows, summarize(rows), perf, record=STUDY, n_jobs=1)
    print(perf.passed.all(), pair.passed.all())
```

| Contrast shift | Mean | 99% bias interval | Coverage (MCSE) | All six accuracy / three paired gates pass |
| --- | ---: | --- | --- | --- |
| 0 | .002430 | [−.002271, .000375] | .94625 (.00564) | yes / yes |
| −.0028 | −.000370 | [−.005071, −.002425] | .94500 (.00570) | yes / yes |
| −.010 | −.007570 | [−.012271, −.009625] | .91188 (.00709) | no / no |

The 1,600 fixed draws at n = 2,000 retain the same bias MCSE of .000513. As expected, the original passes and the larger corruption fails. With the small shift, the coverage lower bound .928633 clears .90 and the SE-ratio interval [.94558, 1.03247] lies inside [.80, 1.20]. The paired difference interval [−.002804, −.002794] fits inside ±.003077. The RMSE ratio upper 1.0233, coverage difference lower −.0100 and excess calibration upper .000246 clear 1.10, −.025 and .05 respectively. The two arms still subtract to the contrast. The R estimates are unchanged.

**Impact.** The table's pass cannot establish accuracy at the scale of this small clinical contrast. The negative shifted mean is within one MCSE of zero. This is a deterministic test of the verdict's resolution, with no claim of a reversed population sign or a defect in the original fit.

**Suggested fix.** Show the target and absolute tolerance beside each accuracy row and flag contrasts whose tolerance spans the null. Use a separately declared, better resolved contrast for any claim about direction.

**Related.** None. The [deep review](../codex-deep-review-findings.md#L954) discusses the general margins. This check tests a concrete change to both arms and the paired verdict.

---

### F-002: Four survival pages mark calibration thresholds as unused despite a binding failure

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Point-treatment survival, ordinary, cross-fitted, policy and hazard studies
- **Location:** [Ordinary, Measured values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#measured-values), lines 231–235. [Cross-fitted, Measured values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cross-fitted-point-treatment-survival.md#measured-values), lines 113–117. [Policies, Measured values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival-policies.md#measured-values), lines 144–148. [Hazard, Measured values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-survival-hazard.md#measured-values), lines 203–207.

**What is wrong.** All four pages say “No cell of this study reads it” for each endpoint of the coverage and SE calibration bands.

**Why it is wrong.** `tests/studies/point_survival_properties.py:644–661` and `point_survival_crossfit_properties.py:295–301` both call the shared rule, as do `tests/studies/point_survival_policies_properties.py:286` and `tests/studies/point_survival_hazard_properties.py:549`. The table refresh at `tests/studies/evidence/document.py:1753–1765` copies the old source description with `match.group('source')` when updating the numeric values. In `tests/studies/evidence/property_verdicts.py:1517–1533` positives read `ratio.within(*margins.calibration_se_ratio)` and coverage containment. Joint coverage also reads the coverage band at lines 967–975.

**Reproduction.** From the library root run `rg -n 'weighted_t5__correctly_specified|No cell of this study reads it' docs/technical-reference/method-evidence/point-treatment-survival.md`. Compare `tests/canonical/point_survival/properties.csv:26` with the declared bounds in `tests/studies/evidence/registry.py:55–59`. Deterministic check, no sampling:

```python
from random import seed
seed(417)
print(.92 <= .942058 <= .968892 <= .98, .93 <= .980745 <= 1.076249 <= 1.07)
print(.90 <= .929985 <= 1.020392 <= 1.10, .90 <= .999952 <= 1.001453 <= 1.10)
```

Expected if unused, removing the SE-ratio check leaves the decision unchanged. Actual results are `True False` and `True True`. Only that upper endpoint turns the cell red. The ordinary page itself explains this at lines 190–201. The cross-fitted page applies the same bands at lines 55–62.

**Impact.** Readers get contradictory accounts of why the weighted cell failed. Its documented owner `X13-finite-sample` and verdict stand.

**Suggested fix.** Derive threshold-use statements from each declared property rule and check them against the study's actual verdict path.

**Related.** None for the text error. The recorded red cell is already owned.

---

### F-003: The joint-coverage control can pass with zero gain from the band

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** STUDY
- **Component:** Ordinary survival-curve LTMLE, all reported parameters
- **Location:** `tests/studies/evidence/property_verdicts.py:919–925,967–975,3180–3194`, `tests/unit/test_method_evidence.py:2064–2080`, `tests/canonical/ltmle_survival/properties.csv:41–42`. [Theory properties](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/ordinary-survival-curve-longitudinal-tmle.md#theory-properties), lines 113–116, 168–183.

**What is wrong.** The rule says the control shows the band's wider critical value “does work on these laws”. Its control accepts `coverage.high < 1.0 - margins.alpha`. Its positive accepts containment in [.92, .98]. The rules overlap.

**Why it is wrong.** The same coverage record can satisfy both sides. Neither clause measures improvement over the other. This matters to the control's explanatory claim even with fully correct implementation of both marginal tests.

**Reproduction.** Run `python -B probes/F/evidence_laws.py "$SRC"`. The [transcript](runs/evidence/laws.jsonl) reports `CONTROL EXCEPTION simultaneous_coverage all_reported__pointwise_joint_control True True`. This is the equivalent check on the exact published endpoints:

```python
import csv, random
random.seed(417)
with open("tests/canonical/ltmle_survival/properties.csv") as f:
    for r in csv.DictReader(f):
        if r["cell"].startswith("all_reported__"):
            lo, hi = float(r["coverage_ci_lower"]), float(r["coverage_ci_upper"])
            print(r["role"], .92 <= lo <= hi <= .98, hi < .95)
```

Observed `control False True` and `positive True True`. A control meant to establish added benefit should lose that verdict when given the positive band's own outcomes. Copying the positive outcomes into both roles gives identical intervals [.92389, .93734] and zero gain, yet both clauses hold. This is an exact counterexample to the two decision rules, independent of file integrity checks.

**Impact.** The actual 9,600 paired fits at n = 2,000 show .93083 joint band coverage (MCSE .00259) versus .72292 for the pointwise control (MCSE .00457, 99% interval [.71099, .73462]). The observed improvement is clear. The control rule alone cannot guarantee it. The page already explains the shortfall from .95 and the switch to 10,000 Mammen multipliers. This finding concerns the control's ability to reject a zero gain.

**Suggested fix.** Require a positive lower bound on the paired coverage gain if claiming added coverage, or describe only the two separate coverage tests. Isolate the scale before attributing a gain solely to the critical value.

**Related.** The [previous deep review](../codex-deep-review-findings.md#L948) covers the former Rademacher band's red cell. No previous ID for the overlapping control.

## Coverage

Read with [the declarations and control mechanisms](F-evidence.md#coverage). [Independent probe](probes/F/evidence_laws.py) and [all targets, orders and control results](runs/evidence/laws.jsonl). Each row uses the Python `summary.csv` truths and `performance-tests.csv` bias margins in the named `tests/canonical/` directory. The maximum is relative to absolute truth on the inference scale, including log ratios. The earlier property maxima concern different cells.

| Study | Primary values | Largest absolute truth discrepancy | Largest primary margin / effect | Mutation distinguished / tested | Small-rung rows |
| --- | ---: | ---: | --- | ---: | ---: |
| tmle3 | 17 | 2.31e−6 | 4.20% binary PAF | 1/1 | 0 |
| tmle3_cvtmle | 17 | 2.31e−6 | 4.21% binary PAF | 2/2 | 0 |
| ltmle | 5 | 1.42e−14 | 2.50% dynamic vs never | 9/9 | 2 |
| ltmle_survival | 8 | 4.16e−15 | 5.78% dynamic vs never at t=2 | 14/15 | 3 |
| lmtp_ltmle_competing | 16 | 0 | 8.23% static relapse at t=2 | 12/12 | 0 |
| lmtp_clustered_tmle | 3 | 4.55e−7 | 8.12% ATE | 1/1 | 0 |
| tmle_weighted | 5 | 4.44e−16 | 2.20% log OR | 5/5 | 0 |
| point_survival | 21 | 2.22e−16 | 151.82% relapse at t=4, 84.19% at t=2 | 17/17 | 1 |

## Areas that look sound

The two Gauss–Legendre orders (64 and 88) differ by at most 6.0e−15. Both point studies use the same scrambled Sobol quadrature for truth (`src/cleverly/datasets/synthetic.py:71,164–197`). Their largest discrepancy is binary OR 2.13117073 versus 2.13116842. The grouped ATE differs by 4.55e−7 against a margin of .00845. These numerical differences are negligible for the decisions inspected. The finite-law checks reconstruct the targets from primitive probabilities, sharing the declared hazard tables for competing LTMLE. All 92 Python primary accuracy rows pass. The separate weighted survival property remains red.

The six small-rung rows are resolution checks, separate from the 62 mutation tests. Both end-of-study n=500 rows and the dynamic and static t=2 survival n=1,000 rows have upper coverage endpoints below .95. The static t=1 and held survival n=1,000 rows clear the .90 floor. A pass on the first four documents a shortfall. The mutation check applies the negative criterion to the actual control and a matched positive, reading committed summaries. It neither refits the estimators nor independently reproduces every bootstrap interval. Only F-001 replays the full primary and paired gates on perturbed records. The ninth exploratory DR-TMLE study in [F](F.md) remains outside this eight-study sample.
