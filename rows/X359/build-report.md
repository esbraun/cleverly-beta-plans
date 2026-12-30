# X359 build report

## Open questions

**How should the span step handle a fitted column that is zero in the law but nonzero in floating point?** Four existing tests pass on BASE and fail here. This build is **not ready to merge**. Section 2 and `ref9.py` scale each nonzero column to unit RMS before the relative 1e-9 cutoff. On the exact outcome law the four tilt columns peak between 6.96e-16 and 1.84e-15. Scaling retains three directions and moves the mechanism by 0.05. On the exact mechanism law the joint fit retains six directions, four from roundoff in (10). Supplying only the analytically known zeros in a diagnostic restores all four tests. I left the rule and exact assertions intact. A numerical zero rule needs a decision.

In `tests/unit/test_drtmle_projection.py` the oracle plug-in SE is 0.0408402321 versus 0.0408415670. The largest curve gaps are 0.22115024 on the outcome law, 0.35063752 with Q alone and 0.50701443 on the three-arm law. Both sets of six three-arm scores pass.

**Should section 2a.2 expand two existing refusals?** Both trees refuse `simulated_confounding` for a projection coefficient and `cluster_variance="jackknife"` for this DR fit. I preserved these refusals. Replicate-weight JK1 works separately. The omitted-variable bound works with `assume_consistent_mechanism=True`.

Run this from the workspace to reproduce both questions.

```powershell
$env:PYTHONDONTWRITEBYTECODE="1"
$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:OMP_NUM_THREADS="1"
$b="plans/rows/X359/evidence/build"
foreach ($t in "base","tmle") {
  $env:PYTHONPATH="$pwd/$t/src;$pwd/$t"
  & env/Scripts/python.exe "$b/routes.py" $t
}
& env/Scripts/python.exe "$b/exact.py"
```

## Reference gate

The decision of 2026-12-30 came **after the numbers were seen**. The limit stays 1e-8. Each point gap uses the reference SE. Each column's RMS row gap uses its reference SD. The largest single row in SE units remains visible and does not decide. The reference starts at the library's initial arrays. Only converged reference draws count.

| Form | Draws | Max point | Max RMS | Max row |
|---|---:|---:|---:|---:|
| Ordinary | 25 | 4.39e-11 | 2.71e-12 | 6.58e-10 |
| Declared | 25 | 4.41e-11 | 2.71e-12 | 6.54e-10 |
| Estimated | 25 | 7.75e-11 | 8.02e-11 | 3.19e-8 |
| Estimated two, 300 rows | 5 | 1.22e-12 | 6.83e-12 | 2.02e-9 |

All counted draws passed. The main laws were trial, strata, score, two and strong, 1,000 rows, seeds 0–4. For two at 300 rows both tilt solvers reported failure on seeds 0, 2, 5 and 6. Seeds 1, 3, 4, 7 and 8 counted. One raw fit exceeded the bounds, ten tilts reached a bound and twenty stayed interior. The largest reference score was 8.27e-13. BASE failed **both measures on all 50 guarded main draws**.

On strata seed 0 the 48-digit bounded solve reached score 9.53e-36. Largest probability gaps were 5.22e-10 for the library and 3.43e-10 for the double reference. Largest curve gaps were 9.40e-8 and 6.22e-8 SE respectively. The library was farther away. Projecting each fitted design onto the analytic rational span of the cubics before solving reduced the probability gaps to 8.16e-15 and 9.44e-16. This isolates roundoff in the fitted column spaces. The production solve still uses the specified fitted columns.

## Section 3 on BASE

Plan rev 5 at `c230462f` cites `3e2fe8ff7`. I checked the mapping against BASE `fcae02df915bfdb07c1e94d8c87d6d709453331f`. The build continues `aa4adcf4` on `codex/x359`. Plans are at `9b4238df`. Locations below are under `src/cleverly`. The underlying roles stayed the same except as noted.

