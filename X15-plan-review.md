# X15 plan review (rev1)

Reviewer: opus, 2026-10-03. Worktree `cleverly-tmle-beta-x15` at `f71548ce` (read-only).
I read the R sources in the pinned containers: `tmle` 2.1.1 (`cleverly-tmle-mar:2.1.1`),
`drtmle` at `538a3a2`, `tmle3` at `ed72f8a`, and `ltmle` 1.3-0. I also read the open-access
Moore & van der Laan (2009) manuscript (PMC2857590) and the abstract and theorem layout of
Hahn (1998).

Verdict: **the plan needs a revision (rev2) before implementation.** The theory core (C1, C2, C5)
is correct. Most of the refusals in 2.5 do not hold up under the generous rule. Some of their
stated reasons are also factually wrong. The ATT/ATC R pairing is not like-for-like. The
refit-on-modified-data readers are missing from the audit. The orchestrator also added LTMLE to
scope, and the plan has no design for it.

Severity: **H** blocks implementation, **M** must be fixed in rev2, **L** is advisory.

---

## A. Theory and sources

**1. (M) C1–C3 are confirmed by Moore & van der Laan (2009). Cite it directly, with section locators.**
Evidence: the PMC author manuscript makes three statements. (a) With a known mechanism the TMLE
"is always consistent whatever the estimator for Q" (Section 2). (b) "the true treatment mechanism
is used, inference based on the corresponding influence curve is not conservative whereas with an
estimated treatment mechanism the corresponding influence curve is conservative" (Section 5).
(c) "efficiency is increased when estimating it from the data if Q(A,W) is not correctly
specified" (Section 4.2, Simulation 3, Table IV). This covers C2's exact-IC and non-conservative
claim and C3's direction claim in one published source. The van der Laan & Robins (2003)
"Theorem 2.3 / Section 1.6" locator is unverified. The book is not open access, and I could not
confirm the numbering.
Required change: make Moore & van der Laan (2009) Sections 2, 4.2 and 5 the primary locators for
C1–C3. Keep Tsiatis et al. (2008) as the second C3 source. Cite van der Laan & Robins (2003) only
if the implementer reads the theorem number first-hand. Confirm the section numbers against the
published Stat Med version (doi:10.1002/sim.3445), not the manuscript. The memory rule says
preprint and published numbering differ.

**2. (M) C3 needs a parametric-model restriction.**
The conservative-SE and smaller-variance claims hold when `g` is fitted by MLE in a
finite-dimensional model that contains `g0`. Examples are logistic regression on the
randomization strata, or the intercept-plus-strata model of Moore & van der Laan. With a
data-adaptive `g` and a wrong `Q̄`, the TMLE need not be asymptotically linear at all. That is the
irregularity DR-TMLE exists to fix (Benkeser et al. 2017, the paper this repo already cites).
The plan's condition, "the `g` model contains `g0`", does not exclude Super Learner.
Required change: C3 and the docs choice table say "a parametric `g` model that contains `g0`,
fitted by maximum likelihood". With a flexible learner and a possibly wrong `Q̄`, the docs route
the user to the known array or to DRTMLE.

**3. (L) Hahn (1998) locators.**
Theorem 1 gives the bounds with an unknown propensity score. Theorem 2 gives them with a known
propensity score. Comparing the two shows that the ATE bound is unchanged and the ATT bound
shrinks (Econometrica 66(2):315–331).
Required change: C2 cites "Theorems 1 and 2 (comparison)", not "Theorem 1". C4 cites Theorem 2
for the known-score ATT bound.

**4. (M) C4 is correct. Record the algebra, and name the efficient alternative as a declined extension.**
With `g = g0`, the shipped ATT plug-in (empirical treated mean of `Q̄1* − Q̄0*`) has remainder zero:
- `P0[A(Y−Q̄1)] = P0[g0(Q̄1,0 − Q̄1)]`
- `P0[(1−A)g0/(1−g0)(Y−Q̄0)] = P0[g0(Q̄0,0 − Q̄0)]`

