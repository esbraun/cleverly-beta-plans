# X332 progress

## Current state

- State: code and tests of plan sections 3 and 4 written and reviewed, without the label and the registry edits. A fit without the term already carries `no_fold_covariance`.
- Branches: cleverly-tmle `claude/project-thread-pzqu72` at `db494c32` (`78037984` is the code under independent review; later commits add the study).
- Open PRs: none. The cleverly-tmle PR opens when the study has passed.
- Running jobs: the sizing pilot ([brief](pilot-brief.md)), four cloud runners requested. Scratch: named in the brief.
- Open decisions: the label (plan section 2b), asked of the owner on 2026-12-25.
- Next step: the docs, while the pilot and the independent review run; then the sizes and the chance-to-pass tests in `test_learned_rule_fold_covariance_design.py`, and `DECLARATION_PENDING` empty; label and registry edits (2b) after the answer.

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