| Item | BASE locations and meaning |
|---|---|
| 1 | `estimators/tmle.py` bounds 10062 → 10143, dispatch 10081 → 10162, solve 11031 → 11118, row solve 11349 → 11436, reduction 11294. Refit in `drtmle.py` 1441, slabs and carry in `targeting.py` 1738 and 1803. |
| 2 | `estimators/reduced.py` 471, 1005, 1167, 1252, 1320. Fold, pooled and slab predictions had no nearest-index rule. |
| 3 | `inference/influence.py` 7253 → 7272, `tmle.py` 11743, 11849 and 11781 → 11867, `targets/base.py` 665 → 667. Curve correction only. X345 added outcome arms. |
| 4–5 | `targeting.py` 1560, 1977, 1994, 2286 still alternated with the raw basis. `fluctuation/mechanism.py` 644 and `fluctuation/reduced.py` 206 supply the bounded solver and covariate. Span and one-pass solver are new. |
| 6–7 | `targeting.py` 1421 held the old trace. `reduced.py` 158, 187, 237, 286, 875, 901, 923 required all arrays. |
| 8 | `tmle.py` 12486 → 12575, `inference/influence.py` 6444 → 6463. Divisor and residual used the same reported mechanism. |
| 9 | `validation/drtmle.py` 638, 887, `score.py` 775, 852, 914, 1126, 1149, `_score_summary.py` 581, 605, `_summary/vocabulary.py` 1511, 4367 and `estimators/_method_summary.py` 720–825 read solved or unsolved terms. |
| 10 | `drtmle.py` 254, 308, 839–938, 1093, 1247, 1441, 1601–1660, 1882 read declared guard or all families. Hooks in `tmle.py` 2552, 5593 and `iptw.py` 1082 feed assessment 1523/1824, positivity 1478 and tilt targeting 423. |
| 10 readers | `_support.py` 2131, 2286, 2888–92, `_support_families/_build.py` 75–77 and `_projection.py` 405/415. Fit and learner records 493 and 477–79, effect modification 280. Positivity 1233/1262, replicate 560 and score 1126 tested record presence. |
| 11 | `drtmle.py` 457, 532, 1010, 1743. Existing order was ratio, bivariate, missingness, strata, then one-step or evaluation. Both new option refusals were absent. |

X345 extended constant-cell checks to continuous outcomes and positive-weight scored rows, including the saturated scan at 12956 and checks at 11921–12029. Score filtering at 1508 precedes support. Status precedence stayed reduced regression, estimated weights, constant arm, separation. Existing withholding survives bounded-status checks. X366 at `0a4e337e2` is separate. Its repeat and retarget fold checks precede group bounds. Its fold reporting, submodel, fold averaging and weightless bootstrap changes overlap the surrounding code. DR fold targeting and CV evaluation already refuse at 1074. Foldwise reductions remain separate.

## Implementation and departures

Guarded difference projections change. Declared probabilities use ordinary targeting, nearest-index outcome reductions and subtraction from both point and curve. A wrong declaration is not repaired. Estimated probabilities use one bounded tilt, the initial bounded divisor and a joint outcome solve. Their guarded interval remains withheld. The declared default and Q share the existing binary label, g alone follows the empty guard. In-sample splines lose support as directed. The continuous row stays experimental pending evidence.

I followed the requested local study order and limits where they differ from section 8. No full pilot, probe, declaration or study ran. The study page flags historical results. Side-by-side new numbers, the continuous support row and the recorded-before endorsement await passing runs. The new limit assertion remains red until its two 200,000-row fits exist. I retained the historical bounds separately. The Riesz solve needed the shared carry argument to keep existing fits working. The two refusal conflicts and four numerical regressions remain as described above.

## Section 4 and mutations

All 66 new tests passed. Each named mutation was installed in memory, failed its test and was restored.