So the ATT score equation plus the plug-in gives `ψ̂ − ψ0 = (Pn−P0)D*_ATT(Q̄∞, g0)` exactly,
up to the empirical-process term. The shipped curve is therefore the estimator's exact IC.
The known-score efficient form uses the plug-in `Pn[g0(Q̄1*−Q̄0*)]/Pn[g0]`, with IC
`[A(Y−Q̄1) − (1−A)g0/(1−g0)(Y−Q̄0) + g0(Q̄1−Q̄0−ψ)]/p`. That is a natural extension by plug-in,
and the same algebra gives it a zero remainder. `tmle3`'s `Param_ATT` already uses the
g-weighted plug-in (see finding 10).
Required change: write the remainder algebra into the contract. Record "efficient known-score
ATT/ATC (g-weighted plug-in)" as a candidate follow-up. Do not ship it silently. C4 is
"published directly" (shipped estimator at a degenerate `g_n`), so it needs no verdict entry.

**5. (M) DRTMLE at `g_n ≡ g0`. The guard-`"Q"` branch is blind at the exact law, and M5 has no fast detector.**
At `Pn = P0` with `g = g0`, `Pn D_A = P0[Qr/g0 · (A − g0)] = 0` before any fluctuation. The
fluctuation therefore runs with `ε_g = 0`, and E3 passes whether the g-fluctuation exists or not.
That breaks the CLAUDE.md "terms that vanish at the truth" rule. M5 (drop the g fluctuation) is
caught only by the R pairing, which is not a fast test.
Required change: add W5. On a finite sample, with a wrong `Q̄`, known `g` and guard `("Q",)`,
assert three things: initial `|Pn D_A| > 1e-3`, final `|Pn D_A| ≤ tolIC`, and `max |g* − g0| > 1e-4`.
Make W5 the M5 detector. Also write C5's statement down: the guard-`Q` fit moves `g*` off `g0` on
purpose. Its curve `D* − D_A` is the curve of the estimator that fluctuates a known `g`, and it is
not the known-`g` TMLE curve. `drtmle` does the same: `gnStar` starts from the user's `gn` and
`fluctuateG` moves it (drtmle source lines 239–253).

**6. (L) drtmle `gn=` behaviour, confirmed in `538a3a2`.**
A user `gn` gets a lower-only floor at `tolg`, with no renormalisation (`drtmle` lines 122–127).
`gn_se <- gn`. `Qn` stays cross-validated under `cvFolds` while `gn` is used as given. This
matches the plan's CV-DRTMLE pairing.
Required change: in the pairing, set `tolg` below `min(g0)` and assert in the R runner that no
`gn` value binds.

## B. R comparator facts that change the plan

**7. (H) R `tmle` 2.1.1 ATT/ATC with `g1W=` is not a known-`g` estimator. Restructure the ATT/ATC pairing.**
Source (`tmle::tmle`, deparsed lines 213–256, and `tmle:::oneStepATT`):
- (a) ATT rows are trimmed to `g1W ≥ min(g1W[A==1])`.
- (b) `g1W` is recalibrated, `g.ATT <- plogis(coef(glm(A ~ 1 + offset(qlogis(g1W)))) + qlogis(g1W))`.
  When the trimmed set loses more than 10% of controls, an SL refit on `(g1W, W)` is used instead.
- (c) `oneStepATT` fluctuates **both** `g1W` and `Q`. Its estimate is the g-weighted plug-in
  `mean((Q1−Q0)·g1W)/mean(A)`.
- (d) It bounds at `gbound.ATT = c(gbound, 1−gbound)`, where `gbound` is the n-based value, not
  0.025.

So R's ATT is an estimated-`g` TMLE that starts from `g0`. Under a wrong `Q̄`, its IC differs from
cleverly's known-`g` ATT at the root-n order. A paired-difference margin can then fail for a
reason that belongs to neither implementation.
Required change: pair ATT/ATC only on the shared **correct** initial `Q̄`, where the constructions
are asymptotically equivalent. Declare the construction difference in the study record, as the
`lmtp` row of method-benchmarking.md does. Pass explicit identical bounds to both sides. Keep
ATE/RR/OR pairing on wrong `Q̄` as well, because R `tmle` uses `g1W` unmodified for those (lines
202–204, after `.bound`). Side note for the implementer, not X15 scope: cleverly's ATT
`g_bounds="auto"` gives 0.025, but `tmle` 2.1.1 gives `5/sqrt(n)/log(n)` for the ATT pair. The
`resolve_g_bounds` docstring says this is "R's tmle". Check which version that matched.

