# X388 plan: working projections in kelvin, birth years and calendar years
Rev 1, 2026-12-30

Base cleverly-tmle `32bbb9355048814c6404222b74656a0e146ff5b7` (main). Python paths below start at `src/cleverly/` unless marked otherwise. All trials are in memory. [Run notes](second.md).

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

No external paper or new asymptotic claim. Section 2 derives the change from the shipped equations.

## 1. Scope

Ship the original coefficient **and its existing inference** when only the units caused a refusal. Same status, support and convergence rules as for any admitted fit. No switch. An independent reason for withholding still applies.

[Seed 388 on main](probes/main-reproduction.txt) reproduces both failures. The earlier [balanced panel](probes/frequency.txt) had 60/180 refusals, all 60/60 at 310 ± .5, 1950 ± 10 and 2015 ± 3, none in the other 120. These are stress frequencies, not usage estimates. On refusal there is no number, interval, label or warning. In standard units the conditional slope was .126930 [.075798, .178061], the logit interaction .645568 [.380532, .910603], both experimental without warning. Keep S3 for this false stop. Also disclose selection of resamples in existing intervals (§2a).

Use the same error class, terms in order, axis, wrappers, advice and punctuation as `msm.py:237-242`, deleting only the variable parenthesis including its leading space. The full inner text is

> the working model's terms {list(terms)} are collinear across the {axis}, so the projection they define is not a single coefficient vector. Drop a term, or check that a modifier is not constant and that an interaction is not a copy of its main effect.

Require identical rendered text across units for fixed terms and axis. Retain the stratum and node prefixes and the distinct positive-weight and update-span errors. Equality for failed computations means same failure, counts and status with this one diagnostic edit. Never hide a true loss of rank.

Leave nuisance fitting, feature definitions, fluctuation basis, DR reductions, score tolerances, overlap, support keys, bands, leverage rules and resampling policy alone. No promise that changing a learner's inputs leaves its predictions fixed, that a coordinatewise median commutes with translation, or that an arbitrarily remote origin is recoverable.

## 2. Theory and complete rule

### Admission

1. At **each existing** `check_projection_rank` call use its exact Gram G, rows, weights, divisor and reduction order. Empty stays empty. Run lines 235–236 first. A finite raw reciprocal 2-condition number at least `1e-10` passes immediately and carries `rescued=False`. Never apply a stricter second test to a pass.
2. On raw refusal only, require finite G and strictly positive diagonal. Set d = sqrt(diag G), C = G / outer(d,d) in float64. Require finite C and finite `1/np.linalg.cond(C) >= 1e-10`. On the **estimated** pre-node matrix also require positive definiteness by Cholesky of C, since singular values alone would accept a negative direction. Failure of a fallback factorization, zero scale or nonfinite fallback fails with §1. Otherwise carry `rescued=True`. No centering, pivot selection, clipping eigenvalues, dropping columns or ridge.
3. A nonzero change of units by a diagonal matrix makes C similar by a diagonal sign matrix. Exact dependence stays singular. For an intercept and m+sZ with equally likely Z = ±1, C has eigenvalues 1 ± |m|/sqrt(m²+s²). The ratio is s²/(sqrt(m²+s²)+|m|)². Thus the three ordinary offsets pass, yet 50001 SD need not. This explains why unit lengths suffice on the named inputs. Preserve the independent already-scaled eigenvalue test with its **strict** pass and the SVD span test at `estimators/_projection_rank.py:46-67,96-116,327-348,439-466`. No new tolerance near equality.
4. Use the result of the gate that owned the computation. For a point MSM or regimen set it is the constructor's Gram (h only), recomputed by subset. The continuous precheck admits only the rule. The materialized coarse set decides its solve. For an effect it is the observation-weighted evaluation, or that stratum's actual check. A fold with its own MSM slice owns its own bit. An effect slice with no raw gate on main gets no independent rescue. Only within a rescued effect parent, use QR on such an identified slice if its own weighted Gram also fails raw and passes scaled. Keep the existing reduced-span route for an unidentified update. A fold report omitted on main can return only through a changed admission.
5. Each repeat, bootstrap sample, deletion, replicate fit and re-evaluation starts again with its own gates. No global cache. A passed fit, stratum, fold or refit with the same inputs uses the original arithmetic bit for bit, even if its sibling changes. In particular **do not** pick QR from a newly computed solve Gram on a raw pass. A report may change only where it consumes a rescued computation, including counts, statuses, covariance, contrasts and limits. Keep all other failed draws failed. A successful parent alone confers no exemption on its children.

