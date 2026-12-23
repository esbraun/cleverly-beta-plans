# X237 progress

## Current state

2026-12-23. **State:** Part A of [plan.md](plan.md) rev 6 (point TMLE) is coded, reviewed twice and once more after
registration, and its study passed. It waits only for a batch PR in cleverly-tmle that merges six fixes with one CI run.
Part B (longitudinal in-sample fits) is in its plan phase and does not need Part A merged to be planned.

- **Branches:** cleverly-tmle `claude/x237-batch-head` @ `40bdbdc3`, the head the batch takes: PR #1280's head `10c120d3` on
  `claude/project-thread-ci8r2m` and one commit that adds the new `.fit` calls to two test lists. Runner branches
  `claude/project-thread-836c2o` (both repos) stay until the batch has merged.
- **Open PRs:** cleverly-tmle #1280, closed by the batch. Its CI was cancelled after its one failure was noted: most
  "every" shards never ran on it, so the batch's CI is their first run.
- **Running jobs:** none.
- **Open decisions:** one, for Part B: whether rare events count (below). Eric chose .02 on 2026-12-22, and the constants are `DESIGN_WIDTH_LIMIT` and `CLUSTER_WIDTH_CAP`
  in `src/cleverly/_support_rows.py`.
- **Part B, plan phase:** [plan-b.md](plan-b.md) rev 7 answers six reviews ([1](plan-b-review.md), [2](plan-b-review-2.md), [3](plan-b-review-3.md), [4](plan-b-review-4.md), [5](plan-b-review-5.md), [6](plan-b-review-6.md)) and waits for a seventh. Its thread is "Limit wide-data longitudinal intervals [X237]". The
  loss of an in-sample longitudinal fit is `d (1/m - 1/n)`, `m` the rows that follow the plan and stay observed at the last visit, and it does not compound over visits. So Eric's .02 holds on those rows. For a rare or
  uneven risk it must also hold on `4E`, `E` the effective events among them: one column per 12.5 events. **Open with Eric:** whether events count, and in Part A's point fits too. Pilots are in `pilot/longitudinal/`.
  Next: resolve the review, then implement in a new thread.
- **Study result, Part A:** run finished 2026-12-23 03:31 UTC at `d80d4309`. 73 of 73 gated cells and 3 of 3 primary tests
  pass, with no failed fit. SE ratios at the limits .976 to 1.010, coverage .945 to .957.
- **Reviews:** [implementation](implementation-review.md), [design](design-review.md). No open finding.

Notes on Part A:

- **Moved labels:** [moved-labels.md](moved-labels.md), for the reviewer.
- **Differences from the plan's text:** the learned-rule sentence names its studied design ("at most 6 columns on at least
  2,000 rows"). The advice is in the reason and in the summary note, in the same words.
- **The 3-on-40 pair** of `T11.in_sample` and `T12` rests on `whole_40`, which reads `T11.in_sample`, and `whole_80`, which
  reads `T12`. Both passed.
- **Count differs from the plan's words** where the plan counted a fitted model's columns: products and powers of arm
  indicators, and all but one spline basis of an indicator, are left out because they are zero or repeats (review F7).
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
