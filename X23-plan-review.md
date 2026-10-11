# X23 plan review (adversarial, one pass)

Reviewer inputs: `X23-plan.md` revision 1; `X18-plan.md` (a), (b) and `X18-plan-review.md`
finding 3; `F4-plan.md` revision 2; `_x18_roadmap_sections.md` (the X23 section); the worktree
`cleverly-tmle-beta-x23` at `6a55f038` (read only); the R sources `_x18_drtmle.R`,
`_x18_estimate.R`, `_x18_fluctuate.R` (drtmle 1.1.2 at `538a3a2`); and one live probe of the
shipped estimators in the worktree venv (`_x23_probe.py`, plans dir, never commit). Policy applied:
the generous natural-extension rule of `AGENT-BRIEF.md`.

Overall: the theory is sound and the construction is the right one. Two things need to change
before implementation. First, the refusal list narrows the composite below *both* of its parents
(the complete-data DR-TMLE route and the shipped missing-outcome TMLE), on compositions that need
no new code and no new theory; the generous rule says lift them. Second, the "shipped numbers are
unchanged" claim rests on a predicate (`complement_form`) that most of the listed sites cannot
evaluate, because they hold a bare array and key the complement on its shape; the plan must name
the carrier and add the readers that would silently use the wrong indicator. Severity: blocker,
major, minor, info.

## A. Theory

### 1. Identification and the chain rule hold. Info, with one wording requirement.

Checked by hand: under consistency, $Y(a)\perp A\mid W$, $Y(a)\perp\Delta_A\mid A,W$ and
$Y\perp\Delta_Y\mid A,\Delta_A=1,W$, $E\{Y\mid A=a,\Delta_A=1,\Delta_Y=1,W\}$ collapses to
$E\{Y(a)\mid W\}$ in three steps, and $g_a = P(\Delta_A=1\mid W)P(A=a\mid\Delta_A=1,W)
P(\Delta_Y=1\mid A=a,\Delta_A=1,W)$ is the law of total probability, so no factor needs a causal
reading. Theorem 1 of Benkeser et al. (2017) applies to $O'_a=(W,C_a,C_aY)$ as stated.

Required wording, on the theorem page and in the refusal messages of finding 15: the stated
conditions let $\Delta_A$ depend on $A$. Then $P(A=a\mid W)$ is **not identified** from the
observed data (only $P(A=a\mid\Delta_A=1,W)$ is). That single fact is the true reason ATT, ATC,
`ey_obs`, PAR, PAF, `incremental=`, `shifts=` and `msm=` are refused with a missing treatment: their
targets or clever covariates read $P(A\mid W)$ or the observed treatment law. The plan's current
reasons ("condition on the treatment value", "evaluates a rule at each row's recorded treatment")
describe the implementation, not the identification gap. Write the gap.

### 2. The composite floor at the defaults is $10^{-6}$. Minor.