**8. (M) R `tmle` `gbound` does truncate `g1W`.** This answers the plan's open item in the parity table.
`g1W.total <- .bound(g$g1W * g.Delta, c(gbound, 1))` applies a lower-only bound to each arm's
total. Required change: record this in the study README, and give R the same explicit bound as
cleverly.

**9. (M) R `tmle` has a bootstrap with a known `g1W` (`B=`).**
`tmle(..., g1W=, B>1)` resamples rows or ids (`b.rows`), and the nuisances, including `g1W`,
stay fixed and are indexed by `b.rows` (lines 270–336). That is a targeting-only bootstrap, not
cleverly's full refit. It still shows that "known `g` evaluated at the resampled rows" is
established comparator semantics. See finding 14 for the lift.

**10. (M) Q9 is resolved. `tmle3` `LF_known` exists at `ed72f8a`, with caveats.**
- `LF_known$new(name, mean_fun, density_fun, type = "density")` exists.
- `density_fun(learner_task)` returns predictions. For a categorical `A` it must return
  `sl3::pack_predictions` output (`get_density` unpacks and indexes by the observed level).
- `LF_known` has no default `bound`. The default `point_tx_likelihood` bounds an estimated `A`
  at 0.025. The pairing must therefore build `Likelihood$new(list(LF_emp W, LF_known A, LF_fit Y))`
  by hand.
- `density_fun` sees only the task, not the row ids. The runner must map rows by the task's row
  index or by an id node, and must assert alignment on the counterfactual tasks.
- `Param_ATT` updates node `A` as well as `Y` (`update_nodes = c(Y, A)`) and uses the
  g-weighted plug-in. A `tmle3` ATT pairing is therefore a different construction (finding 7).

Required change: put these facts in step 7. Restrict the `tmle3` pairing to TSM and ATE
contrasts, multi-arm.

## C. Refusals, challenged under the generous rule

**11. (H) `learned_rule=`: lift it. The refusal's stated reason is false.**
`interventions/learned.py:223-251`: `_blip` and `_learned_rule_regimes` read only
`nuisance.outcome` (the fold-trained `Q̄`), never `propensity`. The plan's message says "the rule
learner's fold-trained mechanism has no audited known-mechanism form", which is wrong. The target
(van der Laan & Luedtke 2015, Section 7) keeps its CV-TMLE. Known `g` only enters the regime
fluctuation, as in every other regime. Randomized trials are the canonical setting for this target.
Required change: remove the refusal. Add E7: an exact-law learned-rule fit with known `g` equals
the `KnownTreatment`-learner fit (rtol 1e-12). Q6 is decided: **lift**.

**12. (H) `reduced_crossfit="nested"`: lift it.**
`_nuisance.py:1418-1505` (`fit_inner_designs`) refits `g` per left-out fold only to produce
`InnerDesigns.propensities`. A known mechanism is fold-invariant, so every inner propensity is
the known `Propensity`. The change is one branch, and the leave-two-out construction is unchanged
and strictly simpler.
Required change: pass the known `Propensity` into `fit_inner_designs`, skip the treatment refit,
and add an E4-style test (known array vs `KnownTreatment` learner, nested). There is no `drtmle`
comparator for nested, so the evidence is the exact-law equality.

**13. (H) Carry the known mechanism on the data, not on the estimator. This settles Q3 and lifts several refusals.**
Today the array lives on the fitted estimator (`drtmle.py:574`). Every reader that refits on
changed data uses it:
- `validation/refute.py:2086` refits on a permuted treatment (`with_treatment`). The known `g0`
  is not the mechanism of a permuted `A`.
