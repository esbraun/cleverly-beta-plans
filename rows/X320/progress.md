# X320 progress

## Current state

- State: plan phase closed. [Plan](plan.md) rev 4 is reviewed clean ([1](plan-review.md), [2](plan-review-2.md),
  [3](plan-review-3.md)). No library code is written.
- Branches: none in cleverly-tmle yet.
- Open PRs: none in cleverly-tmle.
- Running jobs: none. No study runs.
- Open decisions: none.
- Next step: implement from plan section 8. Start with the failing T1 fits. [probes/edge.py](probes/edge.py) and
  [probes/probe.py](probes/probe.py) take a case name and hold working set-ups for most of them; the settings of the others are in
  the first two reviews.
- Know before starting:
  - Two builders make a longitudinal configuration, `_longitudinal_axes` and `structural_configuration`.
  - The second review built the whole change as a scratch prototype. Of about 1,300 existing tests 38 failed, all in the four files
    that T3 and T6 name. Another failure points to a mistake.
  - X264 (`audit/x264`) edits the same file, and X276 (PR #1281) edits `path_method` in it. Do not edit `_band_rows` or
    the band registry test. Try a throwaway merge with `audit/x264` before the PR.
  - Related row: [X322](../X322/scope.md), weights on point and band rows.

## Log

- 2026-12-23: row opened.
- 2026-12-23: confirmed with `probes/`; plan rev 1.
- 2026-12-23: three plan reviews, answered in revs 2, 3 and 4. The third found no blocker or major.
