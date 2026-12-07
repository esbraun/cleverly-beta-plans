# X178 progress

## Current state

- State: fixing. Audit done against cleverly-tmle main 4e57880a: promises.md (28), probes p01-p17, findings X178-F1 to F7 (F1-F3 major, fix table ranks 12-12c; F4-F7 minor), coverage.md complete, findings review 1 and its repeat clean (`findings-review-1.md`), scale evidence `rows/X143/audit-evidence-X178.md`.
- Branches: plans `claude/project-thread-h6som5` (plans #1427); cleverly-tmle `claude/project-thread-h6som5` (fixes, not started).
- Open PRs: plans #1427.
- Running jobs: none.
- Scratch: /tmp/audit-X178 (delete when the row closes).
- Open decisions: none.
- Next step: fix plans in `fixes/F1`, `fixes/F2`, `fixes/F3` (short plan and plan review each, non-mechanical), implement on the cleverly-tmle branch with witnesses, implementation review, one PR for F1-F3 plus the F4-F7 minors (assessment.py is this row's hot file), study moved: none expected (check F3 against score-check tests and any study reading score rows).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed by thread "Audit diagnostics core (X178)"; pinned cleverly-tmle main 4e57880a. Handed from X148: CoverageStudy DirectoryCheckpoint unpickles with no version check (file as an X178 finding).
- 2026-12-07: promises.md, probes p01-p09, findings X178-F1 (cache keys by repr), F2 (DR-TMLE E-value refits by default), F3 (score rows in rescaled units), F4-F6 minors; R0 assessment cell (5.5 s for assess()); R1 cell and findings review started.
- 2026-12-07: R1 cell (assess() 5.9 s; fit 175 s); findings review 1 (all confirmed, coverage gaps, new F7) remediated with probes p10-p17 and the n ladder; repeat review: minors only, fixed. Audit phase done; F1-F3 in the fix table.