- `refute.py:2145` refits on `data.subset(...)`, which gives a loud length error, or silent
  misalignment if anything reindexes.
- The bootstrap uses `run_bootstrap → design.sample → data.subset` (`inference/bootstrap.py:94-106`).
- The simulated-confounding replays and the `requires_replay="refit_nuisances"` assessments
  (`assessment.py:378,427,3838,3859`) also refit.

Step 3's audit list names none of the `refute.py`, simulated-confounding or refit paths. That is a
silent-misuse risk on equal-`n` modified data.
Required change: store the parsed `(n, K)` mechanism as a field of `CausalData` (or
`LongitudinalData`), set at fit time from the array or mapping form. Add an optional column-name
form `{"active": "p_active", ...}`. `subset`, `with_extra_covariate` and the fold slicing then
carry it by construction. Then:
- Lift `n_bootstrap=` (finding 14).
- Lift `evaluation=` when the companion data declares the same columns. Keep the refusal, with
  that remedy, when it does not.
- Have `refute` subset refits inherit the mechanism.
- `with_treatment` (placebo), and any replay that rewrites `A`, must drop the declaration and
  re-estimate. A permuted treatment has a different mechanism. Record this per test in the
  refutation report, and add a test pinning it.

Add `refute.py`, `simulated_confounding.py`, `assessment.py` replay slots, `retarget` and
`variable_importance.py` to the step-3 audit list.

**14. (M) `n_bootstrap=`: lift it, with one study cell.**
With the carrier from finding 13, a replicate evaluates the known function at its own rows. That
is exact for a known `g0(W)`. The full-refit bootstrap of the estimator is then the bootstrap of an
asymptotically linear functional with one fewer estimated nuisance. R `tmle` `B=` keeps `g1W`
fixed and resamples rows (finding 9). The roadmap kept this refusal only because of row alignment,
and finding 13 removes that cause.
Required change: lift it on TMLE and DRTMLE. Add the cell `boot_known_g__q_wrong`
(percentile interval coverage, standard coverage floor, `POINT_BOOTSTRAP_INFERENTIAL` semantics)
to the registered study. Delete the roadmap sentence. Q3 is decided: **column form ships,
carrier on the data.**

**15. (M) `weights=`: lift it, with a stated condition.**
The weighted target needs `P_w(A=a | W)`. That equals the design mechanism whenever the weights
are a function of `W` alone, as with survey or transport weights. Transport of a trial to a target
population is the main use of weights with a trial. R `tmle` accepts `obsWeights` with `g1W` and
uses `g1W` unchanged. The declaration is already a user assertion, like the array itself.
Required change: lift it. State the condition in the `treatment_probabilities` docstring and the
contract: "with `weights=`, the array is the mechanism of the weight-tilted law. It equals the
design mechanism when the weights depend on `W` only". Add an exact-law test with `w(W)`. This
also lets E1 use population weights (finding 19). Keep `weights_estimated=True` under its own
shipped rules.

**16. (M) `incremental=`: lift it by internal translation. The workaround in the message is unusable.**
`Stochastic.density_fn` receives the covariate frame (`interventions/base.py:383-409`). A user
holding a row-aligned array can only close over it, and that breaks under any subset or
bootstrap. Known `g` makes `q_δ(g0)` a known regime, and the curve without the mechanism term is
the one `Stochastic(density_kind="known")` already ships (Kennedy 2019). The lift is the
plug-in: build the regime density from the known array, run the shipped known-stochastic path,
and report under the incremental names.
Required change: implement that translation. Add an E8 equality test: incremental with known `g`
equals the hand-built `Stochastic` known fit. State in the contract that the curve omits the
mechanism term because `g` is known. An `npcausal` pairing is not possible (no known-`g` argument).

**17. (L) Keep these refusals, with corrected wording.**
- `CTMLE`: keep. `ctmle::ctmleGeneral` takes `gn_candidates`, but with one known candidate it is
  TMLE.
- `screen_treatment=True`: keep. `retained` is only reported, `_nuisance.py:1505-1524`, so the
  screen only touches the replaced learner. Raise `ValueError` (conflicting arguments) rather than
  `CapabilityError`.
