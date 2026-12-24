# X321 progress

## Current state

- State: scope A, B, C and E are implemented, documented and reviewed twice ([1](implementation-review.md),
  [2](implementation-review-2.md)). Study D is declared and reviewed ([design review](design-review.md)), and has not run yet.
- Branches: cleverly-tmle `claude/project-thread-h6frex`. The study's declaration is commit `3c19a0c6`; both shards and the merge
  run at exactly that commit. No PR is open there yet, because each push to a PR costs CI.
- Running jobs: study D, two shards, [brief](study/brief.md). Checkpoint branches in this repo:
  `claude/x321-default-level-s1-ckpt` and `-s2-ckpt`.
- Open decisions: none.
- Waits for: the two shards, and X322, which merges first (it adds a weight axis to the same rows and closes finding 13 of
  implementation review 1). X237 part B edits the same width clause; whichever lands second merges main and keeps both.
- Next step, when both shards report: restore each with `study/ckpt.py`, then in a worktree at `3c19a0c6`, whose branch is pushed, run
  `python -m tests.canonical.ovb_limit_default_level.regenerate --output <empty dir> --jobs 4 --merge <shard 1> <shard 2>` with the
  thread variables of the brief. Commit the artifacts, register the study (registry, descriptions, document, asymmetric
  audit, validation grid, evidence page), add .95 to `_OVB_LEVELS` for each rule whose cells all pass, update the docs of
  plan section 7, merge main, re-execute `docs/examples/point-treatment-tmle.ipynb` with `scripts/execute_notebook.py`, and open one PR.
- `python -m tests.docs_impact` needs waivers for six pages: `api/plotting.md`, `development/pull-requests.md`,
  `development/testing-strategy.md`, `user-guide/assessment.md`, `plots.md` and `refutation.md`.
- If the study is held up for more than two days, the code part merges alone (plan section 8).

For the implementer:

- [evidence/repro.py](evidence/repro.py) shows every fault and should read differently after step 1. It holds the
  fits for the witnesses of plan section 4.
- [evidence/size.py](evidence/size.py) gives the pass probabilities of study D. The design test replaces it, with the shipped interval rules.
- An E-value report is cached on the fit, so each `alpha_sig` needs a fresh fit in a test.
- The strata of an E-value by stratum must be among the covariates.

## Log

One dated entry per step, newest last.

- 2026-12-23: row opened.
- 2026-12-23: finding rechecked at `6a08da3d` and plan rev 1 written.
- 2026-12-23: review 1 fixed in plan rev 2; study D resized to 20,000 draws; X326 opened.
- 2026-12-23: review 2 found no blocker or major; its minors are fixed in plan rev 3. Handoff written.
- 2026-12-23: implementation phase claimed by its thread.
- 2026-12-23: scope A, B, C and E implemented; implementation reviews 1 and 2 closed.
- 2026-12-23: study D declared. The pilot was extended for S5 and S7, the size stays at 20,000 draws, and the design review is closed.
