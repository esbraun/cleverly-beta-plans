# X88 sequential-offers: accuracy review 3

Reviewer: accuracy reviewer (read-only). Rewrite: branch `claude/project-thread-6y4xsw`, commit
1bb33a3 (round 2 was d7b04b6). Base: main b0a533e. Inputs: the p3 reader's view and mechanical
report, the source diff d7b04b6..1bb33a3 (compared paragraph by paragraph after undoing the reflow),
the callback diff, `key.md`, `src/cleverly/validation/refute.py` and
`docs/technical-reference/validation-methods.md` (future-treatment and plasmode glosses).

Outputs: every code cell's stored output is identical to round 2 apart from the run timestamp, and
every output appears verbatim in the p3 reader's view, so the view is current. The callback changes
only follow the `kish_ratio` to `smallest_share` rename and two reworded probe sentences; no
assertion was weakened. No statistical content changed. Line lengths are within the 100-column
limit (two code lines reach exactly 100).

## Part A: the key

No change since accuracy-2: Q2 (with the "7 or 8 more customers in 100" wording), Q4 and Q7 stand
as approved. Two small updates follow from round 3:

- Q4's cells: "Columns, policies, and what must hold" is now the heading over identify-reading, so
  the heading predicts the assumptions. The answer is unchanged.
- Q4's answer can now cite interpret for the consent model's status: "the consent checks above can
  flag a poor consent model but cannot show it is right". Grade either "partly checkable" or "the
  page's checks cannot confirm it" as correct.
