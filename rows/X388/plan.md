# X388 working projections in kelvin, birth years and calendar years
Rev 2, 2026-12-30

Base cleverly-tmle `f692d5fe2474410363e82ca6718dda70aaa77f76` (main including X366). Paths start at `src/cleverly/` unless marked otherwise. [Review](independent-plan-review.md) and [checks](independent-plan-review-check.md). Ready to build.

## 0. Sources read

| Source | Use |
| --- | --- |
| [Scope](scope.md), [decision](decision.md), [first trials](evidence.md) | S3, per-computation equality and permitted changes in reports |
| [X356 rev 5](../X356/plan.md) §§1–3 | boundary at the declared design, before reduced regressions |
| `CLAUDE.md` Scientific changes and Tests and tooling, `docs/architecture-invariants.md:33-52,365-391,506-540,986-988`, `docs/roadmap.md:228-235,367-374` | evidence, declarations, unit and status rules |
| `docs/technical-reference/msm-projections.md:38,222,388-390,559-599`, `inference.md:3440-3445` there | rank, update support, fold report and dropped draws |
| `msm.py:210-242,2211-2279`, `effect_modification.py:780-853`, `longitudinal/blip.py:669-784` | actual estimating equations, including the estimated pre-node matrix |
| `guide/early-challenge.md`, `guide/science.md`, `guide/studies.md:243-376`, `docs/development/testing-strategy.md:315-330`, `method-benchmarking.md:633-650` there | stop, tests and study decisions |
| Closed X366 plan §§2a,5 and X347 final plan §5, study count and review checks | separate a child failure from its report and count only decisions that can change |

## 1. Scope and refusal

Ship the original coefficient **and its existing inference** when only the units caused a refusal. Same status, support and convergence rules as for any admitted fit. No switch. An independent reason for withholding still applies.

[Seed 388 on main](probes/main-reproduction.txt) reproduces both failures. The earlier [balanced panel](probes/frequency.txt) had 60/180 refusals, all 60/60 at 310 ± .5, 1950 ± 10 and 2015 ± 3, none in the other 120. These are stress frequencies, not usage estimates. On refusal there is no number, interval, label or warning. In standard units the conditional slope was .126930 [.075798, .178061], the logit interaction .645568 [.380532, .910603], both experimental without warning. Keep S3 for this false stop. Also disclose selection of resamples in existing intervals (§2a).

Keep the error class, ordered terms, axis and all stratum and node wrappers. Remove the variable condition number from `msm.py:237-242`. Use this exact inner text for every rank refusal at these gates.

> the working model's terms {list(terms)} are collinear across the {axis}, so the projection they define is not a single coefficient vector. Drop a term, check that a modifier is not constant and that an interaction is not a copy of its main effect, or subtract a typical value from a covariate whose values lie far from 0.

Keep distinct positive-weight and update-span errors. Leave nuisance fitting, feature definitions, fluctuation basis, DR reductions, overlap, leverage, support keys, bands and resampling policy alone. Unit comparisons fix predictions or standardize learner inputs. Coordinatewise medians need not commute with translation.

## 2. Complete rule

### Admission and equality

1. Keep every existing `check_projection_rank` site, argument, row mask, weight, divisor and reduction order. Empty passes. For float64 G, raw passes exactly when G is finite and `r = float(1 / np.linalg.cond(G))` is finite and ≥ `1e-10`. Return immediately on a pass. Treat a condition calculation raising `LinAlgError` as a failed check.
2. Only after raw failure, require finite G and strictly positive diagonal. Set `d = sqrt(diag(G))`, `C = G / outer(d,d)`. Apply the same finite inclusive test to C. For the estimated pre-node matrix alone also require `np.linalg.cholesky(C)` to succeed on this fallback. Otherwise raise §1 through the existing wrapper. Use a private helper for that extra requirement. No centering, pivot selection, ridge, clipping or dropping terms.
3. Unit changes conjugate C by a diagonal sign matrix. Dependence stays singular. For equally likely Z = ±1 and columns 1, m+sZ the eigenvalues are 1 ± |m|/√(m²+s²), giving ratio s²/(√(m²+s²)+|m|)². Other terms change the reach. Keep `estimators/_projection_rank.py`'s positive-weight eigenvalue test (strict >), SVD span test, reduced updates and omissions unchanged.
4. **Equal bit for bit where the solve's own Gram passes the raw check**, for identical inputs on the same stack. Judge every kernel separately, including standalone, coarse, fine, fold, stratum, repeat, deletion, replicate, bootstrap, retarget and replay. Store and propagate no decision. A design pass with a raw-failing solve may move a coefficient by about 1e-9 in standard coordinates. No rounding to enforce equality.
5. A report may propagate changed inputs. Keep draws, failure classes, half rule and counting unchanged. Only a report consuming a rescued refit may change its kept set for this reason. All unrelated failures stand. Preserve analytic results for an unchanged parent. The two saved-fit diagnostics below have their own correctness tests.

