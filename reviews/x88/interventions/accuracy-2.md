# Accuracy review 2: docs/examples/interventions.ipynb (draft 2, commit c76a209)

Reviewer: accuracy reviewer, read-only. Inputs: the draft-1 to draft-2 diff, the reader's view
and report in /tmp/claude-0/rr/iv2/, accuracy-1 and the corrected key, the probes
(plans repo `reviews/x86d/`, `reviews/x86d-bounded/`; cleverly-tmle
`reviews/notebook-review/probes/interventions-final/summary.log`), `Shift.apply`
(`interventions/policy.py`), `nonlinear_logit` (`datasets/synthetic.py`), `validation/nuisance.py`,
`BoundedAdjustmentOutcome`, `simulated_confounding`, and the MTP section of
`docs/technical-reference/point-treatment-tmle.md`.

Verdict: **close, not yet passing.** Every round-1 error and gap is fixed or nearly fixed. Draft 2
adds 5 errors, 2 gaps, and 9 minor findings, all in new or reworded text. The fixes below net
about -11 main-path words with option A of N6 (or +16 with option B), inside the 31 words of
headroom.

## 1. Round-1 findings

| id | status | draft-2 text (cell) |
| --- | --- | --- |
| E1 | fixed | "a confounder weaker than that on both sides cannot erase the effect" (bound-reading) |
| E2 | fixed, but see N6 | "would need an offer-side strength of only about 0.17 to pull the lower limit to zero" (bound-reading). The comparison "below `prior_utilization`'s 0.206" was dropped, and key Q6 cites it |
| E3 | fixed | "can also run on offering everyone and on the nudge; the page skips them because each adds 20 refits" (refute-heading) |
| E4 | partly (N7) | "The screen and the raise also need overlap, where the checks, which read the fitted models, found no problem" (interpret). "capped" was dropped, and the raise's own check prints `('support',)` |
| E5 | fixed | "Characteristics that change both who gets navigation and the score are confounders, and every analysis adjusts for them." (plan) |
| E6 | fixed | "No fixed threshold marks trouble; compare the largest weight with the cap of about 88 in the Details." (regime-support-reading) |
| E7 | fixed (minor N16) | "compares a missing confounder with the strongest recorded characteristics" (where-next) |
| E8 | fixed | "differ only for patients the cap holds back, yet their values differ, 0.7761 against 0.8125" (dose-data-reading) |
| E9 | fixed | "A pass or fail needs 400 refits, ... so every verdict here is `descriptive`, and each interval is far wider than the band." (generated-reading) |
| E10 | fixed | "how common their intensity would be after the raise with how common it is today" (shift-support-heading) |
| G1 | fixed | "Adjust only for characteristics recorded before the offer: adjusting for completed calls or length of stay would remove part of the effect." (plan) |
| G2 | fixed | "the raise's answer is not the value of setting every patient to one intensity" (interpret) |
| G3 | fixed | "To choose, the office needs the proposals against one baseline, with one interval for their difference, and the cost of each in navigator hours; `cleverly` fits one kind of policy at a time" (interpret) |
| G4 | fixed | "This page's logistic model cannot represent a step in `age` in how the simulated teams decide, so it is close but not exact." (nudge-model; `nonlinear_logit` has `0.3 * (W4 > 0)`, W4 = age) |
| G5 | fixed | "a measure of how unevenly the weights spread rather than of precision" (regime-support-reading) |
| G6 | fixed | "The intervals cover sampling variation only." (interpret; also the regime-fit-reading Details) |
| G7 | fixed | "A model that overfits those same rows makes it too small, so the booster is shallow and regularized." (dose-fit-heading; reference in-sample default booster 0.76, sweep `quad40` 0.73) |
| M1 | partly (N13) | "how much it would change the weights that correct for who got an offer" (sensitivity-heading) is plain and not false. The prose now says "offer-side", but the `bound` code comment and print still say "weight-side strength" |
| M2 | fixed | "The code measures three recorded characteristics" |
| M3 | fixed | "no validation study covers this exact setup: report the numbers, but say so" |
| M4 | fixed | "which can miss thin spots or invent them" |
| M5 | fixed | "so the cap changed no weight in the standard error" |
| M6 | fixed | "a steep drop in effective sample size says the data support the raise poorly, and an average weight far from 1 can mean the density model is off" |
| M7 | fixed | "With a correct density the weights average 1; here they run a little high." (main text) |
| M8 | fixed | "every patient had a real chance of what each plan assigns them, an offer or usual support" |
| M9 | fixed | "guided by the recorded characteristics"; "set at discharge" |
| M10 | fixed | "because in a probe of these data out-of-fold estimates made the standard error far too large" (the reference probe is `make_shift_dose(n=3000)`) |
| M11 | fixed | "The limit is part of the proposal, so the office states it from its staffing plan." |
| M12 | fixed | "Fix the rule's cut-off as a number in advance; do not compute it from these rows." |
| M13 | fixed | "too extreme (below 1) or too timid (above 1); 1 is ideal" (matches `validation/nuisance.py`) |
| Q6 (quiz) | fixed | interpret now states the bound result and that nothing bounds the nudge or the raise |

