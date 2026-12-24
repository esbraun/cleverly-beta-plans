# Early challenge

Trial for five statistical rows (Eric, 2026-12-24). In the first five rows with an independent review of
the finished change, all nine majors that its check confirmed were found after the code was written.

**Which rows.** A row is statistical when it adds or changes an estimator, variance, interval,
critical value, support rule or decision rule, or needs a new study. The trial takes the first five
whose first plan review starts after this rule merged. Each logs "early challenge trial, row n of 5"
in its `row.md` when it joins. `grep -rl "early challenge trial, row" rows archive/closed` gives the count.
A statistical row outside the trial still gets one independent review of its finished change.

**The plan** answers four questions in section 2a ([template](step-prompts.md#1-planning)):

1. **Can it work at all?** The cheapest check that could show that it cannot, with its result. For a
   repair, compare the gain the target needs with the gain of a version that knows the truth and
   keeps the same safeguards. Run this before the rest of the plan.
2. **Which routes reach the code?** Folds, repeats, clusters, weights, refits, stored copies,
   contrasts, empty cells and unconverged fits, each marked covered (with its test), refused or
   untouched.
3. **Which input would break the rule?** The hardest inputs tried, with their numbers.
4. **What ends the row?** The result that stops it with no change.

| step | when | reviews |
| --- | --- | --- |
| plan | before any library code | one by a fresh session of the row, then one independent challenge |
| finished change | after the code is done, before its study launches | one by a fresh session of the row, then one independent review |

- **Reviewer.** From outside the row, on a different model family when one is available. It forms its
  findings before it opens the row's reviews, and tries small numerical examples of its own.
- **Asking.** Set the status to "waiting for independent review" with the commit. The coordinator
  starts it from [step-prompts.md](step-prompts.md) section 2 or 5; with no coordinator, the row's session does.
  The report goes in `independent-plan-review.md` or `independent-review.md`.
- **Checking.** A session that did not write the change checks each finding before anyone acts on it,
  because the reviewer's own severities run high. Whoever started the review starts the check. Its verdicts go in a `-check.md` file beside the
  report. The checked severity counts: a confirmed blocker sets a [hold](process.md#holds), and the checking
  session deletes a hold whose finding it did not rate a blocker.
- **Repeats.** Repeat the review that raised a finding when its fix changes the theory, the scope or a study, or changes any
  estimate, standard error, interval, p-value, label or refusal, and to clear a hold. The repeat
  reads only the fix. Any other major is closed by a test that fails without the fix, or by the
  corrected text. A later code change, after the study launched, is a fix in this sense.
- **Measuring.** The row's log names each major that a check confirmed from the independent review of
  the finished change. After five rows, the coordinator compares their number with nine and asks Eric
  whether to keep the challenge.
