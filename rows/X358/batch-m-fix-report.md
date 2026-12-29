# Batch M repairs on eafb35a9

## Open points

- No change to a reported estimate, uncertainty measure, support decision or parameter label was found. The forecasts and refusal timing below are intentional.
- **Left out by request**. Findings 1 (mixed cells with no positive weight), 2 (colliding final labels) and 9 (reattaching an unstable bootstrap to a result with intervals) remain separate work. Neither a colliding label nor a zero-mass cell is fixed or covered by a general correctness claim here.
- **8 declined**. Substituting a different fit's replay recipe can still mix its mapped doses with the original mechanism. The library records plan fingerprints on the configuration, but does not stamp an origin on each recipe. Recomputing `_plan_fingerprint` reads the full assignment, probabilities, targets and recoded categorical maps. This costs a pass over those arrays and cannot establish origin when the arrays agree. The configuration is written once, whereas subsequent draws can resolve plans again and the replay plans acquire fitted numerators. I could not establish a cheap check with the required guarantee for copies, loads, contrasts, bootstrap results and subsets. I left the reader unchanged.
- **Verification limits**. The missing study artifacts, static-tier failures and full mypy error are detailed below. No worktree was populated with missing data. All runs used the supplied Python 3.13 environment. No online check, full suite, study rerun, other interpreter or parallel memory measurement was attempted.

## X375, findings 3 and 4 fixed

Fit and preview now use the same ordered declaration pass. The existing repeat check stays first. For each regimen the pass checks target agreement, outcome access, one-fold eligibility, all sources in node order, then the tuner inputs, including training-row availability. Source errors use the same parameter suffix as fit. Ordinary assignments and known levels are checked without evaluating user rules. A fitted callback's returned policy and a rule's returned assignments still require the call. After the last regimen come the working-model and bootstrap refusals, then the scaled validation masses. The fit can then train tuners and learners. The repeated-draw and nominal counting paths reuse the validated declarations.

The finite categorical cap now fails in preview at the treatment node. The exact profiler comparisons are intact. The fold-average composition check and guarded frame access moved into preview, so they left the deferred set. The new successful finite fixtures open the profiler at quantile computation or linear quantile fitting. A scalar quantile uses a numeric cap and skips the piecewise-policy constructors. The population cases record the influence and bandwidth checks, with the linear solver, Jacobian and applicable atom check for a linear boundary. The fitted-policy and learner-backed cases keep their own sets.

### First refusal on both trees

The comparison used 180 rows from the same two-visit law (seed 11), categorical A1, continuous A2, positive weights and LTMLE. It compared exception class, first message line and refusal reason. The checked-in adversarial tests exercise both LTMLE and SDR, preview and fit, with and without a weightless split. The table covers 71 ordered designs at six settings each. The scratch inputs and outputs are in `tmp/pairsfinal.py`, `tmp/finalpairbase` and `tmp/finalpairtmle`.

The seven faults in set D are S (population quantile at A1), O (boundary reads Y), M (mixed targets), F (absent boundary feature), C (ordinary fixed continuous dose), A (ordinary unobserved arm 7) and T (arm 7 beside a population cap). S, O, M and C raise CapabilityError, F raises KeyError, and A and T raise DataError. V is a valid fold-average quantile, Z is a fold-average quantile at A1. The six settings are plain, bootstrap, MSM, both, one fold and repeated splits. "Four settings" means the first four.