### Solving

For fixed terms x (row vectors), projected response q, measure a = observation weight times h and observation mass M, the MSM parameter solves
`E sum h x' (q - μ(xβ)) = 0`. The conditional difference uses q = Qt − Qr and h = 1. The log ratio uses residual `Qt − (Qt+Qr) expit(xβ)` and its existing derivative. The longitudinal index runs over regimen, horizon and cause as today. Identification still requires the existing causal conditions, positive support and a unique finite minimizer. A numerically better basis supplies none of these.

- Use the Gram assembled by that solve with its actual weights and original mass. A failed raw test here selects arithmetic only. Never add an admission gate, bypass the positive-weight preflight or borrow a parent's decision. Keep existing invalid-input and singular-solve failures. If finite positive lengths cannot be formed, retain the shipped solve and its failure handling.
- Identity MSM, difference and observed-row blip regressions start with the original `beta = solve(G, moment)`. On raw failure only, form d and C as above. Exactly twice recompute `u = sum a*x'*(q-x@beta)/M` **from rows** at the current beta, then `beta += solve(C, u/d)/d`. Never subtract Gβ from the stored moment. For MSM call `_projection_state(tiles,mass,spec,beta,p)[0]` twice, reusing the factory in original order. Keep both original unoptimized contractions, broadcast layouts and tile budget. For differences use `weighted.T @ (tau - phi @ beta) / mass` before overwriting weighted. Recompute final relative score as today, return G, convergence true and zero iterations for successful identity solves.
- Keep Newton starts, scores, steps, loss, line search, stopping, counts, warnings and log-ratio code. Only at the final MSM generalized eigenvalue check, if its weighted Gram fails raw, divide **both** Jacobian and Gram elementwise by `outer(d,d)` for `scipy.linalg.eigh`. Keep the same minimum curvature threshold and return the original Jacobian.
- These corrections solve Gδ=u by diagonal substitution. The generalized eigenvalues are unchanged by simultaneous congruence. The root, declared score U and derivative J still give curve J⁻¹U with the shipped observed, plug-in and correction terms. No derivative of a numerical preconditioner enters a zero score. No new nuisance remainder, identification claim, learner or evidence family. X356 retains ownership of reductions.

### Blip

1. Keep the subpanel, observed-history and estimated pre-node gates separate. At readout use `A = phi * (observation[rows]*weight)[:,None]`, `G = A.T @ phi / n` with full panel n. Without prefix refine the reference and each effect independently as above, using `A.T @ (target-phi@beta)/n`. Use final beta in each bracket. Leave curve solves, off-risk zeros and `_corrected` in declared units.
2. With prefix, only if this observed G fails raw, set `S = sqrt(average(phi**2, weights=observation[rows]*weight, axis=0))`. Use `phi/S` before **all** `_targets` products, targeted, stacked fold and untargeted fallback. Keep weight, order, dead rows, masks, regression ranges, padding, floors and clipping. No change to `_fold_regressions`. A raw pass uses the original stage.
3. After scaling restore phi. Multiply stage components by `concatenate([tile(S, blocks), outer(S,S)[triu_indices(p)]])`, blocks = slots × contrasts. Restore target on node rows, means, curve, each initial and fold_initial prediction, lower and upper. Restore each earlier targeted array on that node's at-risk rows and all constant columns. Keep dead zeros and fillers by construction masks in `_prefix.py:559-563,612-636`. Never detect filler by value (0.5 can be real). Keep dimensionless fluctuations, constant flags, clipping shares and diagnostics.
4. Unpack restored means and curve. Gate the **estimated** M and solve Mβ=b directly in declared units. Differentiating gives M⁻¹(Db−DMβ) plus the existing κ-weighted post contribution inside the solve. Preserve pre-node contributions off risk, observation weights, packed order and corrected loadings. No congruence or refinement of estimated moments. Refine the separate reference regression by its own Gram using A multiplied rowwise by κ.

