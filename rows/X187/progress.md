# X187 progress

## Current state

- **State:** part A (label invariance, the wrong reference arm) is on cleverly-tmle main at `0ebd1067c`
  (#1272). Part B's [plan](plan.md) rev 5 passed its fourth review with no blocker or major. No part B code
  exists yet.
- **Branches:** none with unmerged work.
- **Open PRs:** none.
- **Running jobs:** none.
- **Open decisions:** none.
- **Next step:** implement part B on a new cleverly-tmle branch from main, in the order of plan section 9,
  then an implementation review.

### What the implementer should know

- **Studies.** Part B reruns nothing. It moves the `stratum_*` cells of `few_cluster_point_estimands` (S-l1),
  whose rerun is already pending under fix 6 and waits for X313. Part B should merge before that rerun, and
  X313's width projection must count the 1% to 4% wider whole-cluster strata intervals.
- **X54 S-l2 and S-l3** read the same numbers before and after, so their runs do not wait.
- **Open cleverly-tmle PRs on the same files:** X238 (#1269) adds an argument beside the `ClusterReference`
  call and a method to that class. #1277 edits `longitudinal/structural.py`. Merge main before the PR.
- **Most missed so far:** readers that recompute a clustered variance after the stamp. Reviews 1 to 3 each found
  some. Write test 14 (the scan) first and let it list them.
- **Probes** are in [probes/part-b](probes/part-b). Run them with cleverly-tmle's venv.