| Pair in declaration order | Settings | Calls per tree | ecfaa552 | Repaired |
| --- | --- | ---: | --- | --- |
| Each distinct ordered pair in D | Four settings and one fold | 210 | First fault | Same |
| Each distinct ordered pair in D | Repeated | 42 | M if present, otherwise first fault | Same |
| V then each D | Four settings | 28 | Second fault | Same |
| Z then each D | Four settings | 28 | Invalid A1 source | Same |
| V or Z then each D | One fold or repeated | 28 | One-fold or repeats refusal | Same |
| V then V | All six | 6 | Plain reaches nuisance learner, bootstrap refuses bootstrap, MSM and both refuse MSM, one fold and repeats refuse their own settings | Same |
| Raising fitted callback then each D | Four settings | 28 | Callback raised | Second fault |
| Raising boundary learner then each D | Four settings | 28 | Learner raised | Second fault |
| Either raising function then each D | One fold or repeated | 28 | One-fold or repeats refusal | Same |

Of 426 comparisons, 370 matched. In the other 56 the base fit called the first regimen's user function or trained its boundary learner before reaching the later fault. The two traps raise distinguishable assertions. This also explains why invalid callback output, learner failures and post-fit refusals can no longer mask a later invalid declaration. This enumerates the stated combinations, not arbitrary user code or every possible data error.

### Finding 5 fixed

The mass check still uses the weights prepared for the fit. The error says the listed validation folds' weights sum to zero after scaling to the sample size. With 180 rows, three folds and the least positive binary64 value in fold 1, weights of 4 elsewhere give multiplier 0.375 and erase the fold. Weights of 1 elsewhere preserve it in all previews. Full fits also accept 1e-30. Using the least subnormal in an entire fit reached downstream numerical warnings in the original arithmetic, so the exact survival boundary is tested at preview. The split generator also reports two empty validation folds with three clusters. No rescaling, redrawing, threshold or division changed.

## X358, findings 6 and 7 fixed

The two working-model forecasts use the existing cluster counts when resampling clusters, including automatic selection. Explicit IID resampling stores no membership arrays. The parent keeps one int64 row index per original row and one owned array header and tuple slot per cluster. The 8 KiB fixed allowance includes the tuple header and collection overhead. The existing per-draw seed, container, pair, array and name allowance still scales with all draws, independent of jobs. The prepared panel and worker workspaces do not contain those member arrays. Temporary sampled row indices and occurrence codes are per active refit. The records do not retain one set of them per draw.

### Measured bytes

The warmed probe used the actual design and draw collector, fresh names, float pairs and dictionaries. It sampled tracemalloc at construction of the result while both dictionary lists and both output array sets were live. The input codes were allocated before tracing. Peak includes temporary work during construction. No learner was fitted for this measurement.

| Rows | Clusters | Refits | Terms | Members including tuple | Live | Peak | Allowance before margin |
| ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 100 | IID | 5 | 1 | 0 | 8,794 | 10,802 | 15,142 |
| 120 | IID | 300 | 2 | 0 | 393,188 | 395,308 | 534,992 |
| 120 | IID | 300 | 16 | 0 | 1,508,044 | 1,510,284 | 2,073,992 |
| 120 | IID | 300 | 2 long Unicode | 0 | 2,863,364 | 2,865,484 | 3,005,792 |
| 10,000 | IID | 500 | 2 | 0 | 662,144 | 665,960 | 886,192 |
| 10,000 | 10,000 | 500 | 2 | 1,280,040 | 1,942,288 | 2,906,116 | 2,166,192 |
| 100,000 | 10 | 500 | 2 | 801,240 | 1,463,472 | 4,376,435 | 1,687,392 |

Here each member costs 112 bytes for the array header and 8 for its tuple slot, plus 8 bytes per row and 40 for the tuple. The test measures these objects independently on the two very different layouts. The 300-draw check requires coverage within a factor of two of live allocations, allowing runtime layout and allocator variation. It also checks a small collection. This is an allowance for retained records. Temporary sorting and splitting, specifically the 100,000-row design peak, can exceed it. It gives no general bound on fit RSS.

### Ordinary budgets

