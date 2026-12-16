# X147 progress

## Current state

- 2026-12-16: picked up by thread "Audit C-TMLE and DR-TMLE (X153)". The X145 fuzzer and support
  cross-check are ready; full fuzz running on cleverly-tmle e211f7cd (n = 600, L0), scratch
  `/tmp/audit-X147b` (cloud; about 2.5 h). Next: crosscheck with `--fuzz`, read study-API lines.
- State: C1 to C7 done except the fuzzer and cross-check reads of C4 and C5. All findings F1-F13 merged.
- Pinned cleverly-tmle commit: `7fec4e78` (main, 2026-12-05).
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev]" catboost polars pyarrow` in the
  cleverly-tmle clone (pandas 3.1.2, numpy 2.5.5, scikit-learn 1.9.1, polars 2.2.0, pyarrow
  26.0.1, narwhals 2.30.0).
- Branches: plans `claude/x147-audit` (PR #1378 merged); cleverly-tmle `claude/x147-f3-cluster-nan`.
- Open PRs: none. F13 merged in #1069 and #1147 (89a6a571, 2026-12-11). Merged: #1004 (F3), #1013 (F4-F12, merge commit 7cfd5397, 2026-12-07);
  F1/F2 merged by the fix thread (#1007).
- Running jobs: none.
- Scratch: `/tmp/audit-X147` (harness specs and cell outputs; delete when the row closes).
- Findings: X147-F1 (blocker) and F2 (major) with the coordinator's fix thread "Fix treatment
  covariates lost on dedup"; F3 (major, NaN cluster id) owned here; minors F4-F12 for one batch
  PR after the majors. Findings review 1 clean after remediation (`findings-review-1.md`).
- Open decisions: none.
- Next step: read the fuzzer and cross-check output for this surface when X145's
  follow-up lands.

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
- 2026-12-07: main merged into #1013 twice (after #1007, then after bound-refusal changes);
  #1013 merged (7cfd5397). F13 filed from the #1007 review leftovers.
- 2026-12-11: F13 now gates 0.2.11. Most of it was already merged in #1069 (2026-12-07: modifiers,
  EP-rule modifiers, benchmark, simulated_confounding, C-TMLE names). Left over: strata declared by a
  dropped copy escaped the stratum benchmark refusal and the measurement-error strata hold, and
  categorical copies read as unknown in benchmark and simulated_confounding. Fixed in #1147
  (`CausalData.strata_covariates`), Opus implementation review: no blocker, major and minors
  fixed. Error paths only; no study.
- 2026-12-11: #1147 merged (89a6a571) after green CI. F13 closed.
