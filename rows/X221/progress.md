# X221 progress

## Current state

- **State:** plan phase finished on 2026-12-22. [plan.md](plan.md) rev 4 is clean: the
  [fourth review](plan-review-4.md) has no finding. No library code is written. The row waits for an
  implementation thread.
- **Branches:** none with commits. Implementation uses a new branch from cleverly-tmle main; the plan was
  read at `4940e26b`.
- **Open PRs:** none.
- **Running jobs:** none. No study run is needed (plan section 6). Scratch: none.
- **Open decisions:** none waits on Eric. After PR A merges, open a new row for a study that calibrates
  the risks this row marks experimental (plan section 9).
- **Hold:** open no cleverly-tmle PR until the coordinator says that the 0.2.12 release PR is in. Pushing
  the branch is fine.
- **Next step:** plan section 9, step 1: write the inventory reader of test 1 and the target declarations
  of section 3, then the check and its call sites (section 4).

## Notes for the implementer

- Reproduce the finding: `point_survival_properties.fit_label("weighted_t5", draw("survival_t5", 2000,
  191214))` reports 15 of 15 estimates supported. The other fits and seeds are in plan section 0.
- To see which support row a study fit reaches, wrap `classify_longitudinal_fit` and run each study's
  `draw_and_fit(replicates=1, n=2000, n_jobs=1)`: 55 s for 26 modules. The appendices of
  [review 2](plan-review-2.md) and [review 3](plan-review-3.md) describe the scripts for descriptors and bands.
- G13.cross_fitted also declares `rule` and has empty limits today, so it needs a limit too.
- A lean venv: `uv sync --locked --extra dev --extra docs`.
