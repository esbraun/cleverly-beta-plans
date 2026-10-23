# Accuracy review 3: docs/examples/interventions.ipynb (draft 3, commit 60cb2bc)

Reviewer: accuracy reviewer, read-only. Inputs: the `HEAD~1..HEAD` cell diff, the reader's view and
mechanical report in /tmp/claude-0/rr/iv3/, accuracy-2 and the key, `x86d/README.md`, `x86d/d2n.out`,
`x86d-bounded/results.log`, `interventions-final/summary.log` and `sweep_binary.py`, `shift_dgp`
(`datasets/synthetic.py`), `simulated_confounding.py`, `navigation_data`, `CausalStudy.__init__`, and
the callback. Small checks: the flagged share (`navigation_data(n=3000, seed=31)`: 0.507; population
`law.expectation(latent[:,0] > 0)` = 0.5).

Verdict: **no errors; 2 gaps and 4 minor findings.** Every round-2 error is fixed. The fixes below are
word-neutral in total (net 0 against the 2,600 budget).

## 1. Round-2 findings and persona-2 flags

| id | status | draft-3 text (cell) |
| --- | --- | --- |
| N1 | fixed | "Raising each patient's navigation intensity ... by half a unit, unless that would pass the staffing limit of 5, raises a different score by 0.777 (0.751 to 0.803) over current practice." (title) |
| N2 | fixed | "Every data draw and fit sets its own seed, so a rerun prints the same numbers." (setup-heading) |
| N3 | fixed | "the score counts as measured despite a readmission" (protocol-reading). The optional third line was not added; fine |
| N4 | fixed | the interpret sentence is deleted; the 400-refit reading lives only under Go deeper, now with "On this page's own simulated data, the first simulation found no clear bias in the screen" |
| N5 | fixed | "their average estimates sit about half and a fifth of a standard error from the truth" (generated-reading) |
| N6 | fixed, with a new gap (A2) | "below `prior_utilization`'s 0.206 and within the range of the recorded characteristics" (bound-reading) |
| N7 / E4 | fixed | "the checks, which read the fitted models, flagged only the uncapped raises" (interpret) |
| N8 | fixed | "noise of about a tenth of the intensity's spread among similar patients" (sensitivity-other-reading) |
| N9 | mostly fixed | data: `# Simulated data only, to the screen_truth line.`; incremental-fit: `to the distance print.`; dose-data: `# Simulated data only.` The incremental-fit block now covers the table print, but no "On your own data, print `incremental_result.to_frame()`" line replaces it (M3) |
| N10 | fixed | "the printed true value is each proposal's answer for that simulated score" (generated-heading) |
| N11 | fixed, with a new gap (A1) | "doubles each patient's true odds given the recorded characteristics" (incremental-identify-reading) |
| N12 | fixed | "on real data, use a flexible one and keep it from overfitting" (dose-fit-heading) |
| N13 / M1 | fixed | "a ratio of 0.84 where 1 is ideal" (refute-regimes-reading); `bound` comment and print now say "offer-side" |
| N14 | fixed | "a different question ... rules out moving a range of intensities to one value, which the raise does not do" (dose-identify-reading) |
| N15 | fixed | "Each answer is a change in an average 30-day score" (title) |
| N16 | fixed | "compares a missing confounder with recorded characteristics" (where-next) |

Persona-2 flags I marked worth fixing:

| flag | status | draft-3 text |
| --- | --- | --- |
| At a glance "sparing about half" | fixed | "while offering about half of the patients" (title); also interpret |
| explain "odds" | fixed | "so that a 20% chance becomes 33%" (title); "odds of 1 to 4 become 2 to 4" (incremental-identify-heading). Both correct: 0.25 x 2 = 0.5 odds = 1/3 |
| "Check that the rule" | fixed | "Check that the screen's written rule matches the `Rule` in the next cell." |
| "both" against "either" | fixed | "the estimate stays on target ... if either ... is right, and its interval needs both to be reasonably accurate" (nudge-model) |
| `StudyProtocol` optional | fixed | "It is optional and changes no estimate" (`CausalStudy(protocol=None)` default, `study.py:3923`) |
| `conditions()` helper | fixed | docstring "(for display only)" |
| multiplier comment (Q5) | fixed | `# For your own data, change the multiplier in Incremental(2.0) and the protocol text.` |
| "a harder question", N12, N7, N6, `rho` | fixed | see table above |

## 2. New and reworded claims in draft 3

Checked and correct:

