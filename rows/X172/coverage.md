# X172 coverage

Verdict for every checklist item (plan sections 2 and 3, T10) over the X172 surface, at
cleverly-tmle `7fec4e78`. Probes are in `probes/`, repros in `repros/`, findings in the plan's
`findings/` folder. "Repo witness" names an existing cleverly-tmle test the probe relied on
instead of re-deriving.

## C1 Promise inventory

| item | verdict |
| --- | --- |
| Promises listed with a check each | pass: [promises.md](promises.md), P1 to P36 |
| Tutorials | not applicable: the roster assigns no tutorial to X172; tutorial refutation cells belong to their rows |
| UG example output reproduces (P2) | pass (p01: every printed number matches) |

## C2 Correctness

| item | verdict |
| --- | --- |
| Placebo t, p (P5), subset rho and reference (P6), noise shift (P7), recomputed by hand, in-sample and cross-fitted | pass, exact to 1e-12 (p02) |
| Clustered subset counts clusters (P6, P19) | pass, exact (p08) |
| Noise refit reuses the fit's seed and folds: noise-blind learners give a shift of exactly 0 (nonzero witness for the paired baseline) | pass (p02) |
| `seed_spread` baseline: 0 on an in-sample fit, positive on a cross-fitted one | pass (p02) |
| Zero-noise measurement error equals `bootstrap_stability` draw for draw | pass, exact (p05) |
| Seed resolution and determinism; facade equals function (P3) | pass (p01) |
| Invariances: bool, string labels, non-default index, float32, dotted names, polars input give identical refits | pass, exact (p11) |
| Placebo draws: permutation within phase two (two-phase), NaN pattern kept (missing treatment), known mechanism kept at the arm shares (P12, P13) | pass, exact (p10, p12) |
| Placebo draw on case-control design I | **X172-F2** (major): within-outcome permutation keeps the A-Y link |
| Ratio estimands on the log scale, geometric mean (P5) | pass by reading `refute.py` (`on_scale`, `mean_kind`) and p06 (rr, or run); repo witness `TestReportedScaleNoEffectNull` |
| MSM placebo cases, CTMLE ordering, DRTMLE companion (P15, P16) | pass via repo witnesses `TestMSMPlacebo`, `TestAnAddedCovariateGoesAfterTheDeclaredOrdering`, `TestARefitDropsACompanionThatLacksACovariate`, `test_drtmle_companion.py`; p06 ran CTMLE and DR-TMLE |
| Monte Carlo smoke, 200 replicates at n = 2,000 on the T1-like configuration (p09, `probes/results/p09_smoke.txt`): placebo size 0.035 [0.014, 0.071], NCO size 0.040, subset p < 0.05 in 0.045, fit coverage 0.950 | pass: no alarm |
| Power with deliberate-mutation controls: stale-row placebo (30% of rows keep their treatment) and a control confounded by an unmeasured cause of A | pass: 200/200 and 200/200 detected (p09) |
| `random_common_cause` power | not applicable: docs promise no power (descriptive, L0); shift reported, max 0.022 SE in the smoke |
| Subset ladder formula of `learners(checks=("subsample",))` (P21) | pass, exact for n from 500 to 100,000 (p11) |
| Checkpoint resume equals uninterrupted, bit for bit, after a stop at draw 55 of 80 (P30) | pass (p05) |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| n = 25 and 30, 1% and 2% treated, extreme weights | pass (runs); warning spam **X172-F9** (minor) |
| Clustered, weighted, missing outcome, missing treatment, strata, CDE, multi-arm, randomized, two-phase, case-control | pass except case-control placebo (**X172-F2**) (p06, p08, p10, p12) |
| Negative control with NaN, inf, wrong length, constant, a pandas Series | wrong length and Series pass; inf/NaN message and constant control **X172-F6** (minor) |
| Continuous control on a fit with a classifier outcome learner | **X172-F1** (major) |
| Polars and non-default-index inputs | pass (p11) |
| Treatment, outcome, weight and covariate edge cases of the fit itself | not applicable here: owned by X147 (data ingestion) and X150 (point TMLE); refute only replays them |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| Argument errors (`ValueError`, `TypeError`) precede refusals precede refits; `planned_refits` raises the same (P29, P33) | pass on 45 requests (p04), except: duplicate names **X172-F4**, bare-string `tests` **X172-F5**, invalid `random_state` **X172-F7** |
| Family refusals: continuous survival (NCO, ladder, bootstrap), mediation, dose response through the facade (P34) | pass (p08) |
| Same family refusals through `cleverly.validation.refute` | **X172-F3** (minor) |
| Level estimands refuse placebo before any refit (P15) | pass (p06: `ey[0]`, `ey_obs`) |
| Pre-treatment control refusals (equal column, affine copy, floor) (P23) | pass (p04) |
| Measurement-error budget refusal below the rule's floor | pass as coded; the docs do not say it gates the test (**X172-F8**) |
| Checkpoint mismatch refusals name the part (seed, draws, declaration, estimator) | pass (p05) |
| Warnings fire once and only when their condition holds | **X172-F9** (minor); no warning on the default path of a well-posed fit (p01) |
| X145 composition fuzzer output for this surface | waiting on X145 |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| Placebo and NCO read L2 with a verdict on the registered point configurations (TMLE GLM, binary and Gaussian, 5 folds, n >= 2,000) and L0 off them (10 folds, rr, n = 1,500) with the nearest row's differing axis named (P8, P9) | pass (p07) |
| NCO scope reads the control's family and event count, not the outcome's | pass (p07, `refute.py:6972-6986`) |
| Subset reading-only on point and longitudinal fits; noise always L0 | pass (p06, p07, p09) |
| Longitudinal placebo reads L0 on a binary end-of-study fit (study covered survival outcomes) | pass (p07) |
| Every rung in the point and longitudinal compositions of p06 (22 point fits, 4 longitudinal) is L0 or a registered L2 | pass |
| X145 automated cross-check | waiting on X145 |

