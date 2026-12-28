# X346 progress

## Current state

- State: part A is on main (pull request 1342). Part B is reviewed, checked and in CI (pull request 1348).
- Branches: cleverly-tmle `claude/project-thread-uxahvn` (part B, `e103987d7`).
- Open PRs: 1348, body in [pr-body.md](pr-body.md).
- Running jobs: none.
- Open decisions: none.
- Next step: merge 1348 once CI is green, then close the row.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: triage, probes, prototype and plan rev 1.
- 2026-12-27: plan review closed in rev 2, each fix tried on the prototype.
- 2026-12-27: repeat review of rev 2, closed in rev 3.
- 2026-12-28: independent challenge closed in rev 4.
- 2026-12-28: part A implemented; `tests/unit/test_data_ownership.py` is its test module.
- 2026-12-28: part B implemented on `claude/project-thread-uxahvn`, on top of part A; `tests/unit/test_settings_ownership.py` is its test module. Three differences from plan section 3, part B:
  - A fit entry that the running fit calls on its own estimator (`super().fit`, a bootstrap refit) copies nothing again. This replaces handing on the memo of `IPSI`, and covers the refits inside a fit too.
  - A fit works on a copy of the memo it is handed and never extends it. Engines whose `refit` stores the fold labels and then calls `fit` would otherwise keep the labels of every replicate in the shared memo of `refute`. `settles_once` therefore fills the memo from `result.estimator` before the loop.
  - A learner without `get_params` is refused only where it is used, as on main; test 4 of the plan said "used or not".
- 2026-12-28: stop rule: `stop_rule.py` at n = 600, in-sample `Ridge` and `LogisticRegression`, one thread, five batches of 40: placebo 0.31%, random common cause 0.30%, subset 0.33%. Limit 1%, not met.
- 2026-12-28: part A merged, pull request 1342.
- 2026-12-28: implementation review of part B: 0 blockers, 2 majors, 7 minors, closed at `d2798f322`. Independent review back; its check is pending.
- 2026-12-28: minors 5 to 7 of the independent review closed at `16edcbdd7`, on top of `d2798f322` and main: a series is copied without its `attrs`; a refit inside a fit reuses the copies of that fit (tests count one copy per learner); the user guide lists the attributes of a user's subclass. The release notes are in the pull request body. Findings 1 to 4 wait for the check.
- 2026-12-28: CI's torch job found a defect that the reviews missed, closed at `c7a05ae9c`: `TDTransformer` has `fit_panel` but no `fit`, so a fit did not copy it as a learner. With a hook set the copy raised, and without one the result kept the caller's object. Four joint fits give the same estimates with and without the copy. Run the `torch`-marked tests locally after any later change to `_settled.py`.
- 2026-12-28: 1348 waits for pull request 1343, because both change `estimators/tmle.py`. A local merge of `e4da3c0f5`, main and 1343 has no conflict, and its static tier and 1,124 targeted tests pass.
- 2026-12-28: the first full CI run of part B found one more defect: `refute` copied `result.estimator` itself, which a user's wrapper with its own `__getattr__` does not survive. It now copies only the attributes. The other failures were tests of the old sharing, one test of the row that depended on the order of tests (a cached fit hands nothing in), and one test on main that scikit-learn 1.10 breaks. 1343 is merged and taken in.
