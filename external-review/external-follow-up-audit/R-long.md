# External follow-up audit findings

- Auditor: Codex, R historical recovery
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in this packet
- Machine: source review only. Await the GCP environment record.
- Time spent: preparation checkpoint, R

## Summary

The [earlier ledger](R.md) has 34 blockers and majors across X163–X172.
[This assignment](briefs/R-long.md) addresses 12 with fixed inputs. Eighteen
belong to [scale](R-scale.md), two need studies and two have both original and
variant results. All expectations below await returned evidence. I found no
standalone scripts for X163-F7 and X163-F8 in the row archive. The reconstructions
use the reported calls and saved fixtures. Do not infer that the original random
frames have been recovered for those two.

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X163-F1 | Awaiting categories and views. Expect p05 and the inline string fits to run. r12 integer categories should agree with explicit indicators, with a different estimate for raw codes. | Check string and Arrow inputs, move a category to L2, then separately recode panel age or engagement. Check discrete survival strings and the named high-cardinality and continuous-time refusals. | — |
| X163-F4 | Awaiting separate and hazard. A1 determined by W1 should warn with one and two folds, even though all followers took likely arms. Compare r07 point and one-node calls. | Change to three folds, restore original A1 as a control, then inspect both survival fits. Read the at-risk share separately from follower truncation. | — |
| X163-F6 | Awaiting separate. Three folds with separated A1 should yield a readable assessment despite multiple inverse-weight findings. | Change repeats from one to two. Rebuilding one note per breach must duplicate the code on a multi-breach fit. Without two breaches the collision check is inconclusive. | — |
| X163-F7 | Awaiting classes. Two nodes with a classifier and no pseudo learner should name pseudo_learner before fitting. | Compare logistic and forest on LTMLE, SDR and sequential g-computation. Declare linear pseudo regression on each as the positive control. | — |
| X163-F8 | Awaiting classes. Count outcome 0–3 with q_bounds=(0,3) should refuse both logistic and genuine 50-iteration CatBoost classifiers before fitting. | Change estimator to SDR, sequential g-computation or parametric g-formula. Check linear regression on counts and CatBoost on binary Y. | — |
| X164-F1 | Awaiting trim. SDR and LTMLE should bypass the fast path at trim 0.9. Compare all B=60 SDR draws, SEs and reported percentiles to materialized refits. | Change trim to 0.8. Substituting the untrimmed replicate should produce a gap above 1e-6. Compare default and Markov order 1 where eligible. | — |
| X164-F3 | Awaiting identity and bca. Compare LTMLE identity resamples and both B=60 BCa tables with step_bound=1e-4. | Disable step search. Substituting unbounded identity estimates should change at least one value by more than 0.01. | — |
| X165-F2 | Awaiting blip. Original 10 clusters should give finite SEs and no band. The existing 30 and 60 cluster witnesses passed. | Compare 39 with 40 clusters at n=1,200 and turn bands off at 40. Only default 40 should retain a band among the new comparisons. | — |
| X168-F4 | Awaiting hazard. Expect warning and nonzero first-node at-risk shares on A=W1 under one-step hazard targeting. Check iterated and point comparators. | Enable cross-fitting, then separately restore the unmodified treatment as a quiet control. | — |
| X172-F1 | Awaiting control. Both planning and execution should refuse a continuous control with logistic classifier before placebo refits. | Change to histogram boosting or CatBoost. An explicit linear control learner should register real fits and produce both tests. | — |
| X172-F2 | Awaiting placebo. Check every default treatment permutation against an independent copy of the same RNG state. | Sample 40% instead of 60% of controls. The old within-Y permutation must preserve both stratum counts and disagree with the pooled permutation. | — |
| X172-F11 | Awaiting keys. Same repr, different middle values should give different pandas series, array and frame keys. | Check polars copies and edits, then name-only and index-only pandas changes. A repr comparison should miss the planted value edit. | — |

For X164 compare draws and SEs at absolute tolerance 1e-10, as in the pinned
`tests/unit/test_bootstrap_fast_path.py`. Inspect failures, labels and interval
columns even when those gaps vanish. The archive calls normal dispatch “fast”
even if it falls back to a refit. A missing control signal or mismatched output
leaves that comparison open. The r06 original truth predates the treatment
overwrite and cannot measure bias here. The X172 placebo t and mean are descriptive.
The criterion is equality to each seeded permutation. No error-rate claim follows.

