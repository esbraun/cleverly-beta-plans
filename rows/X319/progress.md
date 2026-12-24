# X319 progress

## Current state

- State: plan rev 6 written after review 5 (no blocker, 2 majors, remediated), in its sixth review.
- Branches: plans `claude/project-thread-98l5eo` for this thread's plans PRs. No cleverly-tmle branch.
- Open PRs: none in cleverly-tmle.
- Running jobs: none.
- Open decisions: the two in plan section 9.
- Next step: sixth plan review, to `plan-review-6.md`.

## Log

One dated entry per step, newest last.

- 2026-12-23: row opened.
- 2026-12-24: pilot done ([results](pilot/results.md)): both defects confirmed on every projection estimator, and the corrected curve checked exactly. Plan rev 1 written.
- 2026-12-24: plan review 1: the correction and df are right, the hazard piece and the study laws were not. Rev 2 fixes both, matches the joint test's df, and was piloted on the new laws.
- 2026-12-24: plan review 2: the joint test's df failed beyond two terms, and two results skipped the kind rule. Rev 3 reads the joint statistic against its own working law and covers both.
- 2026-12-24: plan review 3: today's chi-square joint test over-rejects on dense fits too. Rev 4 reads every joint test against the new reference.
- 2026-12-24: plan review 4: which df the joint test's few-cluster rules read was open. Rev 5 names the design df.
- 2026-12-24: plan review 5: the bound on a tiny joint p-value was false, and `design_df` did not reach every test. Rev 6 fixes both.
