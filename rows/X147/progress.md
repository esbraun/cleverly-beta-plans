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
- Findings filed: X147-F1 (blocker, sent to the coordinator), X147-F2 (major).
- Open decisions: none.
- Next step: finish probes (planned_fits on longitudinal and survival routes, StudyProtocol,
  utils, path agreement, global state), write promises.md and coverage.md, file the minors.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: probes p01-p11 run on `7fec4e78`; F1 (treatment_adjustment duplicate empties the
  treatment model, biased `supported` estimate) and F2 (C-TMLE default crash on RR, OR, EY)
  filed. Minor candidates noted in probe output, to be filed with coverage.md.