| Check | Result |
|---|---|
| Declared continuous reference | Joint omission, wrong arm sign and wrong outcome units each failed the point check. |
| Wrong nonzero reduction | Exact truth and cellwise derivative passed. Point-only and curve-only omission each failed. |
| Ordinary targeting | All 12 stopping, step and iterate combinations matched. Mean equals the (8) residual, below 1e-10 SE at default. |
| Nearest site and recoding | Distances 0.29 and 0.14, moves below one SE. Direct and range-clipped reads failed respectively. Target clipping failed cubic recoding. Linear and cubic passed below 1e-8 SE. Weightless sites were excluded. |
| Estimated reference | Pivoted QR checked linear, cubic, constant and three-value indices. Original scores and correction checks passed. Removing the span failed rank. Restoring alternation failed the 1e-12 logit perturbation. Both forms passed all guards. |
| Guards and learners | Exact guard pairs, summaries, folds, estimated weights, slot refusals, tree, spline and cubic labels passed. Two-fold defaults refused where required. Count was 12 outcome reductions. |
| Index and records | The denominator example gave 0.25. The signed identity gave 0.02. Equation (10) was absent when declared and initially nonzero when estimated. |
| Routes | Hand-computed leave-two-out predictions with a floor hit, cuts on retarget, repeats, JK1, refutation and sensitivity checks passed subject to the refusals above. Across 32 combinations, bootstrap, save/load, retarget and truncation checks passed. Strata and missing outcomes refused before replay for all eight guard/mechanism pairs. |
| Unaffected fits | `bits.py` matched all 121 records byte for byte, including hexadecimal points, plugin SEs, supplied SEs and intervals, and statuses. Covered arm means at both orders and every guard, strata, missingness, empty-guard projections and ordinary TMLE. |

Shared tests in `test_drtmle_projection.py` now check unchanged declared probabilities, the correction vector and finite witness, diagnostic and identity rows and six scores per extra equation. The basis and fold-rank tests drop raw-column exceptions. In unchanged `test_projection_deciding_outputs.py` the correction SD fractions were 0.01586, 0.01069 and 0.00154 against 0.35. The design tests distinguish sizing history from current fits and check the new group, streams, control and sizing.

## Studies

The joint omission made the guarded point ordinary and its SE equal the control. A unit-ratio control failed the registered gate. The sizing example reproduced 5,600 draws and 0.987 joint probability. This is a planning check. The 10,000 distinct pilot seeds were enumerated without fitting them. Two draws per group and finite probe mode were smoke only. The few-cluster script lists 21 tasks. Two equal10 draws at each count ran on both trees. The synthetic paired reader passed both coefficients. A planted shift of either sign moved the bias reading from 0.04880 to 0.29880 with upper end 0.32487, failing 0.25.

`scratch/runner-brief.md` gives exact commands, streams, four-core shards and the pre-draw rule. Projection seeds are 20261531/20261532 and cluster seeds 20261130/20261131. Stop if a whole pilot 99% ratio interval is outside [0.95, 1.05]. Use the three positive arms alone, max(5,600, X32a size), stop above 17,600 or without a solution, require joint probability at least 0.90. Preserve existing sizes and gates. Extend flagged paired cells to 2,000 and stop on persistent failure. Timed estimates in CPU hours are 0.304 pilot, 1.176–1.541 declaration, 0.0775 finite probes, 0.024 extrapolated large limits and 4.26 paired screen. The 14 GB and eight-hour limits were not verified at scale.

## Files changed relative to BASE

