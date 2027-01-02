# X440 · Overlap after an odds tilt

## Open questions

None for this repair. The existing contrast bound depends on how a regimen
was declared. Whether that bound should use tilted probabilities is a
separate inference question. This patch preserves the BASE answer. To
reproduce the distinction run the first case of evidence/build/mutate.py.

## Departure from the plan

The attachment alone fixed the report but changed inference. In the
two-plan witness the contrast SE fell from 0.342048 to 0.012900 because
the hidden-variance bound disappeared. The cluster note also changed.
The fitting code uses policy densities to decide both questions.
I added an inference boundary and a fourth mutation to protect the
explicit requirement that intervals, labels and warnings stay unchanged.
No gate, threshold, floor, study law, existing seed or existing assertion
changed. No caution or reason code was added under cautions §§4–5.

## Code and anchors

BASE 07e3ea451 and plans 95b8fed01. No intervening merges or count drift.
X439 changed the dispatch and diagnostic assembly. X137, X166 and X345
touched the g-formula driver and related records. See anchors.sh and
anchors.txt under evidence/build, where all evidence names below live.

- src/cleverly/longitudinal/estimator.py:5328 calls ipsi.tilted_plans once
  for the draw. ipsi.py:161 skips plans without a tilt. regimen.py:813
  attaches the observed-history law by visit. gformula.py:2140 continues
  to draw on simulated histories using the original odds factors.
- gformula.py:2646–2687 already retains the masks, clears node factors
  on the diagnostic copy and stores policy, cumulative_numerator,
  cumulative_unbounded, bounded products and step weights. The numerator
  multiplies observed q. sequential.py:553 includes natural g and any
  censoring probability. Leaving the factors in place would skip g.
- estimator.py:12688–12697 keeps the resolved policy classification for
  inference. The copy feeds _follow_arms:6305 and _regimen_record:6613,
  preserving cluster counts and the policy record for contrasts.
  The original fits retain every diagnostic density. _estimand_kinds.py:490
  resolves an Incremental declaration before the policy follow-share logic.
- validation/longitudinal.py:957–1046 reads policy for assignment, step
  weights for maximum and effective size, and raw versus bounded products
  for clipping. run_all and assess reach the same stage report.
  The summary reads estimates and inference notes. The saved fit retains
  the diagnostic arrays. Planning counts refits. Subset refutation and
  bootstrap refit the estimator. Neither divides the estimate by this product.
- Other readers include longitudinal/weights.py:195,366, validation/
  _learner_longitudinal.py:569,594 and plotting/_overlap_time.py:276.
  sequential.py:5474–5480 reads the previous numerator in a boundary-cell
  calculation. G-formula has no targeting pass. estimator.py:12640 skips
  unseen-history assembly and truncation status is off for this estimator.

## Reader matrix

readers.py, base.txt and build.txt use the same discrete panel. Each
entry describes BASE. Every bare failure became a working report.
“Stage” covers support(), run_all() and assess(). “Restored” means
support after saving and loading or after a full refit. “Other” covers
summary, planned_refits and a three-replicate subset refuter.

| Plan or outcome | Stage | Restored | Other |
| --- | --- | --- | --- |
| Tilt only, fitted or declared | bare IndexError | bare IndexError | runs |
| Tilt after or before a fixed arm | bare IndexError | bare IndexError | runs |
| Tilt beside policy in one plan | runs | runs | runs |
| Policy alone or fixed arms | runs | runs | runs |
| Missing Y without censoring | clear DataError at fit | unavailable | unavailable |
| Final censoring | bare IndexError | bare IndexError | runs |
| Only one of two plans tilts | bare IndexError | bare IndexError | runs |
| Discrete survival, two horizons | bare IndexError | bare IndexError | runs |

The bootstrap fits with declared and fitted tilts completed on BASE,
then had the same stage failure. options.py and options.txt cover 24
successful option fits with cluster IDs, weights, final censoring, bootstrap,
both weighted mechanism declarations, survival and different visit orders.
All 24 ran the readers, subset and restored reports. A weighted declaration
needs mechanism_law. Strata is not a fit keyword. Repeats above one
refuse an in-sample fit. No retarget method applies. Truncation replay
refuses every fit explicitly at estimator.py:17681.

LTMLE and sequential g-computation and IPW run declared tilts and refuse
estimated ones (estimator.py:9614,15873). SDR refuses both at :15214.
IPSI runs both and attaches its own law (ipsi.py:386,590). Continuous time
refuses a tilt at survival/longitudinal.py:587. No sibling gap found.

## Tests and mutations

- tests/unit/test_gformula_policy_tilt.py:119 extends the existing panel
  without altering its tests. Natural odds are 1 to 2 at A and 1 to 2
  or 2 to 1 at B given L. Doubling then halving gives q of 1/2 and
  1/5 or 1/2. For A=1, L=0, B=0 the numerator is 0.4 and denominator
  2/9, so the weight is 1.8. Each prefix uses the observed arm.
  Assignment means are 0.5 and 0.325, maxima 1.5 and 2.25, effective
  sizes 640 and 578.531073. The report agrees with direct sums and
  LTMLE given the natural probabilities.
- red.txt shows the BASE IndexError. mutate.py and mutations.txt show
  one failure per mutation. Omitting attachment raises IndexError.
  Dividing by q mismatches 1,440 entries. Moving the law to the wrong
  visit mismatches 580. At :166 the contrast test fails when observed
  densities leak into inference. Each mutation was reverted.
- green.txt records six passes, including both orders of the two existing
  mixed-policy checks. Their two simulation warnings remain.

## Bit comparison and registration

