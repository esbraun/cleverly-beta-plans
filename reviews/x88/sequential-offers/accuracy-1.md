# X88 sequential-offers: accuracy review 1

Reviewer: accuracy reviewer (full repository access, read-only). Rewrite: branch
`claude/project-thread-6y4xsw`, commit b85bb8b. Base: main b0a533eb. Inputs: the reader's view and
mechanical report of the rewrite, `key.md`, the callback `tests/unit/tutorial_semantics/sequential_offers.py`,
`reviews/notebook-review/probes/sequential-offers/` (summary.log, bias_check_summary.log,
logged_branch_check.log), `docs/technical-reference/longitudinal-tmle.md`, and the method-evidence
pages `known-node-mechanisms-ltmle.md`, `sequential-baselines.md`, `refuter-calibration-longitudinal.md`,
`refuter-calibration-band.md`. The persona quiz is not graded here; a separate reviewer runs it.

Every prose decimal I checked matches its stored output or the probe log it cites: 0.075/0.0754,
CI 0.035 to 0.115, -0.088 (-0.147 to -0.029), 0.163 (0.110 to 0.217), 0.140, 0.018 (-0.032 to
0.069), 0.007 (-0.033 to 0.046), 0.036/0.027, 0.886/0.551, 0.399/0.308, 0.969/0.929, 0.646/0.562,
0.355/0.251, 0.671, 0.054/0.059, 1247/19.7/436/550, 86.4%, AUC about 0.65, 0.0024, 0.0125/0.0134,
0.0160, -0.01 SE, -0.095/0.054 and the moves, 0.609/0.596/-0.0135/-0.95/0.600, coverages 95, 95,
92, 94 and 93, biases 0.0314 (MC SE 0.0019), -0.0061 (0.0029), -0.0060, the 8 and 26 of 100, and
"paired below unpaired on every draw". The capped-weight derivation (0.25³ = 0.0156; 0.01/0.0156 =
0.64; the capped customer never engaged and below the tenure threshold −2.566, in both the true law
and the fitted consent model) is checked by `_check_cap`. The `experimental` gloss ("three offer
levels with logged probabilities") matches the support key's `treatment` and `qualifiers`
(`known_mechanism`) axes in `src/cleverly/_support.py`. The placebo description matches
`src/cleverly/validation/_markov_placebo.py` (a covariate-free first-order kernel on the observed
offers, masked by the at-risk pattern; exact null of zero).

## Part A: the key

**Verdict: approved with amendments to Q4, Q2 (one clause), and Q7.**

- Q1, Q3, Q5, Q6: correct and supported by the cited cells.
- Q2: correct numbers and cells. Amend the last sentence to "Intervals cover sampling variation
  only, and hold only if the assumptions hold, including a correct consent model" once finding 1 is
  fixed, so the key does not accept an answer that drops the modelling condition.
- Q4: one clause is wrong, the same error as finding 1: "the models reasonably accurate for the
  interval". On this page the outcome models are deliberately rough (main terms, no fatigue
  interaction), so the estimate and its interval rest on the known offer probabilities and on the
  consent model being right. With the treatment known and a correctly specified parametric consent
  model, a wrong outcome model leaves the interval valid, if anything conservative
  (`longitudinal-tmle.md`, "Known node mechanisms": "With a wrong outcome regression, the interval
  is conservative for a correctly specified parametric censoring model"; the probe's wrong-model
  LTMLE covered 93 of 100). Replace the clause with "the consent model right (the outcome models
  here are only rough); the interval then holds". Cite ltmle-heading and ltmle-reading after the
  fix.
- Q7: page-specific and its answer is correct (0.035 vs 0.026, 0.036 vs 0.027, paired interval
  -0.032 to 0.069), but it is too easy. It names the formula `sqrt(se_a^2 + se_b^2)` and the word
  "subtract", which the failure-mode-heading prints verbatim beside its reason, so a reader can
  answer by pattern matching on one cell. It also tells the reader the shortcut is wrong, hiding
  the non-obvious part: in which direction it errs. Amended Q7:

  > Against sending nothing, win-back gains 0.075 (standard error 0.020) and free shipping every
  > week gains 0.057 (standard error 0.028). Does this show that win-back is the better policy? How
  > does the page say to check, what does it find for this pair, and would treating the two
  > estimates as independent make you too confident or too cautious, and why?

  Answer: no; a higher point estimate is not a comparison. Compute the difference with
  `result.contrast(...)`, which pairs the two effects because they come from the same customers and
  the same no-offer group. The difference is 0.018 with paired interval -0.032 to 0.069, which
  includes zero, so the data cannot rank them (and in the 100-draw simulation that pair was separated
  on only 8). The independence shortcut is too cautious: the errors are positively correlated and
  partly cancel in the difference, so its standard error is too large (0.035 against 0.026) and its
  interval too wide. Cells: ltmle-reading, failure-mode-heading, failure-mode, failure-mode-reading
  (Details for the 8 of 100, optional).

