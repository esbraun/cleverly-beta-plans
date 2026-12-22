# X237 progress

## Current state

2026-12-22, implementation phase, Part A of [plan.md](plan.md) rev 6. Part B (longitudinal) comes after Part A ships.

- **Branch:** cleverly-tmle `claude/project-thread-ci8r2m`, from main `4940e26b`. Open PRs: none.
- **Done:** `src/cleverly/_design_width.py` (count, units, texts), the limits in `_support_rows.py`, the
  condition in `_support.py`, the summary note `wide_design`, `tests/unit/test_design_width.py` and
  `test_design_width_studies.py`, and the existing tests whose small fits moved.
- **Reviews:** [two implementation reviews](implementation-review.md), the second clean. All findings fixed.
- **Study:** `in-sample-design-width` is written on the branch (`tests/studies/_design_width_law.py`,
  `canonical_in_sample_design_width.py`, `in_sample_design_width_properties.py`, `_pilot.py`,
  `tests/unit/test_in_sample_design_width_design.py`). How it differs from section 5 of the plan is
  [below](#the-study-against-section-5).
- **Next steps, in order:** the design review, the
  declaration commit, the [run](run-brief.md), the reading; then the docs, whose main text is drafted on the branch; the PR.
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

## The study against section 5

Each change was made before the declaration and keeps every threshold.

- **Cell 21** redraws until the library's gate is silent, so all 8,000 of its draws answer the calibration gate. That is
  the same conditional law as 10,400 draws with the others dropped, with a fixed count.
- **Cells 7 and 8** use `A ~ expit(.5 S)`, not `.7 S`. At `.7` the first 1,000 pilot draws of cell 7 were 99.4% supported, so
  its eligibility gate would pass with probability about .90. Section 5 asks for a milder law in that case.
- **Cell 11** has 31 columns, not 30: 31 is the widest that keeps 99.5% of draws inside the limit.
- **Shares** are read by the lower end of their exact 99% interval against .99, which is stricter than the observed share.
- **Learners** are unpenalized (`GLM`), not scikit-learn's penalized default: the harder case for the formula.
- **Replications** are 20,000 a cell at the limit and 8,000 for each control, not 8,000 and 10,400. In the pilot (4,000 draws a
  design, 2,000 at 8,000 rows) the SE ratios of the 21 gated cells run from .963 to 1.030, a real spread. At 8,000 the pooled rule gives
  the whole study a pass probability of .69, at 16,000 .89, at 20,000 .91.
