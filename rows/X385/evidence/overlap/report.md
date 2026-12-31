# X385 revision — contrasts, 2026-12-31

**Decision: retain the screened binary differences that receive X334’s complete variance correction.** The revision is in `plans/rows/X385/plan.md:354–391`. Scripts, results and the detailed implementation inventory are in `plans/rows/X385/evidence/overlap/`.

## The rule in three sentences

A direct difference of two binary means keeps its existing skew-widened t interval when both policy records are compatible, the policies differ on scored rows, the full remaining hidden variance is included, and every independent inference check passes. With several treatment decisions, a positive correction skipped by X334’s 1.3 cutoff still withholds the interval, while a calculated zero qualifies. Means, ratios, other unsupported contrasts and dependent bands retain their withholding rules, with `thin_data / few_events` accompanying every restored difference.

## Reproduction

The review’s four scripts ran on short samples against the specified merged library.

| Experiment | Mean covered | Difference against never | Difference against always |
|---|---:|---:|---:|
| Four followers, one visit | 10/12 | 11/12 | 12/12 |
| Four followers, two visits | 10/12 | 12/12 | 12/12 |
| Three followers, weight 20 | 2/12 | 12/12 | 12/12 |

`low_correlation` withheld six differences in 20 draws. All six covered with X334 enabled. The two other study probes found no hit in their first sampled draw.

These are reproduction checks. The larger screens below determine the recommendation.

## The six answers

### 1. Which differences qualify?

Require the actual binary outcome family, an untransformed direct difference, matching point and influence-curve identities, two compatible policy records, a nonempty deciding group and the actual X334 skew-t branch.

Compute the hidden variance using both policies and subtract any existing node contribution. Require the remaining amount to be included exactly once.

A hand calculation gave the following added variances for both two-level and three-level examples.

| Comparison | Added variance |
|---|---:|
| Different treatment decisions | 0.0461265021 |
| Shared level with unequal probabilities | 0.0166055408 |
| Exact cancellation | 0 |

The user receives the existing difference interval, standard error and p-value. Affected means remain withheld.

### 2. What happens at 1.3?

Keep X334’s existing cutoff and numerical tolerance. Withhold a positive unpaid remainder.

The checks at 1.3 and at relative offsets of \(5\times10^{-10}\) and \(2\times10^{-9}\) produced withheld, withheld and paid respectively.

A paid multidecision correction retains today’s `experimental` label with `thin_data / few_events`. A genuine zero keeps ordinary support, also carrying `thin_data / few_events` because one contributing level has zero observations of the rarer outcome.

### 3. What remains withheld?

| Case | Decision and reason |
|---|---|
| Affected means and working-model coefficients | Existing `constant_arm_cell_plugin` or `constant_node_plugin`. Level variation is unmeasured. |
| Costs and other continuous outcomes | Withhold. The binary bound does not cover their missing variance. |
| MOVER, missing or incompatible records, indistinguishable policies | Withhold. No qualifying difference correction exists. |
| Risk and odds ratios | Withhold. X352’s complete variance calculation does not remove the existing level refusal. |
| Repeated splits, clusters, replicate designs and unscreened combinations | Withhold. The screened single-split correction does not establish their combined inference. |
| Point-treatment fitted fold averages | Withhold public inference. Both ordinary precision screens failed. Retain the private correction calculation. |
| Longitudinal fitted fold averages | Allow the screened single-decision construction with complete fold records and no competing refusal. |
| Dependent bands and subsequent transformations | Withhold or exclude. Their joint or transformed inference does not carry the demonstrated correction. |

The point-treatment fold-average exception is narrower than the review proposed. Its measured standard errors were approximately 27% too large.

### 4. How does the status propagate?

Record the proper-level cause independently of other refusals. Resolve the complete pair before publishing its status.

This matters in practice. Among 61 initially promising longitudinal fold-average restorations, paired refits exposed 57 independent separation refusals.

The revised plan requires consistent saved results, exports, summaries and plots. A later exact subtraction can qualify through the same checks. A subsequent function of a restored difference inherits the original withholding cause when its calculation drops the correction.

The prototype demonstrated two failures of changing the constructor alone. The band accepted the restored estimate, and multiplying the difference by 100 discarded its added variance. Both now have explicit guards and mutation tests in the plan.

### 5. Which tests protect the rule?

**All four original regression cases passed unchanged under the in-memory prototype.**

