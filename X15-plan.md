# X15 plan: Known treatment mechanism (rev 2)

Row X15, priority 1.10, readiness "source audit". Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15`,
branch `agent/beta-x15`, base origin/main `f71548ce`. Planner: opus. Rev 1 is saved at
`_x15_plan_rev1.md`; the review is `X15-plan-review.md` (23 findings). Rev 2 adopts every finding
and the orchestrator decisions (LTMLE in scope, no X29). See "Review disposition" at the end.

Implementation starts only after X8, X24, X25, X27, F1, X12 and X13 have all merged (X13 last).
X12 renames `shifts=` to `policies=`; every X15 message uses X12's names.

---

## 0. What exists today (audit of `f71548ce`)

| surface | known mechanism today | evidence in code |
| --- | --- | --- |
| `TMLE.fit` | none. Always fits `treatment_learner`. The only workaround is a learner that returns the design (the `KnownTreatment` class in `tests/unit/test_stratified_influence_exact.py:32-42`) | `estimators/tmle.py:1060`, `_fit_nuisances` 2844 |
| `DRTMLE.fit(treatment_probabilities=)` | `(n,)` binary (P(A = levels[1])), `(n, K)` level order, or a mapping level -> array. Checks: shape, finite, strictly in (0,1), rows sum to 1 (atol 1e-12), every arm named. Stored on the fitted estimator copy (`drtmle.py:574`) | `drtmle.py:547-575`, 902-1000 |
| DRTMLE refusals | complete data (`drtmle.py:1226-1233`), `n_bootstrap=` at every guard (1234-1242), missing treatment (`composite.py:432-437`) | |
| DRTMLE known path | `fit_treatment=known is None`, then `replace(base, propensity=known)`; resolved `g_bounds` apply; `reduced_crossfit="nested"` refits `g` in `fit_inner_designs` (`_nuisance.py:1418-1505`) | `drtmle.py:801-829` |
| route selection | `missing_data_route` reads `_treatment_probabilities` by `getattr` on any estimator (`composite.py:117-127`) | |
| `randomized=True` | DRTMLE: estimates `g`, selects Díaz & van der Laan (2017) on `delta=`. `PointTreatment(randomized=True)`: licenses an empty adjustment set; `g` is estimated | `drtmle.py:398-408`, `study.py:445-490` |
| study API | `DRTMLEMethod.treatment_probabilities`, forwarded at `study.py:2899-2900` | `methods.py:927-928` |
| refit-on-modified-data readers | placebo `with_treatment` (`refute.py:2086`), data subset (`refute.py:2145`), bootstrap `data.subset` (`inference/bootstrap.py:94-106`), simulated confounding `with_treatment` (`sensitivity/simulated_confounding.py:938`), `requires_replay="refit_nuisances"` slots (`assessment.py:378, 427, 3838, 3859`) | none of them can see an estimator-held array |
| `CausalData.subset` / `LongitudinalData.subset` | `replace(self, ...)` with an explicit field list (`causal_data.py:938-975`, `longitudinal/data.py:664`). A new row-aligned field that is not listed stays full length | trap for finding 13 |
| learned rule | `_blip` and `_learned_rule_regimes` read `nuisance.outcome` only (`interventions/learned.py:223-262`) | |
| `CTMLE` | `fit_treatment=False` staging, then selects `g` | `ctmle.py:877` |
| `LTMLE` | `fit_mechanism` fits every node's treatment and censoring model; `Mechanism` holds regimen-evaluated factors, `*_by_fold` slabs and `*_observed` matrices; the clever covariate is nonzero only on regimen-consistent at-risk rows | `longitudinal/sequential.py:194-307, 659-760` |

Comparator facts (read by the reviewer in the pinned containers):

| comparator | known-`g` argument | behavior that matters | X15 use |
| --- | --- | --- | --- |
| R `tmle` 2.1.1 | `g1W=` | `g1W.total <- .bound(g1W * g.Delta, c(gbound, 1))`, lower-only; ATE/RR/OR use `g1W` unchanged after the bound. ATT/ATC trim rows, recalibrate `g1W` by an offset GLM (or an SL refit), and `oneStepATT` fluctuates `g` and `Q`, with a g-weighted plug-in and `gbound.ATT` = the n-based value. `B=` bootstraps with `g1W` fixed and indexed by `b.rows` | binary pairing: ATE/RR/OR at correct and wrong `Q̄`; ATT/ATC at correct `Q̄` only, construction difference declared |
| `tmle3` 0.2.0 at `ed72f8a` | `LF_known$new(name, mean_fun, density_fun, type = "density")` | no default bound; `density_fun(task)` returns predictions (packed via `sl3::pack_predictions` for categorical `A`); the likelihood must be built by hand (`LF_emp` W, `LF_known` A, `LF_fit` Y); row mapping through the task's row index or an id node; `Param_ATT` updates `A` | multi-arm TSM and ATE contrasts only |
| `drtmle` 1.1.2 at `538a3a2` | `gn=` list in `a_0` order | lower-only floor at `tolg`, no renormalization; `gn_se <- gn`; `gnStar` starts at `gn` and `fluctuateG` moves it under guard `"Q"`; `Qn` stays cross-validated under `cvFolds` | complete-data pairing at each guard, `tolg` below `min(g0)`, runner asserts nothing binds |
| `ltmle` 1.3-0 | `gform` numeric `(n, numACnodes)`; `ltmleMSM` takes `(n, numACnodes, numRegimes)` | entry (i, j) = P(A node j = 1, or C node j uncensored, given following abar up to j); requires `deterministic.g.function = NULL`; a 3-D array unless `variance.method = "ic"`; `CalcCumG` bounds the cumulative product at `gbounds` (default `c(0.01, 1)`) | LTMLE pairing, `variance.method = "ic"`, explicit `gbounds` so nothing binds |
| `ctmle` 0.1.2, `ctmle3` 0.1.0 | none (`gn_candidates` with one candidate is TMLE) | | refuse |
| `lmtp` 1.5.4, `npcausal` | none | | no pairing |

---

## 1. Scope, contract, DoD, parity

### 1.1 Scope

The mechanism is declared on the **data**, not on the estimator (finding 13). Every reader that
subsets or reindexes rows carries it by construction. Every reader that rewrites the treatment
drops it.

| path | status after X15 |
| --- | --- |
| `TMLE` in sample: arm means, ATE, RR, OR, contrasts, PAR/PAF, ATT, ATC, arm MSM, `interventions=` (Static, Rule, known Stochastic), `strata=`, `id=`, `delta=`, `intermediate=` (CDE), `weights=` (condition below) | supported |
| `TMLE(cross_fit=True)`: pooled, `targeting_scheme="fold"`, `cv_evaluation=True` | supported |
| `learned_rule=` | supported (finding 11) |
| `incremental=` | supported by internal translation to a known stochastic regime (finding 16) |
| `n_bootstrap=` (TMLE, DRTMLE, LTMLE) | supported; each replicate reads the known values of its own rows (finding 14) |
| `DRTMLE` complete data, every guard and reduction, in sample and `cross_fit=True` | supported (shipped refusal lifted) |
| `DRTMLE reduced_crossfit="nested"` | supported (finding 12) |
| `DRTMLE evaluation=` | supported when the companion data declares the same mechanism columns; refused otherwise |
| `DRTMLE delta=` | shipped; moves to the data carrier |
| `LTMLE`: known treatment at every node, known censoring at every node, either alone or both; static, dynamic and stochastic regimens; MSM; cross-fitted; clustered; survival and competing risks | supported (section 2.6) |
| multiplier bands, `retarget`, truncation curve, MNAR tilt, refutations, simulated confounding, replay | supported per the reader rules of 2.4 |
| refused | `CTMLE`; continuous treatment and `policies=` (point and longitudinal); `treatment_delta=` (TMLE and DRTMLE); `screen_treatment=True` (as `ValueError`); `evaluation=` without companion mechanism columns |

### 1.2 Contract (base results, locators, steps, inherited conditions)

The implementer reads each source first-hand and records the locator in `docs/references.md`.
Section numbers come from the published version. For Moore & van der Laan (2009), confirm the
PMC2857590 manuscript sections against *Stat Med* 28(1):39-64, doi:10.1002/sim.3445.

| claim | base result (locator) | step | inherited conditions |
| --- | --- | --- | --- |
| C1. With `g = g0` known, the TMLE is consistent for any limit `Q̄∞`. The remainder `P0[(g - g0)/g · (Q̄ - Q̄0)]` is identically zero, so the IC is exactly `D*(Q̄∞, g0)` | Moore & van der Laan (2009), Section 2 ("always consistent whatever the estimator for Q") | published directly; known `g` is the degenerate estimator `g_n ≡ g0` | `Q̄_n -> Q̄∞` in L2; Donsker in sample, or the cross-fitting conditions in `cv-tmle.md`; `g0` bounded away from 0 by design |
| C2. Reported curve = the ordinary curve formula at `g0`. It is the exact IC, so the Wald SE is not conservative. Its variance is at least the efficiency bound, with equality iff `Q̄∞ = Q̄0`. For the ATE family the bound is the same whether `g` is known or not | Moore & van der Laan (2009), Section 5 ("not conservative" with the true mechanism); Hahn (1998), *Econometrica* 66(2):315-331, Theorems 1 and 2 compared | linearity and the delta method for contrasts, RR, OR, PAR/PAF (shipped transforms) | as C1 |
| C3. If `g` is estimated by maximum likelihood in a **parametric model that contains `g0`** (for example logistic regression on the randomization strata), the estimator's true variance is at most the known-`g` variance, and the reported `D*` SE is conservative when `Q̄` is wrong. With a data-adaptive `g` learner and a possibly wrong `Q̄`, the TMLE need not be asymptotically linear (Benkeser et al. 2017); the docs then route the user to the known array or to `DRTMLE` | Moore & van der Laan (2009), Section 4.2 (Simulation 3, Table IV) and Section 5; Tsiatis, Davidian, Zhang & Lu (2008), *Stat Med* 27(23):4658-4677; van der Laan & Robins (2003) only if the implementer reads the theorem number first-hand | documentation claim; no new curve | parametric MLE `g` model containing `g0` |
| C4. ATT/ATC with known `g`: the shipped plug-in (the empirical treated mean of `Q̄1* - Q̄0*`) has remainder zero. With `p = P(A = 1)`: `P0[A(Y - Q̄1)] = P0[g0(Q̄1,0 - Q̄1)]` and `P0[(1-A) g0/(1-g0) (Y - Q̄0)] = P0[g0(Q̄0,0 - Q̄0)]`, so the ATT score equation and the plug-in give `ψ̂ - ψ0 = (Pn - P0) D*_ATT(Q̄∞, g0)` up to the empirical-process term. The shipped curve is the exact IC. It is not the known-score efficient curve: Hahn (1998) Theorem 2 gives a smaller ATT bound when the score is known | shipped ATT contract (`point-treatment-tmle.md`, "Conditional-population effects"); Hahn (1998), Theorem 2 | published directly (shipped estimator at a degenerate `g_n`); no verdict entry | as C1, plus positivity at the reference arm within the conditioning population |
| C5. Complete-data `DRTMLE` with a known `g` is Theorem 1 at `g_n ≡ g0`; the `I(g = g0)` branch holds by declaration. Under guard `"Q"` the fit still fluctuates `g*` along `Q_r/g` (equation 9), so `g*` moves off `g0` on purpose. Its curve `D* - D_A - D_Y` is the curve of the estimator that fluctuates a known `g`. It is not the known-`g` TMLE curve. `drtmle` does the same with `gn=` | Benkeser, Carone, van der Laan & Gilbert (2017), *Biometrika* 104(4):863-880, Theorem 1; pinned `drtmle` `gn=` control flow | published directly | Theorem 1 score and remainder conditions; `R_{g,n}` is trivial at `g0`. The fluctuated `g*` keeps the shipped truncation |
| C6. `incremental=` with a known `g`: the target `E[Σ_a q_δ(a | W) Q̄(a, W)]` with `q_δ = δ g0 / (δ g0 + 1 - g0)` is a known stochastic regime. In the model with `g` known, the tangent space has no `g` scores, so the curve is the shipped `Stochastic(density_kind="known")` curve: the incremental curve without its mechanism term `∂m/∂g · (A - g)` | Kennedy (2019), *JASA* 114(526):645-656, the IPSI EIF; the shipped `Stochastic` contract | plug-in of a known function; the projection of the full-model EIF off `T_g` | positivity of `g0` on the arms `q_δ` charges |
| C7. LTMLE with every treatment and censoring factor known: the ICE-TMLE remainder is a sum of terms, each with a factor `(g_{1:t} - g0_{1:t})`, so it is zero and the IC is `D*(Q̄∞, g0)`. With known treatment and estimated censoring, the usual double-robust conditions apply to the censoring factor only | van der Laan & Gruber (2012), *Int J Biostat* 8(1), the LTMLE remainder; Petersen, Schwab, Gruber, Blaser, Schomaker & van der Laan (2014), *J Causal Inference* 2(2):147-185 (`ltmle`, `gform`) | published directly; known factors are degenerate estimators | the shipped LTMLE conditions for every estimated factor; positivity of the cumulative known product on regimen-consistent rows |
| C8. Weights: with `weights=`, the declared array is the mechanism of the weight-tilted law. It equals the design mechanism when the weights depend on `W` only (survey and transport weights) | the shipped weighted-law contract (`data/weighting.py`); C1 under the tilted law | the declaration is a user assertion, like the array itself | weights a function of `W` for the design reading; `weights_estimated=True` keeps its shipped rules |

No step needs a new limit theorem, and no source records a step as open. Every in-scope cell
qualifies under Eligibility. C6 is the one step that is a projection rather than a direct
citation; record it in `natural-extension-verdicts.md` as a known-weight chain-rule step.

Candidate follow-up (record in the roadmap, do not ship): the efficient known-score ATT/ATC, the
g-weighted plug-in `Pn[g0(Q̄1* - Q̄0*)] / Pn[g0]` with IC
`[A(Y - Q̄1) - (1-A) g0/(1-g0) (Y - Q̄0) + g0(Q̄1 - Q̄0 - ψ)] / p`. The same algebra gives it a
zero remainder. `tmle3`'s `Param_ATT` already uses the g-weighted plug-in.

### 1.3 Definition of done

- One data carrier (`KnownMechanism` on `CausalData`, `KnownNodeMechanisms` on `LongitudinalData`).
  One parser, one bounds rule, one record field (`TMLEConfig.treatment_mechanism`, and its LTMLE
  counterpart), and one refusal set. The complete-data DRTMLE refusal and the bootstrap refusal are
  removed.
- Each remaining refusal has a pre-fit test that pins its exact message, and a spy learner asserts
  zero `fit` calls.
- The exact-law, witness, mutation, reader and study-API tests (3.1-3.5) pass. The R pairings and
  the registered study (3.6) pass, or each red cell is routed by the declared policy.
- Docs, evidence row, validation-grid row, method-evidence page, refusal taxonomy, DR-TMLE pages,
  LTMLE pages and roadmap are updated. Fast suite, ruff (whole tree), mypy, prose ledger and
  `nox -s docs` pass.

### 1.4 Parity table (target state)

| capability | tmle (R) | tmle3 | drtmle | ltmle | cleverly after X15 |
| --- | --- | --- | --- | --- | --- |
| known `g`, binary TMLE, ATE/RR/OR | `g1W=` | `LF_known` | `gn=`, `guard=NULL` | n/a | yes |
| known `g`, ATT/ATC | `g1W=` (recalibrated, g fluctuated) | `Param_ATT` (updates `A`) | no | n/a | yes, shipped construction at fixed `g0` (C4) |
| known `g`, multi-arm | no | `LF_known` | `gn=` per `a_0` | n/a | yes, `(n, K)`, mapping or column mapping |
| known `g`, CV | no | CV spec | `cvFolds` + `gn=` | n/a | yes, every CV shape |
| known `g`, DR-TMLE complete data | n/a | n/a | `gn=` + guard | n/a | yes (C5) |
| known `g`, missing outcome | `g1W=` + `Delta` | yes | `gn=` (joint) | n/a | TMLE yes (new); DRTMLE shipped |
| known `g`, bootstrap | `B=` (targeting-only) | no | no | no | yes, full refit with the carried mechanism |
| known `g`, incremental | no | no | no | n/a | yes, through the known stochastic regime (C6) |
| known node `g` and censoring, longitudinal | n/a | n/a | n/a | `gform` | yes (C7) |
| CTMLE with a known `g` | n/a | n/a | n/a | n/a | refused (no selection left) |

---

## 2. Design

### 2.1 Public surface

- Point treatment: `CausalData.from_frame(..., treatment_probabilities=None)` and
  `TMLE.fit(..., treatment_probabilities=None)` (the fit keyword forwards to `_prepare`). Accepted
  forms:
  - a mapping level -> **column name** (new, preferred in a frame);
  - a mapping level -> `(n,)` array (shipped);
  - an `(n, K)` array in level order (shipped);
  - an `(n,)` array at two arms, read as P(A = levels[1]) (shipped).
  When `data` is already a `CausalData`, the fit keyword is refused if the data already carries a
  mechanism (`ValueError`, "declared twice"). Otherwise it is attached with `with_known_mechanism`.
- `DRTMLE.fit` loses its override and inherits `TMLE.fit`. `DRTMLE.randomized` is unchanged.
- Study API: the declaration moves to the design, because it is design knowledge and applies to
  every method. `PointTreatment(..., treatment_probabilities=None)` takes the column mapping (or the
  `(n,)` / `(n, K)` arrays). `DRTMLEMethod.treatment_probabilities` is deleted (no compatibility
  shim), and `study.py:2899-2900` is deleted. When the design declares a mechanism,
  `CollaborativeTMLEMethod` is refused at identification.
- Longitudinal: `LongitudinalData.from_frame(..., treatment_probabilities=None, censoring_probabilities=None)`
  and the same keywords on `LTMLE.fit` and on `LongitudinalTreatment`. See 2.6.
- `screen_treatment=True` with a declared mechanism raises `ValueError` (conflicting arguments).

### 2.2 Data carrier

- `KnownMechanism` frozen dataclass in `cleverly/data/known_mechanism.py` holds `values (n, K)` in
  arm-code order, `source` (`"array"`, `"mapping"` or `"columns"`) and the column names when
  given. It is built by the moved parser (`_known_treatment_probabilities` and
  `_probabilities_from_levels`, messages unchanged except that "treatment_probabilities" stays the
  keyword name).
- `CausalData.known_treatment: KnownMechanism | None = None`. **Add it to the explicit field list
  of `subset`** (`causal_data.py:938-975`). Also carry it through `with_extra_covariate`. Test:
  `subset` of a declared data set slices the mechanism, and a bootstrap replicate's mechanism
  equals `values[index]`.
- `with_treatment` (placebo and simulated confounding) returns data with `known_treatment=None`. A
  permuted or simulated treatment has a different mechanism, and the refit estimates it. The
  refutation report records "known mechanism dropped; re-estimated" for each test that does this.
  A test pins it.
- The column form is resolved at `from_frame`: the columns are read and checked, and they are
  excluded from the default covariate set (`covariates=None` would otherwise adjust for them).
- `fit_nuisances(...)` reads `data.known_treatment`. When it is set, `fit_treatment` is false
  and the propensity is `KnownPropensity(Propensity)`, a marker subclass. `fits_treatment` stays
  True. `NuisanceEstimates.treatment_mechanism` and `TMLEConfig.treatment_mechanism`
  (`"estimated"` or `"known"`) are recorded; a saved result keeps the config. Register the new
  classes in `estimators/serialize.py`.
- `fit_inner_designs` (nested reductions): when the propensity is a `KnownPropensity`, each inner
  propensity is the known one and the treatment refit is skipped (finding 12).
- `missing_data_route` (`composite.py:117-127`) reads `data.known_treatment` and applies only to
  `DRTMLE`. A `TMLE` with `delta=` and a known mechanism is the ordinary missing-outcome TMLE.
- Summary and `to_frame` print "treatment mechanism: known (declared)". The positivity warning says
  "known" where it says "estimated" today.

### 2.3 Influence curve choice

| fit | reported curve | status | claim |
| --- | --- | --- | --- |
| TMLE (any supported target group), known `g` | ordinary curve at `g0` (exact IC) | ordinary | C1, C2 |
| TMLE, estimated `g` (shipped) | ordinary curve at `ĝ`; conservative under a wrong `Q̄` when `ĝ` is parametric MLE containing `g0` | ordinary | C3 |
| TMLE ATT/ATC, known `g` | shipped ATT/ATC curve (exact IC, not known-score efficient) | ordinary | C4 |
| TMLE `incremental=`, known `g` | known-stochastic-regime curve (no mechanism term) | ordinary | C6 |
| DRTMLE complete, known `g` | `D* - D_A - D_Y` at the targeted collection | ordinary | C5 |
| DRTMLE `delta=`, known `g` | shipped Díaz & van der Laan curve | ordinary | shipped |
| LTMLE, known factors | shipped LTMLE curve at the known factors | shipped status table | C7 |

The docs give the user a choice table. A known array gives an exact interval for any `Q̄` learner.
Estimating `g` with a parametric model on the randomization strata gives a smaller true variance
with a conservative SE. A flexible `g` learner with a possibly wrong `Q̄` goes to the known array or
to `DRTMLE`. X15 ships no stacked parametric-`g` curve.

### 2.4 Readers and bounds

Bounds rule (finding 20). Before any learner runs, the fit checks each known value against
**every bound pair the fit uses**: the ATE-family pair, and the ATT/ATC pair (0.025 under `"auto"`)
when `att` or `atc` is requested. If any pair would move a known value, the fit refuses:

`"treatment_probabilities has {k} values outside the truncation bounds [{lo:.4g}, {hi:.4g}] (smallest {min:.4g}, largest {max:.4g}). Truncating a known design mechanism moves the estimate with no variance reason. Pass g_bounds=(lower, upper) that contains every known probability."`

- DRTMLE: the fluctuated `g*` is no longer the known mechanism, so it keeps the shipped truncation.
- LTMLE: the rule applies to the raw cumulative product on regimen-consistent at-risk rows (2.6).
- The truncation curve stays allowed and reports the moved fraction.
- Step 2 replays the committed inputs of the `drtmle_mar` study to confirm that the rule never
  binds there. If it binds, the defect rule applies: fix it and regenerate the study in this PR.

Reader table (step 3 confirms each row in code and writes the outcome to the progress file):

| reader | rule |
| --- | --- |
| `inference/bootstrap.py` (`data.subset`) | carried; each replicate uses `values[index]` |
| `refute.py:2145` subset refit | carried |
| `refute.py:2086` placebo, `simulated_confounding.py:938` | dropped and re-estimated; recorded in the report |
| `assessment.py` `requires_replay="refit_nuisances"` slots (378, 427, 3838, 3859) and `replayability` | replay reads the data carrier; bit-for-bit replay test |
| `retarget`, truncation curve, MNAR tilt, omitted-variable bound | read the cached `KnownPropensity`; the truncation curve labels its axis "known" |
| `variable_importance.py` | carried through `with_extra_covariate` or the column-drop path; audit which and test it |
| positivity and support reports | "known" wording |
| `learned.py` | unchanged (reads `outcome` only) |
| `fit_inner_designs` | known branch |
| DRTMLE `evaluation=` companion | needs `companion.known_treatment`; refused otherwise |

### 2.5 Refusals (after review)

| composition | error | message |
| --- | --- | --- |
| `CTMLE` (estimator, or `CollaborativeTMLEMethod` on a declaring design) | `CapabilityError` | `"CTMLE selects the treatment mechanism, and the data declares it known, so there is nothing to select. Fit TMLE or DRTMLE on the declared data."` |
| continuous treatment, `policies=`, or a continuous longitudinal node | `CapabilityError` | `"treatment_probabilities= gives arm probabilities, and a continuous treatment has a conditional density, not arms. A known density is not supported; fit without treatment_probabilities=."` |
| `treatment_delta=` on `TMLE` | `CapabilityError` | `"treatment_probabilities= and treatment_delta= are not combined. A missing treatment needs P(A = a | treatment recorded, W), which equals the design mechanism only when recording is independent of treatment given W, and the fit cannot check that. Fit without treatment_probabilities=."` |
| `treatment_delta=` on `DRTMLE` | `CapabilityError` | the same text. `composite.py:437` stops naming Díaz & van der Laan for a TMLE |
| `screen_treatment=True` | `ValueError` | `"screen_treatment= selects covariates for the treatment learner, and treatment_probabilities= replaces that learner. Drop one of the two."` |
| DRTMLE `evaluation=` without companion columns | `CapabilityError` | `"evaluation= evaluates every nuisance on an independent draw, and that draw declares no known treatment mechanism. Declare the same treatment_probabilities columns on the evaluation data, or drop evaluation=."` |
| a mechanism declared on prepared data and again at `fit` | `ValueError` | `"treatment_probabilities is declared twice: on the data and at fit. Declare it once."` |

Deleted refusals, with their tests and doc rows: complete-data DRTMLE ("only used with delta="),
`n_bootstrap=`, `weights=` (never shipped), `incremental=`, `learned_rule=`, nested, LTMLE.
Step 1 greps `tests/` and the RM37 refusal-text registry for every changed text, including
`composite.py:437`.

### 2.6 LTMLE design (finding 18)

- API. `treatment_probabilities` takes three forms:
  - an `(n, T)` array of P(A_t = levels_t[1] | observed past), when every node is binary;
  - an `(n, T, K)` array, when every node shares K levels;
  - a mapping node column -> per-node mapping level -> column name or array (preferred, and
    required for nodes with different level sets).
  `censoring_probabilities` takes an `(n, T_c)` array or a mapping censoring column -> column
  name or array of P(uncensored at t | observed past). Either can be given alone; known treatment
  with estimated censoring is the common SMART case. Values on rows not at risk at a node (censored
  earlier, or after an event) are ignored, and NaN is allowed there. NaN on an at-risk row is
  refused with the row count.
- Carrier. `LongitudinalData.known_treatment` and `.known_censoring`, added to the explicit field
  list of `LongitudinalData.subset` (`data.py:664`). The cluster-bootstrap override keeps them.
- Mechanism build. A known branch in `fit_mechanism` (`sequential.py:659`):
  - `treatment[t][label]` takes the known column at each row's **assigned** arm
    `plan.arm(time)`;
  - `treatment_observed[t]` is the known `(n, K_t)` matrix at the observed history (F1's
    stochastic node policies read it);
  - `treatment_by_fold[t][label]` and `censoring_by_fold` broadcast the known values to
    `(n_folds, n)` (X27's cross-fitted MSM, X25's clustered cross-fitting);
  - `censoring[t][label]` and `censoring_observed[t]` take the known retention probability;
  - diagnostics tuples are empty for known factors.
  This is correct because the clever covariate is nonzero only where the counterfactual history
  equals the observed history (`cumulative_with_unbounded`, `sequential.py:271-307`), which is
  `ltmle`'s `gform` semantics.
- Bounds. The refuse-if-moved rule applies to the raw cumulative product on regimen-consistent
  at-risk rows, against `g_bounds` (LTMLE default `DEFAULT_LTMLE_G_BOUNDS`). The message names
  `g_bounds` and the node where the product first crosses. Products of known factors fall fast
  (0.5 per node reaches 0.01 at about 7 nodes).
- `preflight_mechanism_support` still runs for estimated factors only.
- Refusals: continuous nodes; a stochastic or MTP intervention whose density reads an estimated
  mechanism (X12 names); `deterministic`-style overrides, if any exist in the merged code.
- Study API: `LongitudinalTreatment(..., treatment_probabilities=, censoring_probabilities=)`
  with column mappings.

---

## 3. Evidence

### 3.1 Exact-law construction (finding 19)

`tests/studies/known_mechanism_exact.py` builds a finite law with rational `g0` and `Q̄0`:
- `W2` in {0, 1} and `W1` on three points;
- `g0` in {1/4, 1/2, 3/4} by cell; three-arm cells in quarters;
- `Q̄0` in twentieths.

Rows are replicated as integers in exact law proportions, with each cell's `Y` split exactly, so
`Pn = P0` with no weights. The common denominator gives n = 4,800 (binary) and 9,600 (three arms).
A weighted variant uses population weights `w(W)` (C8). The tolerance follows from the fluctuation
solver: `|ψ̂ - ψ0| <= 10 · tol` on the scaled outcome, with the `tol` value recorded in the test. On
CI it is at least rtol 1e-12 (Linux ULP trap). The rev 1 attribution to
`test_stratified_influence_exact.py` is withdrawn; only its `KnownTreatment` learner is reused.

### 3.2 Exact-law tests (`tests/unit/test_known_treatment_mechanism.py`)

- E1. Wrong `Q̄` and true known `g`: arm means, ATE, RR, OR, ATT and ATC equal the truth. Run for
  binary and three arms, and for all four input forms. The forms give bit-identical results.
- E2. E1 under `cross_fit=True` with pooled, fold and `cv_evaluation=True`.
- E3. Complete-data `DRTMLE` at guards `()`, `("g",)`, `("Q",)` and `("Q", "g")`, with both
  reductions: the estimate equals the truth. The docstring states that the exact-law pass is
  trivial for the `"Q"` guards, because `Pn D_A = 0` at `g0` before any fluctuation. W5 covers it.
- E4. Known equals fitted. A `KnownTreatment` learner that returns `g0` gives the same point, curve
  and SE (rtol 1e-12) as the declared mechanism. Run for TMLE, CV-TMLE, DRTMLE (pooled and nested),
  `n_bootstrap=` with a fixed seed, and LTMLE.
- E5. The reported curve equals the analytic `D*(Q̄*, g0)`, written in the test from the targeted
  predictions, for arm means, ATE, ATT and ATC.
- E6. `delta=` on TMLE with a known `g`: the ordinary missing-outcome curve at `g0` and the fitted
  observation mechanism.
- E7. A learned-rule fit with a known `g` equals the `KnownTreatment`-learner fit (rtol 1e-12).
- E8. `incremental=` with a known `g` equals the hand-built `Stochastic(density_kind="known")` fit
  with `q_δ(g0)`. The curve has no mechanism term.
- E9. The weighted exact law with `w(W)` equals the truth of the tilted law.
- E10. LTMLE on a two-node SMART exact law: a wrong `Q̄` with a known treatment and no censoring
  gives the truth. A wrong `Q̄` with known treatment and known censoring gives the truth. Both
  arrays and mappings are tested.

### 3.3 Nonzero witnesses

- W1. Known vs estimated `g` differ. On one finite draw with an intercept-only treatment learner,
  a `W`-dependent `g0` and a wrong `Q̄`, the estimated-`g` estimate differs from the known-`g`
  estimate by more than 10 SE.
- W2. The curve depends on the array. Moving `g0` by 0.05 (renormalized) changes every treated
  row's curve value (max abs diff > 1e-3). For LTMLE, perturbing one node's array changes the
  cumulative clever covariate on the regimen-consistent rows of that node and later nodes.
- W3. `D_A` is nonzero. With a wrong `Q̄`, a known `g` and guard `("Q",)`, `max |D_A| > 1e-3`, and
  the SE differs from the `guard=()` SE.
- W4. The bounds rule fires. One value at 0.01 with `g_bounds="auto"` at n = 500 (auto lower bound
  0.0360) gives the pinned message; `g_bounds=(0.005, 0.995)` fits. ATT variant: a value at 0.02
  passes the ATE pair at n = 100,000 but fails the 0.025 ATT pair. LTMLE variant: a 7-node product
  at 0.5 per node fails against 0.01.
- W5 (finding 5, the M5 detector). On a finite sample with a wrong `Q̄`, a known `g` and guard
  `("Q",)`: initial `|Pn D_A| > 1e-3`, final `|Pn D_A| <= tolIC`, and `max |g* - g0| > 1e-4`.
- W6. Carrier. A bootstrap replicate's mechanism equals `values[index]`, and a subset refutation's
  mechanism equals the subset rows. A placebo refit has `known_treatment is None`, and the report
  names the drop.

### 3.4 Mutation controls (hash-verified backup first; one mutation process at a time)

| mutation | must fail |
| --- | --- |
| M1. The parser reads `(n,)` as P(A = levels[0]) | E1 (binary, unequal allocation) |
| M2. `fit_nuisances` ignores the carrier and fits the learner | E1, W1 |
| M3. A known value is truncated at the auto bounds without refusal | W4 |
| M4. The curve uses the learner `ĝ` while the point uses `g0` | E5 |
| M5. DRTMLE skips the `g` fluctuation when the mechanism is known | W5 |
| M6. The mapping form maps by position instead of by level | E1 (three-arm mapping) |
| M7. LTMLE reads the node array at the counterfactual arm on non-followers or at the observed arm instead of the assigned arm | E10, W2 |
| M8. LTMLE drops the censoring array (all ones) | E10 (known censoring) |
| M9. `subset` omits the carrier field | W6 |
| M10. `with_treatment` keeps the declaration | W6 |
| M11. The incremental translation keeps the mechanism term | E8 |

The PR body records each mutation's failing test.

### 3.5 Refusal, reader and study-API tests

- Each 2.5 refusal fires before any learner runs (a spy learner records zero `fit` calls), and its
  text is pinned.
- `PointTreatment(treatment_probabilities={...})` and `LongitudinalTreatment(...)` reach the fit.
  `CollaborativeTMLEMethod` on a declaring design is refused. The mechanism columns are not in the
  default covariate set.
- A replay of a known-`g` fit reproduces the estimate bit for bit. A saved and loaded result
  reports `treatment_mechanism == "known"`.

### 3.6 Registered study `known-treatment-mechanism`

The law is declared in `tests/studies/known_mechanism_law.py` before any run.
- Covariates: `W1 ~ N(0,1)`, `W2 ~ Bernoulli(0.5)` (the randomization stratum), `W3 ~ U(-1,1)`.
- Binary arm: `g0 = 0.25` when `W2 = 0` and `0.70` when `W2 = 1`.
- Three-arm cell: `(0.2, 0.3, 0.5)` and `(0.4, 0.4, 0.2)` by `W2`.
- Binary `Y`: `logit Q̄0 = -0.5 + 0.8 a + 0.9 W1 - 0.6 W1² + 0.5 W2 + 0.8 a W2 + 0.7 a W3`.

The `a·W2` term answers finding 21. The wrong `Q̄` is a main-terms GLM in `(a, W1, W2, W3)`, so it
omits `W1²`, `a W2` and `a W3`. Before registration, compute the population bias of
`estimated_g_wrong__q_wrong` (intercept-only `g`) by quadrature and record it. It must be at least
4 times the accuracy margin. If it is not, raise the allocation contrast (0.2 and 0.8) and recompute
it before any run. Truth comes from quadrature (Gauss-Hermite with 200 nodes on `W1`,
Gauss-Legendre on `W3`), summed over `W2`, to 1e-10. Every `g0` lies in [0.2, 0.8], inside every
auto bound at n >= 500 and inside the ATT pair, so no truncation binds.

LTMLE law (two-node SMART), in the same file:
- `L0` baseline, `A1 ~ Bernoulli(0.5)`;
- `L1` depends on `(L0, A1)`, and `A2 ~ Bernoulli(0.3 or 0.6 by L1 > 0)`;
- censoring `C1` with P(uncensored) 0.9 or 0.8 by `L0`;
- binary `Y`.
Truth comes from exact enumeration and quadrature. The wrong `Q̄` uses main terms only.

Learners: correct `Q̄` is a GLM with the true terms; wrong `Q̄` is main terms. Correct estimated
`g` is a logistic GLM on `W2`; wrong estimated `g` is intercept-only.

| cell | role | implementation | n | reps | pass rule |
| --- | --- | --- | --- | --- | --- |
| `known_g__q_correct` | positive | TMLE known | 2000 | 1000 | standard accuracy (bias margin, coverage floor, SE-ratio band) |
| `known_g__q_wrong` | positive | TMLE known | 2000 | 1000 | same (C1) |
| `estimated_g_wrong__q_wrong` | control | TMLE intercept-only `g` | 2000 | 1000 | bias interval outside the margin; population bias recorded >= 4 x margin |
| `known_g__q_wrong__cv` | positive | CV-TMLE pooled, known | 2000 | 1000 | standard |
| `known_g__multi_arm__q_wrong` | positive | TMLE known, column mapping | 2000 | 1000 | standard, every arm and `ate[a vs b]` |
| `known_g__att_atc__q_wrong` | positive | TMLE known | 2000 | 1000 | standard (C4) |
| `known_g__incremental` | positive | TMLE `incremental=` δ = 2, known | 2000 | 1000 | standard (C6) |
| `known_g__learned_rule` | positive | CV-TMLE learned rule, known | 2000 | 1000 | the shipped learned-rule accuracy rule |
| `drtmle_known__{none,Q,g,Qg}` | positive | DRTMLE complete, known, wrong `Q̄`, univariate | 2000 | 1000 each | standard |
| `boot_known_g__q_wrong` | positive | TMLE known, `n_bootstrap=200`, percentile | 500 | 500 | coverage floor; `POINT_BOOTSTRAP_INFERENTIAL` semantics |
| `ltmle_known__q_wrong` | positive | LTMLE, known treatment and censoring | 2000 | 1000 | standard |
| `ltmle_known_treatment__censoring_estimated` | positive | LTMLE, known treatment, logistic censoring | 2000 | 1000 | standard |
| `interval_calibration/known_g__q_wrong` | positive | TMLE known | 2000 | 2000 | SE-ratio and coverage inside the calibration bands (C2) |
| `interval_calibration/shrunken_se_control` | control | same fits, SE x 0.7 | | | SE-ratio interval below the band |
| `variance_direction` | reporting (declared, not gated) | TMLE known vs parametric-MLE `g` on `W2`, wrong `Q̄`, same draws | 2000 | 2000 | report the empirical-SD ratio (estimated/known) with a 99% bootstrap interval and the estimated-`g` SE ratio; expected < 1 and > 1 (C3) |
| `root_n_rate` | positive | TMLE known, wrong `Q̄` | 500, 2000, 8000 | 1000 each | slope interval inside the root-n band |

R pairings (`tests/canonical/known_mechanism/`, one `run_study.R` per container, sharing
`study_harness.R`). Each pairing uses 1,000 reps at n = 2,000 on the study law. Both sides get the
same initial `Q̄` predictions, as `drtmle_mar` does, through a fixed-prediction learner on the
cleverly side. Both sides get explicit identical bounds. The margins are the canonical studies'
paired-difference margin, RMSE-ratio bound, coverage difference and calibration resolution. Every
pairing carries the method-benchmarking nonzero-targeting witness: the mean
`|ψ̂_targeted - ψ̂_initial|` is above its declared floor at the wrong `Q̄`.

| pairing | comparator call | initial `Q̄` | rows | declared construction difference |
| --- | --- | --- | --- | --- |
| R `tmle`, ATE family | `tmle(Y, A, W, Q = Qinit, g1W = g0, gbound = <lo>, family = "binomial")` | correct and wrong | ey0, ey1, ate, rr, or | none |
| R `tmle`, ATT/ATC | same call | correct only | att, atc | R trims, recalibrates `g1W`, fluctuates `g` and uses the g-weighted plug-in; cleverly keeps `g0` fixed (C4). Asymptotically equivalent only at the correct `Q̄` |
| `tmle3` multi-arm | hand-built `Likelihood(LF_emp W, LF_known A, LF_fit Y)` with packed categorical `density_fun` and a row-index assertion on the counterfactual tasks; TSM params | correct and wrong | each arm, ATE contrasts | no bound on `LF_known`; cleverly bounds checked not to bind |
| `drtmle` complete | `drtmle(..., gn = list(1 - g0, g0), tolg = <below min g0>, guard = ...)`; the runner asserts no `gn` value binds | wrong | ey0, ey1, ate per guard | none |
| `ltmle` | `ltmle(..., gform = <n x numACnodes>, variance.method = "ic", gbounds = c(<lo>, 1))` and `ltmleMSM` with a 3-D array for the MSM row | correct and wrong (`Qform`) | regimen means, contrasts | none |

Monte Carlo error: the coverage SE is 0.0069 at 1,000 reps (99% interval ±0.018) and ±0.013 at
2,000 reps.

Budget (declared before the run; GLM learners; the Python and R phases run in sequence, never in
parallel):

| phase | fits | estimate |
| --- | --- | --- |
| Python TMLE cells (incl. calibration, variance, root-n, ATT, incremental, multi-arm) | about 17,000 x 0.2 s | 1.0 CPU-h |
| CV-TMLE and learned rule | 2,000 x 1-2 s | 0.9 CPU-h |
| DRTMLE 4 guards | 4,000 x 2 s | 2.2 CPU-h |
| bootstrap cell | 500 x 200 x 0.1 s | 2.8 CPU-h |
| LTMLE cells | 2,000 x 3 s | 1.7 CPU-h |
| cleverly side of the pairings | 6,000 x 0.2-3 s | 2.0 CPU-h |
| R pairings (tmle, tmle3, drtmle, ltmle) | about 9,000 fits | 3.9 CPU-h |
| total | | about 14.5 CPU-h; **cap 24 CPU-h** |

Red-cell policy (declared now, before any run). Every gated cell keeps its registered budget,
margin and law. A red gated cell first gets a defect search: the exact-law tests, a replay of the
cell's draws, and an R comparison on the same draws. If the search finds a defect, fix it and re-run
the study once. If it does not, the cell stays published red under `reporting`, with a new owner
`X15-known-mechanism` added to the red-cell owners table in the same PR and its reading recorded.
`variance_direction` is `reporting` by declaration and cannot be red. No budget, margin or law
change after a verdict.

---

## 4. Ordered checklist

1. After X13 merges: `git fetch && git merge origin/main`. Use the worktree's own venv and
   assert that `cleverly.__file__` is under the worktree. Grep `tests/` and the RM37 refusal-text
   registry for each refusal text that changes or is deleted.
2. Source read:
   - read C1-C8 first-hand and record the locators;
   - confirm the Moore & van der Laan sections in the published version;
   - read Hahn Theorems 1 and 2;
   - read van der Laan & Gruber (2012) and Petersen et al. (2014) for C7;
   - replay the committed `drtmle_mar` inputs against the bounds rule.

   Side check (finding 7): `resolve_g_bounds` says that the ATT auto value of 0.025 matches
   "R's tmle", but pinned `tmle` 2.1.1 uses the n-based value for ATT. Correct the docstring. If
   any shipped study pairs ATT against R `tmle` at its bounds, apply the defect rule.
3. Reader audit (table 2.4). Record each decision in `X15-progress.md`.
4. Point-treatment code:
   - `KnownMechanism` carrier and parser move;
   - `from_frame`, `subset`, `with_treatment` and `with_extra_covariate` changes;
   - `KnownPropensity`, `fit_nuisances` branch, `TMLE.fit` keyword, and `TMLEConfig.treatment_mechanism`;
   - bounds rule, refusals 2.5, and the deletion of the lifted refusals;
   - DRTMLE: inherit `fit`, nested branch, `evaluation=` companion check, `missing_data_route`;
   - incremental translation to the known stochastic regime;
   - study API move to `PointTreatment`;
   - summary line and serialization;
   - numpydoc. The `Examples` section goes on `EXAMPLE_TARGETS` only: a `TMLE.fit` example on a
     small randomized frame with column-mapped probabilities and explicit GLM learners.
5. LTMLE code (2.6): carrier, `fit_mechanism` known branch, cumulative bounds rule,
   `LongitudinalTreatment` fields, and refusals.
6. Tests 3.2-3.5. Update the shipped tests that pin deleted refusals.
7. Mutation proofs M1-M11, with a sha256 backup and one at a time.
8. Study harness, R scripts and the declaration (law, bias quadrature for the control, cells,
   budget, red-cell policy). Commit the declaration before any run. The R runners use the comparator
   facts of section 0, including the `tmle3` hand-built likelihood, `drtmle` `tolg` and `ltmle`
   `variance.method = "ic"`. Run a smoke at 20 reps per cell.
9. Docs (STE):
   - `point-treatment-tmle.md`: a new "Known treatment mechanism" section with the 2.3 table, the C4
     algebra, C6 and C8;
   - `inference.md`, `cv-tmle.md`, `dr-tmle/supported-estimands.md` (rows 85-86, 119, 179-182),
     `dr-tmle/theorem.md` (`g_n ≡ g0` and C5), `dr-tmle/index.md:155`;
   - the LTMLE pages (known node mechanisms, C7);
   - `scope-and-refusals.md` (drop the DRTMLE row, update the bootstrap row, add the kept refusals);
   - `evidence.md`, `validation-grid.md`, the new `method-evidence/known-treatment-mechanism.md`,
     `natural-extension-verdicts.md` (C6), `references.md`;
   - `user-guide/data-design.md`: a working randomized-trial example with the column mapping;
   - `workflow.md:64`: `randomized=True` against a declared mechanism;
   - run `python -m tests.prose`, judge each finding, then `--update`.
10. Roadmap:
    - delete the X15 row and its section;
    - add the candidate follow-up "Efficient known-score ATT/ATC", in the main grid after the
      beta, with readiness "published support; plug-in extension" and base Hahn (1998) Theorem 2;
    - X29 is not added;
    - update every `#x15-known-treatment-mechanism` link in docs, src comments and tests.
