# X147 progress

## Current state

- State: C1 to C7 done; C4 and C5 wait for X145's fuzzer and cross-check follow-up (still "not
  ready" in harness/HOWTO.md). Fixing: minors PR #1013.
- Pinned cleverly-tmle commit: `7fec4e78` (main, 2026-12-05).
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev]" catboost polars pyarrow` in the
  cleverly-tmle clone (pandas 3.1.2, numpy 2.5.5, scikit-learn 1.9.1, polars 2.2.0, pyarrow
  26.0.1, narwhals 2.30.0).
- Branches: plans `claude/x147-audit` (PR #1378 merged); cleverly-tmle `claude/x147-f3-cluster-nan`.
- Open PRs: cleverly-tmle #1013 (minors F4-F12, branch `claude/x147-minors`; implementation
  review: no blocker or major, its minors fixed; CI running; admin-merge on green). #1004 (F3)
  merged 2026-12-06.
- Running jobs: none.
- Scratch: `/tmp/audit-X147` (harness specs and cell outputs; delete when the row closes).
- Findings: X147-F1 (blocker) and F2 (major) with the coordinator's fix thread "Fix treatment
  covariates lost on dedup"; F3 (major, NaN cluster id) owned here; minors F4-F12 for one batch
  PR after the majors. Findings review 1 clean after remediation (`findings-review-1.md`).
- Open decisions: none.
- Next step: merge #1013 when green, then tell the coordinator; read the fuzzer and
  cross-check output for this surface when X145's follow-up lands. #1013 pins C-TMLE's RR/OR/EY
  crash (`_CTMLE_PENDING_F2` in tests/unit/test_causal_study.py); the F2 fix removes the pin.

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
- 2026-12-06: C6 scale cells with the X145 harness (`probes/study_entry_route.py`): every cell
  passes the plan's thresholds; `planned_fits` exact on every cell; X136 evidence filed; F12
  (minor, slow categorical encoding at ingestion) filed.
- 2026-12-06: #1004 (F3) merged. Minors PR #1013 (F4-F12) opened after implementation review
  (fresh reviewer: no blocker or major; four minors and three nits fixed).