- **"the screen offers half the patients but keeps 0.648 of the gain"** (why-not-ate). The rule flags
  `discharge_risk > 0`, and `discharge_risk` is the first latent column, standard normal: the
  population share is exactly 0.5 (sample 1521/3000 = 0.507). 0.648 = 0.105 / 0.163, the true shares.
  The logic holds: two equal halves where one keeps 0.648 of the total means the flagged half's
  average effect is larger. The number is a true value quoted before the data cell prints it (M4).
- **"For the screen, the estimate stays on target in large samples if either the outcome model or the
  treatment model is right, and its interval needs both to be reasonably accurate"** (nudge-model).
  Correct for a known rule: the TMLE is doubly robust for consistency, and the Wald interval needs
  the product-rate condition stated in the regime-fit Details. "This protection does not hold" for
  the nudge matches Kennedy (2019), whose remainder carries a squared propensity-error term.
- **"A correction step then weights each patient by one over their predicted chance of what the plan
  assigns them, to remove the bias the outcome model leaves"** (regime-fit-heading). The mechanism is
  right: the clever covariate is I(A = d(W)) / g(d(W) | W). But a patient who did not get the plan's
  option has weight zero, not one over a chance (M1).
- **"half and a fifth of a standard error"**: 0.495 and 0.2136 (`x86d/README.md`). "Fail the bias
  band": both read `failed`.
- **"so the boosted outcome model causes it"**: `x86d-bounded/results.log` swaps only the outcome
  learner at the same seed: fractional logit 0.042 [-0.056, 0.140] inside, the booster control
  0.506 [0.408, 0.603] outside. A one-factor swap supports the attribution.
- **nudge: "moved the bias inside the band, but its interval still reaches past the edge ...; its
  standard errors and coverage pass"**: `d2n.out` bias 0.122 [0.024, 0.220], SE ratio 1.01, coverage
  0.96, both inside.
