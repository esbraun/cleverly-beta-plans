# X237 progress

## Current state

2026-12-23, implementation phase, Part A of [plan.md](plan.md) rev 6. Part B (longitudinal) comes after Part A ships.

- **Branch:** cleverly-tmle `claude/project-thread-ci8r2m`, from main `4940e26b`. Open PRs: none.
- **Done:** `src/cleverly/_design_width.py` (count, units, texts), the limits in `_support_rows.py`, the
  condition in `_support.py`, the summary note `wide_design`, `tests/unit/test_design_width.py` and
  `test_design_width_studies.py`, and the existing tests whose small fits moved.
- **Reviews:** [two implementation reviews](implementation-review.md), the second clean. All findings fixed.
- **Study:** `in-sample-design-width` is written on the branch (`tests/studies/_design_width_law.py`,
  `canonical_in_sample_design_width.py`, `in_sample_design_width_properties.py`, `_pilot.py`,
  `tests/unit/test_in_sample_design_width_design.py`). How it differs from section 5 of the plan is
  [below](#the-study-against-section-5).
- **Design reviews:** [two, with their remediation](design-review.md). The second says queue, and its text fixes are made.
- **Run:** finished 2026-12-23 03:31 UTC at `d80d4309`. 73 of 73 gated cells and 3 of 3 primary tests pass, no fit failed, no
  red cell. SE ratios at the limits .976 to 1.010, coverage .945 to .957. The record is merged into the branch.
- **Registered:** the page, registry, grid, `evidence.md`, `index.md` and the limits of `T11.in_sample` and `T12` are on the
  branch. The [final review](implementation-review.md#final-review-registration-docs-and-merged-code) has no open finding.
- **Next steps, in order:** targeted tests and the docs build on the merged head, then the PR (merge commit once CI is
  green), then Part B. The `claude/project-thread-836c2o` branches stay until the PR merges.
- **Moved labels:** [moved-labels.md](moved-labels.md), for the reviewer.
- **Differences from the plan's text:** the learned-rule sentence names its studied design ("at most 6 columns on at least
  2,000 rows"). The advice is in the reason and in the summary note, in the same words.
- **The 3-on-40 pair** of `T11.in_sample` and `T12` rests on `whole_40`, which reads `T11.in_sample`, and `whole_80`, which
  reads `T12`. Both passed.
- **Count differs from the plan's words** where the plan counted a fitted model's columns: products and powers of arm
  indicators, and all but one spline basis of an indicator, are left out because they are zero or repeats (review F7).
- **Open decisions:** none. Eric chose .02 on 2026-12-22.
- **Hold:** none. The 0.2.12 freeze is over, and main at `ac229ecb` is merged into the branch (2026-12-23).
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
- **Added** `whole_80`, the 3-column design on 80 whole-treated clusters, because every `whole_40` fit reads `T11.in_sample`.
- **Arm means** of every design at a limit are reported from the same fits (family `arm_means`).
- **Replications** are 20,000 a cell at the limit and 8,000 for each control, not 8,000 and 10,400. The SE ratios of the 22
  gated cells run from .974 to 1.022 in the pilot (4,000 draws a design, 12,000 for the six closest to a margin, 2,000 for
  `confounded_8k`). At 20,000 the pooled rule gives the whole study a pass probability of .983, and the product of each
  cell's own predictive chance is .992. At 8,000 the pooled rule gives .915.