With four predictors, three folds, one job, two terms, no band, one point or two longitudinal visits, I checked IID, ten rows per cluster and singleton clusters. The point keys used 104 bytes, the longitudinal keys 123. The table shows the largest increase over ecfaa552 among these cases, after margin. Both routes were below 16 MiB at 1,000 rows and 256 MiB at 100,000 rows. A budget between old and new forecasts can still change admission. This checks forecast arithmetic at those sizes, without running hundreds of large fits.

| Rows | Refits | Largest point increase | Largest longitudinal increase | Largest final forecast |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 500 | 1,377,259 | 1,390,084 | 4,469,000 |
| 1,000 | 2,000 | 4,957,459 | 5,008,759 | 8,087,675 |
| 100,000 | 500 | 18,484,460 | 18,497,284 | 234,090,365 |
| 100,000 | 2,000 | 22,064,660 | 22,115,959 | 237,709,040 |

For the same declarations the repair alone adds at most 183,860 and 17,291,060 bytes respectively for singleton clusters at either draw count, allowing for rounding of the 1.35 margin. The difference from base includes the earlier batch's per-replicate charge.

## X370, finding 10 fixed

A one-step dose now uses the missing dose-law reason. An exactly constant tilt bypasses the level matrix, matching the product calculation. A nearly constant tilt still needs a matrix for the product. The existing check for omitting its own nearly constant visit moment remains in place. The missing-matrix test preserves nonzero descriptive groups for a preceding map to zero. The held test substitutes a held second visit on a real mixed fit, traps entry to the cell reader, verifies the held reason and absence of cell checks, and keeps the preceding categorical product descriptive. This isolates the reader, without claiming an ordinary single-column held declaration generates such a mixed visit.

## X376, finding 11 fixed

The refusal table, collaborative reference and private docstring distinguish actual missing outcomes from merely supplying an indicator. Missing treatment under cross-fitting still fails first with implementation_gap. A missing recorded nonrespondent in the sample gives invalid_declaration when the observation model is needed. A complement-only failure retains ValueError. The admitted test adds the three base estimates, plug-in errors and both endpoints to its finiteness checks with room for solver drift. The existing longhand fixture assumes no targeted value reaches its bound. The 600-row example fails that premise, so I kept its original data and used the independent base run.

## X367 and X371, assertion review

- X367 and X370 now state the distinct-final-label and positive-cell-weight conditions where needed. The balance reference distinguishes the population map from classifier training assignments. The reflection fixture also checks the ratio against the fitted node. I left the zero-cell, collision and recipe-substitution cases out for the reasons above.
- X371 now perturbs each risk differently, computes lost time by directly summing the first three risks, and checks restricted means and signed differences against those sums before and after loading. A mixed-mark case isolates the affected arm. The two-name interval test recomputes at a different method and level together and compares the limits and support to an unmarked computation. The survival paragraph keeps the withholding explanation together. The attachment-over-existing-summaries assertion remains out with finding 9.
- X375 covers generated cluster folds and underflow. X358 retains worker-saturation and exact-budget tests and adds allocation measurements. No assertion, seed, threshold, support rule or study was removed or changed to admit a result.

## Negative controls and equality checks

I substituted the reviewed source or changed one computation during import in isolated test processes, then ran the real source again. No mutation was left on disk in the library.

| Control | What failed |
| --- | --- |
| Restore the reviewed X375 and X370 code | 19 cases, including both categorical previews, the two finite profiler sets, source and composition precedence, six scaling messages, both single-dose reasons and the missing identity matrix |
| Omit composition checks alone | Four working-model and bootstrap cases |
| Bypass the held branch | The cell trap fired |
| Omit cluster members or the fixed allowance | The storage check or all three small-collection cases, respectively |
| Quarter or quadruple the container and coefficient charges | Three undersizing failures and two oversizing failures. The long Unicode names dominate the third oversized case |
| Reverse the balance ratios, reverse risk columns, drop interval marks away from the fitted level | 40 reflection cases, four restricted cases and both attached methods |
| Require nonrespondents even without actual missingness | The all-observed indicator control refused. Altering only the inner branch did not reach that code because the outer dispatch also checks for missingness |

