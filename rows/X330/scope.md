# X330: Split the support registry by estimator family and derive each label's scope from its study

Eric approved this row on 2026-12-24 (decision card). It is a restructuring: no label, limit, note, estimate or interval
changes.

## Why

- `src/cleverly/_support_rows.py` has 10,968 lines at cleverly-tmle `86918701`. It changed in 27 of the 78
  first-parent commits after `bb849fd1` (2026-12-18), so most rows wait for each other on it.
- 16 of the 26 S1 findings of the [external audit](../../external-review/external-follow-up-audit-findings.md) are in the
  support area. The usual fault is a label that reached a target, level, visit or setting that its study never scored.
  X221 made the measured target a condition, and X316 and X317 followed from it.
- What a study measured is written by hand twice: in the study's declaration, and in the row that cites it
  (`_measured_targets`, `_measured_bands`, `MEASURED_LIMITS`). `tests/unit/test_measured_target_inventory.py`
  already compares many of these targets with the artifacts, through a third hand-written map.

## What to build

1. One module per estimator family, with the public names of `_support_rows` still in one place. A row that changes one
   family then edits one file.
2. One source for what a study measured. The package cannot import `tests/`, where the declarations live. So the plan
   chooses between a committed table generated from the declarations and a test that compares the two in both directions. Either one replaces or extends `test_measured_target_inventory.py`.
3. The default stays closed: a scope that no declaration states reads `experimental`.

If a hand-written scope turns out wrong, open a separate row for it. This row records it and keeps the label as it is.

## When

After X313, X319 and X329 merge, since all three change support rules. Before batches C, K and L, which edit this
file or its evidence pages. X314 and X316 also edit it: agree the merge order in their logs before the branch is cut, and
keep the time between the branch and the merge short.

## Acceptance

- Every support row, key, limit, note and target is equal before and after. A dump of the full
  registry on both sides of the change shows it, and the dump differs when one entry is altered. The pull request records its digest.
- Every case in `tests/studies/support_cases.py` gives the same label and reason.
- A scope added on one side only (study or registry) fails a test. Show it with one mutation in each direction.
- `tests/docs_map.py`, the docs that name `_support_rows.py`, and the CI tier lists are up to date.
- No study reruns.
- The closing plans PR sets the status of batches C, K and L back to exactly `free`.

It gets an independent challenge of the plan and an independent review of the change
([early challenge](../../guide/early-challenge.md)). It is not one of the trial's five statistical rows.
