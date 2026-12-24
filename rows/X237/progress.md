# X237 progress

## Current state

2026-12-24. **State:** Part A of [plan.md](plan.md) rev 6 (point TMLE) is coded, reviewed twice and once more after
registration, and its study passed. It merged into cleverly-tmle main on 2026-12-23 as #1280, inside batch PR #1285
(`6a08da3d`).
Part B (longitudinal in-sample fits, and events in point fits) is coded. Its count, both studies, registration and final review are done. It is in [PR #1303](https://github.com/esbraun/cleverly-tmle/pull/1303), waiting on CI.

- **Branches:** Part B's is below. Part A's are all merged and need no keeping.
- **Added by the batch to Part A:** `in-sample-design-width` has eight clause-binding witnesses, which the property
  differential needs of a registered study (Part B's study needs its own), and the `T21` shift docs name the width limit.
- **Open PRs:** cleverly-tmle #1303. After it merges, delete the run branches `claude/project-thread-iwnu3o` and `claude/project-thread-8ynomf`.
- **Running jobs:** none.
- **Open decisions:** none. Eric chose on 2026-12-23 that events count in point and longitudinal fits. He chose .02 on 2026-12-22, and the constants are `DESIGN_WIDTH_LIMIT` and `CLUSTER_WIDTH_CAP`
  in `src/cleverly/_support_rows.py`.
- **Part B, coded and reviewed twice:** [plan-b.md](plan-b.md) rev 7 on cleverly-tmle `claude/project-thread-2p7gdd`, in the
  thread "Implement longitudinal width limit [X237]". Main with #1285 is merged in (`4c15890c`). [Review 1](impl-review-b1.md) had 5 majors and [review 2](impl-review-b2.md) 4 minors, all fixed.
  - **Count** (section 9, step 1): done, 2,000 draws of each cell near a limit. No scored target loses its label (plan section 4, "Result of
    the count"), and `src/cleverly/_studied_widths.py` holds the 220 designs.
  - **Study pilot** ([brief](pilot-b-brief.md)): done, 4,000 draws a design. Every design at a limit passes with room. Two controls
    were not narrow enough, were widened (below) and have their own 4,000 draws.
  - **Design review** ([report](design-review-b1.md)): 1 blocker and 3 should-fix, all fixed. [Review 2](design-review-b2.md): queue as is.
  - **Study run:** [brief](run-brief-b.md), run at `04bc4e2e` in 38,193 s. All 93 gated cells and 3 primary tests are green. At
    the limits SE ratios are .973 to 1.003 and coverage .944 to .951. Against the twins the loss is at most 2.1%, joint 99% bound 3.7%.
  - **Final review** of registration, pages and the merge of main: 4 majors, all wording, and 6 minors, fixed. The fast tier
    checks this study on 47 of 139 cells (`VERIFICATION_BUDGETS`), because the whole takes about 20 minutes of a CI unit.
  - **For the next long run:** the push timeout of about 50 s in `wait_run` is too short for a checkpoint of 190 MB.
  - **Decided by Eric** (2026-12-23): events count in point fits too. The point branch is coded (`events` and `arm_events` in `_candidates`), and
    its study is `in-sample-design-width-events` (plan section 11), run at `f264877c`, all 16 gated cells and 3 primary tests green,
    and registered on the branch. SE ratios at the limit .976 to 1.004. No registered point cell has moved.
    [Implementation review](impl-review-events.md) and [design review](design-review-events.md): all fixed. The run has a [brief](run-brief-events.md).
  - **Then** register the main study as the study of events was (page, grid row, `evidence.md`, `index.md`, `inference.md`, clause bindings,
    both audit screens). All done (2026-12-24).
  - **Differences from the plan** are [below](#part-b-differences-from-the-plan).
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

## Part B: differences from the plan

- **Records:** one `width` layer on a support record holds what the plan split into `wide` and `base`. The fit functions
  report each regression to a log as they fit, so a count is of what the learner was handed.
- **Studied designs** are one per count of columns, because the plans of one fit can have models of different width. A
  mixture gave a design below one event per column. The table is generated in `src/cleverly/_studied_widths.py`.
- **The limit on concentrated variance** stands on every in-sample binomial row with an outcome model.
- **The count** skips bootstrap refits, takes longer steps in the hazard walk, and reads the last node of the five-visit
  categorical cells from the data alone (checked against a fit).
- **The study:** survival cells use intercept -1.0. The shift design uses a uniform dose with its marginal density. The
  three-visit designs have confounding .25, and the persistent law risk .93. The early-node cell has 9,000 rows.
  `label_supported` is gated for four cells and `inside_limit` for all. The control at the early horizon is a family of its own.
- **Two controls were changed after the pilot and before the declaration**, because their SE ratios of .939 and .917 gave them
  a chance of .27 and .87 to read below .95: `uneven_wide` has 8,000 people, not 13,000, and `rare_hazard_wide` has 64 columns
  on 3,500 people, not 40 on 2,500. Smaller samples lost up to 15% of the fits to separation.
- **Those two controls run 20,000 replications**, not 8,000, because their ratios are the nearest to the ceiling.
