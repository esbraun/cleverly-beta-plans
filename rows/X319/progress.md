# X319 progress

## Current state

- State: the plan phase is finished. [plan.md](plan.md) rev 7 passed six reviews and a check of its last lines, with no blocker or major finding open ([review 6](plan-review-6.md)). No cleverly-tmle code is written. Implementation waits for X318 (cleverly-tmle #1300), or starts on its branch as the base.
- Branches: plans `claude/project-thread-98l5eo`, merged. No cleverly-tmle branch.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none that block. Plan section 9 records two choices with the default taken: no clustered support row, and the plain SNMM goes to its own row, [X327](../X327/scope.md).
- Other rows on the same files: X318 (#1300) and X313 both change `inference/influence.py` and `inference/cluster.py`, and X323 waits for #1300 to change `inference/results.py`. Fetch main and read their row files first.
- Next step: claim the implementation phase, then plan section 8, step 2: the shared module with its exact tests. The prototype is in [pilot/](pilot/): `exact.py` holds the exact checks and `joint.py` the joint reference.

## Log

One dated entry per step, newest last.

- 2026-12-23: row opened.
- 2026-12-24: pilot done ([results](pilot/results.md)): both defects confirmed on every projection estimator, and the corrected curve checked exactly. Plan rev 1 written.
- 2026-12-24: plan review 1: the correction and df are right, the hazard piece and the study laws were not. Rev 2 fixes both, matches the joint test's df, and was piloted on the new laws.
- 2026-12-24: plan review 2: the joint test's df failed beyond two terms, and two results skipped the kind rule. Rev 3 reads the joint statistic against its own working law and covers both.
- 2026-12-24: plan review 3: today's chi-square joint test over-rejects on dense fits too. Rev 4 reads every joint test against the new reference.
- 2026-12-24: plan review 4: which df the joint test's few-cluster rules read was open. Rev 5 names the design df.
- 2026-12-24: plan review 5: the bound on a tiny joint p-value was false, and `design_df` did not reach every test. Rev 6 fixes both.
- 2026-12-24: plan review 6: tiny tails underflow to a false zero error. Rev 7 fixes it, and a check of its lines says implement. Plan phase finished. X327 opened for the plain SNMM.