| Test | Calculated added variance |
|---|---:|
| `test_point_parts[levels-False]` | 3.86175805e-6 |
| `test_point_parts[levels-True]` | 5.48380141e-6 |
| `test_longitudinal_parts[True-1-False]` | 3.52652033e-6 |
| `test_flag_and_parts_on_a_nonzero_fit` | 7.97021987e-6 |

The first two verify private variance arithmetic. Their public intervals remain withheld under the revised rule.

The plan specifies eight additional test groups with mutations covering omitted variance, one-sided record reads, the cutoff, overlapping refusals, fold weights, persistence, downstream inference and replay accounting.

### 6. What does fresh evidence show?

The retained constructions passed the ordinary coverage and precision screens and the thin-law coverage screen using the implemented caution counts.

## Coverage and simulation error

Each law used 1,000 seeded fits, extended to 2,000 ordinary fits for the borderline rule and fold-average combinations. Coverage entries include one Monte Carlo standard error.

| Construction | Ordinary coverage | Mean SE / empirical SD | Thin coverage without counted cautions |
|---|---:|---:|---:|
| Point rule | .9425 ± .0052 | .988 | .9651 ± .0083 |
| Shared stochastic level | .9425 ± .0052 | .988 | .9651 ± .0083 |
| Three treatment levels | .9420 ± .0052 | .979 | .9614 ± .0087 |
| All three levels contribute | .9540 ± .0066 | .982 | .9633 ± .0085 |
| Longitudinal, one visit | .9460 ± .0071 | .984 | .9582 ± .0089 |
| Shared-level cancellation | .9410 ± .0075 | .980 | .9502 ± .0097 |
| Dynamic, two visits | .9470 ± .0071 | .995 | .9343 ± .0111 |
| Dynamic, three visits | .9470 ± .0071 | .986 | .9442 ± .0102 |
| Stochastic, two visits | .9480 ± .0070 | .990 | .9691 ± .0076 |
| Stochastic, three visits | .9510 ± .0068 | 1.013 | .9495 ± .0096 |
| Event curve, iterated means | .9470 ± .0071 | .966 | .9422 ± .0104 |
| Event curve, hazard | .9430 ± .0073 | .963 | .9422 ± .0104 |
| Longitudinal fold average | .9455 ± .0051 | .977 | .9642 ± .0083 |
| **Point fold average** | .9850 ± .0038 | **1.265** | .9940 ± .0034 |
| **Weighted point fold average** | .9850 ± .0038 | **1.270** | .9960 ± .0028 |

The last two fail the required SE/SD range of .93–1.07.

### Coverage specifically among restored differences

Every restored difference necessarily has a `few_events` caution. There is consequently no unmarked restored subset. The table above uses unmarked samples of the whole thin law.

| Restored subset | Covered | Coverage ± MC error |
|---|---:|---:|
| Point rule | 104/104 | 1.000 |
| Shared stochastic level | 104/104 | 1.000 |
| Three levels | 100/100 | 1.000 |
| All three levels contribute | 111/112 | .991 ± .009 |
| One visit | 46/47 | .979 ± .021 |
| Shared-level cancellation | 47/47 | 1.000 |
| Two dynamic visits | 48/48 | 1.000 |
| Three dynamic visits | 47/48 | .979 ± .021 |
| Two stochastic visits, extra stress | 264/264 | 1.000 |
| Three stochastic visits, extra stress | 339/339 | 1.000 |
| Iterated event curve | 51/53 | .962 ± .026 |
| Hazard event curve | 51/53 | .962 ± .026 |
| Longitudinal fold-average extra stress | 325/335 | .970 ± .009 |

Perfect observed coverage has zero estimated binomial MC error. Its uncertainty remains material. For example, the exact 95% lower endpoint is .965 for 104/104 and .925 for 47/47.

## Registered cells and replays

The registered checks covered 88,000 correlated-contrast seeds, 45,600 hazard seeds and the continuous-dose configurations of 82,400 MTP seeds.

| Correlated-contrast cell | Restored | Covered |
|---|---:|---:|
| `low_correlation` | 770 | 767 |
| `half_hidden` | 828 | 828 |
| `two_ways` | 290 | 279 |
| `subset_pair` | 26 | 21 |
| `empty_side` | 31 | 31 |
| **Total** | **1,945** | **1,926** |

Seven pre-existing separation refusals remain in `empty_side`.