### Saved-fit readers

- For identity links in `validation/refute.py` use a shared private operator test. Keep the existing full normal G and column labels. For design X, weights a = sampling × cell weight and d as above, compute `R = np.linalg.qr((X/d * sqrt(a)[...,None]).reshape(-1,p), mode="r")` once per reference. For each existing RHS B (terms by units), compute `L = solve(R, solve(R.T, B/d[:,None]))`. This equals `diag(d) G⁻¹ B`. Use this factorization only for the zero diagnostic because forming C from rounded G lost genuine zeros in kelvin. No QR dispatch in fitting.
- Row j is zero exactly when `max(abs(L[j])) <= 1e-9 * max(abs(L))` with no floor of 1. Require finite operator and positive finite lengths, treating invalid lengths, nonfinite entries or factorization failure as no exact verdict. `_msm_reference` uses all arms and returns exact 0 only for a zero row, otherwise the fitted mixture projection in declared units. `_longitudinal_msm_reference` uses the same full R with separate B and maximum per horizon. Require zero at **every** horizon, otherwise return NaN and false. Keep nonidentity behavior and existing eligibility checks.
- `working_model_means` must refuse a modifier-dependent design. Replace the absolute row tolerance with `np.all(design == design[:1])` as the constancy predicate. Preserve the existing capability error. A tiny real difference can multiply a large coefficient.

## 2a. Early challenge

**Accuracy.** [Oracle](probes/oracle.py), [trial checks](independent-plan-review-check.md). Four equal atoms with independent Z = ±1 and e = ±.1, conditional mean .5+.2Z, observation mean plus e. Since E(1,Z)'(1,Z) is I, truth in standard coordinates is (.5,.2), curve (e,Ze), population SE .1/√n. Map coefficients by [[1,m],[0,s]] and curve rows by its transpose. At 45000.13+Z, n=60000, the raw solve misses by .001369 (3.35 SE). Two corrections leave 6.42e-8 and slope SE error .685%. At the three ordinary origins the largest coefficient and curve errors were below 3e-14 and 3e-12. Keep inference subject to existing safeguards.

**How often a report includes a rescue.** [Screen and public fits](probes/reports.py), [output](probes/reports.txt). Additive point MSM, 20 Gaussian modifier samples per cell (388–407). Conditional on the parent passing raw, count reports with at least one changed rank decision. Screen the 60 iid resamples from seed 0, 20 JK1 columns retaining all rows, and five validation slices from seed 0. These are gate frequencies. The standardized control has 0/20 for each report at each n. Kelvin SD .5, birth and calendar year each have 20/20 parent refusals at both n, so no old reports. Use SD 1 below.

| n | origin | bootstrap | JK1 | folds | maximum absolute endpoint move / old bootstrap SD |
| --- | ---: | ---: | ---: | ---: | ---: |
| 300 | 305 | 15/19 | 0/19 | 13/19 | 1.101 |
| 300 | 310 | 16/16 | 0/16 | 13/16 | .564 |
| 300 | 315 | 12/12 | 0/12 | 12/12 | 1.515 |
| 1200 | 305 | 4/20 | 0/20 | 7/20 | .222 |
| 1200 | 310 | 12/20 | 0/20 | 11/20 | .397 |
| 1200 | 315 | 12/12 | 0/12 | 11/12 | .448 |

[Moves](probes/moves.py), [rows](probes/moves.txt) fit all 71 affected bootstrap reports, take old percentiles on the raw-pass subset of the same draws and divide the larger absolute difference by their sample SD. Columns are n, origin, seed, recovered count, move, old pair, new pair and CPU seconds. [Three direct pairs](probes/paired.txt) check the reconstruction. [Main refits](probes/main-refits.txt) also show a previously withheld stratum interval returning when losses fall from 42 to 18 of 60, with the same change in the selecting contrast. A public JK1 with 40 columns keeps −.03923007440532007. Five of its refits fail the raw check on their own weighted Gram matrix and are refined, so each endpoint moves by 6.9e-12 ([corrected in the build review](independent-review.md)). Replicate weights keep every row (`data/causal_data.py:2080-2086`). This result does not cover deletions.