11. Checks: ruff format and check (whole tree), mypy, the fast suite, `nox -s docs`.
12. Push `agent/beta-x15` (the run guard requires it). Run the registered study once, last, with the
    Python phase and then the R phase. Write the artifacts as LF, refresh the generated tables, and
    re-run the fast suite.

---

## 5. Risks and open questions (decided)

| # | question | decision |
| --- | --- | --- |
| Q1 | Apply `g_bounds` to a known mechanism? | Yes, but refuse when any pair the fit uses would move a known value. DRTMLE `g*` keeps the shipped truncation. LTMLE checks the cumulative product. The truncation curve stays allowed |
| Q2 | A stacked parametric-`g` curve? | No. C3 is limited to a parametric MLE `g` |
| Q3 | Column form and the bootstrap | Ship the column form and carry the mechanism on the data; lift the bootstrap with a study cell |
| Q4 | ATT/ATC | Support with the shipped curve and the C4 algebra. The efficient g-weighted ATT becomes a roadmap follow-up. R `tmle` pairing at the correct `Q̄` only |
| Q5 | LTMLE | In scope (2.6); no X29 |
| Q6 | `learned_rule=` | Lifted |
| Q7 | Merge order | Start after X8, X24, X25, X27, F1, X12 and X13 merge; use X12's names |
| Q8 | Refusal-text registry | Update every changed text in the same commit, including `composite.py:437` |
| Q9 | `tmle3` `LF_known` | Exists. Build the likelihood by hand, with no bound and packed categorical predictions; TSM and ATE only |
| R1 | The study-API move from method to design changes public API | Allowed (alpha, no compatibility). Callers, tests and docs are updated in the same change |
| R2 | X27, F1 and X25 change `Mechanism` and `fit_mechanism` before X15 starts | Re-read `sequential.py` after the merge; the known branch fills every field that exists then |
| R3 | The LTMLE cumulative bounds refusal may hit long SMART designs | The message names `g_bounds`; the docs show the pass-through for long designs |
| R4 | Budget | Cap 24 CPU-h, one run, last, all cores, nothing else heavy on the machine |

