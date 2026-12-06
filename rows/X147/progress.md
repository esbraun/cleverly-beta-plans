# X147 progress

## Current state

- State: audit in progress (C2 to C5 and C7 probes; scale cells wait for X145's harness).
- Pinned cleverly-tmle commit: `7fec4e78` (main, 2026-12-05).
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev]" catboost polars pyarrow` in the
  cleverly-tmle clone (pandas 3.1.2, numpy 2.5.5, scikit-learn 1.9.1, polars 2.2.0, pyarrow
  26.0.1, narwhals 2.30.0).
- Branches: plans `claude/x147-audit`.
- Open PRs: none yet.
- Running jobs: none.
- Findings filed: X147-F1 (blocker) and F2 (major), both with the coordinator's fix thread
  "Fix treatment covariates lost on dedup"; F3 (major, NaN cluster id); minors F4-F11.
- Open decisions: none.
- Next step: read p21 (quickstart default library) and p22 (mediation, trial, EP, long panel
  planned_fits), close the pending rows of coverage.md, then the findings review subagent.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: probes p01-p11 run on `7fec4e78`; F1 (treatment_adjustment duplicate empties the
  treatment model, biased `supported` estimate) and F2 (C-TMLE default crash on RR, OR, EY)
  filed. Minor candidates noted in probe output, to be filed with coverage.md.
- 2026-12-06: probes p12-p20 (planned_fits on longitudinal and survival, path agreement,
  global state, protocol, utils, clusters); promises.md, coverage.md and findings F3-F11 filed.
