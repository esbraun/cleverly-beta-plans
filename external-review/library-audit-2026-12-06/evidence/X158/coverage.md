# X158 coverage (plan sections 2 and 3)

Pinned cleverly-tmle `main` 4e57880a; lines marked (5535a74b) were rechecked at the close on
`main` 5535a74b, after the F1-F6 fixes merged. Verdicts: **pass**, a finding id, **n/a** with the reason,
or **pending** with what it waits on. Probes are in `probes/` (run from that folder with the
cleverly venv); each prints its own evidence. Exact checks hold to numerical tolerance;
asymptotic ones use the plan's smoke alarm rule. Promise ids (D1-D21, M1-M9) are in
[promises.md](promises.md).

## C1 Promise inventory

| item | verdict |
| --- | --- |
| inventory of the surface's promises | pass: [promises.md](promises.md) (30 promises, each with its check) |
| support rows and implementation-matrix lines read | pass: T15-T18, the `DOSE_RESPONSE_MEASURED` labels (`_support_rows.py`, dose labels outside the support rows by design); finding X158-F1 |
| tutorials `dose-response.ipynb`, `msm-projections.ipynb` | pass: `pytest tests/unit/test_documentation_runtime.py -k "dose_response or msm_projections" -m "slow or not slow"`, 20 passed (execution artifacts consistent, the msm-projections refit at documented size and its semantic check) |

## C2 Correctness against the promise

