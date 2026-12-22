# X237 progress

## Current state

2026-12-22, implementation phase, Part A of [plan.md](plan.md) rev 6. Part B (longitudinal) comes after Part A ships.

- **Branch:** cleverly-tmle `claude/project-thread-ci8r2m`, from main `4940e26b`. Open PRs: none.
- **Done:** `src/cleverly/_design_width.py` (count, units, texts), the limits in `_support_rows.py`, the
  condition in `_support.py`, the summary note `wide_design`, `tests/unit/test_design_width.py` and
  `test_design_width_studies.py`, and the existing tests whose small fits moved.
- **Next steps, in order:** second implementation review (the [first](implementation-review.md) is remediated); the pilot of cell 7's
  exact design, then the study `in-sample-design-width` (plan section 5); docs (section 7); the PR.
- **Moved labels:** [moved-labels.md](moved-labels.md), for the reviewer.
- **Differences from the plan's text:** the learned-rule sentence names its studied design ("at most 6 columns on at least
  2,000 rows"). The advice is in the reason and in the summary note, in the same words.
- **The 3-on-40 pair** of `T11.in_sample` and `T12` rests on cell 19 of the new study. Its design test must
  recompute the pair, and the pair goes if the cell fails. The PR waits for it.
- **Count differs from the plan's words** where the plan counted a fitted model's columns: products and powers of arm
  indicators, and all but one spline basis of an indicator, are left out because they are zero or repeats (review F7).
- **Open decisions:** none. Eric chose .02 on 2026-12-22.
- **Hold:** no cleverly-tmle PR until the coordinator says that the 0.2.12 freeze is over.
- **Stop rule:** if a registered cell moves label and section 4 does not name it, revise the plan. Never raise the limit.
- **Overlap:** X238 also edits `support_for` and the reason texts. Whichever lands second merges main.
- **Useful scripts:** `pilot/pilot5.py` to `pilot7.py` (coverage at the limits), `pilot/review4/spline.py` and
  `pilot/review5/arms.py` (the registered cells of the evidence test).