**Resample selection**, n=300, 315+Z, seed 405. Recover 16/60. Lower limit −.150471 becomes −.230999, 1.51544 old SE. Seed 398 at 305 recovers 29, upper −.003101 becomes .072555. [Direct pairs](probes/paired.py) keep all 44 and 31 survivors respectively and identical analytic results. Name both in the PR.

**Other stress cases.** Exact, rounded and 1e-7 noisy copies fail at all 25 scales, .001 noise passes. For the two-atom design 49999 passes and 50001 fails. An arm interaction can fail already at 20000.13. [Challenge](probes/challenge.py) kept the few-deciding-units withholding in a 12-row stratum. The separate three-fold blip prefix with 315−.75Z had reported curve gap 9.63e-9. The 128 KiB continuous route had endpoint gap below 6e-11.

## 3. Build routes

Keep public signatures, including the None return of `check_projection_rank`. Use [simpler.patch](independent-review/simpler.patch) as a prototype, with §1 wording, estimated-matrix Cholesky, mask-based restoration and reader fixes above. No new stored field, serialization change or call to user code on load.

| Anchor | Action and control |
| --- | --- |
| `msm.py:185,210-242,1331-1338,1382-1391,1575-1609` | Shared admission, point constructor, subset and continuous precheck. Preserve h-only design check. T1–T2 |
| `msm.py:1779-1826,1860-1901,2046-2074,2160-2315` | Dense and tiled kernels, each quadrature rule with its own weights, including shift. T1,T3,T4,T7 |
| `effect_modification.py:611-660,754-853`, `estimators/_strata.py:525-598` | Shared gate for weighted evaluation and each stratum. Refine differences. Preserve stratum alternation, log ratio and slices. T3–T5 |
| `estimators/_projection_rank.py:196-224,327-348,439-466`, `estimators/tmle.py:8991-9007,10955,12152` | Keep other tests, update stale unscaled comment. Preserve subset attempt, change its residual scale-only explanation to “the terms {list(model.terms)} are collinear or nearly so in {fold}” |
| `estimators/tmle.py:6137-6193,12199-12205`, `targets/base.py:539-548,681-711`, `inference/influence.py:6940-6975,7117-7151,7374-7453` | Existing shared callers including CTMLE, DRTMLE, retarget, one-step starts, offsets, leverage and curves. No caller edits. T4,T7 |
| `longitudinal/msm.py:284,306-316,1044-1063,1181-1191,1550-1587`, `longitudinal/hazard.py:4581-4606,5050,5186,6204-6227` | Shared checks and solves for pooled regimens, iterated means, SDR, IPSI, transformed cells, hazard walk trials and separate causes. Keep unseen-history loadings. T6 |
| `longitudinal/blip.py:573-593,694-784,1551-1574`, `longitudinal/_prefix.py:413-478,546-662` | Observed regressions, prefix inputs and restoration, estimated gate. Keep component fits and correction equations. T6 |
| `validation/refute.py:1892-1936` `_msm_reference` | Weighted row test and declared mixture projection. T8 point |
| `validation/refute.py:1939-1972` `_longitudinal_msm_reference` | Weighted row test within each horizon for the selected cause. T8 longitudinal |
| `msm.py:2594`, `sensitivity/missingness.py:1238-1244` | Fix row constancy for means. Tilt replay already calls shared solver. T8 |
| `validation/_point_generated.py:191,225,312,318,360` | Independent generated-law projections untouched, five scales or links checked by [g1](independent-review/g1.py). |
| `estimators/tmle.py:5645-5660,6463-6499`, `inference/bootstrap.py:230-255,872-883,1016-1073` | No algorithm edit. Same draws, error subclasses, half rule and counts. Document them |

## 4. Tests

