# X382 progress

## Current state

- State: built and [approved](independent-review.md); X353 merged in.
- Library base: fcae02df915bfdb07c1e94d8c87d6d709453331f.
- Branches: cleverly-tmle `claude/project-thread-rqstxs` (contains `codex/x382`).
- Open PRs: cleverly-tmle 1386.
- Running jobs: none.
- Open decisions: none. Working models: [X401](../X401/scope.md).
- Next step: full CI on PR 1386, merge, close the row.

## Log

- 2026-12-29: row opened.
- 2026-12-30: reproduced, screened survey columns, traced [18 calls](routes.md) and stopped at the ordinary-sample check.
- 2026-12-30: applied the owner decision to the plan. Checked all 14 exposed draws and both L31 nodes. No lost point or unexpected interval loss. See [evidence](evidence.md).
- 2026-12-30: independent review: 0 blockers, 2 majors, 4 minors.
- 2026-12-30: built, reviewed: 0 blockers, 0 majors, 4 minors.
- 2026-12-30: [`ef26b490` read](fix-reading.md), its one minor fixed in `aa2594d4`.
- 2026-12-31: main with X353 merged in, PR 1386 opened.
- 2026-12-31: [merge read](merge-reading.md): 1 major, 3 minors. Repaired in `ef7968fa`.
- 2026-12-31: second reading done, [X410](../X410/scope.md) opened, hold cleared.
