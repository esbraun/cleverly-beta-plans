# X147 progress

## Current state

- State: audit phase done except the scale cells (C6), which wait for X145's harness.
- Pinned cleverly-tmle commit: `7fec4e78` (main, 2026-12-05).
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev]" catboost polars pyarrow` in the
  cleverly-tmle clone (pandas 3.1.2, numpy 2.5.5, scikit-learn 1.9.1, polars 2.2.0, pyarrow
  26.0.1, narwhals 2.30.0).
- Branches: plans `claude/x147-audit` (PR #1378 merged); cleverly-tmle `claude/x147-f3-cluster-nan`.
- Open PRs: cleverly-tmle #1004 (X147-F3 fix; implementation review clean after remediation;
  CI running; admin-merge on green).
- Running jobs: none.
- Findings: X147-F1 (blocker) and F2 (major) with the coordinator's fix thread "Fix treatment
  covariates lost on dedup"; F3 (major, NaN cluster id) owned here; minors F4-F11 for one batch
  PR after the majors. Findings review 1 clean after remediation (`findings-review-1.md`).
- Open decisions: none.
- Next step: when X145's harness lands, run the C6 cells (R0, R1, n and p ladders at the study
  entry, copies of X at ingestion, planned_fits against counted calls at 100k x 100) and write
  `rows/X136/audit-evidence-X147.md`. Merge #1004 when green, then the minors PR (F4-F11).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: probes p01-p11 run on `7fec4e78`; F1 (treatment_adjustment duplicate empties the
  treatment model, biased `supported` estimate) and F2 (C-TMLE default crash on RR, OR, EY)
  filed. Minor candidates noted in probe output, to be filed with coverage.md.
- 2026-12-06: probes p12-p20 (planned_fits on longitudinal and survival, path agreement,
  global state, protocol, utils, clusters); promises.md, coverage.md and findings F3-F11 filed.
- 2026-12-06: findings review 1 (fresh reviewer): all findings confirmed, five with changes;
  remediation and coverage gaps closed (p24-p27); fix-table entries X147-F1 to F3 added.
- 2026-12-06: plans #1378 merged. F3 fix opened as cleverly-tmle #1004 (`encode_clusters` refuses
  missing ids; `missing_values` reads NaT); implementation review: no blocker or major, its
  minors fixed.