The restored checks passed. Documentation-only edits were checked against behavior, without assertions on the wording of pages. The one-step, identity, source and subnormal cases were run against the reviewed revision to isolate each repair. The baseline for all result comparisons was the separate unchanged ecfaa552 tree, with its source and root first on the import path and the imported file checked.

| Matched comparison | Records or runs |
| --- | --- |
| Fitted policy, including the reflection and shift controls | 46 estimate records before the old reader refused |
| Cumulative visit cases | 32 estimate records |
| Fold controls including the surviving small weight and the population case | 11 plus 4 records |
| Per-arm admitted design | 6 recorded entries from the wrapped fit, covering three estimands |
| Interval and restricted comparisons | 12 and 168 entries including original estimates and recomputed limits, errors and draws |
| Working models | Four coefficient records each at 2,500 short-name draws and 500 long-name draws, including plug-in and bootstrap results and every draw |

The comparisons used binary64 bytes for the estimates, plug-in errors and endpoints. The interval runs also compared the one-sided limits. Earlier readers that lose marks fail the new assertions after the numbers are captured. The additional ordinary controls compared ratios, balance columns and calibration members on 20 fits, plus survival failure counts 1, 2 and 100 out of 100. These comparisons also matched. These comparisons do not establish that stale attachments are cleared.

## Integration checks

Counts are per run. Groups overlap, so adding them would overstate coverage. Each used at most the requested concurrency, with scratch files and test directories under `tmp`.

| Run | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Assessment, tuning and reviewed lists | 3,225 | 9 | 0 |
| Final affected tuning and planning modules | 2,260 | 0 | 0 |
| Fitted-policy and parity modules after adding the successful finite fixtures | 171 | 1 corrected | 0 |
| Corrected exact-set checks and allocation controls | 11 | 0 | 0 |
| C-TMLE, capabilities and refusal paths | 4,670 | 0 | 0 |
| Interval, survival and related modules | 3,573 | 1 | 0 |
| Memory guard and related modules | 1,098 | 0 | 0 |
| Other memory modules | 366 | 0 | 2 |
| Additional unit and end-to-end callers | 1,378 | 0 | 0 |
| Static tier, each tree | 11,868 | 15 | 1 |

The batch and additional lists cover 102 distinct modules, plus five other memory modules and the caller selection. The latter follows source references and local helpers. The restored mutation selections passed 47 and 26 cases. The exact-set failure was an overstatement of the scalar quantile path. The corrected comparison passed without relaxing any set assertion. The C-TMLE indicator addition was checked separately, including the bit comparison on both trees. The first attempt to reuse the longhand control failed its bound premise. The unchanged fitted numbers supplied the replacement reference.

- The same nine assessment nodes failed on base with the same missing paths. Eight require `learner_assessment_dose/property-replicates.parquet` or its supplement's `readings.parquet`, and one requires `inverse_weight_calibration_longitudinal/property-replicates.parquet`. The interval failure in `test_ltmle_bootstrap.py` also reproduced on base, missing `ltmle/replicates.parquet`. All paths are under `tests/canonical`.
- Static failed on the identical 13 CI scope nodes and two red-cell ledger nodes on both trees. The skips were the existing lean checkout and platform limitations (sysconf and malloc_trim). No test was disabled.
- Ruff check and format check passed (3,981 files). The configured full mypy checks stopped identically at the existing internal error in `validation/_density_checks.py:1096`. Mypy passed for all 14 batch source modules. I read the prose reports for the 11 changed pages. No Sphinx build or external inventory lookup was run.
- The patches in `tmp/fix-rows` replayed from eafb35a9 in order X367, X370, X375, X376, X371, X358 with hunk context checked. The result matched the final contents of all 30 changed library paths. The review, build report, plan and base worktree were left unchanged. No commit or push.