- **"On this page's own simulated data, the first simulation found no clear bias in the screen"**:
  `summary.log`, poly2 (the page's treatment model, booster outcome model as on the page): screen mean
  error -0.00028 (MC SE 0.00037); booster g -0.00037 (0.00035).
- **"noise of about a tenth of the intensity's spread among similar patients"**: `shift_dgp` has
  `dose_scale=1.0` with standard normal noise, and `simulated_confounding` applies `A' = A + k_A U`
  with U standard normal, so k_A = 0.1 is exactly a tenth of the conditional SD.
- **At a glance**: 0.115 / 0.239 = 0.48 (half an SD); 0.115 / 0.171 = 0.67; 20% to 33%; "unless that
  would pass the staffing limit of 5" matches `Shift.apply`; "over current practice"; "do not compare
  it with the other two"; the horizon is 30 days for the dose protocol too (unchanged `horizon`).
- **interpret**: "keeping two thirds ... with offers to half the patients"; "flagged only the uncapped
  raises" (screen: none; capped raise 0 impossible levels, 67.6%).
- regime-support-reading's new sentence (see M2), shift-support-reading ("The capped raise, the one
  reported, calls no intensity impossible"), identify-heading ("turns these into the question the fit
  answers"), surface-intro ("with the hidden variable kept out of the score, it mislabels offers
  only"), refute-regimes-reading ("average about zero"), nudge-model's closing sentence: correct.

### Gaps

**A1. incremental-identify-reading:** "a campaign run from a fitted model of those odds gets close to
it only when that model is accurate."
- *What is wrong:* draft 2's "a different policy, which this page does not cover" is gone. The new
  sentence is true about the campaign's value: it converges to the target as the fitted model
  converges. But it invites the reader to carry the page's interval over to such a campaign. The
  identification output says the realized policy "is a different parameter with a further term", and
  the interval leaves out the error of the model that runs the campaign. Key Q6 needs "the nudge
  answer does not cover running the nudge with estimated odds".
- *Fix (+7):* "...gets close to it only when that model is accurate, and the interval omits that
  model's error." Paid for by A2 (-7).

**A2. bound-reading:** "would need an offer-side strength of only about 0.17 to pull the lower limit
to zero, below `prior_utilization`'s 0.206 and within the range of the recorded characteristics."
- *What is wrong:* the phrase is literally true of the offer side only (cf_d of 0, 0.104, 0.206), but
  the confounder in the sentence has cf_y = 1, over three times the strongest recorded 0.290. "Within
  the range of the recorded characteristics" reads as if the whole confounder were, which overstates
  the fragility. The "range" is also of the three benchmarked columns, not all recorded ones
  (`discharge_risk` cannot be tested). "Below 0.206" already carries the point that key Q6 needs.
- *Fix (-7):* delete "and within the range of the recorded characteristics".

### Minor

- **M1. regime-fit-heading:** "weights each patient by one over their predicted chance of what the
  plan assigns them". *Fix (0):* "A correction step weights each patient who got what the plan
  assigns by one over their predicted chance of it, to remove ..." (drop "then", add "who got").
  regime-support-heading then reads consistently.
- **M2. regime-support-reading:** "a largest weight near the cap of about 88, or an effective sample
  size of a small share of the patients, would mean the estimate rests on a few patients". The ESS
  half is right. One weight near 88 among 3,000 does not by itself mean that; it means the cap may
  start to bind and change the estimate. *Fix (+1):* "...would mean the estimate rests on a few
  patients or on the cap, though ..." (+4), and "The screen's effective sample size is the largest."
  becomes "The screen's is the largest." (-3).
- **M3. incremental-fit (code comment, N9 leftover):** the simulated-only block now includes the
  table print, so a reader who drops it loses the estimate. Add above it `# On your own data, print
  incremental_result.to_frame() instead.` (no main-path words).
- **M4. why-not-ate:** "keeps 0.648 of the gain" quotes a true value before the data cell prints it,
  while At a glance and interpret say "two thirds" from the estimates. Not false. Optional, +2:
  "keeps a true 0.648". Skip if the budget is tight.
- Outside the page: `tests/unit/tutorial_semantics/interventions.py:519` still quotes "a weight-side
  strength"; the assert at 546 matches the new print. A comment only.

### Word accounting

A1 +7, A2 -7, M1 0, M2 +1; cut "of" in At a glance ("while offering about half the patients", -1).
Net 0. M3 is a code comment. M4 is optional and would need a 2-word cut.

## 3. Key, ledger, and dropdowns

**The key holds**, with these touch-ups:
- Q1, Q7: "half a level", "raised levels", "conditional density of the level" become "half a unit of
  the navigation intensity index", "raised intensities", "density of the intensity among similar
  patients". Q1's "within a capacity of 5" should read "unless that would pass the limit of 5".
- Q4: "found no problem for the screen or the capped raise" matches interpret ("flagged only the
  uncapped raises").
- Q5: add the raise and limit in `failure-mode` (new comment) to the list.
- Q6: the 0.17 item is on the page again. The estimated-odds item needs A1. "One simulated sample"
  now lives in nudge-model (Go deeper), not interpret; add nudge-model to Q6's cells.
- Q7: why-not-ate now gives the 0.648 share as evidence; add it beside "keeps 0.115 of 0.171".
- Revisions: add "Round 2 (accuracy-2): vocabulary and Q4/Q6 cell references; Round 3: Q1/Q7
  vocabulary, Q6 cells."

**Stale ledger rows, as they should now read:**

| row (old cell, claim) | should read |
| --- | --- |
| title, no node after A | kept: plan ("Adjust only for characteristics recorded before the offer: adjusting for completed calls or length of stay would remove part of the effect") |
| plan, not a dose-response value | kept: interpret ("the raise's answer is not the value of setting every patient to one intensity") |
| regime-fit-heading, not correctly specified (step in age) | kept: nudge-model. "q_bounds required" stays dropped from the main path (dose-fit Details notes a cross-fitted fit needs it) |
| regime-fit-heading, contrast with joint influence curve | simplified: regime-fit-reading gives 0.056 (0.048 to 0.065); "its own interval" dropped from regime-fit-heading; failure-reading keeps the shared-rows reason |
| regime-fit-heading (new wording) | the correction step is described as one-over-predicted-chance weighting (M1) |
| data-reading, values table / effect modification | simplified: title (two thirds, about half the patients), why-not-ate (half the patients keep 0.648), interpret |
| protocol-reading, fingerprint | simplified: protocol-heading ("each result carries its ID") |
| regime-support-reading, screen largest | kept without 1459 (printed); new main-text guide to trouble (ESS share, weight near the cap of about 88) |
| incremental-identify-reading, estimated g | simplified: "a campaign run from a fitted model of those odds gets close to it only when that model is accurate" (+ A1's interval clause) |
| shift-support-reading, mean ratio 1.04, 1.03, 1.08 | main text: "With a correct density the weights average 1; here they run a little high"; probe means stay in Details |
| failure-reading, 0.0133 quoted | simplified: SEs printed only; the shared-rows reason kept |
| refute-regimes-reading, placebo 0.0009 against 0.1147 | simplified: "average about zero" (0.0009 printed) |
| refute-regimes-reading, within about a sixth | kept as "within about 16%" |
| generated-reading, 400-draw probe | main path under Go deeper (generated-reading, second paragraph), numbers as "about half and a fifth of a standard error", with the page-law result from `sweep_binary`. The interpret summary sentence is removed |
| interpret, joint-interval sentence | kept: interpret ("one baseline, with one interval for their difference") |
| interpret, one simulated sample | moved to Go deeper (nudge-model) |
| dose-fit-heading, use a flexible one | kept: dose-fit-heading ("on real data, use a flexible one and keep it from overfitting") |
| dose-identify-reading, which the raise does not do | kept; "a harder question" now "a different question" |
| sensitivity-reading, 0.085688 and induced association 0.0415 | simplified: "moves the screen's estimate by 6.1 standard errors"; 0.0857 and +0.0415 printed only |
| sensitivity-other-reading, neither a bound | dropped there; carried by interpret ("nothing bounds one for the nudge or the raise") |
| where-next, strongest recorded characteristics | simplified: "compares a missing confounder with recorded characteristics" |

No other ledger decision changes. No simplification makes a kept claim false.

**Dropdowns:** five, unchanged in content. None hides main-path explanation. regime-fit: the rate
condition and 117/120 (main says "both models reasonably accurate"). regime-support: cap and min g
(main now states what a weight near the cap of 88 or a small ESS would mean). dose-fit: probe numbers
(main states the condition). shift-support: probe only (main has the average-weight reading).
bound: definitions, Remark 8, descriptive status, E-value (main has the robustness value, the
benchmark, and 0.17 against 0.206).

accuracy: no errors; pass after A1 and A2.

## Quiz grading

Persona 3's answers (/tmp/claude-0/rr/iv3/persona-3.md section 2), graded against the key as
corrected in section 3, using only the cells the persona cited and the page at HEAD (60cb2bc).

| question | grade | reason |
| --- | --- | --- |
| Q1 | correct | All three proposals with the right baselines (no one; current practice twice). "Capped at 5" is looser than "unless that would pass 5", but not wrong as a summary. |
| Q2 | correct | All three estimates and intervals, half an SD, two thirds of 0.171 with offers to half the patients, the raise not comparable, sampling noise only. It leaves out the 0.056 the screen gives up, which is secondary. |
| Q3 | correct | 0.581 against 0.383, flagged patients score higher without navigation, 0.199 against 0.163, plus the ATE being the wrong question. |
| Q4 | correct | The three conditions the data cannot check, partly checkable overlap (none for the nudge; raised intensities for the raise), everything fixed in advance, the nudge's accurate treatment model, both models for the intervals. It omits that the checks flagged only the uncapped raises (interpret), as persona 2 did in round 2. The offer-records extra is correct. |
| Q5 | correct | Every key item, including the multiplier (the new comment works) and failure-mode. "Print `regime_result.to_frame()`" is right. It notes that the page gives no advice on `CrossFitting(enabled=False)` for real data, which is fair (flag 6). |
| Q6 | partly | Has: do not rank, the raise not comparable, no bound for the nudge or the raise, a modest confounder could erase the screen's lower limit, not a dose-response value, own settings only, not validated, simulated. Misses: the nudge answer does not cover a campaign run on estimated odds (the A1 gap: the page now says only "gets close to it"), the refutation checks cannot detect a missing confounder (refute-heading, not cited), and the 0.17-below-0.206 detail (only "modest"). One baseline, a joint interval, and costs appear in its Q7 instead. The third round running that Q6 is partly; A1 and A2 target its two page-side causes. |
| Q7 | partly | Strong on why 0.171 cannot judge the screen, the nudge, or the raise, on the nudge's needs, on the raise's needs, and on what a choice needs. But the screen's overlap is inverted: "flagged patients must sometimes have gone unoffered, and the reverse". The screen assigns an offer to flagged patients, so it needs flagged patients who were sometimes offered and unflagged patients who sometimes went unoffered (identify-reading states it correctly: "a real chance of what each plan assigns them"). The comparison with offer-to-none adds the need for flagged patients who went unoffered, so half of the answer is right. The page is not at fault. |

Result: 5 correct, 2 partly (Q6 page-side, Q7 a reader slip).

### Persona 3 blocking flags

1. **why-not-ate, 0.648:** fix. A reader cannot have a true value. Word-neutral: "(the screen offers half the patients but keeps two thirds of the gain)" (+1), consistent with At a glance and the estimates; cut "usual" from "The usual question" (-1). This replaces M4.
2. **identify-heading, "turns these into the question":** not worth fixing. The next sentence and the printed conditions show what the call produces; more words would add library mechanics.
3. **protocol, swapped `treatment_versions` order:** fix, as a code comment (no main-path words): `# Versions follow the order of treatment_strategies: none, all, screen.`
4. **simultaneous band or pointwise:** not worth fixing. "Hold for both comparisons at once" says when they matter. If budget appears later, "; quote them when a report uses both" is the fix.
5. **"gaussian" family, nearest row:** false alarm (as in round 2). A Gaussian working family with `q_bounds` and a logistic fluctuation is correct for a 0-to-1 score, and the reading explains `experimental`.
6. **dose-fit-heading reverses the cross-fitting advice:** not worth main-path words. The reason is specific to this density fit and given in its Details; a general rule is outside the tutorial.
7. **outcome model matches the simulation:** not worth fixing. The heading says so plainly and tells the reader what to do on real data.
8. **`cf_d` vague, `rho`:** not worth fixing. The Details define both; main text gives "the worst case".
9. **bound-reading has no plain verdict:** fix via A2. Deleting "within the range of the recorded characteristics" removes the mixed signal. The remaining judgment (whether a hidden factor rivals `discharge_risk`) is correctly left to program staff.
10. **generated-reading, a buried negative finding:** partly false. The bias is on scores the test simulates, not on the page's score, and the last sentence says the screen showed no clear bias on the page's own data. Not worth more words. The `reviews/x86d/` path names a repository a reader may not be able to open; that is a sourcing question for the owner, not an accuracy error.
11. **"standardized bias 0.472 in (-0.15, 1.09)":** false. The reading says the bias comes "with a 95% interval" and why every verdict is `descriptive`.
12. **"correlation of the hidden variable with the treatment" printed, never read:** fix at no word cost. Drop that field from both prints (`sensitivity`, `sensitivity-other`). Draft 3 already removed its reading sentence.
13. **what a real nudge campaign gets:** fix via A1 (the interval leaves out the fitted model's error). Nothing more is worth adding.
14. **regime-support-reading, the check can be wrong both ways:** not worth fixing. The sentence names what to look at, and M2 sharpens it.

Word accounting with these: flag 1 is 0; flags 3 and 12 are code; A1, A2, M1, M2 and the At a glance cut stay net 0. M4 is withdrawn in favour of flag 1.

## Draft 4 check

Commit cb62ef6, against 60cb2bc. I compared the cell sources and the stored outputs.

| fix | status | draft-4 text |
| --- | --- | --- |
| A1 | applied | "...gets close to it only when that model is accurate, and the interval omits that model's error." |
| A2 | applied | "...to pull the lower limit to zero, below `prior_utilization`'s 0.206." |
| M1 | applied | "A correction step weights each patient who got what the plan assigns by one over their predicted chance of it" |
| M2 | applied | "would mean the estimate rests on a few patients or on the cap". The optional "The screen's is the largest" cut was not taken, which is fine at 2,595 words |
| M3 | applied | `# ... On your own data, print incremental_result.to_frame() instead.` |
| flag 1 | applied | "keeps two thirds of the gain". The true share is 0.648 and the estimate 0.115 / 0.171 = 0.67, so "two thirds" is accurate for both. "One question, the average treatment effect (ATE)" is accurate |
| flag 3 | applied | `# Versions follow the order of treatment_strategies: none, all, screen.` This matches the code: `treatment_versions[1]` is "No access", then `[0]` the standard offer, then the screen's version |
| flag 12 | applied | the correlation is dropped from both prints. The stored outputs match: -6.1, -6.4, and -0.9 standard errors, unchanged. The callback still asserts `induced_treatment_association` on the cell objects, not on printed text, so it is unaffected |
| At a glance | applied | "with offers to half the patients" (population share 0.5, sample 0.507) |
| protocol-reading cut | safe | "and the score lies between 0 and 1" is removed. The range is still stated in At a glance ("a patient-reported score from 0 to 1"), in regime-fit-heading (`q_bounds` is the score's range), and in the protocol code comment |

The notebook was rerun: the regime-fit timestamp changed. Every other number is identical, and only the two sensitivity prints changed, as intended. No new claim was introduced.

One cosmetic point, not an accuracy finding: two markdown source lines now run past 100 characters, in why-not-ate ("...keeps two thirds of the gain), so the screen's value depends on whom") and bound-reading ("...0.206. The check cannot test `discharge_risk`, which the rule reads, so the program staff"). Rewrap them if the house style wraps at 100. I found no test that enforces this.

**accuracy: pass.**
