# Accuracy review 1: docs/examples/interventions.ipynb (draft 1, commit 8d5d319)

Reviewer: accuracy reviewer, full repository access, read-only. Inputs: reader's view and
mechanical report in /tmp/claude-0/rr/iv1/, the original page (HEAD~1), the key
(cleverly-beta-plans/reviews/x88/interventions/key.md), the callback
(tests/unit/tutorial_semantics/interventions.py), the probes reviews/x86d/ and
reviews/x86d-bounded/, the technical reference, and the source of `sensitivity/omitted_variable.py`,
`assessment.py`, `datasets/synthetic.py`, and `validation/_point_generated.py`.

Verdict: **not yet passing.** 10 errors, 7 gaps, 13 minor findings. Most fixes take one clause
or one sentence. The main path has 264 words of headroom (2336 of 2600), which covers every
restoration below.

## 1. Answer key and Q7

**Q7 approved.** Only this page answers it. Answering it means joining five or six cells
(why-not-ate, identify-reading, incremental-identify-reading, dose-identify-reading, the two
overlap sections), and At a glance alone does not answer it. Its second half ("what does each
proposal need from the data") overlaps Q4. When grading, require the first half too: no
rescaling of the ATE gives the screen, and the nudge and the raise start from current practice.

**The key is approved with these corrections:**

- **Q2:** "Intervals cover sampling variation only" appears nowhere in the rewrite. Either add
  it to `interpret` (recommended, one clause, as the point-treatment page does) or drop it from
  the key.
- **Q4:** "overlap for the screen and the raise (... the checks support it)" repeats wording that
  finding E4 below calls an overclaim. Use "the checks, which read the fitted models, show no
  problem for the screen or the capped raise".
- **Q6:** "the raise is not a dose-response value" is not on the page; see G2. Restore it on the
  page, or drop it from the key. Also, "a hidden factor that sways the offer as much as
  `prior_utilization` and explains most of the score could overturn the screen" is not what the
  page says. The page gives cf_y = 1 ("all the remaining score variation") with cf_d about 0.17,
  for the lower limit. Rewrite the key line to match: "a hidden factor that explained all the
  remaining score variation would need a weight-side strength of only about 0.17, below
  `prior_utilization`'s 0.206, to pull the lower limit to zero."
- Q1, Q3 and Q5 are correct as written.

## 2. Findings

### Errors

**E1. bound-reading:** "The screen's robustness value is 0.394 (0.365 for the lower limit): a
confounder would need both strengths that large to erase the effect."
- *What is wrong:* this is false. The bias bound is
  `rho * sqrt(cf_y * cf_d / (1 - cf_d)) * sqrt(sigma^2 nu^2)`, which increases in each strength
  (`omitted_variable.py`, module docstring and `SensitivityBounds`). The RV is the *equal*
  strength that reaches zero, so a confounder with both strengths below 0.394 cannot erase the
  estimate. An unequal confounder can, though. The page's next sentence shows one: cf_y = 1 with
  cf_d about 0.17. At cf_y = 1 the point estimate is erased at cf_d = 0.204
  (0.11473 / 0.22682 = 0.5058, so cf_d / (1 - cf_d) = 0.2559). That is far below 0.394. The
  reading therefore contradicts itself. The Details definition is correct.
- *Fix:* "a confounder weaker than 0.394 on both sides cannot erase the effect (0.365 for the
  lower limit)." The same sentence is on `point-treatment-tmle.ipynb` (sensitivity-reading); flag
  it for that page as well.

**E2. bound-reading:** "But a confounder that explained all the remaining score variation would
need a weight-side strength of only about 0.17, less than `prior_utilization`'s."
- *What is wrong:* the sentence does not say what the 0.17 achieves. Coming right after "to erase
  the effect", a reader takes 0.17 as the strength that erases the point estimate. The code
  bisects on `ci_lower > 0`, so 0.17 pulls the *one-sided 95% lower limit* to zero. The point
  estimate needs about 0.20.