Add `tests/unit/test_projection_units.py` and `tests/unit/test_longitudinal_projection_units.py`. Keep old controls and thresholds. Use named absolute floors in standardized coordinates. Compare every term by the full linear map, including interactions, and curves row by row. For inference compare the appropriately transformed contrast with its covariance, never combine marginal endpoints as if independent.

- **T1.** Four atoms at 1200 and 60000, one tile and 61 tiles (60 blocks of 19 then 60 rows at n=1200, step 997 at n=60000). For standard units, three ordinary origins and 1e±12 require absolute errors ≤1e-9 in coefficients, ≤1e-7 in curves and relative SE error ≤1e-6. At 45000.13 require ≤1e-6 in coefficients, ≤1% relative error in each population SE and ≤.001 absolute curve error. Force raw, use stored-moment subtraction, drop intercept translation and transpose the curve map separately. Each must break a check.
- **T2.** [Limits](probes/limits.py), every integer exponent −12 through 12. Copy, constant, all zero, noise 1e-7 and round(2Z,6) fail with one full message per axis. Noise .001 passes. Assert type, terms, axis and equality across units. Check empty, nonfinite, nonpositive diagonal, 49999/50001, diagonal [1,1e-10] raw equality and the separate strict preflight boundary. Use an indefinite estimated matrix with diagonal (1,1e12), off-diagonal 2e6 to kill a singular-value-only fallback. Remove positive weights from every varying row and restore just one. A skipped mask must change the verdict. Add [quadratic](independent-review/a3.py) refusals and centered passes at the three origins.
- **T3.** Repeat [public examples](probes/reproduce.py) with scaled nuisance inputs. Require usual value, interval, label and warning behavior at all three origins and 1e±8,1e±12. Standardized slope and limits within 1e-8, curves within 1e-7. [Known links](probes/links.py) at η=.2+.3Z with unequal weights and zero rows check log, logit and log ratio against (.2,.3), within 1e-9. Perturb Qt alone and omit the total in the ratio derivative to expose wrong sign and weight.
- **T4.** [Continuous fixture](probes/limits.py), large and 128 KiB tiles, nonuniform h, by-row and broadcast, doubled rule, distinct coarse and fine predictions. Check shift and both vectors against independent weighted stacks, include a last short tile. Mutate away first tile, fine mass and residual at initial fit separately. Check convergence flags against a forced iteration limit. Include stratified log ratio, DR corrections nonzero in both arms, CTMLE and one-step. Keep the public declaration and memory tests.
- **T5.** Adapt `tests/unit/test_projection_fold_rank.py:442-453,892-904` from false loss to recovery, including retarget. Keep genuine rare-level, zero-fold, half and all-lost controls. Use [reports](probes/reports.py) and [pairs](probes/paired.py) with clustered, zero-weight and repeated settings. A rank failure in repeat two must still suppress the combined fold report. Check derived bootstrap limits, kept indices, counts and warning. Assert 18/60 failed and unidentified, finite matching stratum and selecting-contrast intervals. Require fold evaluation on fit and retarget without the old warning. Include the 12-row weighted stratum with 17 clusters and check plugin status and slopes against standard units. Check a one-class binary outcome still refuses and a continuous constant outcome keeps its boundary status.
- **T6.** [Routes](probes/routes.py), [two folds](independent-review/px.py), [three folds](probes/challenge.py). Exercise actual feature declarations as well as isolated recoding. Compare hazards to `tests/unit/test_hazard_msm.py:279-288` with its independent derivative, include wrong-hazard targeting, two causes, pooled regimens, weighted cells, SDR/IPSI and a nonconvergent link. On P and Q require ≤1e-8 coefficient and ≤1e-7 curve error, ordinary and corrected, and unchanged inference status. (The build review made the curve bound of the recoded P and Q fits 1e-8 times the largest curve value, for [rounding](independent-review.md).) Include two folds, multiple slots and levels, a prefix-only rescue, and a singular prefix despite observed rank. Check all restored fields, including a real 0.5 and a filler. Perturb a held-out history with scaling fixed and check its training fit. Kill mutations dropping κ, reversing the reference, losing the off-risk term, using subpanel mass, transposing the upper triangle, substituting the observed Gram, or feeding coded scores to declared loadings. Retain the nonzero controls in `tests/unit/test_blip_projection_prefix.py:555-609,706-746`. Keep original hazard derivative tolerances on the original fixture. For the recoded three-term hazard check mapped coefficients within 1e-8 and curves within 1e-6.
- **T7.** Spy on refinement. Require zero calls for every raw-passing solve Gram and two fresh residual evaluations for each raw-failing observed identity solve. Freeze a [weighted case](independent-review/c1.py) with raw-passing admission and failing solve, compare to standard coordinates and check the change against main within 2e-9. For raw passes compare dtype, shape and bytes on the same stack for estimates, predictions, curves, covariance, limits, draws and scores plus exact labels, counts and warnings. Include an independently rescued sibling and surviving refits in a changed report. Replace brittle source-line checks with behavior checks preserving their intent.
- **T8.** Save/load, select and mix coefficients, run truncation replay, fixed-null refutation, missingness tilt, cluster deletion, JK1 and bootstrap. Check replay against fresh results, the reference operator against direct weighted projection and the loading variance against a literal contrast of unit curves. Include `tests/unit/test_replicate_projection_fits.py:365-432` and an unsupported refit combination. Drop a recovered draw from a contrast as a negative control.
  - [Point](independent-review/m1.py), seed 1, n=600. At units 1, 1e12 and 1e-12 require exact flags (false,true,false,true) for intercept, a, V, a:V and slope .5388144594 per SD within 1e-9. Check [public placebo](independent-review/m2.py) gives no exact verdict for V. Include kelvin and a genuine zero. Make `working_model_means` refuse binary V at 1e-12 and the [tiny continuous modifier](probes/references.py), accept repeated identical rows.
  - [Longitudinal](independent-review/m3.py), n=500. At units 1, 1e12 and 1e-12 require (false,true,false) for intercept, always, V. Add equal-weight horizons with columns (1,−1) and (1,+1) respectively. The second operator row is nonzero at each horizon and cancels if pooled. Verify cause matching and NaN for nonexact. Both readers must fail their controls if row scaling is removed.