| item | verdict |
| --- | --- |
| known truth, dose curve (D2, D3) | pass at interior pairs: p05 smoke, oracle `Q`, truths by independent quadrature of `DoseResponse.weight`. Alarm A1 at the tail pairs (below) |
| known truth, continuous-dose MSM (M1, M3, M4) | **X158-F2** (major), fixed (#1122, #1151): the estimand is now the integral (Gauss-Legendre with a doubling check). (5535a74b) `tests/unit/test_continuous_msm_integral.py` `test_identity_linear_recovers_the_integral_truth_exactly`, the Gateaux oracle and the #1122/#1151 calibration cells |
| known truth, finite-arm MSM (M1, M2) | pass: p12, a saturated design equals `CounterfactualMean` per arm to 1e-6 (exact); identity, logit and log links fit |
| exact identities with oracle nuisances | pass (dose curve): p05 oracle `Q` solves the score; unit tests cited in TR-D (exact law) rerun green. Continuous MSM (5535a74b): `test_identity_linear_recovers_the_integral_truth_exactly` |
| TMLE against one-step ladder | n/a for the harness ladder: X145's harness has no dose route. Weaker substitute (5535a74b): `test_the_linear_fluctuation_is_the_hajek_one_step`, `test_the_fluctuation_solves_the_efficient_score`, and A1 plus the X158-F6 acceptance study, which ran the paired one-step on every replicate. The continuous MSM has no TMLE-against-one-step check; its calibration cells cover it instead |
| invariances: row order (in sample), column order, index, dtypes, dotted names | pass: p02b, within solver tolerance (2e-7 with `tol=1e-12` lbfgs; 6e-4 at default tolerance is the solver) |
| invariances, rerun (5535a74b) | pass: p02b, 23/23: in-sample invariances 0 or within 3.9e-7; cross-fitted row order with the folds replayed: curve 4.7e-7, MSM 5.6e-7; a noise covariate moves estimates at most 0.043 SE, a duplicated covariate 0; outcome shift and scale with the linear fluctuation equivariant to 1e-8 |
| invariances: integer column names | X147-F5 (also seen; not refiled) |
| path agreement: study route vs direct (D9), `summary`/`to_frame`, save/load (D18), `n_jobs`, `keep_learners`, `random_state` (D16) | pass: p02, p02_paths (bit for bit) |
| path agreement: `max_memory_bytes` | pass: p02_paths, 500 MB against unconstrained, bit for bit (the pass is always tiled); a 2 MB budget refuses before fitting |
| quadrature doubling check (D5) | pass: p03 (tiny bandwidth: shift 22 SE warns), p04 |
| logistic vs linear fluctuation (D20) | pass: p04, logistic stays in range; linear leaves it at the tail pair (documented; that pair reads `experimental`) |
| nonzero witness for vanishing terms | pass (dose curve): the cited wrong-`Q` unit test. Continuous MSM (5535a74b): `test_each_mutation_misses_the_truth` |
| Monte Carlo smoke | dose curve, alarm **A1**: p05, oracle `Q` with the study's sieve hazard, n = 2,000, 200 reps: interior pairs pass; pairs at dose 4 (Kish about 76, mostly `supported`) cover 0.82-0.84, SE ratio 0.75; band joint coverage 0.81. Design review 2: with oracle nuisances the TMLE plug-in covers 0.79-0.80 where the paired one-step covers 0.92-0.93, and still 0.77-0.81 at n = 4,000 above the Kish floor. Study [A1-plan.md](studies/A1-plan.md) Rev 9 ran (4,000 replicates per gated cell, plans `claude/x158-a1-run` `b24c3715`): **X158-F6** (major), the TMLE plug-in under-covers at `supported` pairs on the alarm and the registered laws; the one-step covers. Fixed by #1151 (weighted fluctuation, score-weight cap, node-Kish floor 60), studies regenerated there. Continuous MSM: X158-F2, fixed |

## C3 Input edge cases

All from p03 (its output was scratch and is not committed; rerun `probes/p03_edges.py`), dose curve unless noted.

| item | verdict |
| --- | --- |
| n below the fold count | pass: n = 8 refused before any learner; n = 60 fits, every pair `experimental` |
| NaN, `pd.NA`, inf in dose, outcome, covariates, weights | pass: each refused before any learner, column named |
| constant, duplicated covariates; string, categorical, a category seen once | pass: fit, estimates unchanged |
| 1,000-level categorical | pass: refused (695 levels) with the encoding advice |
| all-zero, all-one, bool outcome | pass: estimates 0 and 1; bool equals float |
| dose with few distinct values; string dose | pass: refused (fewer than 20 distinct doses; non-numeric) |
| interval outside the observed dose range | pass: refused before any learner |
| bandwidth tiny, huge; dose at the support edge | pass: tiny warns through the doubling check; huge reads `supported`; edge pair below the Kish floor reads `experimental` |
| weights: unit, constant 2, a zero, negative, NaN | pass: unit and 2 equal unweighted; a zero weight reads `experimental` (weights are unmeasured); negative and NaN refused |
| clusters | pass: refused (X95 b) before any learner |
| strata, a 3-row stratum, strata not a covariate | pass: fit; a tiny stratum's pairs read `experimental`; not-a-covariate refused |
| continuous outcome without `q_bounds`; `q_bounds` narrower than the data | pass; the narrow `q_bounds` raw `ValueError` is X150-F1 (also seen) |
| polars, Arrow, `pyarrow.Table` | n/a here: the shared data layer, covered by X147 |
| finite-arm MSM: string labels with `MSM.linear` | pass: p12, `DataError` naming the label |
| times, panels, clusters of one | n/a: no time or panel input on this surface |
| more edges (5535a74b): collinear covariates, p > n, extreme weights, a category held out of a fold, nullable boolean / Int64 / Float64, perfect separation, finite-arm MSM edges | pass: p14_edges2 (p > n reads `experimental`; a 1e6 weight is refused; integer column names are X147-F5) |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| refusals before any learner (D6), `planned_fits` raises them (D19) | pass for the declaration and data refusals above (p03 learner-fit counter 0; `planned_fits` refuses the same) |
| band settings `multiplier_kind`, `alpha`, `n_replicates` | **X158-F3** (minor): raw `ValueError` / `IndexError` after every learner fit; `planned_fits` does not refuse |
| `density_bins` below 3 | pass for timing (refused before any learner); a plain `ValueError` from the shared TMLE check (`tmle.py:2129`), X156's surface |
| post-fit refusals (D7) | pass: unit tests cited in TR-D |
| `treatment_support=` (D8) | pass: unit tests cited; p09 |
| study route refusals (D10) | pass: p09 |
| MSM refusals (M5): undeclared or estimated design or weight, `MSM.linear` on labels | pass: p12, each a `CapabilityError` or `DataError` naming what is missing |
| continuous MSM refusals: missing outcome, intermediate, declared support, atoms | pass: `test_continuous_msm_mechanism_refusals.py` rerun green |
| `working_model_means` refusals (M6) | pass: p12, modifier design refused; continuous refused (p10) |
| warnings fire once, only when their condition holds | pass: the Kish and quadrature warnings appear once per fit and only when the condition holds (p03) |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| dose-curve labels (D11-D13) | pass: p01, p03, p10; the label reads the declared configuration, not the law |
| floor-60 labels after F6 (5535a74b) | pass: `test_dose_response.py:353-387`, `test_dose_response_study.py:269` |
| a lowered `support_floor` | **X158-F7** (blocker): p15_floor, floor 0 lets pairs at node Kish 0.19 and 0.03 read `supported`; fix cleverly-tmle #1167 |
| a kernel the study did not declare | **X158-F8** (blocker): p15_floor, `triweight` and `uniform` read `supported`; fix cleverly-tmle #1167 |
| non-default band settings, `nodes_per_piece` | pass: p15_floor, the band settings read `experimental`; `nodes_per_piece` only changes the quadrature, which the doubling check guards |
| continuous-dose MSM labels (M9) | **X158-F1** (blocker): `T16.dose_identity` read `supported` on bias-only cells covering 0.83-0.86; fix cleverly-tmle #1030 |
| finite-arm MSM labels | pass: p12, identity MSM on a binary outcome reads `experimental` with the nearest row named (T18 covers a continuous outcome) |
| summary text agrees with the label | **X158-F4** (minor): the short summary's band note does not say an `experimental` band is experimental |
| support records (`CLEVERLY_SUPPORT_RECORD`) | n/a: dose fits read `DOSE_RESPONSE_MEASURED` and write no record by design; X182's cross-check exempts them (told 2026-12-07) |

## C6 Scale

| item | verdict |
| --- | --- |
| section 4 cells (L0, R1 at 10k / 30k / 100k, p = 100) | **X158-F9** (major, owner X142; 5535a74b): defaults refused at 100k for both routes; at 17 bins the curve's overhead is 1,641 s and peak 6.9 GB (22 designs), the MSM's 8.8 GB (29 designs); n exponents 1.4-1.6. L0 only, LOADED; R1 handed to X142. Evidence `rows/X142/audit-evidence-X158.md` |
| profile at n = 20k, p = 20 | report: p08, wall 309 s mostly learner time; library overhead predict 51 s (`CausalData.rows` 31 s, vstack 11.5 s), density long expansion 16 s, node pass 15 s |
| `planned_fits` against counted fits | pass: exact on every cell run (20 of 20) |
| band cost at n = 100k; `DoseSecondOrder` copies | in X158-F9: the 100k direct cell includes the default band (10,000 draws); the 10k profile puts the overhead in node predictions and the density, not the band; `DoseSecondOrder` copies are X142's scope |

## C7 API consistency

| item | verdict |
| --- | --- |
| argument names and defaults against siblings | pass: `random_state`, `n_folds`, learners, `max_memory_bytes`, `keep_learners` match TMLE |
| result surface (`summary`, `to_frame`, `plot`, `capabilities`, assessment D15) | pass: p07; `diagnostics.tuning()` redirect is **X158-F5** (nit); plots leave figures open (X180-F*, X181 own it) |
| no global state changes | pass: p07 (global RNG, rcParams, warning filters unchanged) |
| error text names the user's columns | pass: p03 |

## T5 Effect curves

| item | verdict |
| --- | --- |
| a simultaneous band is labelled and computed as simultaneous | pass: p07 band summary (max-t multiplier, draws stated), pairs pointwise; label display is X158-F4 |
| constant-basis projection estimates the ATE | pass: p12 saturated design equals per-arm means exactly (the constant basis per arm) |
| heterogeneity test, TOC/Qini, `rank_exposures` | n/a: X159's surface |
