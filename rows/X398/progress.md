# X398 progress

## Current state

- State: reading studies.
- Branches: `claude/project-thread-6rtcm8` in both repos.
- Open PRs: the plans PR that opens the row.
- Running jobs: paired fits in the row's cloud session (scratch only).
- Open decisions: none.
- Next step: finish the paired readings, then the cleverly-tmle PR with the ledger rows.

## Findings

**Why the screen missed it.** X337's screen takes a study's fits from its `generate_property_rows`. This study's property module has none: its
property phase runs through `run_shard`. The screen wrote that down in the study's stamp ("module ... has no attribute 'generate_property_rows'"), fitted
25 draws of the one comparison cell, `ate_regimen[rule vs never]` of `k2_l2_censored_end` at 10 clusters, saw no move, and reported a clean result. Its list of
missed cells reads `property-replicates.parquet`, which this study does not have either, so it stayed empty. `few-cluster-point-estimands` and
`few-cluster-longitudinal-msm` have the same shape.

## Log

One dated entry per step, newest last.

- 2026-12-30: row opened.
- 2026-12-30: cause of the miss found in the screen's archive (`claude/project-thread-shyx50-ckpt` at `38318610`).
