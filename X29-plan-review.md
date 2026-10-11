# X29 plan review (rev 1)

Reviewer: plan reviewer, 2026-10-06. Sources read: `X29-plan.md` (with the orchestrator decisions),
`X17-plan.md` rev 2, `_x17_bcvdl.txt` (Section 3 steps 1-7, Theorem 1, Appendix C, Appendix F
conditions (i)-(vi), Lemma 1, the proof's R21-R24), `_x18_estimate.R` / `_x18_drtmle.R` /
`_x18_fluctuate.R` (drtmle 1.1.2), and the x29 worktree at `d7727727`: `estimators/composite.py`,
`estimators/ctmle.py` (status hook 698-732, oat nuisances 1014-1192), `estimators/tmle.py`
(1640-2060, 2320-2345, 3290-3395), `estimators/_strata.py`, `sensitivity/missingness.py`,
`inference/influence.py:1136`, `tests/canonical/drtmle_composite/run_study.R`,
`tests/studies/evidence/{registry,properties,property_verdicts,inference}.py`, roadmap F5/F21.

Verdict: the scientific core is right (finding 1). Two HIGH defects in the plan's control flow and
admitted surface (findings 2, 3), one MEDIUM comparator trap (5), one MEDIUM scope-accounting gap (4).
Decisions Q4, Q5, Q9 are in findings 6-8.

---

## 1. CONFIRM (the crux): the product design is the right Theorem 1 design, and q_a-only conditioning keeps MAR identification

**Evidence.**

- Chain rule on the design sigma-field. With `q = Qbar_n(a, W)` (and `S` with strata):
  `P(C_a=1 | q) = P(Delta_A=1 | q) * P(A=a | Delta_A=1, q) * P(Delta=1 | A=a, Delta_A=1, q)`.
  The plan's fit masks (2.1: treatment factor on recorded rows; outcome-observation factor on
  `A=a` and recorded; treatment-observation factor on every row) give exactly these three
  conditionals. This holds for every law, as `composite.py`'s module docstring says of the
  W-level product. Note that the treatment factor is `P(A=a | Delta_A=1, q)`, not `P(A=a | q)`;
  the plan's prose "P(A=a|q) P(Delta=1|A=a,q) P(Delta_A=1|q)" is shorthand and should say so.
- MAR enters only through the outcome regression. On `O'_a = (W, C_a, C_a Y)`,
  `Qbar_0(W) = E[Y | C_a=1, W]`, and `E[Y(a)] = E_W Qbar_0(W)` under the X23 conditions. That step
  conditions on all of `W`. The design never needs a MAR property. Theorem 1's proof uses two
  facts only, and both hold for any design that is a function of `q`:
  (a) double robustness, `P0 D(Qbar_0, Q_0W, G*) = E[ E[C_a (Y - Qbar_0) | W] / G*(q) ] = 0` for
  every `G*`, because `E[C_a (Y - Qbar_0(W)) | W] = P(C_a=1|W) (E[Y|C_a=1,W] - Qbar_0(W)) = 0` by the
  definition of `Qbar_0`, with no MAR assumption;
  (b) the R2 chain (pp. 30-31): replace the true `G_0(W)` by `C_a` (the multiplier is
  `W`-measurable), then `C_a` by `E[C_a | Qbar_n, Qbar*_n, Qbar_0]` (the multiplier is measurable
  in those, which needs every factor to read `q` only and `Q*(a, .)` to be a function of `q`).
  So conditioning each factor on `q_a` alone does not break identification; it is precisely the
  collaborative choice that Theorem 1 licenses once `Qbar_n` is consistent.
- Condition (iii) for a product. For factors in `[0, 1]`,
  `|prod a_i - prod b_i| <= sum |a_i - b_i|`, so the product converges at `o_p(n^{-1/4})` in
  `L2(P0)` if each factor does. One step is missing from the plan: each factor is fitted on a
  subpopulation (`A=a` rows; recorded rows), so its rate is in `L2(P(. | A=a, Delta_A=1))`. The
  transfer to `L2(P0)` uses `E f(q)^2 <= E[f(q)^2 | sub] P(sub) / inf_q P(sub | q)`, which needs
  the projections of the preceding factors bounded below. That is condition (d) and the
  positivity clause, so the step holds, but the contract must state it.