### Solve only a rescue

For fixed terms x (row vectors), projected response q, measure a = observation weight times h and observation mass M, the MSM parameter solves
`E sum h x' (q - μ(xβ)) = 0`. The conditional difference uses q = Qt − Qr and h = 1. The log ratio uses residual `Qt − (Qt+Qr) expit(xβ)` and its existing derivative. The longitudinal index runs over regimen, horizon and cause as today. Identification still requires the existing causal conditions, positive support and a unique finite minimizer. A numerically better basis supplies none of these.

1. Use **solve** weights now. M is the existing mass, not sum of a over arms. In tile order, flatten row then cell, compute column lengths D from sums of `a*x²/M` (diagonal matrix of square roots). Ignore a=0 in the factorization, never divide by a. Require positive mass and lengths. For an MSM/regimen rescue additionally apply the scaled test of step 2 to the actual weighted design Gram, so zero-weight rows cannot identify a coefficient. This guard applies only to a newly admitted computation.
2. Start R0 with zero rows and p columns. For each tile stack R0 above `sqrt(a/M) x D^-1`, and replace R0 by `np.linalg.qr(stack, mode="r")`, keeping up to p rows. Require p finite nonzero diagonal entries at the end. R = R0 D, in declared order. No explicit inverse. For one tile this is ordinary weighted QR. The squared cross-product is preserved at each stack, so `R'R = sum a x'x/M`. Use the same factory for each pass, no whole grid or stored Q. Solve `R' Z' = x'` on each tile, including zero-weight prediction rows.
3. Run the shipped identity or Newton kernel on Z with the same q, h, weights, start, line search, iteration and curvature checks. Use the kernel's score, count and convergence in those coordinates. Return `solve(R,γ)` and `R' Jz R` in the existing ProjectionFit. Keep declared x everywhere outside the projection. Never feed Z to targeting, reduced regressions, public term metadata or leverage correction. Preserve existing warnings and refusals on nonconvergence. Do not retry a failed solve using a reduced number of terms.
4. Indeed Zγ = xβ for γ = Rβ. A row score U in declared coordinates becomes R⁻ᵀU, and the negative score derivative J becomes R⁻ᵀJR⁻¹. Thus the coefficient curve `J^-1 U` equals `R^-1 Jz^-1 Uz`. U includes the observed residual, plug-in discrepancy and any shipped correction in their existing units. No separate derivative of the sample R enters. For every empirical distribution the transformed root mapped back is the same root, and differentiating a multiplier on a zero score adds zero. The original Jacobian interface keeps offsets, cluster sums, decision loadings and contrasts in their original coordinates. Check the accuracy of that return path, including corrected curves.
5. This identity leaves the original remainder unchanged. No new estimated index or linear nuisance-error remainder. Existing DR restrictions and withholding stay in place, including any conditions on fitted reductions. X356 owns their basis and return map. X388 meets it only at admission and at the final projection of the declared columns.

### Blip exception to a row factorization

The subpanel MSM, the node features and the estimated pre-node matrix have distinct gates. Never assume that success of one proves another.

- For a rescued node use x = φ on histories at risk, a = observation × node weight, M = full panel n. The gate itself keeps the original divisor. Without a prefix use Z in the reference, difference and first-order solves at `longitudinal/blip.py:694-717`. Map each coefficient and curve block back by solving with R. Keep the full-panel zero rows. Rebuild the declared Gram and call `_corrected` with original φ, mapped betas and original subpanel pieces.
- With a prefix do **not** fit component regressions on mixed QR columns. For a rescued history gate take S = diag of weighted RMS lengths of φ (divide sums by sum a). Scale each b target by 1/Sjj and each upper-triangle M target by 1/(Sjj Skk), including fold targets. Use the same component order, dead-row zeros and masks. If history passed raw, use identity S and the unchanged stage.
- On this scaled path, construct training targets first in original units. For each fold and component divide by the maximum absolute training target on `train & (rows | dead)`, using 1 for an empty or zero column. Run the same fold regression and multiply predictions back before converting to the pooled S units. No held-out value selects a training range. Use the existing pooled padding, constant and clipping tests on the S-scaled targets. Positive component scaling commutes with min, max, subtraction and division by range. It leaves the scaled regressions and stacked logistic updates unchanged in exact arithmetic away from the absolute floors. It prevents the absolute 1e-12 floor from erasing ordinary variation in tiny products. Do not alter the floors.
- Restore target, means, curve, initial, fold_initial, targeted, lower and upper to declared units for PrefixFit (preserve filler positions). Leave dimensionless node fluctuations, clipping shares, constant flags and diagnostics alone. Test the restored estimated Gram G at its own gate. With no rescue anywhere keep the existing node arithmetic. For a prefix-only rescue form R from the same observed node rows, leaving the prefix fit untouched.
- For either rescue solve the **estimated** equations by congruence. From the scaled stage use B = S R⁻¹ by right solve, `Gz=B' Gscaled B`, `bz=B' bscaled`, and transform each row of the stage curve the same way, unpacking symmetric products before mapping. Use Z for the post term. The bracket is observation times `Dbz − DGz γ + κ w Z' (Da − Dr)`, with the post part zero off risk. This follows by differentiating Gβ=b. Solve with Gz and then R per block. The reference uses the actual κ-weighted rows in Z as at lines 746–751. Return α, β, first-order curves and Gram in declared units. Map each pre-score block back by R' before `_corrected` at lines 770–784, including the rows gone before the node. Never substitute the observed Gram for the estimated one.

