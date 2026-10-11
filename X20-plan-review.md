# X20 plan review (revision 1 of `X20-plan.md`)

Reviewer: plan reviewer (Fable). Worktree read: `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20`
at `8ec68865`. Comparator sources read: the planner's `scratch_ctmle_*.R` (ctmle at `18de559`),
`tests/canonical/ctmle_selector/run_ctmle.R`. Probes run in the worktree venv.

Verdict: the plan covers the six parts and the comparator parity table is complete. Five findings
need a plan change before implementation (two blockers, three majors). The rest are minors and
decisions on the open questions.

## Verified claims

| claim | result |
| --- | --- |
| R1: `contrast(fn, names, scale="ratio")` is defective | **Confirmed by probe.** On `make_linear_ate(n=80)` with GLM learners, `cross_fit=False`: `psi=1.986`, `log_psi=None`, `std_error=0.1876`, which equals the psi-scale delta-method SE. The log-scale SE is `0.0944`. `.ci`, `.pvalue`, `.to_dict()` raise `ValueError: a ratio-scale estimate requires log_psi for inference` (`influence.py:421-424`). The curve is `IC_1/psi_0 - IC_0 psi_1/psi_0^2` (psi scale) under a label that `_wald_interval` exponentiates (`influence.py:341-346`). The fix in plan 2.1 (store `log v`, divide the curve by `v`) is the correct chain rule |
| Part (e): R `ctmle` reports the ICg-corrected interval, not `varDstar` | **Confirmed.** `run_ctmle.R:48-66` calls `ctmleDiscrete(..., detailed=TRUE)` for all three scenarios (`preOrder = ordered`), reads `std_error = sqrt(fit$var.psi)` and `ci = fit$CI`. `ctmle_discrete.R:182-193` sets `var.psi = varIC_origscale[best_k]/n` and `CI = est ± 1.96 sqrt(varIC_origscale[best_k]/n)`. `varIC` is `results.all$varIC` from `evaluate_candidates` (`functions_discrete.R:200-203, 218, 409`) which calls `calc_varIC(..., ICg=TRUE)` and keeps `temp[2]`. The greedy (`preOrder=FALSE`) path reaches the same function through `construct_candidates` (`:409`). The row's wording "the interval that R ctmle reports" is wrong; plan R2 is right to document the truth |
| The `term1`, `I`, `IC` formulas in plan 2.6 | **Match** `functions.R:39-60`. I also checked the derivative: `d D*/d beta = -(Y-Q) W~ [A(1-g)/g + (1-A) g/(1-g)]`, sign and factors as R writes them, and the `ey1`/`ey0` split in the plan is the correct decomposition. The intercept-only skip (`NCOL(W) > 0`) and the silent `solve` fallback are as the plan states |
| Longitudinal cluster rule | `_inference_status` (`estimator.py:1615-1645`) can only take `few_cluster_plugin`; `id=` above one fold is refused at `estimator.py:2550`. The plan's status claims for the bootstrap hold |
| RM36 collision | None. RM36's two unmeasured outputs are default bands and `strata=` (`roadmap.md:268-290`). RM36-plan.md never mentions the bootstrap. Q6 does not collide |

## Findings

Severity: **blocker** = the plan cannot be implemented as written or would ship a wrong claim;
**major** = a required plan change; **minor** = adopt or record a reason.

### 1. [blocker] `truncation_curve()` would refuse every bootstrapped longitudinal fit

Evidence: `_fitted_replay_matches` (`src/cleverly/longitudinal/estimator.py:2723-2743`) calls
`_exact_replay_equal(result.estimates, replay.estimates)`, and `_exact_replay_equal` (`:2695-2720`)
recurses into every dataclass field, including `ParameterEstimate.bootstrap`. The plan (2.7 "replay"
row, checklist "assessment.py replay") makes the replay carry `bootstrap=None` and the fit's estimates
carry `BootstrapSummary` through `with_bootstrap`. The field-for-field comparison then fails and the
replay refuses (`architecture-invariants.md:124-128` requires the replay to equal the fit).

Required change: `_fitted_replay_matches` compares estimates with `bootstrap` stripped
(`replace(e, bootstrap=None)` on both sides), and the plan states it. Add a fast test:
`truncation_curve()` runs on an `LTMLE(n_bootstrap=2)` fit and reports the same curve as the
`n_bootstrap=0` fit. Apply the same stripping to the `transform` field if a transformed estimate can
ever reach a result (the plan says it cannot; pin that with a test).

### 2. [blocker] The bounded R witness for part (e) cannot be computed as written