- Shared `src/cleverly/estimators/tmle.py` functions are `_uses_corrections`, `_fit_single`, `_retarget_detailed`, `_solve`, `_solve_reduction`, `_solve_rows`, `_estimates_for`, `correction_parts`. In `inference/influence.py` they are `reduced_correction_parts` and `effect_modification_coefficients`. In `_support.py` they are `_in_sample_learners` and `point_key`. No bootstrap or results module edit. The shared projection study page changed only in prose.
- Other `src/cleverly` files are `_summary/vocabulary.py`, `_support_families/_projection.py`, `effect_modification.py`, `estimators/{_method_summary,drtmle,iptw,reduced,targeting}.py`, `fluctuation/{_span,reduced}.py`, `inference/replicate.py`, `riesz/engine.py`, `sensitivity/positivity.py`, `targets/base.py`, `validation/{_fit_record,_learner_assessment,_score_summary,drtmle,score}.py`.
- Tests cover `tests/unit/test_{drtmle_projection,drtmle_projection_once,projection_basis,projection_fold_rank,projection_methods_design}.py`, `tests/diagnostics/x359_projection/{__init__,run}.py`, `tests/canonical/projection_methods/first_run.py` and `tests/studies/projection_methods` with suffixes `.py`, `_limit.py`, `_limit.csv`, `_pilot.py`, `_properties.py`, `_probes.parquet`, `_smoke.csv`.
- Under `docs/technical-reference` the Markdown pages are conditional-effects, evidence, index, inference, nuisance-learners, point-treatment-tmle, replicate-weights, scope-and-refusals, dr-tmle/{diagnostics,index,supported-estimands,targeting,theorem} and method-evidence/{few-cluster-point-estimands,projection-methods,validation-grid}. Under `docs/user-guide` they are assessment, conditional-effects, methods-learners, refutation, sensitivity and settings.
- `plans/rows/X359/build-report.md`, scripts, outputs and lists under `plans/rows/X359/evidence/build/`, and `scratch/runner-brief.md`. BASE stayed clean. No commit or push.

## Commands and last lines

Used the supplied interpreter, each tree's src and root first, import checks, bytecode off, single numerical threads and fresh temp directories. The final source search found 897 candidates, 167 near the routes and 52 selected. Per the size limit I ran BASE on failures only. Counts below overlap. Lists and failing IDs are in `evidence/build/`, including `results.txt`.

| Command or selection | Last result |
|---|---|
| `check.ps1`, `compare.py base`, `precision.py` | PASS, negative control 50 PASS, projected reference gap 9.44e-16 |
| `mutate.py`, `bits.py base`, `bits.py tmle` | Alternation assertion failed as intended, 121 estimates, bitwise equal |
| `CLEVERLY_TEST_TIER=static pytest -q -n 2 --dist loadgroup tests/unit` | 15 failed, 12,111 passed, 1 skipped. BASE repeated all 15 failures. |
| `pytest -q` projection, deciding outputs, basis and fold rank | Initially 9 failed, 320 passed. Four exact failures remain. |
| `pytest -q -n 2 --dist loadgroup` on `batch.txt` | 10 failed, 3,155 passed. BASE failure selection 3 failed, 11 passed. Repair selection 19 passed. |
| Design checks, joint mutation, `smoke.py`, `probe_smoke.py`, `cluster.py`, `reader.py` | Initially 6 failed, 52 passed. Joint test passed. Smoke readings above. Final pilot subset 11 passed, 1 pending declaration skipped. |
| Focused projection, design and reduction rerun | 5 failed, 243 passed. Final new file plus multi-arm test 1 failed, 66 passed. |
| `ruff check .`, `ruff format --check .`, `mypy` | All checks passed, 4,046 already formatted, no issues in 413 source files. |
| `python -m tests.docs_impact --worktree --body-file ../scratch/body.md`, `docs.py` | PASS. Prose scanned 22 pages with advisories. Offline Sphinx stopped at missing `myst_nb`. |

**Environment failures and unverified work.** BASE reproduced 13 Bash startup failures in `test_ci_scope_sites.py`. Missing `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz` blocked two red-cell ledger checks. Missing `tests/canonical/ctmle_sequences/r_folds.csv.gz` blocked the registered-label check and two support-row cases on both trees. The full suite, `test_method_evidence.py`, full studies and rendered documentation remain unchecked. The smoke data cannot establish coverage or authorize a label.

Docs-waiver: docs/technical-reference/adaptive-iptw.md: The internal correction hook accepts data. Adaptive IPTW keeps its existing equation and interface.
Docs-waiver: docs/technical-reference/riesz-tmle.md: The internal solve accepts the shared carry argument. The Riesz method and public settings are unchanged.
Docs-waiver: docs/user-guide/capabilities.md: The existing conditional contrast and DR-TMLE entries link to the updated pages. No new estimand or interface is available.