The claim ledger is complete: every pre-rewrite claim I traced has a fate, and the stated reasons
for drops hold, with the exceptions in findings 2 and 6 below (a simplification that became false,
and an evidence claim whose drop leaves this page's exact case unsupported on the page).

## Part B: findings

### Major

**1. ltmle-heading (and the main path generally): the condition for the interval is wrong, and the
true condition sits only in a dropdown.**

Quoted: "Because the offer probabilities are known, the estimate stays on target in large samples
if either the outcome models or the consent model is right; the interval needs both to be
reasonably accurate."

What is wrong: the first half is right (double robustness given the known offer probabilities, up
to the weight cap). The second half is the guide's generic double-robustness phrase, and it is false
for this fit and contradicts the page. The ltmle-reading Details says the outcome models are wrong
("their main terms omit the discount-fatigue interaction ... The estimate therefore rests on the
consent model"), so by the main-path sentence the page's own headline interval would not be valid.
The blind-outcome section then shows LTMLE intervals covering with a useless outcome model, and its
heading says LTMLE "needs only one of the other two pieces to be right". The condition the reported
interval actually needs, a correct consent model, appears only inside the ltmle-reading dropdown;
At a glance, interpret, and the key's Q4 never state it. That is a main-path condition kept in a
dropdown, which R7 forbids, and the old page's plan table also stated it in the main text.

Evidence: `docs/technical-reference/longitudinal-tmle.md`, "Known node mechanisms": "With the
treatment declared and the censoring estimated, the censoring factor must be consistent ... With a
wrong outcome regression, the interval is conservative for a correctly specified parametric
censoring model." The registered cell
`known_mechanism_accuracy/ate_regimen__ltmle_known_treatment__censoring_estimated`
(`known-node-mechanisms-ltmle.md`, theory properties) has coverage 0.927 to 0.964 under wrong
outcome regressions. Probe summary.log: main LTMLE coverage 92 to 95, SE/SD ratios 0.97 to 1.05;
wrong-model LTMLE coverage 93 to 96.

Suggested fix: replace the last clause in ltmle-heading with something like "Here the outcome
models are deliberately simple and miss part of the truth, so the estimate and its interval rest on
the consent model: when that model is right, the interval holds, if anything slightly wide." Move
the first sentence of the ltmle-reading Details ("The outcome models are wrong ...") to the main
path, or shorten it there. Add "and that the consent model is right" to the assumptions in interpret
(and, briefly, to the At a glance caveat). Amend key Q4 as in Part A. The extra words (about 40)
fit the 2,600 budget (2,472 now).

**2. refutation-reading: the sentence about which study covers the refutation checks is false.**

Quoted: "The only study of these checks for treatments over time covers time-to-event outcomes,
so here you judge the numbers."

What is wrong: the longitudinal refutation study also covers law E, an end-of-study Gaussian
outcome, for SDR, IPSI, sequential g-computation, sequential IPW, the parametric g-formula, and the
structural nested mean model. Only its LTMLE cell (L1) is on the survival law. The band-rank study
is a second study of the placebo check for treatments over time. The printed summary says why this
fit gets no verdict: it "differs on outcome family 'binomial'" from the LTMLE row. The ledger's
simplification of "the registry calibrates LTMLE on survival only" dropped the words "for this
method", which made it false.

Evidence: `docs/technical-reference/method-evidence/refuter-calibration-longitudinal.md`, "What was
tested" (cells L1 on law S; S1, I1, B1 to B3, SN1 on law E); `refuter-calibration-band.md`;
`check_refits` asserts "This fit differs on outcome family 'binomial'".

Suggested fix: "For this method, the study of these checks covers only time-to-event outcomes, and
this fit's outcome is a 0-or-1 order in week 4, so here you judge the numbers." Optionally note
that the study calibrates only the placebo and the 70% refits; the noise and resampling checks have
no reference on any fit.

### Minor

**3. At a glance, sensitivity-heading, interpret: the consent assumption is stated narrower and
stronger than the one the analysis makes.**

Quoted (At a glance): "the answer assumes that who withdraws depends only on recorded engagement
and tenure". The same wording is in sensitivity-heading ("consent loss depends only on recorded
engagement and tenure") and interpret.

What is wrong: the fit conditions on the whole record, earlier offers included (the `history at`
lines), and the assumption it needs is that nothing unrecorded drives both withdrawal and the week-4
order. The plan cell states that version: "nothing unrecorded drives both consent loss and the
order." The At a glance version is sufficient but not necessary, and it leaves out the earlier
offers. The old page said "depends only on the recorded history".

Suggested fix: "assumes that, given the customer's record (tenure, engagement, and earlier offers),
nothing unrecorded affects both who withdraws and who orders, which the data cannot check." Use the
same wording in the other two cells.

**4. assessment-heading: "cannot test the assumptions above" contradicts identify-reading.**

Quoted: "These checks read the fitted models and cannot test the assumptions above."

What is wrong: identify-reading says "'Check the fit' reads the consent part" of overlap, and the
weights do read it. The checks cannot test exchangeability, consistency, or no interference.

Suggested fix: "These checks read the fitted models. They show whether the data have overlap for
each policy, but cannot test whether an unrecorded cause drives consent loss."

**5. identify-reading: "required nuisances names the helper models: an outcome model per week, and
the offer and consent models."**

What is wrong: no offer model is fitted. The identify-heading says so ("instead of a model of who
got which offer"), and the ltmle output prints "known factors (declared, no learner): offer@1,
offer@2, offer@3". The reader is told two contradictory things.

Suggested fix: "... an outcome model per week, the offer probabilities (read here from the logged
columns), and the consent model."

**6. blind-outcome-reading Details and method-evidence: the evidence for this page's exact case is
no longer on the page.**

Quoted: "The test `tests/unit/test_known_node_mechanisms.py` shows that LTMLE with every factor
known returns the truth under a wrong outcome regression".

What is wrong: the sentence is accurate, but the case it covers declares consent known. This page
estimates the consent model. The old page cited the registered cell with the treatment known, the
censoring estimated, and wrong outcome regressions, which is this page's case. The ledger dropped
the cell id as library vocabulary, which is a fair reason, but the claim went with it. The
method-evidence cell's "checks this method's bias and interval coverage on other simulated data" does
not say the study includes that case.

Evidence: `known-node-mechanisms-ltmle.md`, theory-properties row
`ate_regimen__ltmle_known_treatment__censoring_estimated` (bias −0.00088 to 0.0041, coverage 0.927
to 0.964, pass); `longitudinal-tmle.md`, "Known node mechanisms".

Suggested fix: in method-evidence add "including a case like this page's, with the treatment
probabilities known, the censoring model fitted, and a wrong outcome model". In the Details, say
the unit test declares every factor, and that the estimated-consent case rests on the theory in the
linked section plus that study cell.

**7. Library words printed with no plain reading: "node", "potential history".**

Where: identify output ("sequential exchangeability given the recorded history at every node",
"consistency: each observed history equals the potential history under its realized regimen") and
ltmle output ("decision times 1, 2, 3"). The ledger drops "node" because "the page says week", but
the printed assumptions use it, and identify-reading paraphrases them without mapping the word.
Every other printed library word is glossed or relabelled (regime/regimen, nuisances,
explicit-adjustment, support/experimental, simultaneous bands, effective n, cap/g_bounds, verdict/
descriptive, the protocol ID).

Suggested fix: in identify-reading, "(a node is one week's send)". Make the consistency gloss
match the printed line: "a customer's recorded engagement and order are what they would show
under the offers actually sent, which needs each offer to be one declared code."

**8. refutation-reading: "All four behave as expected" claims more than two checks can show.**

What is wrong: the noise and resampling checks have no reference (the old page said "No reference
law gives this reading a verdict" and "The check has no reference"). The resampling spread, 0.0160,
is printed beside the 0.0204 standard error with no comparison, and the heading's bullet for
`bootstrap_stability` gives no expectation. A reader cannot tell whether 0.0160 against 0.0204 is
"as expected".

Suggested fix: "The placebo and the 70% refits behave as expected ... The noise column moves the
estimate by -0.01 standard errors and the resamples spread by 0.0160; neither has a reference
value." Or give the bootstrap bullet an expectation and say how far 0.0160 is from it.

**9. failure-mode-reading: "because the shared noise cancels when you subtract".**

What is wrong: it cancels only partly (paired SE 0.027, not 0). Also, sharing customers and a
reference group makes positive correlation likely, not guaranteed. Here it is shown: paired below
unpaired on 100 of 100 draws, and the estimate correlations are 0.36 to 0.61 in
bias_check_summary.log.

Suggested fix: "because the shared noise partly cancels when you subtract".

**10. interpret: the conclusion drops "had every customer stayed tracked".**

Quoted: "among active subscribers whose term runs through week 4, win-back would raise the week-4
full-price share by about 0.075 over sending nothing".

What is wrong: the quantity is hypothetical. It is the share had every customer followed the policy
and stayed tracked (plan, protocol-reading: "The strategy is hypothetical"). The conclusion is the
sentence a reader copies, and it leaves that condition out.

Suggested fix: "... would raise the week-4 full-price share, had every customer stayed tracked, by
about 0.075 ...".

**11. Small wording inaccuracies.**

- assessment-reading: "it sends the likelier offer in each engagement group". There are three
  offers, so the word is "likeliest". Win-back sends `none` (0.40) to engaged customers and
  `discount` (0.45) to the others, the most likely offer in each group.
- At a glance: "lowers the share by 0.088 (-0.147 to -0.029)". The sign of the interval does not
  match "lowers by". Write "changes it by -0.088 (-0.147 to -0.029)" or "lowers it by 0.088 (0.029
  to 0.147)". Also "7 or 8 more orders per 100 customers": the outcome is whether a customer orders
  at full price, so write "7 or 8 more customers in 100 placing a full-price order".
- protocol-reading: "Codes expire at the end of their week, and the term runs through week 4, so no
  account closes early." Code expiry is not a reason no account closes. It is why no code can be
  redeemed in week 4, and that point was lost. Split the sentence: "Codes expire at the end of their
  week, so no week-4 order uses a code, and the term runs through week 4, so no account closes
  early."
- setup-reading: "can print slightly different numbers". "Slightly" is a new claim with no evidence.
  The old page said "different numbers".
- deployment-reading: "a pilot that disagreed would point to a broken assumption". It could also be
  chance or a wrong consent model. Write "could point to".
- failure-mode Details: "rarely separate". 26 of 100 is not rare for the second pair. Write "seldom
  separate" or "separate in at most a quarter of draws".

### Checked and found accurate (no change needed)

- **When the estimate is valid.** The double-robustness statements in blind-outcome-heading and its
  Details ("consistent when every outcome regression is correct or the consent model is correct,
  because the offer probabilities are exact; both hold up to the cap") match `longitudinal-tmle.md`.
  The main-path cap condition is carried by assessment-reading.
- **Paired against unpaired.** The direction is right throughout: the unpaired standard error is too
  large and its interval too wide, never too narrow.
- **Placebo.** "follow the week-to-week pattern of the logged ones but ignore the customer, so the
  estimate should be about zero" is a fair plain reading of the Markov kernel. Dropping the
  consent-mask detail does not change the claim.
- **Capped weight and the 0.64 threshold.** Exact, and checked in both the true law and the fitted
  consent model.
- **At a glance and the conclusion.** Neither overclaims a policy choice. Both say win-back beats
  the weekly discount, that the data cannot rank it against free shipping or win-back then ship, and
  that the page names no best policy among the three, which matches failure-mode-reading. The page
  never compares win-back then ship with free shipping, and it says so.
- **Dropdowns.** Apart from the first sentence of the ltmle-reading Details (finding 1), the eight
  dropdowns hold only the arrow table and formulas, derivations, probe numbers, and refusal reasons.
  The association Details' free-shipping paragraph explains a row that the main reading does not
  use, so it can stay there.

### Note (not a finding)

The probe draws (seeds 1000 to 1099) show a small negative bias in the main LTMLE contrasts, with
win-back at −0.0065 (MC SE 0.0019). The 400-draw `bias_check_summary.log` (seeds 2000 to 2399)
puts it at −0.0016 (z −1.58), and the other contrasts are within 2 MC SE. The page quotes only
coverage, which is accurate, so nothing is wrong. If a later draft quotes LTMLE bias, cite the
400-draw run: `bias_check.py`'s docstring says "The page cites `python bias_check.py 2000 400 4`",
but the page does not cite it now.