- `treatment_delta=`: keep. The composite needs `P(A | Δ_A = 1, W)`, which equals the design
  mechanism only if `Δ_A ⊥ A | W`.
- Continuous treatment: keep. A known density is a separate row.

The `treatment_delta` message must be rewritten for TMLE. `missing_data_route`
(`composite.py:117-127`) reads `_treatment_probabilities` by `getattr` on any estimator. A TMLE
that gains the field is routed to `"randomized_missing_outcome"` and gets the text "select the
Díaz and van der Laan (2017) construction" (`composite.py:437`), which is false for a TMLE.
Required change: give TMLE its own text, and make the route function read the new data-carried
declaration.

## D. LTMLE (orchestrator decision: in scope)

**18. (H) Add a full LTMLE design section. The scope is feasible with the shipped `Mechanism` structure.**
Facts:
- `ltmle` 1.3-0 `gform` numeric: entry (i, j) is "the probability that the ith observation of the
  jth A/C node is 1 (if an Anode) or uncensored (if a Cnode), conditional on following abar up to
  that node". `ltmleMSM` takes an `n × numACnodes × numRegimes` array.
- `CheckInputs` requires `deterministic.g.function = NULL`. It requires a 3-D array unless
  `variance.method = "ic"`. The repo's ltmle pairings already use `"ic"`.
- `EstimateG` copies `gform` into `prob.A.is.1`, and `CalcCumG` then bounds the **cumulative**
  product at `gbounds` (default `c(0.01, 1)`).
- cleverly's clever covariate is nonzero only on regimen-consistent at-risk rows
  (`sequential.py` `NodeInputs` docs; `cumulative_with_unbounded` 271-307). So `Mechanism.treatment`
  is read only where the counterfactual history equals the observed history, which is the `ltmle`
  semantics.

Required plan content:
- (a) API. Use separate `LTMLE.fit(treatment_probabilities=..., censoring_probabilities=...)`.
  Known treatment with estimated censoring is the common SMART case. Treatment takes `(n, T)`
  P(A_t = 1 | observed past) for binary, or `(n, T, K)` / per-node mappings for categorical.
  Censoring takes `(n, T_c)` P(uncensored). Values on rows not at risk are ignored, and NaN is
  allowed there. Use the data carrier from finding 13.
