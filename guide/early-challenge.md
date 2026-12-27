# Early challenge

Every new statistical plan gets one independent challenge before any library code, and the finished
change gets one independent review (Eric, 2026-12-25). A trial on five rows came first. The challenge
found 19 confirmed blockers and majors in their plans. The four rows built since had 4 in the finished
change, against 9 in the five rows before the trial. It was small and had no control group.

**Which rows.** A row is statistical when it adds or changes an estimator, variance, interval,
critical value, support rule or decision rule, or needs a new study. The rule holds for every
statistical row whose first plan review starts after 2026-12-25 18:50Z. A row whose plan was reviewed
before that keeps the path its `row.md` names, and still gets the independent review of its finished change.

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
- **Asking.** Set the status to "waiting for independent review" with the commit. For a finished change, set the
  [hold](process.md#holds) in the same PR. The coordinator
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
- **Record.** The row's log names each major that a check confirmed, and says whether the challenge or
  the review of the finished change found it.