## 2. New findings in draft 2

### Errors

**N1. title, third bullet:** "with no one above the staffing limit of 5 units, raises a different
score by 0.777 (0.751 to 0.803), on separate simulated data."
- *What is wrong:* two problems. (a) "No one above 5" is false. `Shift.apply` keeps a patient at
  their own intensity when the raise would pass the cap (`np.where(held, a, moved)`), so the 32
  patients (1.1%) already above 5 stay above it (maximum 7.11). The plan states the rule
  correctly ("unless that would pass the limit of 5"). (b) Draft 1's "over current practice" was
  dropped, so the only bullet without a baseline sits right before "The answers start from
  different baselines". Key Q1 needs it.
- *Fix (+2 words):* "Giving each patient half a unit more navigation intensity, a recorded
  measure of how much navigation they get, unless that would pass the staffing limit of 5 units,
  raises a different score by 0.777 (0.751 to 0.803) over current practice, on separate
  simulated data."

**N2. setup-heading:** "The first cell loads the tools and fixes the random seeds, so a rerun
prints the same numbers."
- *What is wrong:* the setup cell sets no seed. It imports and sets pandas options. The seeds are
  in the data calls (`seed=31`, `seed=32`) and in each fit (`random_state=31`/`32`). Draft 1 was
  right ("Every fit sets its seeds").
- *Fix (+2):* "The first cell loads the tools. Every data draw and fit sets its own seed, so a
  rerun prints the same numbers."

**N3. protocol-reading:** "a readmission does not change the score"
- *What is wrong:* this misreads the line "Use the transition score regardless of readmission"
  (a treatment-policy strategy). A readmission can lower the score. The strategy says the score
  is used as measured whether or not the patient was readmitted: readmitted patients are neither
  dropped nor re-scored.
- *Fix (-1):* "the score counts as measured despite a readmission". Optional, at +10 words: the
  third line ("Analyze the offer regardless of completed contacts") is not read, and it is the
  protocol form of the plan's post-offer rule: "and the offer counts whether or not the calls
  happen".

**N4. interpret:** "A longer test under Go deeper finds a bias of up to half a standard error in
the screen's and the nudge's methods."
- *What is wrong:* the main-path summary moves a finding from a generated outcome law to "the
  screen's method". The 0.495 and 0.2136 come from `simulated_outcome`/`plasmode` on a Beta
  score that `BoundedAdjustmentOutcome` generates, not on this page's score law. On this page's
  own law, the repeated-draw sweep the page cites (`sweep_binary`, `poly2`, 120 draws) finds the
  screen's mean error -0.00028 (MC SE 0.00037), about -0.07 of the empirical SD: no detectable
  bias. The nudge's is +0.00011 (0.00008), about +0.13 SD. For the screen, the triage traces the
  generated-law bias to the boosted outcome learner. A correctly specified fractional logit gives
  0.042 [-0.056, 0.140] (`x86d-bounded/results.log`). A reader of interpret will take the sentence
  to mean that the 0.115 may be off by half a standard error.
- *Fix (+3):* "On simulated scores, a longer test under Go deeper finds the screen's and the
  nudge's fits biased by up to half a standard error." The +0.0 bias on the page's own law is
  already in the regime-fit-reading Details (117 of 120). If budget allows, add there: "and
  their mean error was under a tenth of a standard error".

**N5. generated-reading:** "with standardized biases of 0.495 and 0.2136: their estimates sit up
to about half a standard error from the truth."
- *What is wrong:* a standardized bias is (mean of the refits - truth) / SD of the refits. Screen:
  (0.051377 - 0.049828) / 0.003131 = 0.495 (`p400_screen.out`). It locates the *average*
  estimate. Single estimates scatter about one SD around that average, so "their estimates sit up
  to half a standard error from the truth" is false as written. The SD of the refits also stands
  in for the standard error. That is acceptable here: the nudge's SE ratio is 0.96, and the
  screen's is withheld.
