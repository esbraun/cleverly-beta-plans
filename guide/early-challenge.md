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
| plan | from its first complete draft, before any library code | one independent challenge, and one more round when its fix changes the rule. The row does not review its own plan first |
| finished change | after the code is done, before its study launches | one independent review. When the session that wrote the plan, or one of the same model family, also wrote the code, a fresh session of the row reviews it once before that |

Until 2026-12-28 a row also reviewed its own plan before the challenge. That took four to seven passes on
several rows, and the challenge still found blockers (Eric, 2026-12-28, decision card).

- **Reviewer.** From outside the row, on a different model family when one is available. It forms its
  findings before it opens the row's reviews, and tries small numerical examples of its own.
  One agent may write both the plan and the code. The challenge of the plan and the review of the finished change
  then both come from another model family, as does the review of a fix that a reviewer wrote. If that reviewer is
  not free, the piece waits (Eric, 2026-12-30).
- **Scripts.** Each blocker or major comes with a short seeded script that shows the failure, compares it with
  today's `main` and says how often it occurs, and with the smallest fix that was tried. A finding about
  theory, a claim or a study rule may bring a derivation or a source instead. One with neither counts as minor
  until somebody reproduces it.
- **Asking.** Set the status to "waiting for independent review" with the commit. For a finished change, set the
  [hold](process.md#holds) in the same PR. The coordinator
  starts it from [step-prompts.md](step-prompts.md) section 2 or 5; with no coordinator, the row's session does.
  The report goes in `independent-plan-review.md` or `independent-review.md`.
- **Checking.** For a plan, the plan's own session runs the scripts and writes a verdict on each finding in a
  `-check.md` file beside the report. It never dismisses or downgrades a blocker or major alone: a fresh session that wrote
  neither side checks each one it disputes, and that verdict counts. For a finished change, the reviewer reproduces its
  findings itself when it can run the code, and otherwise a session that did not write the change checks them. A
  confirmed blocker sets a [hold](process.md#holds). The builder of a change and the author of a plan never clear a hold on it.
- **Stop.** When a blocker is still open after the second round on a plan, stop amending. Propose the simplest safe form
  (withhold the interval, or label it `experimental`), or park the row. Eric decides when that changes what a user sees.
- **Repeats of a finished-change review.** Repeat it when a fix changes the theory, the scope or a study, or changes any
  estimate, standard error, interval, p-value, label or refusal, and to clear a hold. A small patch that the reviewer wrote
  and tested itself, taken unchanged, needs none. The repeat reads only the fix. Any other major is closed by a test that
  fails without the fix, or by the corrected text. A later code change, after the study launched, is a fix in this sense.
- **Stop, for a finished change.** When two readings of the same repair have each found a blocker or major in it, stop refining it
  (Eric, 2026-12-31). Ship the simple form the plan agreed on: the last version that a reading cleared, or the simplest safe form
  (withhold the interval, label it, or refuse the input). The finer rule gets its own row, with the failed attempts and their scripts
  in its scope. The simple form still needs a reading without a blocker or major, and no known wrong number ships with it.
  If no simple form is safe, set the hold and put the choice to Eric. X381 refined one comparison three times, each reading found a new blocker or major, and it went back to the plan's own rule.
- **A reviewer's own fix.** A reviewer may write one small fix. If the reading of that fix finds a blocker or major, the
  reviewer writes no second one: the session that built the change takes it over, with both readings.
- **Building.** The code may be written by another agent than the plan's author. It builds from the final plan's commit, lists every departure
  from it, and sends a question about the rule back to the author. It does not settle one itself.
- **Record.** The row's log names each major that a check confirmed, and says whether the challenge or
  the review of the finished change found it.
