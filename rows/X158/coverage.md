# X158 coverage (plan sections 2 and 3)

Pinned cleverly-tmle `main` 4e57880a. Verdicts: **pass**, a finding id, **n/a** with the reason,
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
| known truth, continuous-dose MSM (M1, M3, M4) | **X158-F2** (major): p06, the plug-in is a trapezoid sum while the clever covariate targets the integral; spread 1.8-2.2 x SE at n = 8,000 with oracle `Q`; a wrong `Q` misses by 5 MCSE; a 41-dose grid restores SE ratio 0.97-1.01 |
| known truth, finite-arm MSM (M1, M2) | pass: p12, a saturated design equals `CounterfactualMean` per arm to 1e-6 (exact); identity, logit and log links fit |
| exact identities with oracle nuisances | pass (dose curve): p05 oracle `Q` solves the score; unit tests cited in TR-D (exact law) rerun green. Continuous MSM: the missing exact witness is part of X158-F2's fix plan |
| TMLE against one-step ladder | pending: X145's harness and its statistical review |
| invariances: row order (in sample), column order, index, dtypes, dotted names | pass: p02b, within solver tolerance (2e-7 with `tol=1e-12` lbfgs; 6e-4 at default tolerance is the solver) |
| invariances: integer column names | X147-F5 (also seen; not refiled) |
| path agreement: study route vs direct (D9), `summary`/`to_frame`, save/load (D18), `n_jobs`, `keep_learners`, `random_state` (D16) | pass: p02, p02_paths (bit for bit) |
| path agreement: `max_memory_bytes` | pass: p02_paths, 500 MB against unconstrained, bit for bit (the pass is always tiled); a 2 MB budget refuses before fitting |
| quadrature doubling check (D5) | pass: p03 (tiny bandwidth: shift 22 SE warns), p04 |
| logistic vs linear fluctuation (D20) | pass: p04, logistic stays in range; linear leaves it at the tail pair (documented; that pair reads `experimental`) |
| nonzero witness for vanishing terms | pass (dose curve): the cited wrong-`Q` unit test. Continuous MSM: X158-F2 plan (wrong `Q`, true density, four mutations) |
| Monte Carlo smoke | dose curve, alarm **A1**: p05, oracle `Q` with the study's sieve hazard, n = 2,000, 200 reps: interior pairs pass; pairs at dose 4 (Kish about 76, mostly `supported`) cover 0.82-0.84, SE ratio 0.75; band joint coverage 0.81. Design review 2: with oracle nuisances the TMLE plug-in covers 0.79-0.80 where the paired one-step covers 0.92-0.93, and still 0.77-0.81 at n = 4,000 above the Kish floor. Study [A1-plan.md](studies/A1-plan.md) Rev 9 ran (4,000 replicates per gated cell, plans `claude/x158-a1-run` `b24c3715`): **X158-F6** (major), the TMLE plug-in under-covers at `supported` pairs on the alarm and the registered laws; the one-step covers. Continuous MSM: X158-F2 |

## C3 Input edge cases

All from p03 (`p03.out` reproduces), dose curve unless noted.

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
| continuous-dose MSM labels (M9) | **X158-F1** (blocker): `T16.dose_identity` read `supported` on bias-only cells covering 0.83-0.86; fix cleverly-tmle #1030 |
| finite-arm MSM labels | pass: p12, identity MSM on a binary outcome reads `experimental` with the nearest row named (T18 covers a continuous outcome) |
| summary text agrees with the label | **X158-F4** (minor): the short summary's band note does not say an `experimental` band is experimental |
| support records (`CLEVERLY_SUPPORT_RECORD`) | n/a: dose fits read `DOSE_RESPONSE_MEASURED` and write no record by design; X182's cross-check exempts them (told 2026-12-07) |

## C6 Scale

| item | verdict |
| --- | --- |
| section 4 cells (L0, R1 at 10k / 30k / 100k, p = 100) | pending: the L0 ladder ran under load (LOADED); rerun on a quiet machine, then R1. Evidence goes to `rows/X142/audit-evidence-X158.md` |
| profile at n = 20k, p = 20 | report: p08, wall 309 s mostly learner time; library overhead predict 51 s (`CausalData.rows` 31 s, vstack 11.5 s), density long expansion 16 s, node pass 15 s |
| `planned_fits` against counted fits | pass: exact on every cell run (20 of 20) |
| band cost at n = 100k; `DoseSecondOrder` copies | pending: the ladder |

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
