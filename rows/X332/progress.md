# X332 progress

## Current state

- State: code, tests and docs of plan sections 3 and 4 are written and reviewed. The study is declared and sized. The label (plan section 2b, option (a)) is in the library, tests, docs and both notebooks: no fit of the learned rule's value has a support row.
- Branches: cleverly-tmle `claude/project-thread-pzqu72`, at `8fead5c7`, with the main of 2026-12-25 evening merged. The study runs at `98b6dd88`.
- Open PRs: none. The cleverly-tmle PR opens when the study has passed.
- Running jobs: the declared run is on six cloud runners ([brief](study-brief.md)). Scratch: named in the brief.
- Open decisions: none.
- Next step: when all six shards are in, merge them as the brief's last section says, read the gates by the study module's docstring, and register the study.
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
- 2026-12-25: the pilot read cleanly and the study is sized. The weakest cells are the contrast with treating everyone under a constant effect (SE ratio .951, floor .93), fold-specific targeting (coverage .932) and the EP learner (.937 on 1,500 draws). A rehearsal of the split and the merge found a manifest key that would have stopped the declared run at its end. It is fixed and has a test.
- 2026-12-25: the label of option (a) is in the library: the rows of family `P11` left the registry, their studies are exempt with a reason, and every such fit reads `experimental` with one reason.
- 2026-12-25: the label's tests, docs and notebooks are done. The `ovb_limit` rows of the learned rule stay in the library and license nothing, except the optimal rule's, because a limit reads no better than its estimate. The page's 400-sample check with the term: coverage .960, SE over SD 1.014 (was .9475 and .992).
- 2026-12-25: [review of the label](label-review.md): no blocker, 1 major, 4 minor, 5 nits, all text; the label code is right. All fixed at `8fead5c7`. The waivers and the shared test edits for the PR are in [pr-body.md](pr-body.md).
- 2026-12-28: the six shards were merged at `98b6dd88` and every number was read against the declared red-cell readings: none is triggered. The study is registered on the branch (`5ad5dbb0`), with a per-row check of each verdict in `test_method_evidence.py`. Main as of `581e1a3a` is merged in. Two draws of every setting, refitted on that code, reproduce the committed rows exactly, so the study needs no recorded-before row.
- 2026-12-28: [claims review](study-claims-review.md), its fixes and a repeat read.