- *Fix (0):* "...0.495 and 0.2136: their average estimates sit about half and a fifth of a
  standard error from the truth." Cut "the probe record" from "(the probe record `reviews/x86d/`
  in the project's plans repository)" (-3).

### Gaps

**N6. bound-reading:** "So the gain survives a confounder like any recorded one the check can
test, but not one that explains the rest of the score."
- *What is wrong:* the second half drops the condition. A confounder with cf_y = 1 erases the
  lower limit only when cf_d is at least about 0.17. With cf_y = 1 and cf_d = 0.05, the lower
  limit stays positive. The first half is correct: the lower limits are 0.0439, 0.0849, and
  0.1068. The draft also dropped round 1's "below `prior_utilization`'s 0.206", which carries
  the point and is in key Q6.
- *Fix, option A (-21, recommended):* delete the "So the gain survives ..." sentence, and end the
  previous one "...to pull the lower limit to zero, below `prior_utilization`'s 0.206."
  *Option B (+6):* keep the sentence: "...but not one that explains the rest of the score and is
  nearly as strong as `prior_utilization` on the offer side." interpret ("with a modest
  offer-side strength") is accurate either way.

**N7. interpret (E4, partly fixed):** "The screen and the raise also need overlap, where the
checks, which read the fitted models, found no problem"
- *What is wrong:* the raise's check prints `checks that need attention: ('support',)`. The cause
  is the uncapped comparison policies (2 and 3 levels called impossible). The capped raise shows
  0 such levels and 67.6% ESS. Without "capped", the sentence contradicts the output.
- *Fix (+2):* "...where the checks, which read the fitted models, flagged only the uncapped
  raises, and the nudge needs..."

### Minor

- **N8. sensitivity-other-reading:** "and the estimate moves 0.9 standard errors, so small
  recording errors in the intensity matter less." The two perturbations are not the same size.
  Flipping 10% of the offers swaps whole labels. The raise adds 0.1 x a standard-normal latent,
  noise about a tenth of the intensity's spread among similar patients (conditional SD 1). The
  gap between -6.1 and -0.9 SE therefore does not show that intensity errors "matter less". *Fix
  (+2):* replace "so small recording errors in the intensity matter less" with "for noise a tenth
  of the intensity's spread among similar patients".
- **N9. simulated-data-only marking (data-heading promises "Every line marked").** These lines use
  the truth but carry no mark of their own:
  - `data`: `def effect_of_offer` and `screen_truth = law.expectation(...)`, covered only by the
    clause "like every use of truth and law" on the line above. The block comment
    `# Simulated data only.` marks the print block that follows, not single lines.
  - `incremental-fit`: `print(against_truth(incremental_result, {NUDGE: double_odds})...)` and
    `tilt = ...`. The comment marks `double_odds` and "the distance below", but the table print
    breaks once `double_odds` is gone.
  - `dose-data`: the final `print("true values ...")` loop over `dose_truth`.

  Comments cost no main-path words. *Fix:* add `# simulated data only` to each line. In
  `incremental-fit`, add the regime-fit pattern: "# On your own data, print
  incremental_result.to_frame()". Or change data-heading to "Every line marked ..., and every use
  of `truth`, `law`, or `dose_truth`".
- **N10. generated-heading:** "the printed true value is that effect on the score's own scale."
  The printed value is each proposal's true answer under the simulated score, such as the screen
  contrast 0.0498 or the nudge 0.0163. It is not a rescaled 0.5. *Fix (+2):* "the printed true
  value is each proposal's answer under that simulated score."
- **N11. incremental-identify-reading:** "The answer assumes the campaign doubles each patient's
  true odds". The estimand doubles the odds *given the recorded characteristics*. The protocol
  reads "current conditional odds ... given the recorded baseline variables". "True odds" can
  read as odds given everything the team knows. *Fix (+4, optional):* "true odds given the
  recorded characteristics". The rest of the sentence is correct. "A campaign that must first
  estimate them is a different policy" matches the identification output ("An intervention
  defined *through* the estimated mechanism is a different parameter with a further term").
- **N12. dose-fit-heading:** the draft dropped "on real data, use a flexible one". "Which real data
  never let you know" implies it but does not say what to do. *Fix (+1):* "...matches how these
  scores were simulated; on real data, use a flexible one."
- **N13. refute-regimes-reading and bound:** "printed as the scatter ratio `rho`" reuses the
  name `rho` from the bound, where `rho = 1` means something else. *Fix (-6):* "(their ratio is
  0.84, where 1 is ideal)". Also change the `bound` comment and print from "weight-side strength"
  to "offer-side strength", to match the prose (M1).