- Ledger: the sensitivity-reading row ("an unrecorded cause can act through other paths and be
  larger") holds again. The data-heading row ("so the draw was not picked") no longer holds
  (finding 1).

## Part B: findings

### Round-2 findings: status

| accuracy-2 finding | status |
| --- | --- |
| 1 (major) "the conclusions do not hinge on that one variable" | fixed: replaced by "The rules, win-back among them, cannot be refit without it" and a not-a-bound sentence |
| 2 interpret: what the data can check | fixed: "The data cannot check the first, third, or fourth, and the consent checks above can flag a poor consent model but cannot show it is right" |
| 3 noise and bootstrap "no reference value" | fixed: "no reference for how much movement or spread is too much" |
| 4 "act through other paths" | fixed |
| 5 placebo threshold | fixed: "(no study sets that threshold for this fit)", and t is "the average over the standard error of that average" |

### Round-3 changes checked and accurate

- plan: "an arrow means 'causes'" and "$D$ ... (built into the simulation, not a column)". True;
  $D$ is `_fatigue_step` summed inside `make_sequential_offers`, and no column holds it.
- identify-reading: "working back from the last week (the sequential g-formula)" fits the
  iterated-expectation form. "(the output's 'potential history')" is attached to the counterfactual
  clause ("what they would show under the offers actually sent"), which is what the printed
  consistency line means.
- ltmle-reading: "(2.411 standard errors each way instead of 1.96)" matches "critical value 2.411
  vs 1.960 pointwise".
- ltmle-reading Details: "conservative (wider than it needs to be)" matches
  `longitudinal-tmle.md`, "Known node mechanisms".
- ltmle-heading: "so the interval rests on the consent model". This drops "the estimate and", but
  the sentence before it already says the estimate needs the outcome or the consent model, so
  nothing false is implied.
- assessment-heading: "None of these can test whether an unrecorded cause drives consent loss."
  This is accurate, and with the overlap clause gone it no longer conflicts with identify-reading.
- Monte Carlo standard error gloss ("The simulation's own standard error"), the E-value gloss ("how
  strong a hidden cause would have to be to explain the effect away"), refutation-reading's
  `descriptive` sentence, sensitivity-reading, and interpret: all accurate.
- New own-data comments in association, blind-outcome and deployment. All three are true: the
  blind-outcome and deployment comparisons need `truth`, and a real pilot is a table of customers
  sent the policy.
- The headings "Setup", "Write down the study design", "Columns, policies, and what must hold",
  and "When the outcome models are useless" each match their content.
- Dropdowns: unchanged in role. No main-path explanation moved into a dropdown (2,590 of 2,600
  words).

### Minor

**1. data-heading: the reason the seed matters was dropped.**

Quoted: "The seed, 1000, was fixed before the page first ran."

What is wrong: round 2 said "so the draw was not picked for its results". That clause is the claim
the sentence exists for: the reported draw was not cherry-picked, which is why one interval could
miss. The ledger records it as kept ("fixed before the page first ran, so the draw was not
picked"). Without it, the bare fact gives the reader nothing to conclude. Restore the clause, or
record a reason for the drop in the ledger.

**2. refutation-reading Details: the future-treatment gloss names the wrong kind of variable.**

Quoted: "The future-treatment check, which tests whether a later offer appears to change an earlier
outcome, needs a binary treatment".

What is wrong: the test reads a control measured before the later treatment that the fit does not
use, and checks that, given the history, the later treatment appears to have no effect on it. That
control is not the study's outcome, and the word "outcome" invites that reading.

Evidence: `validation-methods.md` ("The `future_treatment` test reads a control `C` that the fit
does not use. Under no unmeasured confounding of `A_{t+1}`, the control is independent of `A_{t+1}`
given the history"); `refute.py` `_refuse_future_treatment` (binary later node).

Suggested fix: "which tests whether a later offer appears to change a measurement taken before it".

**3. refutation-reading Details: the plasmode gloss covers only the outcome (nit).**

Quoted: "the plasmode check, which refits on outcomes simulated to mimic these data".

What is wrong: the plasmode check resamples customers and simulates treatments from a frozen model
as well as outcomes. On a longitudinal panel it simulates the whole history from frozen node models
(`refute.py` module docstring, `plasmode`). "refits on data simulated to mimic these" is accurate
and no longer.

### Carried forward (page signal, not an error)

At a glance still leaves out the population ("active subscribers whose term runs through week 4")
and the hypothetical quantity ("had every customer stayed tracked"). Both are stated in plan and
interpret. Persona 2's Q1 missed both, so the round-3 quiz should show whether this needs a fix.

## Part C: quiz grading (persona 3)

| question | grade | notes |
| --- | --- | --- |
| Q1 | correct, one omission | Names the five policies and the week-4 full-price share against no offers, and includes "had every customer stayed tracked", which persona 2 missed. Still leaves out the population (active subscribers whose term runs through week 4) and "which beats which". The At a glance gap carried forward above is now only the population. |
| Q2 | partial | Every number is right: 7.5 points (3.5 to 11.5), 7 or 8 in 100, discount about 9 points (3 to 15), win-back over discount 16 (11 to 22), and no ranking among the top three. Leaves out that the intervals cover sampling variation only and that they rest on a correct consent model. This is the second persona in a row to drop that condition from a "manager words" answer, although At a glance states it ("the interval also leans on a correct model of who withdraws"). Consider moving the caveat into the answer paragraph next to the 0.075, not the caveat paragraph. |
| Q3 | correct | Confounding of the no-offer group (0.646 vs 0.562; 0.049 vs 0.072), engagement as both confounder and mediator, and the selected tracked group. |
| Q4 | correct | All conditions, including the consent model and positivity with the weight checks. The three uncheckable ones are right, and the status of the consent model is stated exactly as interpret puts it. |
| Q5 | correct | Covers every cell in the key, plus association, blind-outcome and deployment. Its note that `OFFER_WEEKS` and `plans` carry no hint (its B2) is fair. |
| Q6 | correct | Adds the pilot-agreement point and the simultaneous-bands point, both supported by the page. |
| Q7 | correct | Full answer: paired `result.contrast`, 0.018 (-0.032 to 0.069), too cautious, 0.035 against 0.026, partial cancellation. |

Summary: 6 correct, 1 partial, 0 wrong. The open page signal is Q2's interval condition.