With PYTHONHASHSEED=0 run readers.py once per source tree, then compare.py.
compare.txt shows exact equality across 15 g-formula and five sibling fits
for serialized public estimate fields including statuses, support and
bootstrap, scaled levels and curves, warning categories and messages,
exported frames and summary text. Full regimen fits match for static,
policy, mixed and the unchanged plan beside a tilt. Private records
reference the changed diagnostic steps and were excluded from the public
field comparison. No equality claim for the entire saved tilted object.

registered.sh reads source only. G1 and G5 include odds x2 in the
parametric g-formula study. The recorded cells consume estimates and
inference. None reads this diagnostic product. No registered result is
expected to move. No study, screen or registered draw ran.

## Neighboring rows

branches.sh and overlap.py compare the four branch tips in revisions.txt
with their own merge bases. All four differ in _estimates. X414 also
differs in _fit_draw, the only shared function edited here, and
_parameter_status. X436 and X442 differ in _admits_small. Those branch
diffs include merged work. The X442 scope itself concerns point-treatment
reductions. X436 also touches _longitudinal_stagewise. Keep its row masks
when merging. None changes _run_gformula in this comparison.

## Documentation and checks

- docs/technical-reference/parametric-gformula.md:99 and
  docs/user-guide/longitudinal-estimators.md:625 distinguish observed
  assignment from simulated outcomes. No new module, docs map entry or
  tier change. The extended every-tier module took under two seconds
  against the 1,500 second group budget.
- python -m tests.docs_impact --base 07e3ea451 --worktree --body-file
  handoff.md ended PASS. Three unchanged pages have scoped waivers.
  python -m tests.prose --path on both pages flagged 8 and 21 long
  sentences, none in the additions. The release bullet awaits a merged
  link in handoff.md. No released version was edited.
- ruff check and ruff format --check with tests/canonical excluded
  ended All checks passed and 3,485 files already formatted.
  mypy found no issues in 418 source files.
- CLEVERLY_TEST_TIER=static pytest -q -n 0 --dist loadgroup tests/unit
  --tb=short ended 12,460 passed, 1 skipped, 2 failed. Both ledger
  failures require continuous_time_longitudinal/longitudinal-rows.csv.gz,
  absent on both checkouts. No other failure needed a BASE rerun.
- select.py found 447 files. selection.txt names each candidate and the
  17 selected. pytest -q -n 0 --tb=short --durations=10 on that list
  reached 265 passed, 14 warnings before the CPU budget cut. It covered
  baseline memory, categorical IPSI, both g-formula modules selected
  before the at-risk tests, and known-mechanism weights. The at-risk
  suite and subsequent files were not completed in that run.
- The focused longitudinal memory and reviewed-site run reached 14
  passes in the memory guard before the same cut. priority.txt records
  the partial result. No existing test was weakened.
- pytest -q -n 0 on test_longitudinal_mixed_node_sites.py and
  test_parametric_gformula.py with -k 'mixed_node_sites or tilt or incremental'
  ended 7 passed, 114 deselected. See tilt.txt.
- No full suite, external inventory build, complete memory grid or study
  rerun. The matrix exercises one subset refuter and representative
  combinations. The continuous-time boundary was checked in source.

## After the review

The review found that the contrast of two plans compared the observed arm where a plan draws by a tilt. That
inflated the variance of `other vs q`, and two different tilts could read as the same plan. Repaired on
the build branch, which also holds main 283c6af0.

- The densities of a tilted visit now go into the variance record (`record_fits` in `longitudinal/estimator.py`). Cluster
  counts, degrees of freedom, status and support keep main's view of the plan: 24 clusters with eight on the fixed arm
  count 8 with 6 degrees of freedom, for the level and for both contrasts
  (`test_fixed_arm_before_tilt_counts_its_clusters`, which fails on the first version of this repair).
- On the review's law the standard errors fall from 0.342 and 0.553 to 0.0129 and 0.0278. Points and curves do not move.
  22 fits with 39 estimates agree with main and with the earlier head on every route this row calls unchanged.
- **Coverage.** A first run covered 371 of 400. The larger run had its rule fixed beforehand: 3,000 samples each at 720 and
  2,880 rows, seed 681925147, independent rows. It passed.

| n | contrast | coverage % [exact 99%] | below / above truth | mean SE / SD |
| ---: | --- | --- | ---: | ---: |
| 720 | other − q | 95.20 [94.10, 96.15] | 64 / 80 | 0.983 ± 0.013 |
| 720 | always − q | 94.90 [93.78, 95.88] | 85 / 68 | 0.975 ± 0.013 |
| 720 | other − always, no tilt | 95.30 [94.21, 96.24] | 76 / 65 | 0.987 ± 0.013 |
| 2,880 | other − q | 94.83 [93.70, 95.82] | 63 / 92 | 1.011 ± 0.013 |
| 2,880 | always − q | 94.63 [93.48, 95.64] | 89 / 72 | 0.984 ± 0.013 |
| 2,880 | other − always, no tilt | 95.00 [93.88, 95.97] | 74 / 76 | 0.988 ± 0.013 |

- The term for the fitted treatment probabilities is in the curve at both visits. Its derivative was checked against
  central differences over all 16 histories of one sample: the largest discrepancy is 6.4e-12.
- Tests after the join: 3,256 passed in 41 files that name the estimator, the hidden variance or the cluster count. Three
  memory-guard cases stopped for lack of free memory and pass when run alone. Static tier: 12,464 passed, with the 15 failures
  this checkout shows on main too.
- Plans that mix a fixed visit with a tilt in `LTMLE` and `IPSI`, or with a known policy, count all clusters. That is row X444.