**One registered interval cannot be carried forward unchanged.** In `policy_pair`, replicate 1955, seed 8404816690885, the factor was 1.234359. The remaining hidden variance was positive and unpaid. The existing interval covered, but the revision withholds it.

Reconstructing the affected gates from their published sufficient statistics gives a coverage lower bound of .94533, an unflagged lower bound of .94602 and a length upper bound of 1.00403. All three still pass.

The hazard sweep found one qualifying rule contrast at horizon three, replicate 772 of the 1,000-row ladder. Its ladder gates read the static and stochastic comparisons. The MTP configurations use continuous doses throughout.

Neither replay changes. Both retain their existing assignments, seeds, budgets and ledgers. A contrast gate passing on both sides needs no adjustment. A gate passing on only one side requires a draw-by-draw mixed reading. The second replay’s clustered and learned-rule cases receive no exception.

## Implementation inventory

The complete file-and-line inventory is in `plans/rows/X385/evidence/overlap/sites.md`. The principal sites are below.

| Area | Repository-relative locations |
|---|---|
| Point construction | `src/cleverly/estimators/tmle.py:12140,12324–12472,13184,13396–13503,13759` |
| Longitudinal construction | `src/cleverly/longitudinal/estimator.py:6429,6704,6886–7010,7074,7142,7225–7314,7637–7691,12145–12210` |
| Level scorer | `src/cleverly/longitudinal/sequential.py:5307–5358` |
| Policy records and variance | `src/cleverly/inference/_hidden.py:77,97,134,151,161,212,316,386` |
| Interval and status assembly | `src/cleverly/inference/influence.py:527–547,2786,2865–2933,3067–3190,3426,3754,4078,4870,5850,6043–6225` |
| Later contrasts and ratios | `src/cleverly/inference/results.py:1047–1105,1184–1335,1445,1515,1692,2176,2301–2356` |
| Bands and bootstrap | `src/cleverly/inference/multiplier.py:963,1503–1574,1869`, `inference/bootstrap.py:708`, `inference/results.py:2629,2829,2960` |
| Persistence and plots | `src/cleverly/estimators/serialize.py:118,195,251,289`, `plotting/_core.py:1804`, `plotting/_forest.py:60`, `plotting/_curves.py:145,160` |
| Regression tests | `tests/unit/test_fold_average_record.py:81,185,223,270`, `test_x334_design.py:153–158`, `test_constant_level.py:47–60`, `test_hidden_flag.py:59–116` |
| Documentation | `docs/user-guide/inference.md:62,274,317,585`, `user-guide/longitudinal-estimators.md:65`, `technical-reference/inference.md:150,434–504,2020,2026,2176`, `technical-reference/longitudinal-tmle.md:1631–1637,1852–1860`, `architecture-invariants.md:319–348` |
| Study readers | `tests/studies/correlated_contrast_interval.py:313–365`, `x334_fits.py:144,169,220,294,332`, `x334_parts.py:18,124,151`, `x334_gates.py:102,120,217,405,672`, `evidence/simultaneous.py:374,486` |
| Frozen replay driver | `plans/rows/X385/replay/inject.py:59–102`, `worker.py:120–237`, `bands.py:12–92`, `reduce_gates.py:31–277`, `extend.py:227,344`, `replay.py:184–270` |

## Open questions and limits

- Point-treatment fold-average calibration needs a separate investigation before public inference can be restored.
- `subset_pair` covered only 21 of 26 restored registered draws. That small conditional sample warrants disclosure.
- The future caution API is unavailable at this commit. The screens implement the relevant counts directly.
- The missing `details.parquet`, `replicates.parquet`, `property-replicates.parquet` and hazard pilot data prevented full artifact-level comparisons and independent execution of the registered replay tests. The `policy_pair` gate calculation is a reconstruction from the available tables.
- The two existing replays were left running under their original rules. Their final mixed-gate verdicts remain unverified here.
- The prototype establishes feasibility and exposes propagation failures. Production integration and its complete mutation suite remain for the reviewed build.

## Verification

- Four original regression cases passed without test edits.
- Hand variance calculations, cutoff checks, paired refits and persistence checks passed.
- Plans checker returned **zero errors and five pre-existing archive warnings**.
- All 78 changed or newly created files passed UTF-8, LF and size checks. The largest is 149,814 bytes.
- The library remains unchanged at `830b94d61c45`. No commit or push was made.