## 2a. Early challenge

### 1. Can it work at all?

Yes. [First oracle](probes/oracle.txt) and [QR trial](probes/trial.py), [output](probes/trial.txt), before the other routes. Four equal atoms, independent Z = ±1 and e = ±.1, mean .5+.2Z and observed mean plus e. The truth-aware calculation uses the same admission, weights and projection with known means, then the known residual. Since E(1,Z)'(1,Z) is I, truth is (.5,.2), curve (e,Ze), population SE .1/√60000 = .000408248. Compare after mapping by [[1,m],[0,s]]. At 45000.13+Z the raw error .001369 exceeds 3.35 SE. Even .001 SE requires over 3300-fold improvement. QR leaves <7e-13 coefficient and <5e-9 curve error with one and 61 tiles. The [public trial](probes/stable.txt) needs no true means. The largest standardized slope or endpoint gap was 1.19e-10. This supports retaining the interval. No new calibration claim.

### 2. Which routes reach it?

| Route | Disposition and witness in §4 |
| --- | --- |
| point treatment, conditional difference and log ratio, continuous quadrature and lazy tiles | covered T1–T4, T7 |
| CTMLE, DRTMLE, one-step starts, retarget and assessment | same declared design and corrections, covered T4, T8. No change to selection or reduction |
| observation, arm and node weights, zero rows, empty cells | covered T2,T5,T6. No positive support still refused or omitted by existing guards |
| strata and their per-stratum alternations | covered T4,T5. Retain stratum in error and exception type |
| folds, stacked and fold-evaluated estimates, repeats | covered T5. A missing direction, weightless fold or unsupported update keeps the existing refusal or omission |
| clusters, cluster deletion, survey refits and bootstrap, derived contrasts | covered T5,T8. Linearized variance has no refit. Keep existing unsupported combinations refused |
| longitudinal pooled fit, SDR, IPSI, hazard, blip with and without prefix | covered T6. Nonfinite link optima still meet existing refusal |
| saved fits and replay | covered T8. No new call to a user function on load |
| one-value outcomes, nonconvergence, true rank loss | existing class and boundary rules untouched, T2,T4,T6 |
| nonprojection estimands, structural nested equations, unrelated learner ranks | untouched, no shared gate |

**How often a report includes a rescue.** [Screen and public fits](probes/reports.py), [output](probes/reports.txt). Additive point MSM, 20 Gaussian modifier samples per cell (388–407). Conditional on the parent passing raw, count reports with at least one changed rank decision. Screen the 60 iid resamples from seed 0, 20 JK1 columns retaining all rows, and five validation slices from seed 0. This is a rank panel, not 20 full survey runs. The standardized control has 0/20 for each report at each n. Kelvin SD .5, birth and calendar year each have 20/20 parent refusals at both n, so no old reports. Use SD 1 below.