## 5. Studies and CPU

**No study reruns, new study, recount or Recorded before entry.** The [full-data review](independent-plan-review.md) closed the study question. Same estimands, estimators, variance and evidence claims. No study compute.

Budget **0.1 CPU-hour** for one sequential build regression panel, one numerical thread. Estimate from 103.219 s for the historical 71-report panel, 7.078 s for direct pairs, about 23 s for the review kernels and 25 s for reader and challenge probes, with room for controls and imports. Use the fixed pairs in routine tests. Full-suite and docs CI time is separate and unmeasured. Raw identity failures add two tile passes and two small solves. Raw passes add only the local condition check to the solve.

## 6. Plots and assessment

No new result, engine, estimand, support key, KINDS or plot matrix entry. Keep existing arrays and covariance in declared units. Draw a recovered interval and retain refusal for a withheld one. Test fresh and saved operations in T8. Structural nested equations, unrelated learners and nonprojection estimands stay unchanged.

## 7. Docs and delivery

Under `docs/technical-reference/` update `msm-projections.md:38,388-390,559-599` for raw then scaled admission, separate update support, folding, a per-degree kelvin example, birth and calendar years. Explain that interactions and squares can still fail. Give §1 advice to subtract a typical value before building powers and interactions. Give no universal distance limit. Update `blip-projections.md:143-181,295-303` for estimated moments and feature scaling. In `inference.md:3445` and `inference/bootstrap.py:178-185` add this sentence.

> A resample that identifies the terms after column scaling counts as a successful refit if the rest of the fit succeeds, so fewer draws may be dropped and a bootstrap interval may move or become available.

Update the rank and solve docstrings and the obsolete fold comment. Explain that users choose and validate learners, with links to validation tools if learners are discussed. No X388 heading in `docs/roadmap.md`. No roadmap removal. Name the changed parent, stratum, fold, contrast and refit examples from §2a in the PR, including the interval that crosses zero.

Build admission, solve kernels, readers and T1–T8 together. Preserve X356 ordering and return maps if it lands first and run joint controls. Check targeted tests, static checks, memory, docs impact and the full suite in a complete checkout. Review the finished change before release. Block release on missed rank loss, failed accuracy or equality controls, incorrect inference, or loss of support. Keep the cut and the bootstrap decision fixed.