## C6 Scale

| item | verdict |
| --- | --- |
| Per-refit cost against the fit's cost, peak memory and X copies per draw (placebo, noise hstack, subset copy), `planned_refits` against counted fits at R0/R1, `sample_limit` duplicate check (X143 C6, C7) | pass at R0 and on the n ladder: per-refit cost 0.34x to 0.97x the fit, counts equal the plan, at most 3.24 designs above data, n slope 1.00 at the largest rung; R1 CatBoost: about 0.85x a fit per refit, 1.76 GB peak, counts equal the plan, default class slow ([evidence](../X143/audit-evidence-X172.md)) |
| `planned_refits` against counted learner fits at small n, every X172 test, in-sample and cross-fitted, plus a sampled call (P29) | pass: counts equal or within [min_fits, learner_fits] (p03) |
| Default usability class (R1, 60 refits) | slow: 2.8 h cold at R1, 1.5 h with `sample_limit=20000`; not a finding, since `planned_refits` states the cost first and `sample_limit` is the cheaper option ([evidence](../X143/audit-evidence-X172.md)) |

## C7 API consistency

| item | verdict |
| --- | --- |
| No frame mutation, no global RNG change (P10) | pass (p01) |
| `summary`, `to_frame`, `draws_frame` consistent (P11) | pass, except the measurement-error probability **X172-F8** |
| Facade and function agree | pass on supported families (p01); **X172-F3** on unavailable ones |
| `bool(report)` raises on a descriptive report (P4) | pass (p01) |
| Argument names match siblings (`random_state`, `n_replicates`, `checkpoint`, `progress`) | pass by reading signatures of `refute`, `planned_refits` and `learners` |

## Findings review 1 remediation (2026-12-06)

Review 1 (fresh reviewer, review model) confirmed F1 to F9 at their severities, found no
duplicate root cause in any row's findings, corrected F2 (a unit test pins the defect; design II
note) and listed coverage gaps. Verdicts for the gaps:

| gap | verdict |
| --- | --- |
| Placebo power against an estimator leak (T10) | pass: an outcome learner that swaps in the original treatment gives placebo mean +1.073, t +100.8; the honest learner +0.008, t +0.59 (p13) |
| `progress` exception stops the call (P31) | pass (p13) |
| `n_jobs=1` against `n_jobs=4` | pass, identical refits (p13) |
| Arm relabel: reference 1 against reference 0 negates every placebo and subset refit | pass, exact (p13) |
| `placebo_mode="draw"` on a 1% third arm keeps every arm (P12) | pass, 20 refits ran (p13) |
| `_subset_draw` design-I reference | pass as documented: the user guide states the single share's reference does not account for a sampling design |
| Sampled refute equals `refute()` of the sampled fit (P32) | repo witness `test_refute_sampled.py::test_w1_a_sampled_point_call_is_the_refutation_of_the_sampled_frame` and the panel variant; p08 checks the no-op and the sample record |
| `bootstrap_stability` keeps folds and seeds (P26); strata held under measurement error (P27) | repo witnesses `test_refute_checkpoint.py`, `test_capability_row_predicates.py`, `test_measurement_error_panels.py`; p05 zero-noise equality |
| Replicate-weight refusals (P20) | repo witness `test_refusal_codes.py`; not reprobed |
| `unavailable` on blip, ATMLE, continuous longitudinal, EP curves (P34) | repo witness `test_assessment_coverage_table.py` rebuilds the table from the declarations; the function path's gap on these families is part of F3 |
| `noise_nodes` per node (P17) | pass: `noise_nodes=True` changes the longitudinal refits (p12) |
| Level smoke on the other registered configurations (binary TMLE, CTMLE, DR-TMLE, longitudinal) | not re-smoked: the registered study cells measured them (refuter-calibration-point and -longitudinal); one T1-like smoke reproduced its size; no alarm motivates more |
| Row-order and column-order invariance | not applicable as exact checks: placebo, subset and noise draws are positional by design, so reordering rows changes the draws; column-name and dtype invariance pass (p11) |
| Warning filters, thread pools, `save`/`load` of a report | `RefutationResult` has no `save`; warning filters and thread limits are owned by X146/X148 shared checks; the default refute path changes neither the NumPy RNG nor the frame (p01) |
| Warning counts on the reference workload; C6; fuzzer; support cross-check | waiting on X145 |