- *Fix:* "...would need a weight-side strength of only about 0.17 to pull the lower limit to zero,
  less than `prior_utilization`'s 0.206."

**E3. refute-heading:** "The same checks, and a column of pure noise (`random_common_cause`),
also run on offering everyone and on the nudge, at 20 refits each."
- *What is wrong:* this is false. The page runs only `placebo` and `subset`, only on the screen
  (`refute-regimes` code). The original said the same checks *apply* to the other contrasts and
  are left out for cost. The ledger records "cost note kept", but the cost note now reads as a
  statement that the checks ran.
- *Fix:* "The same checks, and a column of pure noise (`random_common_cause`), can also run on
  offering everyone and on the nudge. The page skips them because each adds 20 refits."

**E4. interpret:** "The screen and the raise also need overlap, which the checks support"
(the same wording is in key Q4).
- *What is wrong:* this overclaims. The library says that no threshold entitles the support check
  to clear positivity: `assessment.py:_support_item` returns `COMPLETED`, not `PASSED`, for that
  reason. The shift report states that "these diagnostics do not establish true support or
  identification". For the raise the check *needs attention* (`('support',)`), though only
  because of the uncapped comparison policies. The checks read the fitted models.
- *Fix:* "...also need overlap. The checks, which read the fitted models, found no problem for
  the screen or the capped raise."

**E5. plan:** "The characteristics change both who gets navigation and the score, which makes them
confounders, so every analysis adjusts for them."
- *What is wrong:* this is false for `caregiver_support` in the intensity data. `shift_dgp` puts W3
  only in `outcome_mean` (`synthetic.py:1950-1954`), so it is a precision covariate, not a
  confounder. The ledger dropped the precision-covariate note as unused, but the new sentence now
  states the opposite.
- *Fix:* "Characteristics that change both who gets navigation and the score are confounders, and
  every analysis adjusts for them. Adjusting for one that changes only the score, such as
  `caregiver_support` in the intensity data, sharpens the estimate."

**E6. regime-support-reading:** "Warning signs would be weights in the hundreds or an effective
sample size of a few dozen."
- *What is wrong:* the page gives no source for this threshold, and none exists in the
  repository. The technical reference says outright: "No source here calibrates a threshold, so
  the report gives the number and no warning" (point-treatment-tmle.md, MTP section).
  `_support_item` grades no ESS threshold. On this fit, a weight in the hundreds is also capped
  at about 88 (the Details).
- *Fix:* remove the sentence, or tie it to this page: "No fixed threshold exists. Compare the
  largest weight with the cap of about 88, and the effective sample size with the 3000 patients."

**E7. where-next:** "[Point-treatment TMLE] ... compares a missing confounder with every recorded
characteristic."
- *What is wrong:* this is false. That page benchmarks `discharge_risk` and `medication_burden`,
  two of its four covariates (its `sensitivity` cell).
- *Fix:* "...compares a missing confounder with the strongest recorded characteristics."

**E8. dose-data-reading:** "The capped and uncapped half-level raises add the same navigation but
differ in value, 0.7761 against 0.8125."
- *What is wrong:* this is false. The capped raise adds nothing for the 2.5% of patients above 4.5
  (failure-mode output), which is exactly why the values differ. failure-heading states it
  correctly.
- *Fix:* "The capped and uncapped half-level raises differ only for patients the cap holds back,
  yet their values differ, 0.7761 against 0.8125."

