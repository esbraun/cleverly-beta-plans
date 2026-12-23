# X320 progress

## Current state

- State: implemented, implementation review running. [Plan](plan.md) rev 4.
- Branches: cleverly-tmle `claude/project-thread-eoi4iy`, first commit `161305e2`.
- Open PRs: none. [Draft body](pr-body.md). It waits its turn in the merge order (after #1282).
- Running jobs: none. No study runs.
- Open decisions: none.
- Next step: answer the review, trial-merge with `audit/x264` and #1281, open the PR.
- Departures from the plan:
  - Section 3.5 says blip features are empty for intercept blips. Each node's features always hold the intercept, so the code
    tests that no feature has a factor.
  - T1 reads the repeated LJ1 fit from its configuration, because 20 refits of three splits take 50 seconds.
- X264 (`audit/x264`) edits the same file. Do not edit `_band_rows` or the band registry test. Related row: [X322](../X322/scope.md).

## Log

- 2026-12-23: row opened.
- 2026-12-23: confirmed with `probes/`; plan rev 1.
- 2026-12-23: three plan reviews, answered in revs 2, 3 and 4. The third found no blocker or major.
- 2026-12-23: implemented at `161305e2`.