Q4's `composite_bounds = (g_lo * nb**k, g_hi)` gives $0.01\cdot0.01^2 = 10^{-6}$ with both
indicators present, against $10^{-4}$ for the shipped D&vdL route (each factor bounded, two
factors). The construction is consistent (the initial clip is a no-op, as the plan says), but the
tilt can then drive $g_{c,a}$ three orders of magnitude lower than any shipped route allows.
Required: state the effective number on the theorem page and the method-evidence page; make the
positivity report print the composite row with its minimum and the share of rows below `g_lo`
(drtmle's `tolg` scale, so a reader can compare); and have the truncation curve report which of
the two factors a sweep of `g_bounds` moved. No change to the floor itself is required, but the
alternative (floor the composite at `g_lo` after the tilt, as drtmle's `tolg` does to the product)
must be named and rejected or adopted in the plan, not left implicit.

### 3. Page-25 reading and the K-stack. Info.

The $T=AM$ objection is about discarding known design information. On an observational law
nothing about $g_A$ is known, and the composite discards nothing. The per-arm stack with no shared
fluctuation parameter is F4's argument and transfers. No change.

## B. "Shipped fits keep their numbers" and the complement form

### 4. The predicate cannot be evaluated where the plan puts it. Major.

`complement_form(propensity) = n_arms == 2 and propensity.simplex` needs a `Propensity`. Of the
2.4 sites, these hold a **bare array** and key the complement on its shape or on
`len(arms) == 2`:

| site | what it keys on today | on an `(n, 2)` composite array |
| --- | --- | --- |
| `influence.py:1166-1185` `reduced_correction_parts` | `len(reduced.arms) == 2` then `raw.reshape(-1)` | reshapes `(n, 2)` to `2n` and fails on broadcast (loud, but it must be rewritten) |
| `fluctuation/reduced.py` `reduced_mechanism_covariate`, `_bounded_armwise_propensity` | `values.ndim == 1` | already take the column-by-column branch for `(n, 2)`; no change needed |
| `targeting.py:1182, 1209` | `len(arms) == 2` | would call the binary one-tilt solver with a `(n, 2)` array |
| `targeting.py:1416-1443` `response`, `targeted_g`, `inner_g` | `len(arms) == 2` | `response` would be `1(A = a_1)` instead of the codes the armwise solver needs |
| `targeting.py:2538` `_propensity_from` | `len(arms) == 2` | would build the complement from column 0 of a 2-column array |
| `tmle.py:4193` `reported_mechanism` with no mechanism tilt (`guard=()`) | `len(arms) == 2` -> `nuisance.propensity.arm(arms[1])` | returns the **treatment factor**, not the composite, to every reader |

Required plan change: declare one carrier for the composite's two-arm form. The cheapest
consistent rule is the one `fluctuation/reduced.py` already uses: **the targeted mechanism array
is `(n,)` exactly when the complement form applies, and `(n, K)` otherwise**, and the composite
route always carries `(n, 2)` with `Propensity(..., simplex=False)`. Then every `len(arms) == 2`
branch above becomes a shape test (or reads `propensity.simplex` where a `Propensity` exists), and
a test asserts the two carriers agree (`_propensity_from(values, arms, simplex=False)` round-trips
`(n, 2)` at K = 2; `Propensity.simplex` is `False` on every composite result). "Every shipped
complete-data fit has `simplex=True`" is verified: no constructor in `src/` passes
`simplex=False` (`sensitivity/positivity.py:840` records the same fact), so the predicate is safe
once it is evaluated on the right object.

### 5. Readers of `data.treatment` on the composite route use the wrong indicator. Major.

I1 says every indicator downstream is `view.treatment == arm`. But `correction_parts`
(`influence.py`, module level, rebuilt from `result.data` on a loaded result) passes
`data.treatment` and `data.observed` to `reduced_correction_parts`, which forms
`(a == arm)` from the **raw** codes. On a row with $\Delta_A = 1$ and $\Delta_Y = 0$ the raw code
is a real arm, so `1{A=a}` is 1 while $C_a$ is 0: the reported `D_g` curve, `correction_check`
and the score checks would all read a different indicator from the one the fit solved. The same
applies to `validation/drtmle.py`, the truncation curve, `retarget`, and the positivity report.

Required: a grep-backed list of every reader of `data.treatment` and `data.observed` on a DR-TMLE
or TMLE result, each routed through `composite_view(data)` when the recorded route is
`"composite"`; a test that `correction_check` on a composite fit reads $C_a$ (mutation: feed the
raw codes and the identity fails on the $\Delta_A=1,\Delta_Y=0$ rows). `sensitivity/positivity.py:840`
reads `1 - inside.max()` as the control denominator "because nothing in `src/` builds a two-arm
`simplex=False` mechanism today"; X23 builds one, so that line must be restructured, not left as a
recorded exception.

### 6. The view must never enter `fit_nuisances`. Minor.

`composite_view` sets `observed = Delta_A * Delta_Y`, so `view.has_missing_outcome` is `True` and
`fit_nuisances(view)` would fit a missingness mechanism on the composite indicator with design
`[A, W]` containing `NaN`. The plan's nuisance table fits on the original data with masks, which
is right; say explicitly that the view is for targeting, influence and validation only, and add
an assertion in `composite_view`'s consumers (or a test) that no learner is fitted on a view.

## C. Data layer

### 7. One gate, not a list. Major.

With `treatment_delta=` declared, `CausalData` carries `NaN` codes and reaches **every**
estimator and every reader of `.treatment`. 2.6 enumerates refusals per composition, which
leaves the default open: any estimator or reader the list misses computes on `NaN`. Required:
one gate in the shared preflight (`TMLE._resolve_estimands_for_data` or
`_preflight_fit_configuration`, inherited by `CTMLE` and `DRTMLE`) that refuses
`data.has_missing_treatment` unless `missing_data_route(...) == "composite"`; the 2.6 table then
supplies the messages for the named compositions and one generic message covers the rest.
`CausalStudy.identify`, `assessment.py` (arm counts), `validation/nuisance.py`,
`PositivityReport` and `datasets` summaries that call `np.unique`/`bincount` on the codes need a
grep and either the view or a refusal. E16 and the sweep do not reach non-estimator readers.

### 8. The observed-design prediction needs the fill too. Minor.

`cross_fit_predictions` returns an `"observed"` prediction for every nuisance. For
$\pi_Y(a, W)$ (design `[A, W]`, trained on $\Delta_A=1$) and $\bar Q(a, W)$, the observed design
on a $\Delta_A=0$ row holds `NaN`, and sklearn raises on predict. `treatment_design(missing_as=)`
must be the design every observed-design prediction reads on the composite route, or the route
must skip the observed-design prediction for those two learners. E11 then pins both.

### 9. Minor data-layer points.

- "all 1 is refused" for `treatment_delta=`: mirror `check_delta` exactly, whatever it does for
  `delta=`; do not write a stricter rule for the treatment than for the outcome.
- A coded `A` on a $\Delta_A=0$ row is accepted and ignored, as `check_outcome` does for `Y`.
  Agreed; it is what makes E12 reachable. Record it on the data page.
- `CausalData.with_treatment` validates codes against the declared support, so a permuted
  column with `NaN` would be refused there, not in the refuter. If `placebo` stays refused with a
  missing treatment, pin that it refuses **before** `with_treatment`. Permuting within the
  $\Delta_A=1$ rows is a cheaper, well-defined alternative (finding 18).
- `encode_treatment(recorded=None)` keeps LTMLE byte-identical; the plan's LTMLE pin is right.

## D. Refusals: which are new theory, which are reachable now

Probe results (shipped tree, `_x23_probe.py`): the in-sample missing-outcome `TMLE` accepts
`weights=`, `id=`, `strata=` (with the stratum in `covariates=`), `att`, `n_bootstrap=`,
`screen_treatment=`. The complete-data `DRTMLE` accepts `weights=`, `id=`, `guard=("Q",)`,
`guard=("g",)`, `reduction="bivariate"`, `n_bootstrap=`, `screen_treatment=`. The randomized
missing-outcome `DRTMLE` accepts `id=`. `repeats=2` with `cross_fit=False` is a `ValueError` for
every estimator. The composite is the complete-data route on the view, so each row below that the
complete-data route accepts needs no new code.

### 10. `weights=`: lift on both composite routes. Major.

Both parents accept fixed weights (probe). A known weight is a step in the Eligibility table, and
`fit_reduced` already threads `data.weights` (`estimators/reduced.py:867, 912`). The plan's
message "has no contract" is not true of the construction. Required: accept `weights=` on the
composite TMLE and composite DR-TMLE; keep the F5 `estimated_weight_plugin` status rule for
`weights_estimated=True`; add E1 with a `W`-dependent weight (the exact weighted functional is a
finite sum) and a weighted E16 row. The D&vdL route keeps its own weight refusal (not this PR).

### 11. `id=`: lift on both composite routes. Major.

Cluster-as-unit changes the covariance and the fold draw only (`inference.md#clusters`); the fit
on the view is unchanged. Both parents accept it, including the randomized missing-outcome DR-TMLE.
Required: accept, with a test that the composite point estimate is identical with and without
`id=` and the SE reads the cluster sums.

### 12. `strata=`: lift on the composite TMLE; the DR-TMLE refusal already exists. Minor.

The shipped missing-outcome TMLE fits strata in its pooled outcome step (probe). A finite
partition is a listed step. `DRTMLE` at a non-empty guard refuses strata everywhere through
`refuse_stratified_targeting` (X8); the composite DR-TMLE meets that refusal with that message,
so write no new one.

### 13. `repeats > 1`: delete the row. Minor.

Unreachable in sample for every estimator (probe: `ValueError` at `fit`). A refusal row for an
unreachable composition is dead code and a false DoD item.

### 14. Partial guards (Q5): lift. Major under the generous rule.

The complete-data route ships `guard=("Q",)` and `("g",)` (probe; `evidence.md` lines 115-148
"each single guard is its own construction", exact-law oracle witnesses, no registered study).
Theorem 1's single-equation forms on $O'_a$ are the same reductions. The plan's reason ("the D&vdL
route also requires both guards") is about a different estimator. Required: accept both partial
guards on the composite with E1-E4 parametrized over `guard`, plus the partial-guard correction
invariant test (`correction_check` reports one term). If the orchestrator prefers to keep the
refusal, the message must say "not wired in this PR", not cite D&vdL.

### 15. `reduction="bivariate"`: lift. Major.

Shipped on the complete-data route (probe; `dr-tmle/index.md:150`, van der Laan 2014 Theorem 3 as
Benkeser et al. cite it). drtmle supports it with `DeltaA` and `DeltaY` (`R/fluctuate.R` lines
169-172, the bivariate `H2` with the composite indicator). On the view it is the same construction,
with no multinomial involved. The plan reuses the D&vdL wording ("its own five reductions"), which
is false for the composite. Required: accept, parametrize E1-E4 over `reduction`, and keep the
`gr2 is NaN` pin. `evaluation=` and `reduced_crossfit="nested"` may stay refused, with an honest
message ("the nested construction carries one fold-free mechanism; the composite has three
factors, and this PR does not carry them") and a pinning test.

### 16. ATT, ATC, `ey_obs`, PAR, PAF with a missing treatment: keep, reworded. Minor.

Genuinely unidentified under the stated conditions (finding 1), so these are not standard steps.
Note that for the `delta=`-only observational composite DR-TMLE they are refused by the existing
DRTMLE estimand rule (unchanged), and the composite TMLE with `delta=` only is the shipped path,
where `att` already works (probe). The new refusal is needed only for a missing treatment.

### 17. `randomized=True` or `treatment_probabilities=` with a missing treatment: keep. Info.

The declaration selects D&vdL by name; the remedy is to drop it. Routing to the composite with a
warning would be more generous but changes a declared construction silently. Keep.

### 18. Post-fit rows with a missing treatment. Minor.

- `missingness_tilt`: the stated reason ("does not vary $\Delta_A$") does not refuse anything in
  itself; a tilt of the $\Delta_Y$ condition while holding the $\Delta_A$ condition is the
  ordinary single-assumption sensitivity analysis. The re-mix reads $\pi_Y(a,W)$ and $\bar Q^*$,
  both defined on the composite. Lift if the re-mix formula is unchanged, with the sentence
  "holds the treatment-missingness condition fixed" on the page; else keep with that sentence as
  the reason.
- `placebo_treatment`: permute within $\Delta_A=1$ rows (one line) or keep refused; either way pin
  the behavior.
- `screen_treatment=True`: screening on the $\Delta_A=1$ rows is a one-line mask. Lift or keep;
  not a theory question.
- `variable_importance`, omitted-variable bound, simulated confounding: keep as planned.

### 19. `cross_fit=True` (Q7): keep, F21. Info.

The plan names it as a follow-up, and the shipped cross-fitted missing-outcome contract has fold
preflights the composite would need. Accept.

## E. Tests, witnesses, mutations

### 20. An independent per-arm Theorem 1 reference at K = 2. Major.

Q13 says the composite DR-TMLE at K = 2 has no bit pin. The exact-law E1-E4 are blind to the
corrections at the truth, E13 covers K >= 3 only, and the drtmle pairing tests one limit. F4's
review required a test-local reference implementation under live drift (W9); X23 needs the same
for the composite: a test-local Benkeser Steps on $(W, C_a, C_aY)$ with the same reduction
learners, run under E2's and E3's drifts with nonzero tilts asserted as preconditions, agreeing
with the composite fit within a tolerance measured and pinned with the gap in a comment. That is
the evidence that the K = 2 composite with two independent tilts is Theorem 1 per arm.

### 21. Witness power must be computed, not hoped. Minor.

E5-E8 assert "misses the truth by more than 0.01". Compute each omitted-factor and
renormalized limit in the law module at import (a finite sum under the drift) and assert the
margin there, so a law edit that collapses a witness fails at import rather than passing a weak
test.

### 22. Routing tests. Minor.

Add explicit pins that (i) `TMLE` with `delta=`, an observed treatment and no `randomized=` stays
`"missing_outcome"` and bit-identical to the shipped fit, (ii) `DRTMLE(guard=())` with `delta=`
observational is the same, and (iii) `DRTMLE(guard=("Q","g"), randomized=True)` with `delta=` is
`"randomized_missing_outcome"` at K = 2 and K = 3 (F4's pin). The 3.2 replay covers numbers; the
route stamp needs its own test.

### 23. E17 kinds and the gate. Info.

Fine as planned. Add a `tmle+missing_treatment+weights` or `+id` kind if findings 10-11 are
adopted, so the lifted compositions carry capability rows.

## F. Comparator pairing with drtmle 1.1.2

### 24. `NA` treatment handling, read from source. Info, one requirement.

- `R/drtmle.R` 207-209: `DeltaA = as.numeric(!is.na(A))`, `a_0 = unique(A[!is.na(A)])`. Pass
  `a_0` explicitly in code order (the plan does).
- `R/fluctuate.R` 28, 98, 169-172: `A == a & DeltaA == 1 & DeltaY == 1`. With `A = NA` and
  `DeltaA = 0`, R's three-valued logic gives `NA & FALSE = FALSE`, so the covariate is 0 on every
  unrecorded row. No `NA` propagates.
- `R/estimate.R` 1109-1110, 1164-1165, 1339-1340, 1472-1473: `Aeqa[is.na(Aeqa)] <- FALSE` in
  every reduced regression. The `glm_Qr` slip (1176-1178) is harmless with `NA` coding, as the
  plan says, and would bite only in the fallback (coded `A` with explicit `DeltaA`), where the plan
  correctly switches to `SL_Qr`.
- With `gn` and `Qn` supplied, `estimateG` is skipped (`drtmle.R` 364). `fluctuateG` applies
  `trimLogit(g, tolg)` to the supplied composite; `min g_c >= 0.07 > 0.01`, so it never binds.
- `out$tmle` (`drtmle.R` 861, 884) is `fluctuateQ1` alone: one `glm` logistic fluctuation with
  covariate `C_a / g_c`, scaled by `min(Y)`/`max(Y)`. On a binary outcome that is the same MLE the
  composite TMLE's Newton solve converges to, so the pairing is between the same estimator.

Requirement: the runner must pass `Y` as `NA` on $\Delta_Y=0$ rows **or** keep the shipped
runner's convention (a coded `Y` with explicit `DeltaY`); state which, because `fluctuateQ1`'s
`l, u` scaling reads `min(Y, na.rm=TRUE)`. Either works on a binary outcome; say so in the README.
The fallback of 3.3 is unlikely to be needed; keep it declared.

### 25. Oracle composite columns for `gn`. Info.

With `pi_treatment[w, a] = P(Delta_A = 1 | A = a, W = w)`, the composite is
$g(a\mid w)\,\pi_A(a, w)\,\pi_Y(a, w)$ directly; the chain's conditional factors multiply back to
it. Write the identity in the law module docstring so a reader does not look for a separate
$P(A=a\mid\Delta_A=1,W)$ table.

## G. Study design

### 26. Cells, R, MC error, budget, policy. Info, two additions.

The cell set mirrors F4's (adopted after its review); R = 800/1,200/2,400 with the stated
half-widths is consistent; the budget is a planning estimate re-measured in the smoke run; the
red-cell policy is declared before the run. Two additions:

- If findings 10 and 11 are adopted, the weighted and clustered compositions need evidence rows.
  A registered cell is not required by the DoD for a composition the parent studies already cover
  (`weighted-point-treatment-tmle`, `clustered-point-treatment-cv-tmle`), but the method-evidence
  page must say which instrument covers each, and E16 must exercise both.
- `simultaneous_coverage` measures the missing-treatment shapes only. The `delta=`-only
  observational composite band (5 names) has the same shape as the binary D&vdL band RM36
  measures; say on the page that it is covered by shape, or add the cell.

### 27. The exact law's saturation guard. Info.

Three `W` levels, as F4 finding 14 requires. On the composite at K = 2 the outcome tilt is armwise
with one covariate per arm, so saturation is less likely than on the D&vdL two-parameter tilt, but
the E4 precondition (nonzero tilt coefficients) stays required.

## H. Docs, roadmap, overlaps

### 28. Docs rows the plan does not list. Minor.

- `point-treatment-tmle.md` "Weights, strata, and clusters" (line 386) and `inference.md#clusters`
  if findings 10-12 are adopted.
- `sensitivity/positivity.py:840` comment (finding 5) and the positivity page's composite row.
- X18's `_x18_dependent_apply.py` writes a pinned **test string** ("written yet; docs/roadmap.md
  X23 tracks this work.", line 134) and four doc rows naming X23 (lines 27-43, 198). The plan's
  grep catches `X23`; add `tests/` to the grep path (it has it) and list the test string so it is
  not missed.
- `theorem.md` lines 140-149 ("Observational treatment and missing treatment remain refused")
  is the paragraph to rewrite, not only line 148.

### 29. Roadmap edits. Info.

Deleting the X23 row and section, narrowing F5, and adding the cross-fit line to F21 are right.
If findings 10-15 are adopted, F5's list of DR-TMLE compositions that stay refused shrinks to:
partial guards and bivariate only if the orchestrator keeps them; `evaluation=` and nested
reductions on the composite; strata at a non-empty guard (X8, already there).

### 30. Overlap with F4 and X18. Info.

`complement_form` is `False` at K >= 3 regardless of `simplex`, and `True` at K = 2 for every
`simplex=True` mechanism, so F4's K = 2 literal pin and its K >= 3 armwise D&vdL route are
unchanged. F4's `_missing_outcome_state` passes `simplex=True` for an off-simplex `(n, K)` state;
that is harmless at K >= 3 and the plan must not "fix" it. After X18 merges, take its verdict-page
convention for the owning-row column.

## Decisions on Q1-Q14

| id | decision | note |
| --- | --- | --- |
| Q1 | **accept**: require `treatment_delta=` | no strong reason against; the outcome rule is the precedent, and E12 needs it. Accept a coded value on a $\Delta_A=0$ row (ignored), mirroring `check_outcome`. Record the deviation from the roadmap's "coded as a missing value" |
| Q2 | accept the chain | it reduces to the shipped $g\pi$ (E14) and matches `estimateG`; the direct per-arm regression is not offered |
| Q3 | accept `missingness_learner` for $\pi_A$ | document it beside `drtmle`'s single `SL_g` |
| Q4 | accept, with finding 2 | state the $10^{-6}$ effective floor; positivity row; name the rejected alternative |
| Q5 | **lift** partial guards (finding 14) | or an honest "not wired" message |
| Q6 | **lift** `weights=` and `id=` on both composite routes; **lift** `strata=` on the composite TMLE; **delete** the `repeats` row; **lift** bivariate; keep `evaluation=`/nested with an honest message | findings 10-15 |
| Q7 | accept the cross-fit refusal; F21 | |
| Q8 | lift the tilt with a missing treatment if the re-mix is unchanged; else keep with the "held fixed" sentence | finding 18 |
| Q9 | accept `out$tmle` as the composite-TMLE comparator | finding 24: same MLE on a binary outcome |
| Q10 | accept the fallback; expect not to need it | R's `NA & FALSE = FALSE` (finding 24) |
| Q11 | accept | |
| Q12 | accept, with the base-class gate (finding 7) | the sweep does not reach non-estimator readers |
| Q13 | **add** the per-arm Theorem 1 reference under drift (finding 20) | |
| Q14 | accept | |

## Summary of required plan changes

| # | severity | change |
| --- | --- | --- |
| 4 | major | name the carrier of the two-arm form; rewrite the shape-keyed sites; `reported_mechanism` at `guard=()` |
| 5 | major | route every `data.treatment`/`data.observed` reader through `composite_view`; restructure `positivity.py:840` |
| 7 | major | one shared preflight gate; grep of non-estimator readers |
| 10, 11 | major | lift `weights=` and `id=` on both composite routes |
| 14, 15 | major | lift partial guards and bivariate (or honest messages) |
| 20 | major | independent per-arm Theorem 1 reference under drift at K = 2 |
| 1, 2, 6, 8, 9, 12, 13, 16, 18, 21, 22, 28 | minor | as stated |
| 3, 17, 19, 23-27, 29, 30 | info | verified or small additions |

No blocker. The row's verdict (X18 (a) and (b): qualifies) stands.