| n | origin | bootstrap | JK1 | folds | maximum absolute endpoint move / old bootstrap SD |
| --- | ---: | ---: | ---: | ---: | ---: |
| 300 | 305 | 15/19 | 0/19 | 13/19 | 1.101 |
| 300 | 310 | 16/16 | 0/16 | 13/16 | .564 |
| 300 | 315 | 12/12 | 0/12 | 12/12 | 1.515 |
| 1200 | 305 | 4/20 | 0/20 | 7/20 | .222 |
| 1200 | 310 | 12/20 | 0/20 | 11/20 | .397 |
| 1200 | 315 | 12/12 | 0/12 | 11/12 | .448 |

[Moves](probes/moves.py), [rows](probes/moves.txt) fit all 71 affected bootstrap reports, take old percentiles on the raw-pass subset of the same draws and divide the larger absolute difference by their sample SD. Columns are n, origin, seed, recovered count, move, old pair, new pair and CPU seconds. [Three direct pairs](probes/paired.txt) check the reconstruction. [Main refits](probes/main-refits.txt) also show a previously withheld stratum interval returning when losses fall from 42 to 18 of 60, with the same change in the selecting contrast. A public JK1 with 40 columns keeps −.03923007440532007 and its interval exactly. Replicate weights keep every row (`data/causal_data.py:2080-2086`). This result does not cover deletions.

### 3. Which inputs could break it?

1. **Resample selection**, n=300, 315+Z, seed 405. Recover 16/60. Lower limit −.150471 becomes −.230999, 1.51544 old SE. Seed 398 at 305 recovers 29, upper −.003101 becomes .072555. [Direct pairs](probes/paired.py) keep all 44 and 31 survivors respectively and identical analytic results. Name both in the PR.
2. **Censoring before node 3**, exact law Q. A naive adapter lost a 1e-12 feature product and mixed correction coordinates ([negative control](probes/routes.txt)). Returning the scores before correction and scaling the products restores both extremes. [Local fold trial](probes/prefix.py), [output](probes/prefix.txt), calendar year, two folds, differs by 1.651e-10 from enumerated coefficients and 6.781e-8 from the standard corrected curve. [Other routes](probes/blipcheck.txt) have maximum longitudinal and hazard curve errors 3.49e-11 and 2.07e-9.
3. **Near the cut**, 49999 SD passes and 50001 fails. [Limits](probes/limits.py), [output](probes/limits.txt). Exact, 1e-7 noise and six-place rounded copies each fail at 25/25 scales with one message, .001 noise passes 25/25. A 128 KiB tiled continuous fit gives .255787 [.143834, .366592] per SD, endpoint gap ≤6.41e-12, curve gap ≤6.23e-10, standard control byte-identical.

### 4. What ends the row?

No change if the exact-law or unit controls fail after implementing this rule, a genuinely unidentified direction slips through, an unchanged computation moves, or correct ordinary inference or support is lost. Stop for a new theorem or an unresolved study verdict. Return the paired numbers and options. Do not weaken the cut, remove intervals, reclassify fits or reopen the [refit decision](decision.md).

## 3. Code

Use private helpers. Retain public signatures, including the None return from `check_projection_rank` and original behavior of standalone solvers called without admission. No user option. Search at base for `check_projection_rank`, `_MIN_RCOND`, `unidentified_terms`, `solve_projection`, `.project(`, `.jacobian` and the error class. The dispatch is part of the repair.

