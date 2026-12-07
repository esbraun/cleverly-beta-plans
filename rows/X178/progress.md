# X178 progress

## Current state

- State: audit in progress against cleverly-tmle main 4e57880a. promises.md (28), probes p01-p09, findings X178-F1 to F6 (3 major, 3 minor), coverage.md drafted; R0 cell done (all no-flag checks under 7 s); R1 cell (CatBoost) running; findings review (Opus, fresh subagent) running.
- Branches: plans `claude/project-thread-h6som5` (plans #1427).
- Open PRs: plans #1427.
- Running jobs: R1 harness cell `/tmp/audit-X178/cells/assess-L1.json` (rerunnable: `cd external-review/library-audit-2026-12-06 && $PY -m harness cell /tmp/audit-X178/cells/assess-L1.json --out /tmp/audit-X178/cells/R1`; spec in the probes' `assess_route.py` docstring).
- Scratch: /tmp/audit-X178 (delete when the row closes).
- Open decisions: none.
- Next step: read the findings review, remediate, finish coverage.md (R1), write fix-table entries X178-F1 to F3, then fix plans.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed by thread "Audit diagnostics core (X178)"; pinned cleverly-tmle main 4e57880a. Handed from X148: CoverageStudy DirectoryCheckpoint unpickles with no version check (file as an X178 finding).
- 2026-12-07: promises.md, probes p01-p09, findings X178-F1 (cache keys by repr), F2 (DR-TMLE E-value refits by default), F3 (score rows in rescaled units), F4-F6 minors; R0 assessment cell (5.5 s for assess()); R1 cell and findings review started.
