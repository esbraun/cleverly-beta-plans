# X332 progress

## Current state

- State: code and tests of plan sections 3 and 4 written and reviewed, without the label and the registry edits. A fit without the term already carries `no_fold_covariance`.
- Branches: cleverly-tmle `claude/project-thread-pzqu72` at `02c6b6d0` (the fixes of the independent review are `dc097133`, the last commit that changes the library).
- Open PRs: none. The cleverly-tmle PR opens when the study has passed.
- Running jobs: the sizing pilot ([brief](pilot-brief.md)), four cloud runners running since 2026-12-25 12:00 UTC, at `db494c32`. Scratch: named in the brief.
- Open decisions: the label (plan section 2b), asked of the owner on 2026-12-25.
- Next step: when the pilot is in, collect the parts, run `python -m tests.studies.learned_rule_fold_covariance_pilot --parts DIR --summarize`, commit the CSV, size `CELL_REPLICATES` with `chance_to_pass` (all gated cells together at .90 or more) and empty `DECLARATION_PENDING`. Label and registry edits (2b), and the docs and notebooks that name the label, after the owner's answer.
- Committed studies: `tests/diagnostics/x332_fold_covariance/` refits their draws with the new term. Each has a row in `recorded-before.md`, except `few_cluster_point_estimands`, which already waits on a rerun. No study reruns. Two SE-ratio cells of `learned_rule_ovb_limits` (`S5_z1_*`) are forecast just past their ceiling, on the side of longer limits; the row says why that is no reason to rerun.

Notes on the code:

- The pairs are stored as an (n, V) `int8` matrix whose own-fold column holds the realized rule.
- The enumeration test uses a law of its own, because the script of the review's law was not kept. Its pinned numbers differ from plan section 4: with risks .4/.4 the cross term is .051599 against a shipped .047351, and with .3/.6 it is .046404 against .095925.
- The refits that read a point alone (`overfit_gap`, drift, `benchmark`) skip the pair fits.
- The memory check before a fit does not cover learned rules at all, so it does not count the pair matrices (plan 3.10).
- The summary prints the standard error without the term in a note.
- Pair fits call `fit_fold_rule` without `fold=`. Study harnesses that record that call skip them.
- Harness checks that rebuild a variance from the curve now read `curve_std_error`. The committed results of those studies stand.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: pilots and plan rev 1. The pilots' draws are not kept; the scripts in `evidence/` make them again.
- 2026-12-25: plan review, plan rev 2.
- 2026-12-25: two repeat reviews of the fixes, plan rev 3 and rev 4.
- 2026-12-25: independent challenge and its check, plan rev 5.
- 2026-12-25: implementation: pair fits, storage, readers, notes, plots, and the tests of plan section 4 (`test_learned_rule_fold_pairs.py`, `test_learned_rule_fold_covariance.py`, `test_learned_rule_fold_covariance_readers.py`).
- 2026-12-25: implementation review, its fixes, and a re-read of them.
- 2026-12-25: the study, its design review and the pilot's brief.
- 2026-12-25: the docs of the term, `chance_to_pass`, and the recorded-before rows of the committed learned-rule studies.
- 2026-12-25: the [independent review](independent-review.md)'s one blocker (B2 with M2) and its smaller findings are fixed at `dc097133` with the [check](independent-review-check.md)'s patch, read and tested again here: 112 tests of the change and 2,952 of its neighbours pass, and mypy passes. No repeat is due.
- 2026-12-25: the pilot runs at `db494c32`, before those fixes. They change only a fit with a pair that cannot be fitted, so read the pilot's `failed` column: a cell with failed draws needs them again.