| Anchor | Edit or connection |
| --- | --- |
| `msm.py:185,210-242,1331-1338,1382-1391,1575-1609,1710-1741` | Factor private rank decision returning bool or raising. Public check delegates. Set private init-false bit on MSMSet in its existing check so replace recomputes. Keep precheck coarse and streaming |
| `msm.py:1176-1185,1779-1826,1860-1901,2046-2074,2160-2279` | Private dispatch on bit to old kernel or §2 tile wrapper. In quadrature_shift use each row set's coarse admission for both solves, factor each rule separately with its own weights. Preserve compact broadcast layouts and one-tile memory bounds, shrink rescue QR chunks to at most half the original tile rows, minimum one |
| `effect_modification.py:611-660,701-717,754-853`, `estimators/_strata.py:525-542,570-598`, `estimators/tmle.py:9245-9255` | Store evaluation bit privately. Return per-code bits from the stratum check and attach to the evaluated effect set. Pass code to private slice helper for stratum solves, including `estimators/targeting.py:1025-1070` and `estimators/tmle.py:12138-12154`. Keep independent fold logic in §2. Use the same QR helper around both project kernels. Leave transformed reduced-span designs unflagged |
| `estimators/_projection_rank.py:196-224,327-348,439-466`, `estimators/tmle.py:8991-9007,10955,12152` | Keep other tests, update stale unscaled comment. Preserve subset attempt, change its residual scale-only explanation to “the terms {list(model.terms)} are collinear or nearly so in {fold}” |
| `estimators/tmle.py:6137-6193,12199-12205`, `targets/base.py:539-548,681-711`, `inference/influence.py:6940-6975,7117-7151,7374-7453` | Pass private MSM bit through TargetContext to dense and lazy projection dispatch. Keep public msm_coefficients as the unflagged entry to its private implementation. Effect path already receives the set. Retain declared Jacobians for all curve, offset and leverage consumers |
| `longitudinal/msm.py:284,306-316,1044-1063,1181-1191,1550-1587`, `longitudinal/hazard.py:4581-4606,5050,5186,6204-6227` | Same init-false bit on RegimenMSM. Dispatch for iterated means, transformed cells and every MSMTargets.project, including trials in the hazard walk. Keep distinct cause blocks. Check unseen-history loadings at `longitudinal/unseen_history.py:388` |
| `longitudinal/blip.py:573-593,694-784,838-904,1336,1394-1424,1450-1454,1551-1574,1663-1685,1748-1782,2130,2203` | Carry history bit per node from evaluation into readout and prefix closure. Update planning unpack too. Keep subpanel design in declared units. Map each slot, contrast and cause independently as §2 |
| `longitudinal/_prefix.py:413-445,478,546-592,615-662` | Private scaled branch only on history rescue. Feed raw fold targets to training as specified and convert output for stitching. Keep original scale on public record |
| `validation/refute.py:1904-1936`, `sensitivity/missingness.py:1238-1244` | Pass saved bit to projection dispatch. For the identity reference operator on rescue solve its normal equations with the same R factors and original RHS, then apply the existing zero test in declared coordinates |
| `estimators/tmle.py:5645-5660,6463-6499`, `inference/bootstrap.py:230-255,872-883,1016-1073` | No algorithm edit. Same draws, error subclasses, half rule and counts. Document them |

The [prototype](probes/trial.py) recomputes the gate for its fixtures and uses a short message. [Blip adapter](probes/blipcheck.py) injects feature coding only and tests a single contrast. The build must use the actual gate bits, full §1 wording, independent training inputs, full PrefixFit restoration and all block layouts above. No runtime patching.

## 4. Tests

Add `tests/unit/test_projection_units.py` and `tests/unit/test_longitudinal_projection_units.py`. Keep old controls and thresholds. Use named absolute floors in standardized coordinates. Compare every term by the full linear map, including interactions, and curves row by row. For inference compare the appropriately transformed contrast with its covariance, never combine marginal endpoints as if independent.