**E9. generated-reading:** "With 10 refits each interval is far wider than the band, so every
verdict is `descriptive`; the band is set for 400 refits..."
- *What is wrong:* the stated cause is wrong. The verdict is withheld because 10 draws fall below
  the calibrated minimum of 400 ("10 draws are below the calibrated minimum of 400, so the
  readings state no verdict", the original stored output). The width of the interval is not the
  reason.
- *Fix:* "10 refits are below the 400 that a pass or fail needs, so every verdict is
  `descriptive`, and each interval is far wider than the band. The 400 refits take over an hour
  for the three tests together."

**E10. shift-support-heading:** "A patient's weight compares how common the raised level is with
how common their current level is, among similar patients."
- *What is wrong:* the sentence reads as g(A + δ | W) / g(A | W), which is the wrong direction.
  The clever covariate is g(A − δ | W) / g(A | W) (point-treatment-tmle.md, "Modified treatment
  policies"). That is how common the patient's own level would be *after* the raise, compared with
  how common it is today.
- *Fix:* "A patient's weight compares how common their level would be after the raise with how
  common it is today, among similar patients."

### Gaps (a claim lost without a valid reason)

**G1. Old title, "no node after A other than Y" (the ledger asks).** Reject the drop. A reader who
adapts the page needs this: adjust only for characteristics recorded before the offer, never for
completed contacts or length of stay, because that would block part of the effect. Nothing in the
rewrite says "before the decision". `plan` defines W only as "the recorded characteristics", and
the `identify` comment says "change the column names". The protocol line "Analyze the offer
regardless of completed contacts" does not carry this. *Fix:* in `plan`, add "Adjust only for
characteristics recorded before the offer. Adjusting for completed calls or length of stay would
remove part of the effect." (about 20 words).

**G2. Old plan and interpret, "the raise is not a dose-response value" (the ledger asks).**
Reject the drop. The key's Q6 answer cites it, and the page no longer says it. "Start from what
each patient gets today" implies it but does not state it. *Fix:* in `interpret`, after "Each holds
only for its own ... capacity", add "and the raise's answer is not the value of setting every
patient to one level."

**G3. Old interpret, the joint interval (the ledger asks).** Reject the drop. It is the
actionable half of "do not rank": to choose between the screen and the nudge, the office needs both
against one reference with a joint interval, and `cleverly` fits one intervention class at a time,
so this page cannot give it. Without it the reader learns only "don't". *Fix:* one sentence in
`interpret`.

**G4. Old regime-fit-heading, "the degree-2 logistic g is not correctly specified (step in
`age`)".** Reject the ledger's claim that `nudge-model` covers it. `nudge-model` says calibration
cannot show the right form, but it never says that this page's model *is* the wrong form. That
fact matters for the nudge, which is not doubly robust: the page's own treatment model is close but
not exact, and its probe bias of +0.00011 is the cost. *Fix:* one sentence in `nudge-model` (Go
deeper, no budget cost): "This page's logistic model cannot represent a step in `age` in how the
simulated teams decide, so it is close but not exact."

**G5. Old term table, effective sample size "is not the precision of the estimate".** The ledger
does not list this caveat. The rewrite says "its 3000 patients count as 948 equally weighted
ones", which a reader can take to mean the standard error of n = 948. *Fix:* add "it measures how
concentrated the weights are, not the precision of the estimate" in `regime-support-reading`, or
in its Details.

**G6. Key Q2, "Intervals cover sampling variation only".** This claim is in the key but not on
the page (see section 1). Add it to `interpret`.

**G7. Old dose-fit-heading, why the density learner is restrained.** The main text gives the
reason for in-sample fitting (out-of-fold makes the SE too large) but not the condition it needs.
In sample, an overfit density makes the SE too *small*: the reference's in-sample default booster
gives 0.76. That is why the booster is shallow and regularized. Only the Details says so, and only
through scikit-learn's early-stopping rule. This condition belongs on the main path. *Fix:* one
clause in `dose-fit-heading`: "...and the booster is kept shallow, because a density that overfits
the same rows makes the standard error too small."

### Minor

- **M1. sensitivity-heading** ("the share of the variation in the patients' weights that only it
  adds"): cf_d is a share of the *second moment* (mean square) of the weights, not of their
  variation. Suggest "the share of the size of the patients' weights (their mean square) that only
  it adds". The page also calls it "on the offer side" there and "weight-side strength" in `bound`
  and `bound-reading`. Pick one name.
- **M2. sensitivity-heading** ("measures each recorded characteristic on these scales"): the code
  benchmarks three of the four, because `discharge_risk` cannot be dropped. Say "three recorded
  characteristics".
- **M3. regime-fit-reading** ("because no validation study covers a rule like this on a 0-to-1
  score"): this paraphrases the output, which reads "No registered study covers this
  configuration. Nearest row: T02.continuous ..., differing on family". The `experimental` label
  also applies to offering everyone, which is not a rule. Suggest "because no validation study
  covers this exact setup".
- **M4. regime-support-reading** ("The check reads the fitted model, which can smooth over thin
  spots"): this is one-sided. The Details shows the opposite case: the fitted model invents a
  probability of 2.664e-06 where the simulated teams never go below 0.05. Suggest "which can miss
  thin spots or invent them".
- **M5. regime-support-reading Details** ("so the cap changed no weight"): true for the weights in
  the standard error. The cap still limits the correction step at the 2.664e-06 row. Accept the
  ledger's drop of the mechanics, but say "changed no weight in the standard error".
- **M6. shift-support-reading** ("a steep drop in effective sample size, or an average weight far
  from 1, says to choose a smaller raise or a cap"): an average weight far from 1 mostly signals
  a poor density model (the reference: "can signal density estimation error"), not a raise that is
  too large. "Choose ... a cap" also conflicts with dose-identify-reading, which says the capacity
  must come from the staffing plan. Suggest "says the data support this raise poorly; a smaller
  raise, a capacity from the staffing plan, or more data would help, and an average far from 1
  can also mean the density model is off."
- **M7. shift-support-reading:** the main text says "The average weight should be 1" but never
  reads this output (1.04, 1.03, 1.08); that reading sits only in the Details. Move "Here they run
  a little high, most for the full-level raise" to the main text (about 12 words).
- **M8. identify-reading:** overlap is explained for the screen only. The fit also reports
  offering everyone, which needs every patient to have had a real chance of an offer. Add one
  clause.
- **M9. plan** ("guided by a recorded risk assessment"; "a continuous level that the staffing
  model sets"): the simulated offer depends on all four characteristics (`nonlinear_logit`), and
  no source says that a staffing model sets the intensity. The original said "set at discharge".
  Suggest "guided by the recorded characteristics" and "a continuous level set at discharge".
- **M10. dose-fit-heading** ("out-of-fold estimates here make the standard error too large"): the
  3.91 probe used a default booster density and a boosted outcome model, not this configuration.
  Say "in a probe of these data" rather than "here", or rely on the Details.
- **M11. failure-reading** ("A capacity inside the bulk of the levels would cost more, so the
  office must state it as part of the proposal"): the "so" does not follow. The reason is that the
  capacity is a staffing fact and changes the question. Suggest "...would cost more. The capacity
  is part of the proposal, so the office states it from its staffing plan."
- **M12. data / identify, for own data:** the screen's cut-off "above the average" is 0 here
  because the data are standardized. On real data, computing the average from the sample makes the
  rule estimated, which is a different quantity that the "known" condition excludes. Suggest
  adding to the `identify` comment: "Fix the cut-off as a number; do not compute it from these
  rows."
- **M13. incremental-fit-heading** ("The calibration slope asks whether the predicted chances match
  the observed offer rates"): this is loose. The slope asks whether the predictions are too spread
  out (below 1) or too compressed (above 1). The mean match is a separate question. Suggest "asks
  whether the predicted chances are too extreme or too timid, where 1 is ideal".

### Claims checked and correct

These hold against the stored output, code, reference, or probe:

- **At a glance:** all numbers.
- **why-not-ate:** the effect grows with risk (`effect = 0.9 + 0.4 tanh(W1) ...`; share kept
  0.648).
- **data-reading:** flagged patients score higher without navigation (`0.8 sin(1.5 W1)` in the
  baseline). Naive 0.199 against 0.163.
- **identify-reading:** the conditions.
- **regime-fit-reading:** numbers, the 1479 patients spared, the simultaneous bands, and 117 of
  120 in the Details.
- **regime-support:** 35.7, 948, 1459, the cap of 88, 2.664e-06.
- **Nudge:** 20% to 33%; weights between 0.5 and 2; the policy is built from today's chances, so
  the estimate is not doubly robust (Kennedy 2019 §3.3; reference line 1698). Estimated odds are
  not covered; 0.025 (0.023, 0.027); 0.9 SE; slope 0.94 (0.05).
- **nudge-model:** probe 116/120, 110/120, +0.00011/+0.00066 (0.00008), about eight MC SEs, and
  slopes 0.93/0.94 (callback `check_sources`).
- **Cap:** the cap holds back above 4.5; 2.5%; 0.038 (0.029, 0.047) against 0.036; SE 0.0047
  against 0.0133 because of shared rows; piecewise invertibility rules out mapping a range to one
  level.
- **Shift overlap:** exp(−δ²) for a normal with SD 1; 67.6%, 25.4%, 36.8%; 2 and 3 levels called
  impossible.
- **Shift Details:** 114 to 117 of 120; means 1.03 to 1.05 against 1.00 to 1.01; 3.91 and 0.98;
  the study fits in sample with the quadratic Q; early stopping above 10,000 rows.
- **Benchmarks:** `prior_utilization` 0.290/0.206 is the strongest, lower limit 0.0439, rho = 1;
  `discharge_risk` cannot be benchmarked because the regime reads it
  (`_axis_benchmark_refusal`: the short model would estimate another target); cf_y/cf_d/rho/RV in
  the Details; Remark 8 gain proxies (`_benchmark_strengths`); refusals for the nudge and the raise;
  E-value.
- **Stress surfaces:** 0.1147 to 0.0857, −6.1 SE, +0.0415, misclassification rather than
  confounding; nudge −6.4 SE and raise −0.9 SE.
- **refute-regimes-reading:** 0.0009, 0.0026 against 0.0031, "within about a sixth"
  (1/√38 ≈ 0.16), negative control.
- **generated:** a Beta draw for the bounded scores; the plasmode's frozen model is an unpenalized
  logistic fitted once and clipped (`PlasmodeLaw`); no plasmode for a continuous level; the means
  against the truths.
- **generated Details:** 0.495 and 0.2136 (x86d/README); dummy outcome passes; the raise passes;
  fractional-logit triage inside the band (d2: 0.042 [−0.056, 0.140]) against booster control
  0.506; nudge d2n: 0.122 [0.024, 0.220] with SE ratio 1.01 and coverage 0.96 inside, so
  inconclusive.
- **method-evidence:** each study supplies the exact g or density; the MTP study uses another
  curvature (0.15). All link anchors resolve.

## 3. Claim ledger

| ledger drop | decision |
| --- | --- |
| potential-outcome framing (title) | accept |
| which covariates enter A; precision-covariate note | accept the first. Reject the second as written, because the new plan sentence is false without it (E5) |
| no post-decision adjustment (title) | **reject**: G1 |
| deaths, censoring, missing scores | accept (the protocol output carries the composite strategy) |
| formula table (plan) | accept |
| "not a dose-response value" | **reject**: G2 (the key's Q6 depends on it) |
| Kennedy §3.2 locator | accept |
| "not correctly specified (step in age)" | **reject**: G4; `nudge-model` does not cover it |
| "q_bounds required or the fit refuses" | accept (the code comments carry the instruction) |
| narrow margin 0.10533 | accept |
| targeting update limited by the bound | accept, with the M5 wording |
| fingerprints, 0.024137, score-equation rows, 5.6%, the "cap has no default" sentence | accept |
| interval widths (dose-fit-reading) | accept |
| nudge placebo null sentence | accept, but the cost note that replaced it is now false (E3) |
| 0.884 SE ratio | accept |
| nudge se_ratio and coverage at 10 draws; withheld readings | accept |
| default-strength bound | accept (replaced by benchmarks, a better reading) |
| joint-interval sentence (interpret) | **reject**: G3 |
| "cannot run" clause (where-next) | accept (no longer true), but see E7 |
| not in the ledger: ESS "not the precision" | **gap**: G5 |

No simplification other than E1, E5 and E8 makes a kept claim false. Conditions are present except
G1, G7 and E4.

## 4. Dropdowns and the main path

Main-path words: 2336 of 2600. No dropdown hides main-path explanation to meet the budget, with
two borderline cases:

- **dose-fit-heading Details:** it carries the only statement of why the density learner is
  restrained. The condition it implies, that an overfit in-sample density makes the SE too small,
  belongs on the main path (G7). The probe numbers can stay in the Details.
- **shift-support-reading Details:** its first sentence is the reading of this output's average
  weights (M7). Move it up. The probe numbers stay in the Details.

The other four dropdowns hold only exact conditions, formal definitions, and probe numbers:
regime-fit-reading (the rate condition, 117 of 120); regime-support-reading (the cap, min g);
bound-reading (cf_y/cf_d/rho/RV definitions, Remark 8, the descriptive status, refusal reasons,
E-value); generated-reading (the 400-refit probe, which sits under Go deeper anyway). The
restorations above add about 90 to 110 main-path words, which stays within budget.

## 5. Persona quiz

Not graded yet. The persona's answers have not arrived, and grading follows the corrected key in
section 1.

## Quiz grading

Persona 1's answers (persona-1.md section 2) are graded against the key with the corrections in
section 1, using only the cells the persona cited and the page at HEAD (8d5d319). The page lacks
"intervals cover sampling variation only" and "not a dose-response value" (G2, G6), so an answer
that leaves them out loses nothing.

| question | grade | reason |
| --- | --- | --- |
| Q1 | correct | Names all three proposals, each one's reference (no one for the screen, current practice for the nudge and the raise), and that the page does not choose between them (title, plan, why-not-ate, interpret). |
| Q2 | correct | All three estimates and intervals are right, as are the "two thirds of 0.171 with offers to half" reading, the raise on a separate composite score, and the confounding caveat. The rescaling to "points" is the persona's own and is arithmetically sound. |
| Q3 | correct | Gives 0.581 against 0.383, flagged patients scoring higher without navigation, and 0.199 against the true 0.163, plus why offering everyone does not answer the proposals (data-reading, why-not-ate). |
| Q4 | correct | Names the three conditions the data cannot check, overlap for the screen and the raise as partly checkable, an accurate treatment model for the nudge, everything fixed in advance, and both models accurate for the intervals. The nudge's "no overlap condition" appears only in the Q7 answer, and overlap for offering everyone is missing. The page itself omits the second (M8). |
| Q5 | correct | Lists every key item: data, the ten protocol fields, columns and rule, learners and `q_bounds`, `Incremental(2.0)`, `Shift` and cap, learners and `density_bins`, benchmark covariates. The note that the truth lines in later cells must also go is a fair usability point, not an error. |
| Q6 | partly | Has: do not rank, holds only for its own settings and not for cost, one sample, refutation cannot detect a missing confounder, the nudge excludes estimated odds. Missing two limits that bound-reading states on the main path: nothing bounds confounding for the nudge or the raise, and a hidden factor explaining all the remaining score variation would need only a weight-side strength of about 0.17, below `prior_utilization`'s, to pull the lower limit to zero. The persona did not cite bound-reading. |
| Q7 | correct | Gives the staffing reason, higher-risk patients gaining more so no rescaling works, and the nudge and raise starting from current practice. Per proposal: overlap for the rule plus a rule fixed in advance; an accurate treatment model and no overlap condition (weights 0.5 to 2); a continuous level, overlap at raised levels, and a staffing capacity. It leaves out the raise's fitted density of levels and the outcome and treatment models for the screen. Those are secondary, so the answer stands. |

Result: 6 correct, 1 partly (Q6). Q6 shows that the sensitivity section's main-path conclusion
did not reach the persona. It sits only in bound-reading, after a definition-heavy
sensitivity-heading, and `interpret` does not repeat it. Suggest one clause in `interpret`: "nothing
here bounds a missing confounder for the nudge or the raise, and for the screen a confounder
somewhat stronger on the offer side than `prior_utilization`, which also explained the remaining
score variation, could push the lower limit to zero". That clause also carries the corrected key
Q6.