Evidence: plan 3.1 "(e) R witness" pairs rows "where the two selected the same candidate".
`tests/canonical/ctmle_selector/replicates.csv.gz` has columns `implementation, scenario, replicate,
n, estimand, truth, estimate, inference_estimate, std_error, ci_lower, ci_upper, inference_scale,
covered, initial_estimate`. Neither side records the selected candidate, and `run_ctmle.R` cannot be
rerun without the container (a regeneration).

Required change: pair on the estimate instead. The paired mean difference is `5.5e-5` with paired SE
`4.2e-5` (`equivalence.csv`), so rows where `|est_cleverly - est_R| < 1e-6` are, with the plan's
`LogisticRegression(C=1e6)` and full-sample `Q`, the rows at one candidate. Refit at most 10 replicates
(a C-TMLE selector fit at `n=2000` with five selection folds is seconds each; the fast tier cannot
take 20), declare the pairing rule and the tolerance on `std_error` in the test, and record the
qualifying count on the evidence page. Keep the fallback: if fewer than 5 rows qualify, commit one R
run on one sample (container, hashed in the manifest).

### 3. [major] The bootstrap must not move the fit's own random draws

Evidence: `_bootstrap_design` (`bootstrap.py:218`) is written "without changing inference draw order",
and every registered longitudinal study reproduces from `random_state`. The plan's
`_bootstrap_estimates` draws replicate seeds through `SeedSequence(random_state).spawn`. If `LTMLE`
takes its bootstrap stream from the same generator that draws the outer partition or the multiplier
band, every `regenerate.py` under `tests/canonical/ltmle*` stops reproducing its committed rows, which is a
provenance defect the fast suite cannot see.

Required change: state in 2.7 that the bootstrap stream is spawned from the fit seed without
consuming the fit's generator, as `TMLE` does. Add two pins: (i) a fit with the new code at
`n_bootstrap=0` is bit-identical to the fit before the change (compare against a committed
`replicates.csv.gz` row of `canonical-ltmle` at its seed, `float_precision="round_trip"`); (ii) at
`n_bootstrap>0`, every analytic field of every estimate equals the `n_bootstrap=0` fit exactly.

### 4. [major] Part (d) has no exact-law test independent of the implementation

Evidence: plan 3.1 (d) checks `rmst("always", 2) == 2 - F(1)` with `F(1)` from `law.functional`, and
`rmst + sum_j rmtl_j == tau`. Both are the implementation's own formula restated; the second is an
algebraic identity of two calls to one `linear_functional`. The row's acceptance asks for "an exact-law
test for each part".

Required change: `tests/studies/survival_grid_law.py` must expose `E[min(T, tau)]` and
`E[(tau - min(T, tau)) 1{J = j}]` by direct enumeration over event times under each regimen (sum of
`min(t, tau)` times the path probability), computed without the risk sums. The fast test compares
`rmst` and `rmtl` at every `tau` in `2..K+1` to those truths at the saturated fit, and the curve to the
law's EIF combination. Keep the `tau` identity as a consistency check, not as the witness. The
shipped two-node laws (`HORIZONS = (1, 2)`, `discrete_law_survival.py:157`,
`discrete_law_competing.py:216`) can carry the `tau=3` case only, which is why the four-node law is
the witness.

### 5. [major] The bootstrap's licensing scope must be stated, and the ledger row updated

Evidence: `docs/references.md:449` records "bootstrap inference | no source read | no source covers a
bootstrap of this estimator", and `:1040-1045` records Cai and van der Laan (2020) as a bootstrap that
fixes the HAL tuning. The nonparametric refit bootstrap is consistent for a smooth parametric
M-estimator; it is not a listed Eligibility step for a TMLE with data-adaptive nuisances, and the row
itself says the interval is inferential only after a registered coverage study. The plan's study fits
correctly specified GLM learners only (3.3). So the study licenses the percentile interval for
parametric nuisances at the measured laws and sizes, and nothing wider.

