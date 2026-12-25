# X133 progress

## Current state

- State: plan phase. Plan rev 9 in `plan.md`; pilots in `pilot.py` (`exact`, `level`, `power`) and `pilot_dictionary.py`; first review with its remediation table in `plan-review.md`, then `plan-review-r2.md` to `plan-review-r7.md`.
- Branches: none in cleverly-tmle.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none. Eric parked the row on 2026-12-25.
- Next step: none while parked. See "If the row is reopened".

## If the row is reopened

**Why it is parked.** The level holds, but the test rarely speaks. At 5,000 rows and five folds, through
the public fit, it rejected none of 184 fits by boosting, forests and main-terms regression whose
coverage was .54 or lower. The power table in plan 2a.1 comes from heavily penalized ridge fits, whose
errors are linear, the one shape that the default dictionary sees. Evidence: M5 in
[the check](independent-plan-review-check.md).

**What could reopen it.** One pilot, before any library code: five folds; the default library, boosting,
a forest and main-terms regression; 5,000 and 20,000 rows; at least three laws that were not used to
choose the rules. Build only if the default dictionary rejects at least half of the fits in most cells
where coverage is .5 or less, and at most 5% where the null holds. Let step 3 of plan 2.5 try smaller
splines first.

**What the plan must fix before code.** Rev 9 is not ready to implement. The check gives each change:

- B2: read the outcome fit that targeting starts from (`shrunk(alpha)`), and state the conditions in 2.2.
- B3: print the weaker sentence. A default fit without bias can be rejected.
- B4: remove the missing treatment from what is covered, and replace cells L4 and C4.
- M1: place each null at the limit of the standard error that the fit reports.
- M5: let the spline size back off in step 3 of 2.5.
- M6: size the gates at nominal, and let a red fold cell stop the study without a claim about the level.
- B1, M2, M3, M4, M7, M8, m2: text and small study changes.

## Log

One dated entry per step, newest last.

- 2026-11-30: row proposed from the X130 survey (`guide/learner-assessment/survey.md`).
- 2026-12-02: Eric approved the split; row claimed and queued.
- 2026-12-24: claimed for the plan phase; early challenge trial, row 2 of 5.
- 2026-12-24: read arXiv 2306.10590v4 and 1904.04276 in full. The main text of 2306.10590 has a sign error in the third-order term (plan section 0).
- 2026-12-24: gate 1. The test has power with two folds (bias of about 2 to 2.5 SE at n = 5,000, 1.6 SE at n = 50,000) and little with ten.
- 2026-12-24: gate 2. The scope's statement about the targeting step was wrong; plan 2.2 gives what holds. Folds combine by a union bound.
- 2026-12-24: plan review closed in rev 2. Its main catch: a column with few treated rows makes one fold over-reject, so the dictionary now has a support check.
- 2026-12-25: repeat review closed in rev 3. One fold alone can over-reject when the error sits in a few hundred rows, so the level is claimed for the combined rule only.
- 2026-12-25: third review closed in rev 4. A rare or very skewed outcome made the combined rule reject at 0.08 to 0.12, so every column now needs outcome support as well as rows.
- 2026-12-25: fourth review closed in rev 5. Counting the outcome itself hid skewed noise behind a predictable signal, so the count now reads residuals, and a final check on the fit's own residuals may refuse the call.
- 2026-12-25: fifth review closed in rev 6. Checking columns one by one misses combinations of them, so a rejection now counts only if the terms behind the statistic itself are many.
- 2026-12-25: sixth review closed in rev 7. The final check blocks far less on ordinary data; the plan now names the law that no check on the data can see.
- 2026-12-25: seventh review: ready to implement, 2 minors and 2 nits closed in rev 8. Waiting for independent review.
- 2026-12-25: X310 will refuse ordinary fits with 2 to 4 folds, so rev 9 advises five folds, gives the power there and adds five-fold study cells. Two-fold cells use the fold-targeted construction, which stays allowed.
- 2026-12-25: question 9.1 (is the power at five folds enough to build it): the project's coordinator chose to build it, as recommended. This is not Eric's decision; Eric can still stop the row before code starts.
- 2026-12-25: independent challenge checked: no blocker, six majors. Eric parked the row.