**Required plan change.** In 1.3 step (h) add the double-robustness sentence and "the design
needs no MAR property; MAR enters through `Qbar` only". In "inherited conditions" add the
subpopulation-to-`L2(P0)` transfer and that it rests on the positivity of the preceding factors.
In 1.2 write the treatment factor as `P(A=a | Delta_A=1, q_a)`.

## 2. HIGH: R1 does not fall through as the plan says

**Evidence.** `missing_treatment_refusal` (`composite.py:428-518`) checks, in order: the
collaborative clause (`method == "collaborative_tmle"`), then
`if method not in ("tmle", "drtmle"): return _message(data, "This fit is not one of those
compositions.", ...)`. A per-arm `oat` fit that skips the narrowed collaborative clause has
`method == "collaborative_tmle"` and so meets the generic refusal next. It never reaches the
`cross_fit` clause (F21 sentence) or the target clause. Plan 2.6 R1 ("A per-arm oat fit falls
through to the shipped clauses. Cross-fitted, it meets the shipped sentence unchanged") is false
for the code at `d7727727`.

**Required plan change.** 2.2 composite row: also admit a per-arm `oat` `CTMLE` at the method gate
(for example `method not in ("tmle", "drtmle") and not per_arm_oat`), using one shared predicate
with `per_arm_design_admits`'s first line so the two cannot disagree. 3.1 #12 asserts the
cross-fitted per-arm message is the F21 sentence and that an in-sample per-arm `ey_obs` request
meets the `_UNIDENTIFIED_TARGETS` sentence, not the generic one. Also update the refusal prefix of
`_resolve_natural_course_contract` ("... currently support ordinary TMLE under their audited
implementation contracts"), not only its method clause.

## 3. HIGH: strata x natural course is admitted with no witness and no registered cell

**Evidence.** 1.3 admits "every X17-admitted configuration with `strata=`, `delta=` or both, in
sample and cross-fitted ... plus `ey_obs, par, paf` without a missing treatment". The natural-course
contract (`tmle.py:1935-2008`) does not refuse strata, and 2.2 edit (2) takes the per-arm fit off
the arm-indexed surface, whose strata clause (`tmle.py:1924`) is what refuses the stacked joint
fit with strata today. So a cross-fitted per-arm fit with `strata=`, `delta=` and `par`/`paf` is
admitted. The roadmap's own F21 follow-up table records exactly this composition for TMLE as
needing "the finite-partition step ..., with a witness and a registered cell". The plan has
neither: 3.1 #7 has no strata variant, and `interval_calibration/strata_missing` lists only the
marginal and stratum `ate`. The in-sample joint stratum natural course (`_stratum_natural_course`,
`tmle.py:3366`) with per-arm factors is likewise unevidenced.

**Required plan change** (choose before the declaration commit; the first is preferred under the
limit-refusals policy):
- add `ey_obs`, `par`, `paf` (marginal and per stratum) to the estimands of
  `interval_calibration/strata_missing` (no extra fits), and add a strata variant to 3.1 #7 (each
  stratum `ey_obs` equals an unstratified per-arm fit on the stratum subset, to 1e-9; the marginal
  equals the `P_n(S=s)` mixture with the mass term, witness above 1e-3), in sample and
  cross-fitted; or
- withhold or refuse the natural-course estimands with `strata=` on a per-arm fit and say so in
  1.3 and in the F21 table.
If adopted, the F21 table row stays for ordinary TMLE and gains one sentence that per-arm `CTMLE`
ships it.

## 4. MEDIUM: leaving the arm-indexed surface drops eleven clauses; the plan accounts for three

**Evidence.** `_resolve_arm_indexed_missing_contract` (`tmle.py:1836-1933`) refuses, for a
cross-fitted arm-indexed missing-outcome fit: the C-TMLE clause, the linear fluctuation, the
one-step update, target weights, `cv_evaluation`, `att`/`atc`, an unbounded continuous scale, a
supplied `split_plan`, `repeats != 1`, fold targeting, weights, `id=`, strata and bootstrap. Plan
2.2 edit (2) returns `False` from `_on_arm_indexed_stacked_surface` for a per-arm fit, so all of
them go at once. 2.5 decides strata, weights, repeats, linear/one-step/target weights and
bootstrap; `CTMLE` already refuses fold targeting and `cv_evaluation` (`ctmle.py:752, 807`), `att`
and `atc` on `oat`, and `id=` (F22); the scale rule is kept. `split_plan` is not mentioned. Also,
`_preflight_missing_outcome_folds` (`tmle.py:2010-2027`) runs the arm-indexed content preflight
only for `tmle`; for per-arm `CTMLE` the general `_check_training_support` (`tmle.py:2333-2344`)
then runs, plus the new R3. The plan does not say this.

The admitted set is wider than what ordinary TMLE ships for the same data (TMLE refuses the
cross-fitted linear fluctuation, one-step, target weights, weights and strata with missing
outcomes). The per-arm fit earns it through the reduction to X17 on `O'_a`. That argument applies
to ordinary TMLE too, so the asymmetry is package conservatism, not theory.

**Required plan change.** Add a table to 2.5 with one row per dropped clause: disposition
(admitted / refused by an earlier `CTMLE` rule / status) and the test that pins it (3.1 #9 or
#12). Name the `split_plan` disposition. State which preflight replaces `_preflight_arm_indexed_folds`
for the per-arm fit (general support check + R3) and add one fast test of a fold with no respondent
in arm `a`. In `cv-tmle.md` (step 9) say in one sentence why per-arm `CTMLE` is admitted where the
TMLE contract refuses. Suggest to the orchestrator a later row to lift the same TMLE clauses by the
same reduction (out of X29 scope).

## 5. MEDIUM: drtmle runner, the `A` coding on `DeltaA = 0` rows (settle now, not in step 2)

**Evidence.** `estimateG`'s GLM branch tests
`length(a_0) == length(unique(A)) & length(unique(A[!is.na(A)])) == 2` (`_x18_estimate.R:318`; the
SL branch at 179 is the same). `unique(A)` keeps `NA`, so an `A` with `NA` on unrecorded rows has
three unique values and enters the multi-level branch. There `paste0("A~", glm_g)` (line 353) pastes
the named list, and `colnames(thisDat) <- c("A", colnames(W))` (line 351) has the wrong length (the
design holds the `Q1W`/`Q0W` columns). The X23 composite runner passes `A` with `NA` safely only
because it supplies `gn`, so `estimateG` never runs. X29 runs `estimateG`.

drtmle's default `DeltaA = as.numeric(!is.na(A))` (`_x18_drtmle.R:207`) means a non-`NA` coding
must pass `DeltaA` explicitly. Everything downstream masks by `DeltaA`: the `A` fit uses
`trainDeltaA == 1` rows (lines 319-321), the `DeltaY` fit uses `include <- (trainDeltaA == 1)`
(line 381), and `fluctuateQ1` uses `A == a & DeltaA == 1 & DeltaY == 1` (`_x18_fluctuate.R:28`).
`Y = NA` on `DeltaY = 0` rows is safe (`glm` drops rows whose `H1 = 0`; the X23 composite pairing
passed with `NA` outcomes).

Confirmed equivalence with `stratify = TRUE`: `gn[[1]] = gn_A[[1]] * gn_DeltaY[[1]] * gn_DeltaA`
(lines 585-591), with `gn_A[[1]] = P(A_rec = 1 | DeltaA = 1, Qn)` (two-level GLM branch 316-331),
`gn_DeltaY[[1]]` fitted on `DeltaA == 1 & A == a` rows (glm stratify branch 521-548), and
`gn_DeltaA` on every row (116-169). `tolg` floors the product only (593-596). With
`stratify = FALSE` the `DeltaY` formula `B` has no `A`, so it fits `P(Delta = 1 | q)` on all
recorded rows. That is the plan's "observation factor on every row" mutation, so `stratify = TRUE`
is required. `drtmle`'s `stratify` is arm-stratification of the `DeltaY` regression, not baseline
strata; keep the two words apart in `references.md`.

**Required plan change.** 3.3: code `A` as `as.numeric(A == a)` with `0` on unrecorded rows, and
always pass `DeltaA = dA` (all ones on laws without a missing treatment). Fix the 1.5 line
references: the `A` factor is lines 316-331, not 116-169 (that is `DeltaA`). The `DeltaY` glm
stratify branch is 521-548, and the product is 585-591.

## 6. DECISION Q4 (repeats with missing data): withhold, as the plan proposes

**Evidence.** The orchestrator's test is whether the combination reaches F21's unproven report.
X17 step (f) admits `repeats` through `median_estimates` (`inference/influence.py:1136-1166`). That
is the coordinatewise median with the split-dispersion variance
`median_r{sigma_r^2 + (psi_r - psi~)^2}` of Chernozhukov et al. (2018), eq. 3.14. It is not a plain
fixed-dimension average. F21 (roadmap 1253-1268) records as open exactly "its coordinatewise median
and split-dispersion variance ... to the targeted MAR plug-in". A per-arm fit with missing data and
`repeats > 1` produces that report for a targeted MAR plug-in, so it reaches F21's open item.

**Decision.** Keep the key line (`missing and repeats > 1 -> generated_design_plugin`), the 2.7
reason sentence, and the natural-course "set repeats=1" refusal. Complete data with strata keeps
X17 (f). The `missingness_tilt` multi-draw branch becomes reachable on these non-admitted fits.
F21's sentence "No admitted fit reaches the multi-draw branch" stays true; add a fast test that the
tilt on such a fit reports the plug-in columns.

## 7. DECISION Q5 (`missingness_tilt`): keep it, by keeping the full-W `pi(a, W)` for the tilt; drop R4

**Evidence that the plan's design would make the tilt wrong.** The tilt mixes
`pi_a(W) Q*(a,W) + (1 - pi_a(W)) expit(logit Q*(a,W) + gamma)` and averages over rows
(`missingness.py:470-498`). It reads `repeat.nuisance.bounded_missingness(...)`, which is the stored
`nuisance.missingness` (line 463). Under the plan, that field holds the design factor
`pi~_a(q_a) = E[pi_a(W) | A=a, q_a]`. The per-arm `Q*(a, .)` and `Q_miss` are functions of `q_a`.
The tilt parameter therefore needs `E[pi_a(W) | q_a]`, which differs from `E[pi_a(W) | A=a, q_a]`
unless `A` is independent of `W` given `q_a`. The plan's 2.6 R4 argument is right. As planned
(`fit_observation=False` and the design factor in `nuisance.missingness`), the tilt would silently
compute a different parameter. That would remove a feature that runs today (X17 per-arm `delta=`
fits keep the full-W `pi`).

**Decision (per the orchestrator: do not remove a working feature).** Keep the tilt correct by
keeping the full-W outcome-observation learner on per-arm `delta=` fits, as X17 does today.
- `_fit_nuisances` keeps fitting `P(Delta = 1 | A = a, W)` (and, on the composite route,
  `P(Delta = 1 | A = a, Delta_A = 1, W)`, as TMLE's composite tilt reads it). Skip only the full-W
  treatment-observation learner, which has no reader.
- Store the full-W `pi` in a field that targeting never reads, for example a tilt-only field on
  `CTMLEOutcomeAdaptiveFit` or `RepeatFit`. The design factor stays where `composite_mechanism`
  and the natural course read it.
- `missingness_tilt` and `tipping_gamma` read the full-W `pi` through one accessor.
  `truncation_curve(mechanism=True)` and the positivity report read the design factor.
- Remove R4 and the `"outcome_adaptive_observation"` rule. 3.1 #14 asserts that the tilt is
  available on a per-arm `delta=` fit.
- New witness in 3.1: on a law where `pi(a, W)` varies inside a `q_a` tie cell and `A` depends on
  `W` given `q_a`, the tilt at `gamma = +-1` equals a longhand with `pi(a, W)` to 1e-10. It differs
  from the design-factor version by more than 1e-3.
- New mutation in 3.2: the tilt reads `nuisance.missingness`. It must fail that witness.
- Cost: one learner fit per fit, which X17 per-arm `delta=` fits already pay.

## 8. DECISION Q9 (weights x strata/missing cell): add one cell

**Evidence.** 3.1 #10 (integer weights equal duplicated rows) checks the point estimate only. The
weighted standard error is not the duplicated-row standard error, because `n` differs. The only
weighted coverage evidence is X17's complete-data `weighted` cell. 2.5 admits fixed weights with
strata and missing data, cross-fitted. One cross-fitted cell costs about 1,000 fits, about 10% of
the Python budget. That is cheap.

**Decision.** Add the cell `weighted/strata_missing`:

- the `strata_missing` law, cross-fitted (`n_folds=5`), `strata=S`, `delta=`;
- X17's declared known weight `w(W) = 0.5 + 1{W1 > 0}`;
- n=3,000 and R=1,000;
- the marginal `ate` and the stratum `ate`s, with `interval_calibration` verdicts (coverage CP
  floor, SE ratio);
- the truth under the weight-tilted law. `S` is independent of `W`, so the stratum masses do not
  move.

List the cell in both revert-flag lists, by the Q7 precedent. Add it to the budget table and to
the failure probe.

## 9. MEDIUM-LOW: state the natural-course step (j) as the proof with a refined design, and answer Appendix C's last sentence

**Evidence.** Theorem 1 as stated uses the design `P(Delta = 1 | Qbar(X))` with `X = (A, W)`. The
plan uses `P(Delta = 1 | A, Qbar(A, W))`, a design refined by the arm. That is valid, and the
reason should be written down:

- the R2 chain holds with `X_n = (A, Qbar_n(A, W))`;
- Lemma 1 applies inside each arm (differentiability in the continuous coordinate);
- the update `expit(logit Q(A,W) + eps / pi~_A(q_A))` is measurable in `(A, q_A)`;
- condition (i) is the single pooled natural-course equation, which the one shipped coefficient
  solves.

It is not "Theorem 1 as stated". Appendix C (p. 24) ends: "We leave to future work the
identification of general strategies for selecting adaptive censoring mechanism target
parameters." The objection search for verdict (m) must quote this sentence. It must say why the
two reductions are not such a general strategy: each data structure has Theorem 1's form
(`O'_a`; `(X, Delta, Delta Y)`), and the target is Theorem 1's own projection, refined by a
finite partition.

**Required plan change.** Rewrite 1.3 step (j) with those four points. Add the Appendix C quote to
the verdict (m) objection-search cell.

## 10. MEDIUM: revert-flag lists are not consistent

**Evidence.** By Q7, `interval_calibration/strata_missing` sits in both lists, because its
configuration has strata and missing data. `simultaneous_coverage/band` runs on the same law and
configuration (`strata_missing`, cross-fitted, `strata=S`), but it is only in the strata list. A
red band would then leave missing-data bands admitted. With findings 3 and 8, the natural-course
estimands of `strata_missing` and the new weighted cell are listed positive cells too.

**Required plan change.** Put the band cell in both lists. List the new estimands (finding 3) and
`weighted/strata_missing` (finding 8) in both lists. State in 2.4 that a red natural-course cell
in the `missing_outcome` primary withdraws all missing-data inference, arm targets included. That
is conservative and acceptable, but it must be declared.

## 11. LOW: study design conditions a-h

- (a)-(f) are the right conditions, and each one guards a claim. (a) and (b) are the design-gap
  witnesses for strata and for missing data, and (b) covers the natural course too. (c) proves
  superefficiency is visible. (d) keeps every factor inside its own bound, so R23 stays second
  order. (e) is condition (iii) per factor and per stratum. (f) gives non-degenerate estimands.
  Add to (b) one gap for the missing-treatment law: the three-factor `P(C_a = 1 | q_a)` against
  the two-factor product that ignores `Delta_A`. Add to (d) the treatment-observation projection
  `P(Delta_A = 1 | q_a)`.
- (g) "the smallest stratum at the cell's n >= 400 rows": with `P(S=2) = 0.2` at n=2,000, the
  expected count is exactly 400. The realised count falls below 400 in about half the draws. Write
  "expected count >= 400", or raise the `strata` primary to n=2,250. At that n the mean is 450 with
  SD 19, and the realised count is >= 400 with probability > 0.99.
- (h) is verified. Under `clopper_pearson` at the registry default `confidence_level=0.99`
  (two-sided), R=800 needs at least 670 rejections for `rejection_ci_lower >= MINIMUM_POWER = 0.80`.
  `P(X >= 670 | p = 0.858) = 0.9545`, and 0.857 falls below 0.95, so 0.858 is the threshold and
  the 0.90 target has margin. Compute (h) with the SD of the per-arm C-TMLE curve of `ate` on
  `O'_a`, the condition-(c) numerator, not with the EIF SD.

## 12. LOW: tests and mutations to add

- Mutation: fit the treatment factor on every row, with an unrecorded treatment counted as not
  `a`. It must fail 3.1 #4 (missing treatment).
- 3.1 #1 or #4: a `treatment_delta=` with `strata=` case. The configuration is admitted (1.3), and
  no cell or test covers it.
- 3.1 #7 strata variant (finding 3), the tilt witness and mutation (finding 7), the
  arm-respondent preflight (finding 4), and the multi-draw tilt plug-in columns (finding 6).
- The exact-law tests with an oracle `Qbar` give `eps = 0`, so the point estimate there is blind
  to the design (the CLAUDE.md caveat). Only the curve (#5) and the longhand with an estimated
  `Qbar` (#4) see the design. Keep #4 at a nonzero `eps` and assert `|eps| > 1e-3` as its witness.

## 13. LOW: R3 should extend the shipped stratum check, not add a sibling

`_strata.refuse_untrainable_stratum_folds` (`_strata.py:189-232`, X8) already has the message shape
"inside baseline stratum {label}: a cross-fitting fold has no trainable rows for a reduced
regression of arm {arm!r}. " + `_POST_DRAW_REMEDY`. Generalize it with a family argument
(`"reduced regression"`, `"treatment design"`, `"observation design"`) and a no-strata mode. Do
not write `refuse_untrainable_stratum_designs` beside it. The in-sample case has no pre-learner
check today: `absent_arm_error` (`tmle.py:3724`) fires at targeting, after the learners. R3's
in-sample sentence is therefore new, and it must run before any learner.

## 14. LOW: study and comparator details

- The `strata` primary says "paired per stratum" but also reports marginal estimands. Say whether
  the marginal is paired: the `P_n(S=s)` mixture of the R subset estimates, with the variance of
  the embedded curves plus the mass term. Otherwise the marginal is truth-only.
- `design_gap_missing` compares against "the X17-style product `g_a(q_a) pi(a, W)`". After X29
  that construction no longer exists in the source. Say that the study builds it locally (the
  full-W `pi` kept by finding 7 makes this cheap) and that its arrays are not a code path.
- `interval_calibration/missing_outcome`: add `rr`, `or` and `paf`. They are free on the same fits.
- Budget: the band cell, at up to 9,600 cross-fitted n=3,000 three-stratum fits, needs about 60
  small GLMs per fit plus the outcome folds. It is likely above the 0.2-1.5 s range and may
  dominate. Time it separately in the smoke, and fix R by the RM36 rule before the declaration
  commit. Add the finding 8 cell.

## 15. LOW: docs and roadmap edits to add to steps 9-10

- `composite.py` module docstring: name per-arm `CTMLE` and Benkeser, Cai and van der Laan
  (2020), Theorem 1, beside the 2017 Theorem 1. Write the `(n, K)` treatment-observation carrier.
  Update the `missing_data_route` docstring.
- `ctmle.py` `_inference_status` docstring. It says that a fit with `delta=` is outside the
  theorem.
- F5: also narrow the sentence "Each C-TMLE extension needs its target-specific collaborative
  score and selection-risk contract". A per-arm `oat` fit selects nothing.
- F21: if finding 3 is adopted, the strata row of the follow-up table stays for TMLE and gains one
  sentence for per-arm `CTMLE`.
- Verdict (m) conditions row: add the norm-transfer condition (finding 1) and the refined
  natural-course design (finding 9).

## Summary of required changes (for rev 2)

| # | sev | change |
| --- | --- | --- |
| 1 | confirm | add the DR identity and the subpopulation-to-`L2(P0)` transfer to the contract; write the treatment factor as given `Delta_A = 1` |
| 2 | HIGH | admit per-arm `oat` at `missing_treatment_refusal`'s method gate; fix the R1 text and the natural-course refusal prefix |
| 3 | HIGH | strata x natural course: add the estimands to `interval_calibration/strata_missing` and a strata variant of #7, or withhold |
| 4 | MEDIUM | a table of the eleven dropped arm-indexed clauses with dispositions and tests; the preflight that replaces the arm-indexed one; the `cv-tmle.md` sentence |
| 5 | MEDIUM | R runner: `A = 0` on unrecorded rows and an explicit `DeltaA`; corrected line references |
| 6 | DECISION | Q4: withhold `repeats > 1` with missing data (it reaches F21's median and dispersion report) |
| 7 | DECISION | Q5: keep the tilt; keep the full-W `pi` in a tilt-only field; drop R4; add a witness and a mutation |
| 8 | DECISION | Q9: add `weighted/strata_missing`, listed in both flags |
| 9 | MED-LOW | step (j) as the proof with a refined design; quote the last sentence of Appendix C |
| 10 | MEDIUM | the band and the new cells in both flag lists; declare the natural-course consequence |
| 11 | LOW | conditions (b), (d) and (g) refined; (h) verified at 0.858 |
| 12 | LOW | the missing tests and mutations |
| 13 | LOW | generalize `refuse_untrainable_stratum_folds` |
| 14 | LOW | the marginal pairing, the local design-gap construction, free estimands, the band budget |
| 15 | LOW | the docstring, F5, F21 and verdict (m) edits |