- **N14. dose-identify-reading:** the draft dropped "which the raise does not do", so the reader
  cannot tell whether the last condition holds. *Fix (+4):* "...rules out moving a range of
  intensities to one value; the raise does not." "A harder question" is vague but not false.
  Optional: "a different, data-dependent target" (`Shift` docstring).
- **N15. title, first paragraph:** "Each answer is a change in the average 30-day transition
  score, a patient-reported score from 0 to 1". The third bullet is on "a different score" with no
  fixed range. This predates draft 2. Optional: "Each answer is a change in an average 30-day
  transition score".
- **N16. where-next:** "with the strongest recorded characteristics". The point-treatment page
  benchmarks `discharge_risk` and `medication_burden` and never shows that they are the strongest.
  Its code comment only advises using "your strongest". *Fix (-1):* "with two recorded
  characteristics".

## 3. New claims checked and correct

- "about half a standard deviation of the score": 0.115 / 0.239 (printed SD) = 0.48.
- "two thirds of the 0.171": 0.115 / 0.171 = 0.67.
- "a bedside plan and two navigator calls": the protocol's version text.
- plan: the graph's A ("an offer, or for the raise an intensity"); "set at discharge".
- "in this simulation such patients score higher even without navigation" (data-reading).
- protocol-heading: "each result carries its ID" (the summary prints the protocol fingerprint).
- "death before day 30 counts as the worst score" (protocol line, composite strategy).
- regime-fit-heading: the treatment model is "nearly unpenalized" (C = 1000), with squared and
  pairwise terms.