- **T1.** Recreate the four-atom law at 1200 and 60000, one and 61 tiles. Require error ≤1e-9 for coefficients and ≤1e-7 for curves. Check SE against .1/√n under the population convention. Force raw solve to expose the hard case. Drop the intercept translation and transpose the curve map separately, each must fail.
- **T2.** [Limits](probes/limits.py), every integer exponent −12 through 12. Copy, constant, all zero, noise 1e-7 and round(2Z,6) fail with one full message per axis. Noise .001 passes. Assert type, terms, axis and equality across units. Check empty, nonfinite, nonpositive diagonal, 49999/50001, diagonal [1,1e-10] raw equality and the separate strict preflight boundary. Use an indefinite estimated matrix with diagonal (1,1e12), off-diagonal 2e6 to kill a singular-value-only fallback. Remove positive weights from every varying row and restore just one. A skipped mask must change the verdict.
- **T3.** Repeat [public examples](probes/reproduce.py) with scaled nuisance inputs. Require usual value, interval, label and warning behavior at all three origins and 1e±8,1e±12. Standardized slope and limits within 1e-8, curves within 1e-7. [Known links](probes/links.py) at η=.2+.3Z with unequal weights and zero rows check log, logit and log ratio against (.2,.3), within 1e-9. Perturb Qt alone and omit the total in the ratio derivative to expose wrong sign and weight.
- **T4.** [Continuous fixture](probes/limits.py), large and 128 KiB tiles, nonuniform h, by-row and broadcast, doubled rule, distinct coarse and fine predictions. Check shift and both vectors against independent weighted stacks, include a last short tile. Mutate away first tile, fine mass and residual at initial fit separately. Check convergence flags against a forced iteration limit. Include stratified log ratio, DR corrections nonzero in both arms, CTMLE and one-step. Keep the public declaration and memory tests.
- **T5.** Adapt `tests/unit/test_projection_fold_rank.py:442-453,892-904` from false loss to recovery, including retarget. Keep genuine rare-level, zero-fold, half and all-lost controls. Use [reports](probes/reports.py) and [pairs](probes/paired.py) with clustered, zero-weight and repeated settings. A rank failure in repeat two must still suppress the combined fold report. Check derived bootstrap limits, kept indices, counts and warning. Swap pooled and slice bits to make the fold-only and stratum-only witnesses fail. Check a one-class binary outcome still refuses and a continuous constant outcome keeps its boundary status.
- **T6.** [Routes](probes/routes.py), [mapping](probes/blipcheck.py), [prefix](probes/prefix.py). Exercise actual feature declarations as well as isolated recoding. Compare hazards to `tests/unit/test_hazard_msm.py:279-288` with its independent derivative, include wrong-hazard targeting, two causes, pooled regimens, weighted cells, SDR/IPSI and a nonconvergent link. On P and Q require ≤1e-8 coefficient and ≤1e-7 curve error, ordinary and corrected, and unchanged inference status. Include two folds, multiple slots and levels, a prefix-only rescue, and a singular prefix despite observed rank. Perturb a held-out history with admission fixed and check its training fit. Kill mutations dropping κ, reversing the reference, losing the off-risk term, using subpanel mass, transposing the upper triangle, substituting the observed Gram, or feeding coded scores to declared loadings. Retain the nonzero controls in `tests/unit/test_blip_projection_prefix.py:555-609,706-746`.
- **T7.** On a frozen pass panel use a spy that raises on any entry to fallback or QR. Compare to main on the same numerical stack by dtype, shape and bytes for all estimates, fitted predictions, curves, covariance, limits, draws and scores, plus exact labels, counts and warnings. Include a raw pass whose solve weights alone fail raw, an independently rescued sibling, and the successful refits inside a changed report. No cross-version float snapshots.
- **T8.** Save/load, select and mix coefficients, run truncation replay, fixed-null refutation, missingness tilt, cluster deletion, JK1 and bootstrap. Check replay against fresh results, the reference operator against direct weighted projection and the loading variance against a literal contrast of unit curves. Include `tests/unit/test_replicate_projection_fits.py:365-432` and an unsupported refit combination. Flip the bit on reload and drop the changed draw from a contrast as negative controls.

## 5. Studies

**No new study and no rerun identified.** Same targets, estimators, variance formulas and labels. Existing evidence is not being used to certify a larger method family. Exact identities and paired regressions test this numerical repair. No new gate, comparator, law, replication budget, power claim or runner shard.

[Registry screen](probes/studies.py) reads 250 registrations via `tests/studies/evidence/registry.py:121-141,610`, their manifests and tracked S entries. [Inventory](probes/studies.txt) gives directory, count of missing files and source hits. The screen deliberately includes shared imports and scenario text. [Row counter](probes/count.py), [counts](probes/count.txt) read committed subject estimates, failure counts and report fields in batches. Separately [failure scan](probes/failures.py), [output](probes/failures.txt) finds 0 matching rank failures in 12,419 records in 34 available failure tables. A failed-replicates count on a property row alone does not identify its cause.

| Complete directory | Subject primary rows | Property rows | Rows flagged | Decision |
| --- | ---: | ---: | ---: | --- |
| tmle3_msm | 2400 | 46000 | 0 | unaffected |
| projection_methods | 2400 | 133200 | 0 | unaffected by X388 only |
| hazard_msm | 28800 | 153600 | 0 | unaffected |

Zero of 366400 subject rows have a reported failure, nonfinite estimate or matching rank/refit marker. These are output rows, not independent fits. The script also checks the producing modules for nested report options. No such option in the three studies. See `tests/studies/canonical_point_msm.py:190`, `point_msm_properties.py:145`, `projection_methods.py:536-550`, `canonical_hazard_msm.py:256`, `hazard_msm_properties.py:287`. The hazard pilot adds 106600 lines with no matching message. This is a committed-row screen, not a replay from individual design matrices.