Required change: the evidence page, `longitudinal-tmle.md` compositions row and `inference.md`
state that scope in one sentence each ("measured with correctly specified logistic and linear GLM
nuisances at `n = 1000`; no result covers a data-adaptive nuisance, and Cai and van der Laan (2020)
is the warning"). Update the `references.md:449` row to point at the new study. Pre-declare in the
design test a failed-replicate cap per cell (I suggest: a cell whose mean failed fraction exceeds 1%
publishes its verdict as `conditional on surviving replicates` and claims no coverage), because
dropping is the point-bootstrap contract (`bootstrap.py:20-27`) and it narrows the spread when
failures correlate with the estimate.

This lifts the refusal within the generous policy: the construction is the shipped point bootstrap
applied to a second estimator, the contract is written first as the row asks, and the inferential
claim is evidence-gated. It is adequately evidenced only with the scope sentence above.

### 6. [major] Rule 2 of the red-cell policy must distinguish a defect from a shortfall

Evidence: plan 3.3 rule 2 publishes a red `ratio_calibration` or `rmst_calibration` cell as a
"measured shortfall". Those cells run correctly specified GLM nuisances at `n = 2000` where the
delta-method curve is exact and the registered `rr`/`or` cells of the point studies are green. A red
cell there is, with high probability, an implementation defect, and the brief says a defect is fixed
and the study regenerated in the same PR.

Required change: rule 2 reads "a red derived-contrast cell is first checked against the fast-tier
exact-law test on the four-node law; a defect found there is fixed and the study regenerated once,
declared in the PR; a red cell that the exact test cannot explain is published red with an owner row".
No margin, budget, law or learner moves in either branch. Rules 3 and 4 stay as written.

### 7. [minor] Rule 3's `licensed` flag is acceptable, but keep it off `spread_name`

The pre-declared demotion to the diagnostic names is reporting, not buying a pass: it narrows the
claim and widens nothing. Implement it as `BootstrapSummary.inferential: bool` (named after
`supplies_inference`), read by `ParameterEstimate.to_dict`, `spread_columns` and the two
`summary()` bodies. Do not add a second key to `spread_name` (`_inference_status.py`), which the
architecture invariant keys on status alone (`architecture-invariants.md:134-137`).

### 8. [minor] `kind="or"` with `view="survival"` should compute, not refuse

Plan 2.8 refuses it because the survival OR is the reciprocal of the risk OR. That is a supported,
well-posed composition (`psi -> 1 - psi`, `IC -> -IC`, then `log_odds_ratio_influence`). CLAUDE.md
refuses *unsupported* compositions. Compute it, name it `survival_or_regimen[...]`, and pin the
reciprocal identity as the test. Also state whether `kind="or"` is admitted on `risk_regimen` and
`cif_regimen` levels (they are probabilities, so it should be), and reuse the registry's own
admission rule for `or` rather than a new `family == "binomial"` test (`targets/builtin.py:506, 659`).

### 9. [minor] Default names should agree with the registry when the quantity is registered

`result.ratio("ey1", "ey0")` on a binary fit is the registered `rr`; the plan names it
`rr[ey1 vs ey0]`. For multi-arm inputs it names `rr[a vs b]`, which is the registered name. Pick one
rule: when both inputs are registered levels of one fit, use the registered name; otherwise
`rr[<num> vs <den>]`. Pin by test that a derived estimate with a registered name is bit-identical to
the registered one.

### 10. [minor] `to_dict()` of a transformed estimate needs its inference-scale value

The plan adds `"transform": name` and keeps `std_err` on the `f` scale beside `psi` on the `h` scale.
The ratio precedent emits `log_psi` for this reason (`influence.py:516-517`). Emit the transformed
value too (`transform_psi`), and require `scale in ("level", "difference")` with `transform=`: a
`scale` label other than those two has no meaning once `f` carries the inference scale.

### 11. [minor] Two mechanisms for one idea

`scale="ratio"` + `log_psi` and `transform=Transform.log()` are the same construction. The plan keeps
both (2.3 "not refactored"). Acceptable for this PR, but record the reason in `inference/results.py`
and pin that `contrast(h, names, transform=Transform.log())` and `contrast(h, names, scale="ratio")`
report the same `std_error`, interval and p-value bit for bit on `h = p0/p1`, so the two paths cannot
drift.

### 12. [minor] `plugin_interval == varDstar interval` is a claim that needs a pin

Plan 2.6 documents `plugin_interval` as R's `varDstar` interval. R uses `var()` (ddof 1) on the full
sample at the bounded `g`. Add a one-line test that `plugin_std_error` on a selector fit equals
`sqrt(var(D*, ddof=1) / n)` of the retained curve, so the documentation sentence is pinned.

### 13. [minor] Parallel layers and the study budget

`run_bootstrap(n_jobs=)` inside `LTMLE.fit(n_jobs=)` is two layers. State that the bootstrap passes
`n_jobs=1` to each replicate fit when replicates are parallel. The budget table assumes `0.06 s` for
the four-node, three-regimen, four-horizon survival fit; the timing script measured two-node fits.
Twelve backward recursions of up to four nodes is plausibly 5 to 10 times that. R7's smoke pass is
the right control; declare the extrapolated budget in the design test before the run.

### 14. [minor] `LongitudinalData.subset` and cluster occurrence codes

`CausalData.subset` re-derives cluster codes with `np.unique` (`causal_data.py:873-875`), so two
draws of one cluster would merge unless `_BootstrapDesign.sample` overrides the codes afterwards.
State that `LongitudinalData.subset` accepts the same override, and that the round-trip test
(R5) covers `cluster`, `weights`, `weight_spec`, `uncensored`, `event`, `cause_event` and every
`time_varying` array by field name.

### 15. [minor] Docs cross-references the checklist misses

`scope-and-refusals.md:125, 151, 196, 232` are missing-outcome contracts and stay. The
`longitudinal-tmle.md:313` refusal row and `:265-270` compositions table are in the plan. Add:
`docs/technical-reference/collaborative-tmle.md:228-231` ("the pinned R ctmle computes a binary
parametric term for each candidate, then uses the selected candidate's variance") is already correct
and should be cited, not rewritten. The evidence page
`selector-based-point-treatment-c-tmle.md` "What was compared" table needs a row "variance |
`plugin_std_error`, the plug-in variance of `D*` | `var.psi`, the `calc_varIC(ICg = TRUE)` variance"
(see R3 below).

## Decisions on the open questions

| id | decision | reason |
| --- | --- | --- |
| R3 | **Not a study-moving defect. Do not regenerate.** | The study compares what each implementation ships, and cleverly ships `plugin_std_error`. The committed `se_ratio` columns differ by 0.001 (`summary.csv`: 0.9437 vs 0.9427 discrete) because `term1` vanishes at the study's correctly specified `Q`. No verdict is wrong. What is missing is the sentence that names the two constructions (finding 15) and a construction-matched witness (finding 2), both delivered in this PR. Switching the paired column to `plugin_logistic_std_error` would be a declared design change before a future regeneration, recorded in `tests/canonical/provenance-revisions.md`, and is not part of X20 |
| Q1 | No fit-time ratio estimands | Agree with the plan. `lmtp_contrast` is post-fit; the post-fit route covers every result and adds no band member or narrowing rule |
| Q2 | No numeric reference | Agree. `wald_test(null=)` on the level answers it without `lmtp`'s anti-conservative warning case |
| Q3 | Node units only | Agree. State `Delta x RMST` for an equal grid in the docstring |
| Q4 | No learner check | Agree. The `plugin_logistic_` name and the docstring carry the assumption |
| Q5 | Row-level partition in a cross-fitted replicate | Agree, as point parity. The cross-fit cell measures it; its scope sentence (finding 5) names it |
| Q6 | **Yes, add the point-TMLE cell** | RM36 does not cover the point bootstrap (its second output is `strata=`). Rename the study `full-refit-bootstrap-and-derived-contrasts` so a point cell is not under an `ltmle-` slug. Rule 4 stands |
| Q7, Q8 | No joint test, no one-sided test | Agree. No pinned comparator ships them |

## Parity coverage check against the row

| part | covered by the plan | gap |
| --- | --- | --- |
| (a) RR, OR of regimens; of survival and CIF at a horizon; log scale | yes (2.4) | survival-view OR refused (finding 8) |
| (b) Wald test at a declared null | yes (2.2) | none |
| (c) interval on a user transform, mapped back | yes (2.3), with `drtmle`'s `fh_grad` form reproduced by test | none |
| (d) RMST with its contrast | yes (2.5), plus RMTL | independent truth (finding 4) |
| (e) document the R interval; ICg term under a `plugin_` name; no status change | yes (2.6), with the corrected statement | witness pairing (finding 2) |
| (f) `n_bootstrap=` with a contract written first | yes (2.7) | replay (finding 1), draw order (finding 3), scope (finding 5) |
| acceptance: exact-law test and mutation control per transform and gradient | 3.1 has one per row | (d) as above |
| acceptance: `ci`, `pvalue`, `std_error` still refuse on selector paths | 3.1 "(e) status" | none |
| acceptance: registered coverage study before the bootstrap interval is inferential | 3.3 | none |

## Study design check

| item | verdict |
| --- | --- |
| truths | exact: `law.TRUTH` and enumeration over `2^17` paths, pinned against `10^6` draws at 4 SE. Adequate |
| replicate counts and MC error | coverage SE 0.0044 at `R = 2400`, 0.0069 at `R = 1000`. Adequate against a 0.90 floor |
| controls | the 0.70 shrink gives about 0.83 coverage, detected with probability near 1 at either `R`. Adequate |
| red-cell policy | declared before the run, `reporting`, both branches implemented. Rule 2 needs finding 6 |
| budget | estimate only; smoke pass declared (R7). Finding 13 |
| seeds | `stream_seed(STUDY, ...)` in the design test. Finding 3 for the fit's own stream |
| learners | correctly specified GLMs. The scope sentence of finding 5 bounds the claim |