- (b) Mechanism build. Fill `treatment[t][label]` with the column at each row's assigned arm, and
  `treatment_observed` at the observed arm (F1's stochastic node policies read it). Fill the
  `treatment_by_fold` / `censoring_by_fold` slabs by broadcasting the known values across folds,
  for X27's cross-fitted MSM and X25's clustered cross-fitting.
- (c) Bounds. Apply the plan's refuse-if-moved rule to the raw cumulative product on
  regimen-consistent rows. Products of known factors cross 0.01 by about 7 nodes at 0.5 each, so
  the message must name `gbounds`/`g_bounds`.
- (d) Contract C7. The ICE-TMLE remainder is a sum of terms each carrying a
  `(g_{1:t} − g0_{1:t})` factor. With every treatment and censoring factor known it is zero, and
  the IC is `D*(Q∞, g0)`. With known treatment and estimated censoring the usual double-robust
  conditions apply to the censoring factor only. Sources to read: van der Laan & Gruber (2012)
  Int J Biostat 8(1); Petersen et al. (2014) J Causal Inference 2(2) (the `ltmle` paper).
- (e) Refuse `deterministic.g`-style compositions if any exist in cleverly.
- (f) Evidence. Exact-law E-tests on a two-node SMART law, plus witness W2 for the node arrays.
  Mutations: M7 reads the array at the counterfactual arm instead of the assigned arm, M8 drops
  the censoring array. Pair with `ltmle(gform = matrix, variance.method = "ic", gbounds` set
  explicitly so nothing binds`)` and with `ltmleMSM` (3-D array). Add study cells
  `ltmle_known__q_wrong` and `ltmle_known_treatment__censoring_estimated`.
- (g) Delete X29 from the plan and the parity table.

Q5 is decided: **include**, after F1, X12 and X13 merge.

## E. Tests and study design

**19. (M) The E1 pattern is misattributed.**
`tests/unit/test_stratified_influence_exact.py` does not set `Pn = P0`. It samples a law and
checks the analytic curve (lines 60-156). An exact-law estimate equal to the truth needs either
population weights, which the plan refuses with known `g` (finding 15 lifts that), or integer row
replication in exact law proportions with rational `g0` and `Q̄0`.
Required change: name the construction. Set the E1 tolerance from the fluctuation solver's
tolerance, not a fixed 1e-10, and state the solver tolerance used.

**20. (M) Bounds rule: endorse refuse-when-moved, with four amendments.**
This decides Q1. Amendments:
- (a) Check against every pair the fit actually uses. The ATE family and the ATT/ATC pair (0.025
  auto) differ.
- (b) The LTMLE cumulative rule (finding 18c).
- (c) The DRTMLE fluctuated `g*` is no longer the known mechanism and keeps the shipped truncation.
- (d) The truncation curve stays allowed.

The plan's message is fine. W4's numbers check out: auto lower bound at n=500 is 0.0360 > 0.01.

**21. (M) The mechanism-necessity control may not fail.**
In `estimated_g_wrong__q_wrong`, `g0` depends on `W2` only. The wrong `Q̄` omits `W1²` and `a·W3`,
and keeps main terms that include `a` and `W2`. The both-wrong bias is
`Σ_{w2} c(w2) E[(Q̄0 − Q̄∞)(a, W) | W2 = w2] P(w2)`. The GLM score equations on `1, a, W2` push the
`W2`-conditional residual means toward zero, so the bias can sit inside the margin and the
control is then red.
Required change: before registration, compute the control's population bias numerically (large
Monte Carlo or quadrature) and require it to be at least 4 × the margin. A simple fix is to put an
`a·W2` term in `Q̄0` that the wrong `Q̄` omits. Record the number in the declaration.

**22. (L) The study's pairing block is under-specified.**
Give the pairing reps and `n`, the shared initial `Q̄` (correct for ATT/ATC per finding 7, and both
correct and wrong for ATE), the margin names from the canonical studies, and the
nonzero-targeting witness that method-benchmarking requires. The DRTMLE cells cost about
4000 × 2 s, and the bootstrap and LTMLE cells add cost. Re-derive the 6 h / 12 h budget, keep
the cap declared, and run the R phase and the Python phase in sequence.

**23. (L) E3 wording.**
At the exact law, guards `()` and `("g",)` keep `g = g0`. For guards `("Q", ...)` the exact-law
pass is trivial (finding 5). Say so in the test docstring.

## F. Open questions, decided

| # | decision |
| --- | --- |
| Q1 | refuse when any used bound moves a known value; amendments in finding 20 |
| Q2 | no stacked parametric-`g` curve; C3 restricted to parametric MLE `g` (finding 2) |
| Q3 | **reverse**: ship the column form and carry the mechanism on the data (finding 13) |
| Q4 | support with the shipped curve and C4 algebra; efficient g-weighted ATT recorded as a follow-up; R pairing only at correct `Q̄` (findings 4, 7) |
| Q5 | **include LTMLE** (finding 18); drop X29 |
| Q6 | **lift** `learned_rule=` (finding 11) |
| Q7 | start after X8, X24, X25, X27, F1, X12, X13 merge; use X12 names |
| Q8 | agree; also grep the registry for the `composite.py:437` text, which changes for TMLE |
| Q9 | `LF_known` exists; build the likelihood by hand; no bound; packed categorical predictions; TSM/ATE only (finding 10) |

Refusals after review: **lifted**: `learned_rule=`, `reduced_crossfit="nested"`, `n_bootstrap=`,
`weights=` (with condition), `incremental=` (translation), `evaluation=` (when the companion
declares the columns), LTMLE. **Kept**: CTMLE, `screen_treatment` (as `ValueError`),
`treatment_delta` (TMLE text), continuous treatment, `evaluation=` without companion columns.