## Coverage

[Dispatcher](probes/R/long.sh) and [driver with all Git blob IDs](probes/R/long.py).
The driver verifies the raw source before selecting lines. Historical paths below are
relative to the plans root except where marked library. Sources retained under
`external-review/library-audit-2026-12-06/` were inspected at
`a44934f4ca39c1222979222ba8eb1547c6935a43` and read at the assigned plans SHA.

| source | selected material |
| --- | --- |
| X163, `cf4ad48e9469d3e993e39036222e8761661f31dc`, rows/X163/probes | p05_edges 1–27 and 40–41, p02_panel 1–29, r12_categorical_ints, r06_separation 1–20, r07_point_separation. Retained findings/X163-F1.md 28–36 supplies the inline fit. F7 uses p05's seed 3 panel with one fold. |
| Library pin, tests/unit/test_longitudinal_classifier_outcome.py | Imports, roles and count sampler plus fit helper at 9–15, 18, 21–33 and 54–74. These lines also occur in the original fix a681ea4d. No test invocation. F8 uses n=600, frame seed 2, count seed 0, one fold. F7 and F8 prose blobs verified. |
| X164, `778d1171348a096761655f646b39b4fef8f806c3`, rows/X164/probes | p01_fast_bootstrap, q01_fast_path_options through its fit helper, q02_step_bound_identity, q04_step_bound_bca. Omit checkout path injection, direct tests imports and runpy. Supply the same helpers in memory. |
| Library pin, tests | discrete_law_longitudinal_horizon and longitudinal_horizon_plans are byte-identical to the 7f92b9e2 helpers. K=3, M=2, n=1,200, frame seed 11, fit seed 7, p01 index seed 3. |
| Retained evidence/X165/probes | p04_blip_basics 1–14, 45–50 and 70. Existing [test records](runs/R/) cover the 30 and 60 cluster calls on the same law. |
| Retained evidence/X168/probes | p03_sep fits 1–19 with diagnostic table for each. p10_views 1–13, 37–43 and p18_backends 1–19, 28–30, 32–33 preserve the original frames and RNG sequence. |
| X168, `0ed75c51d1d27b74b0b06a0543b97e23aa337f09`, rows/X168/probes | p04_point_sep recovered before closure. |
| X170, `3b49d2bad7b3adad1c8da6cda6f9cab484b20eb9`, rows/X170/probes | law 1–40 and p02_edges 7–16, 18–42 and 55. Omit output paths and truth simulation. |
| X172, `366f4a39b79badc6b0116e4f7b9329a54612e68a`, rows/X172 | repros/f1_nco_classifier lines 1–15 with its request unpacked for both entry points. Full repros/f2_case_control_placebo and probes/p15_checkpoint_series_key. |

Additional randomness introduced for variants uses seed 0. Set random_state=0
on the inline two-fold fit, p03 survival and the f1 refute request where the
historical scripts left it unset. Classifier counts cover only the local learner
classes patched inside each isolated process. No inference from a zero count
without the corresponding positive fit.

### Omissions and study needs

* [R-continuation](R-continuation.md) covers X165-F1 and a sparse-cell
  variant of X165-F10 as R-101. [G](G.md) covers X172-F10 as G-002.
* [R-scale](R-scale.md) owns X163-F9/F10, X164-F6, X165-F11,
  X166-F1/F8/F9, X167-F1, X168-F5/F6/F7, X169-F1/F2, X170-F3/F4 and
  X171-F5/F6/F8. No remaining fixed-input cases in X166, X167 or X169–X171.
* [X164-F5](../library-audit-2026-12-06/findings/X164-F5.md) needs a
  reviewed simulation design for horizon-five coverage and SE ratios, including
  dense and rare-follower controls, default versus fixed versus effectively
  nonbinding cumulative bounds, and in-sample versus cross-fitted arms.
  The existing 400-draw cross-fit diagnosis falls below the audit coverage minimum.
* [X165-F10](../library-audit-2026-12-06/findings/X165-F10.md) needs separate
  review of the c=6.4 weak-feature law. Record refusals and the denominator that
  still reports intervals. The original 200 attempts yielded only 47 fits. A new
  design must establish that enough eligible intervals can be measured under
  the current five-row floor, or report the lack of estimable coverage. The
  fixed sparse case does not answer that question.

Neither study is authorized by this brief. No registered study reruns.
