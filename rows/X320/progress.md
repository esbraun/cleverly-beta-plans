# X320 progress

## Current state

- State: ready for CI. Two reviews done, the second with no blocker or major. [Plan](plan.md) rev 4.
- Branches: cleverly-tmle `claude/project-thread-eoi4iy`, commits `161305e2`, `5ae2afee` and `533496d7`.
- Open PRs: none. [Draft body](pr-body.md). It waits its turn in the merge order (after #1282).
- Running jobs: none. No study runs.
- Open decisions: none.
- Next step: the batch PR takes this branch in (coordinator, 2026-12-23). Open an own PR only if it leaves X320 out. Then close the row.
- Departures from the plan:
  - Section 3.5 says blip features are empty for intercept blips. Each node's features always hold the intercept, so the code
    tests that no feature has a factor.
  - T1 reads the repeated LJ1 fit from its configuration, because 20 refits of three splits take 50 seconds.
  - Section 3.3 reads declared censoring from the mechanism record. That counts a declaration the fit only tilts, so the code
    reads the factors the fit divides by.
  - The `procedure` axis holds more settings than section 3 lists: see the remediation in [impl-review.md](impl-review.md).
- X264 (`audit/x264`) edits the same file. Do not edit `_band_rows` or the band registry test. Related row: [X322](../X322/scope.md).

## Log

- 2026-12-23: row opened.
- 2026-12-23: confirmed with `probes/`; plan rev 1.
- 2026-12-23: three plan reviews, answered in revs 2, 3 and 4. The third found no blocker or major.
- 2026-12-23: implemented at `161305e2`.
- 2026-12-23: first implementation review, 0 blocker and 3 major, answered at `5ae2afee`.
- 2026-12-23: second implementation review, 2 minor, fixed at `533496d7`.
- 2026-12-23: trial merge with `main`, #1281 and `audit/x264`: #1281 is clean. X264 conflicts in `refutation.md` (keep both texts) and
  in `test_check_summaries.py`, and twice in `_interpretation.py`: keep both helper functions, and in `resolve` keep X264's `scopes` with the key
  `(_design_mismatches(candidate, fit), len(candidate.mismatches(fit)))`. The tests of both rows pass on that
  merge at X264's `75fbf84b`. Its later head `a909f8bf` adds the words that `test_check_summaries.py` missed there.
