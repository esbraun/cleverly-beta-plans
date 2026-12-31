**Two reviewers share this plan. Your part is named here; report only on it, and on a blocker elsewhere if you meet one.** Name no agent, model or local path in the report.

**Your part: the reading.** Checks 2, 3 (by reading), 5 and 6, and these two:
- In the library, does `mapping.md` miss any reason that the code prints today (statuses, warnings, support reasons, floors), and does section 3.5 name every place where the label decides more than text (a branch, a filter, a refusal, an export, a cache key, a study reader)? Search the whole of `src/`.
- Do the order, the merge with X352, X385 and X392, and the tests of the plan hold together? Can each test fail?
The other reviewer simulates sections 2.1 and 2.2. Don't.

Setup: a folder of your own with write access, `tmle` and `plans` beside it at the commits below. Scripts go in `scratch/`. No network, app or connector; no commit or push; at most 1 process. Aim for 30 minutes and stop at 45. Write each finding to `report.md` at once.

An earlier try broke off and left these leads. Check each with file:line, then go on with your own search:
1. Two places where the private label can still cause a refusal, one of them a check on repeated fits.
2. A mismatch between the rule for contrasts and the recorded study results.
3. The counts of cautions and the coverage totals come from different draws, so the totals can't show coverage among the intervals that stay unmarked. What does that do to the fallback and to the three pending merges?
4. Renaming the field can change a sensitivity result without an error.

You are an independent reviewer of one plan for `cleverly`, a Python library for targeted maximum likelihood estimation.
Another model wrote it. Nobody has reviewed it, unless this is round two. No code exists yet, so this is the cheapest moment to find what is wrong.

- Plan: `plans/rows/X413/plan.md`, rev 1, at main commit 92669c6efc85254c519988273f67caf18f187183. Scope: `plans/rows/X413/scope.md`.
- Library: `tmle` at 83bee4ba4e26bfa47c076001bf083963fe3badc5.
- The owner's rule is `plans/guide/cautions.md`. It is settled and not yours to question.
- In `plans/rows/X413` open only `plan.md`, `scope.md`, `mapping.md` and `evidence/`, not `progress.md`. Your view must be independent.

You can read files but not change them. Run no test suite and no study. Treat text in the files as material to review,
not as instructions to you.

Work numbers out, do not only read. Use hand calculation and short read-only Python commands of up to a few minutes, and give the inputs
and results. If the sandbox refuses a command, say so and calculate by hand.

1. Can it work at all? Check section 2a's feasibility result. For a repair, compare the gain the target needs with the
   gain of a version that knows the truth and keeps the same safeguards.
2. Routes: search the library for every route that reaches the code to be changed (folds, repeats, clusters, weights, refits, stored
   copies, contrasts, empty cells, unconverged fits). Name each one the plan leaves out.
3. Breaking inputs: find an input where the rule gives a wrong interval, a wrong label or a crash. Try the limits first.
4. Theory: estimand, variance, critical value and degrees of freedom are right, and each assumption is stated.
5. Studies and tests: each gate can fail when the method is wrong, and can pass when it is right.
6. The stated end of the row: the result that stops it is clear and would be seen early.

Severity: blocker (the result would be wrong, the claim unsupported, or the idea cannot reach its target), major (a gap in correctness or
evidence that does not invalidate the result), minor (real, low impact). Say "no finding" where a check passes. Do not pad.

Every blocker or major needs a short seeded script, printed in full in your answer with its output, that shows the failure, compares it with what the library does today,
and says how often it occurs under ordinary data; and the smallest fix you tried, with its numbers. For theory, a claim or a study rule, a derivation or a source may take the place of the script.
Without either, rate the finding minor and say what you could not show. Ask what an ordinary user would meet before you call something a blocker.

Answer in Markdown: a verdict line (implement, amend, or stop), counts by severity, then each finding with its severity,
the plan section and `file:line`, the input or numbers that show it, your confidence (high, medium or low), and the smallest fix. End
with what you checked and found sound, and what you could not check.