---

## Review disposition

| finding | severity | disposition | where |
| --- | --- | --- | --- |
| 1 Moore & van der Laan locators | M | adopted | 1.2 C1-C3, step 2 |
| 2 C3 parametric restriction | M | adopted | 1.2 C3, 2.3 |
| 3 Hahn locators | L | adopted | C2, C4 |
| 4 C4 algebra, efficient ATT follow-up | M | adopted | C4, 1.2 follow-up, step 10 |
| 5 W5 for the guard-Q blind spot, C5 statement | M | adopted | C5, W5, M5, E3 |
| 6 drtmle `tolg` | L | adopted | 3.6 pairing |
| 7 R ATT is not known-`g` | H | adopted: ATT/ATC paired at correct `Q̄` only, difference declared; side check added | 3.6, step 2 |
| 8 `tmle` `gbound` truncates `g1W` | M | adopted | section 0, 3.6 |
| 9 `tmle` `B=` | M | adopted as comparator semantics for the bootstrap lift | section 0, 1.4 |
| 10 `tmle3` `LF_known` facts | M | adopted | section 0, 3.6, step 8 |
| 11 lift `learned_rule=` | H | adopted (`learned.py:223-262` reads `outcome` only, confirmed) | 1.1, E7 |
| 12 lift nested | H | adopted | 2.2, E4 |
| 13 carrier on the data | H | adopted. Code confirms that `subset` uses an explicit field list, so the field must be added there (M9) | 2.1, 2.2, 2.4 |
| 14 lift bootstrap | M | adopted | 1.1, 3.6 `boot_known_g__q_wrong` |
| 15 lift `weights=` | M | adopted | C8, E9 |
| 16 incremental by translation | H (listed M) | adopted | C6, E8, M11 |
| 17 kept refusals, wording | L | adopted. `screen_treatment` is a `ValueError`; TMLE gets its own `treatment_delta` text; `missing_data_route` reads the carrier | 2.5, 2.2 |
| 18 LTMLE design | H | adopted, plus orchestrator decision: no X29 | 2.6, E10, M7-M8, 3.6 |
| 19 E1 construction | M | adopted (integer replication, solver-based tolerance) | 3.1 |
| 20 bounds amendments | M | adopted | 2.4, W4 |
| 21 necessity control | M | adopted (`a·W2` term, quadrature bias >= 4 x margin before registration) | 3.6 |
| 22 pairing detail and budget | L | adopted (reps, n, initial `Q̄`, margins, witness, budget 14.5 h, cap 24 h, phases in sequence) | 3.6 |
| 23 E3 docstring | L | adopted | E3 |
| orchestrator: LTMLE in scope, no X29 | binding | adopted | 1.1, 2.6, step 10 |

Rejected: none. One extension beyond the review: the study-API declaration moves from
`DRTMLEMethod` to the design objects (`PointTreatment`, `LongitudinalTreatment`). This follows
from finding 13, because the frame lives in the study and the column form needs it.