- regime-support Details: "offering everyone weighs only patients who got an offer" (the static
  arm's weight is I(A = 1) / g).
- "the labels read `ipsi`, for incremental propensity score intervention" (output
  `ate_ipsi[...]`; Kennedy 2019).
- "a campaign that must first estimate them is a different policy" (the identification text, and
  the original's "sources do not establish inference for that realized policy").
- "a limit computed from these data would make the policy depend on the sample" (`Shift`
  docstring: estimating the cap makes the parameter data-dependent).
- In-sample overfitting: "A model that overfits those same rows makes it too small" (reference
  table 0.76; sweep `quad40` SE/SD 0.73). "In a probe of these data" fits, since the reference
  probe is `make_shift_dose(n=3000)`.
- "With a correct density the weights average 1; here they run a little high" (1.04, 1.03, 1.08;
  `quad_oracle320` mean ratio 1.002 to 1.014).
- bound-reading: the first half of the conclusion (lower limits 0.0439, 0.0849, 0.1068 are all
  positive). interpret: "could erase the screen's lower limit with a modest offer-side strength"
  (0.17).
- interpret: "`cleverly` fits one kind of policy at a time" (accepted in round 1).
- "the nudge leans on accurate offer records as heavily as the screen": -6.4 against -6.1 SE.
  In estimate terms, about 0.006 / 0.025 against 0.029 / 0.115, both near a quarter.
- surface-intro: "the test measures mislabeled offers, not a confounder" (the latent does not
  enter the outcome; flip mechanism in `simulated_confounding`).
- refute-regimes-reading: 0.0026 / 0.0031 = 0.84; "within about 16%" (1 / sqrt(38) = 0.16).
- generated-reading: the raise passes (0.0938), the dummy outcome passes (-0.019), the nudge
  replacement reads 0.122 [0.024, 0.220] with SE ratio 1.01 and coverage 0.96, and the
  fractional-logit triage is inside the band against the booster control's 0.506.
- nudge-model: "Monte Carlo standard error, the uncertainty from using only 120 draws".
- "Positivity ... every patient had a real chance of what each plan assigns them".

## 4. Key and claim ledger

**Quiz answers still hold,** with these touch-ups:
- Q1 and Q7 say "half a level", "raised levels", and "conditional density of the level". The page
  now says "unit" and "intensity". Align the vocabulary. Q1's "against current practice" for the
  raise needs N1 (b) on the page's At a glance. plan carries it now.
- Q4 says "no problem for the screen or the capped raise". The page drops "capped" (N7).
- Q6's "below `prior_utilization`'s 0.206" is no longer stated on the page. Both numbers appear in
  bound-reading, but the comparison does not (N6 option A restores it).
- Q2, Q3, and Q5 hold. For Q5, the truth lines are now marked "simulated data only", apart from
  the gaps in N9.

**Ledger rows now stale.** Update their fates to draft 2:
- "no node after A" now kept (plan).
- "not a dose-response value" now kept (interpret).
- "not correctly specified (step in age)" now kept (nudge-model).
- "joint-interval sentence" now kept (interpret).
- "400-draw probe ... moved to Details (generated-reading)" is now on the main path under Go
  deeper, and an interpret sentence summarizes it.
- "mean ratio 1.04, 1.03, 1.08 ... moved to Details" is now the main text ("run a little high").
- failure-reading "kept (0.0133 quoted)": the numbers are now printed only.
- protocol-reading "an ID that ties each result to the description": now "each result carries its
  ID".
- incremental-identify-reading "this analysis does not cover the uncertainty of that step": now
  "a different policy, which this page does not cover".
- refute "within about a sixth": now "about 16%".
- dose-fit-heading "use a flexible one" dropped (N12).
- sensitivity-other-reading "Neither has a bound to read these moves against" dropped. This is
  acceptable, because interpret carries "nothing bounds one for the nudge or the raise".
- dose-identify-reading "which the raise does not do" dropped (N14).

No other ledger decision changes. No simplification makes a kept claim false apart from N1, N3,
N4, N5, and N6.

## 5. Dropdowns and the main path

There are five dropdowns, and none hides main-path explanation:
- regime-fit-reading: the rate condition and 117 of 120. "Sampling variation only" also appears
  in interpret.
- regime-support-reading: the cap mechanics and min g. The main text states the cap of 88.
- dose-fit-heading: the probe numbers. The main text states the condition (G7).
- shift-support-reading: the probe only. The reading of the average weights moved up (M7).
- bound-reading: the definitions, Remark 8, the descriptive status, and the E-value.

The 400-refit reading left its dropdown for Go deeper. Draft 2 resolves both of round 1's
borderline cases.

## Word accounting for the fixes

N1 +2, N2 +2, N3 -1, N4 +3, N5 0, N6 -21 (A) or +6 (B), N7 +2, N8 +2, N10 +2, N12 +1, N13 -6,
N14 +4. With option A the total is -10, and with option B it is +17. Both fit in the 31 words of
headroom. N9 changes only code comments. N11, N15, and N16 are optional.

## Quiz grading

Persona 2's answers (persona-2.md section 2) are graded against the key, as corrected in section
4, using only the cells the persona cited and the page at HEAD (c76a209).

| question | grade | reason |
| --- | --- | --- |
| Q1 | correct | Names all three proposals, each against its own baseline (no one; current practice twice), and says the page does not choose because the baselines differ (title, plan, interpret). |
| Q2 | correct | All three estimates and intervals are right, as are two thirds of 0.171, the 0.056 given up, the 1,479 spared offers, the raise on a different score that cannot be compared, sampling noise only, and the confounding condition. The persona could not put "units" in plain words, which is a page gap (persona flag), not an answer error. |
| Q3 | correct | Gives 0.581 against 0.383, flagged patients scoring higher without navigation, and 0.199 against 0.163, plus that offer-everyone cannot be staffed (data-reading, why-not-ate). |
| Q4 | correct | Has the three uncheckable conditions, overlap partly checkable, the nudge's accurate treatment model with no overlap, everything fixed in advance, both models accurate for the intervals, and a bound for the screen only. It leaves out that the checks found no problem for the screen or the capped raise. interpret states that, but the wording is ambiguous (N7). The extras on offer records and the cap rule are correct. |
| Q5 | correct | Covers every key item except `Incremental(2.0)`, the multiplier. The page gives that cell no "for your own data" comment, so the miss is the page's: add `# For your own data, set the multiplier.` to incremental-identify (a comment, at no word cost). The extras (failure-mode constants, the generated `effect=`, the exp(-δ²) loop) are correct. |
| Q6 | partly | Has: do not rank, holds only for its own settings, not dose-response, sampling noise only, refutation blind to confounders, one sample, no rescaling. In Q6 it misses three things: the nudge excludes estimated odds (Q4 mentions only "true odds"), the 0.17 result (Q4 mentions only `discharge_risk`), and that a choice needs one baseline, a joint interval, and costs (interpret). It also omits that nothing bounds the nudge or the raise, though Q4 has it. For the second round running the bound result has not reached the reader, and the persona's flag ("Is 0.17 a lot or a little?") says why. N6 option A (put "below `prior_utilization`'s 0.206" back) answers it. |
| Q7 | correct | Gives the staffing reason, higher-risk patients gaining more so no rescaling works, the nudge and the raise starting from today, and each proposal's needs (rule fixed in advance and overlap; an accurate offer model and no overlap; continuous intensity data, overlap at raised levels, and a capacity from staffing). It leaves out the raise's fitted density and the screen's two models, which are secondary. |

Result: 6 correct, 1 partly (Q6, the same question as round 1).

### Persona 2 blocking flags judged false or not worth fixing

- At a glance "0.777 can't be compared": the bullet already says "a different score ... on separate simulated data", and the next paragraph says the answers do not rank. Not worth more words.
- "half a unit ... of what?": the simulated index has no physical unit, and the page cannot invent one. At most add "(an index with no physical unit)" if words allow.
- data `law`/`dgp`/`latent`: these lines are marked simulated-only, so a reader drops them. Not worth explaining.
- protocol-heading "why fill ten fields": partly answered ("No estimate depends on it"). `CausalStudy(protocol=None)` is optional, so one word fixes it: "(`StudyProtocol`, optional)".
- protocol code `interference_unit` wording and "consistency" defined later: these are library field names, defined two cells later. Not worth it.
- protocol output hash: protocol-heading says "each result carries its ID". Already answered.
- identify-heading "identify does more than list conditions": true, but the code shows the next step. Not worth main-path words.
- identify `conditions()` helper: page presentation code, not needed on own data. Not worth it, or add a one-line comment that it is a page helper (code, no word cost).
- regime-fit-heading "why logistic, C=1000": nudge-model gives the reason the form matters, and the code comment says to swap learners. Not worth main-path words.
- regime-fit output "outcome family: gaussian looks like a mistake": a false alarm. A Gaussian working family with `q_bounds` and a logistic fluctuation is correct for a 0-to-1 score. Not worth main-path words.
- regime-fit output "T02.continuous, canonical-cvtmle": library output, and the reading explains `experimental`. Not worth it.
- regime-fit-reading "simultaneous bands vs CI": answered by "hold for both comparisons at once". Not worth more.
- regime-support-heading "weights appear for the first time": the heading defines them right there. False.
- regime-support `assess()` "which checks?": not worth it on this page.
- regime-support-reading "what number would worry me": false as a request for a fix. No calibrated threshold exists (E6), and the page now says so correctly.
- incremental-identify output "functional of the observed-data law": library output, and the reading translates it. Not worth more.
- incremental-identify-reading "does this apply to a real campaign?": the page states the limit plainly. Only N11's precision ("given the recorded characteristics") is worth adding.
- incremental-fit `nuisance_models`: a report key in code. Not worth it.
- dose-identify "known function of (A, W)": covered by "The limit must come from the staffing plan". Not worth more.
- dose-fit-heading "turn off cross-fitting on my data?" and "why 40 bins": the reasons are given for this fit, and a general rule is outside a tutorial's budget. Not worth it.
- bound output "one-sided 95% limits" pair: library output, and the reading uses the lower limit. Not worth it.
- generated-heading and generated-reading vocabulary and probe paths: Go deeper material. Only the N4/N5 fixes matter. Not worth more.
- surface-intro "`simulated_confounding` yet not confounding": false. The page names the API and says outright what the test measures.
- sensitivity-reading "why does +0.0415 matter": not worth explaining. Cutting that sentence instead saves about 10 words.
- interpret "no next step to choose": the page says what is needed and that `cleverly` cannot fit it in one model. Not worth more.

The persona flags I judge valid and cheap: restore "while sparing offers to about half the patients" in At a glance (draft 1 had it), explain "odds" where it first appears (the 20% to 33% example), fix protocol-reading's "Check that the rule" by naming the screen's rule in `identify`, clear up "both" against "either" (the interval needs both models, the estimate one), and "a harder question" (N14), the real-data outcome model (N12), the capped raise passing (N7), 0.17 (N6), and `rho` (N13).