**Partial checkout.** Each of the 65 positive missing-file entries in the inventory stands pending contrary evidence. These are possible hits, not 65 changes. No imputation of zero. In particular

- `projection_compositions` has 18 summary rows reporting bootstrap failure fractions, maximum zero (`tests/studies/projection_compositions.py:726-750`). The individual draws are absent.
- `replicate_thin_projections` has 47 property rows with no failed replications but missing inner rows. Its refit MSM uses JK1 and the jackknife deletes rows (`tests/studies/replicate_thin_projections.py:38-46,209-210`). Check both on a full checkout. `long_horizon_primary.py:104-105,187-195` excludes working projections from those bootstrap scenarios.
- The same limitation applies to `projection_thin_cells`, `blip_projection`, `blip_projection_ladder`, `ltmle_msm`, `lmtp_ltmle_msm`, `hazard_multinode`, the few-cluster studies and all other named inventory hits. Do not call a missing failure witness clean. No rank-related defect in a published verdict found. Outside the screen no change identified.

In the build repeat the count on available full data, trace any flagged failure to its gate, and reconstruct unrecorded nested decisions from study seeds where needed. Record the per-study judgement in the PR. For movement alone add a Recorded before entry and note. Rerun in this row only to fix a study or if a verdict could be false, including a margin comparable to the change. If uncertain use a paired probe within two core-hours. Stop for sizing before any necessary rerun, keep declared sizes, diagnose red cells before changing anything and apply `guide/studies.md:243-301` without softening any control.

Timing from process CPU seconds. Inventory 50.625, counts 6.859, failures 1.469, together .0164 CPU-h. The 71-report panel took 103.219 seconds (.0287 CPU-h), direct pairs 7.078, lazy fit panel 11.672. One sequential smoke shard under .06 CPU-h for these checks, one numerical thread, within 8 hours on four cores and 14 GB. No study compute requested. Run from the shared parent with absolute tmle/src then tmle on PYTHONPATH, bytecode off. Run studies then count and failures, reports then moves and paired, trial, limits, links, blipcheck and prefix separately. Moves appends completed keys and resumes.

## 6. Plots and assessment

No added result class, fitted method, engine, family, estimand, option or support-key value. No KINDS or plot matrix addition. All plots, validation and sensitivity operations still read the same declared arrays, covariance, counts and statuses. Refit operations follow the same gates, including the two direct projection callers in §3. T8 exercises saved and fresh paths. Draw a recovered bootstrap interval and keep the existing refusal for a truly withheld one.

## 7. Docs

Under `docs/technical-reference/` edit `msm-projections.md:38,388-390,559-599` for the two gates, units, separate update condition, folding and an example in kelvin with per-degree interpretation. Include birth and calendar years, and why an origin much farther away can still fail. Update `blip-projections.md:143-181,295-303` for the separate estimated matrix and scaled component fits. Update `inference.md:3445` and `inference/bootstrap.py:178-185` with this sentence.

> A resample that identifies the terms after column scaling counts as a successful refit if the rest of the fit succeeds, so fewer draws may be dropped and a bootstrap interval may move or become available.

Update the rank and solve docstrings and the obsolete fold comment. Explain that users choose and validate learners, with links to validation tools if learners are discussed. No X388 heading in `docs/roadmap.md`. No roadmap removal. Name the changed parent, stratum, fold, contrast and refit examples from §2a in the PR, including the interval that crosses zero.

## 8. Order and dependencies

1. Independent plan challenge on this revision before library changes. Repeat after a rule change. Stop with an unresolved blocker after round two.
2. Land admission, dispatch, point and tile tests together, then the longitudinal, hazard and blip connections and tests. No intermediate release with just admission. Keep X356's reduced-term ordering and mapping separate, rebase on it if it lands first and rerun joint controls.
3. Complete T7–T8, evidence screen and docs. Use targeted tests here, static checks and the full suite in a full checkout, including docs impact and memory tests. Independent review of the finished change before any study launch.

## 9. Open questions

None requiring an owner choice. Keep the decided treatment of rescued refits even when the interval crosses zero. The remaining evidence gap is missing inner study data. Keep the existing verdicts unless the full-data check supplies a rerun reason.

