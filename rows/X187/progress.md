# X187 progress

## Current state

- **State:** part A (label invariance, the wrong reference arm) is on cleverly-tmle main at `0ebd1067c`
  (#1272). Part B's [plan](plan.md) rev 5 is implemented, code and tests.
- **Branches:** cleverly-tmle `claude/project-thread-4z6buu`, with main merged at `8777b639`.
- **Open PRs:** cleverly-tmle #1279, watched by the owner thread.
- **Running jobs:** none.
- **Open decisions:** none.
- **Next step:** #1279 merges inside a batch PR with #1273, #1277, #1280, #1281 and #1282, built by the thread
  "Merge six waiting audit fixes together". The final commits, CI fixes included, are on
  `claude/project-thread-4z6buu-batch` at `351d4155`. With #1277, `_centring_factor` must count only the
  clusters with positive weight. Close the row once the batch has merged.

### Deviation from the plan

The plan left fold-evaluated fits (`cv_evaluation=True`) unchanged, and review b4 said the equal-mass refusal
covers them. It does not. Equal weight totals do not give equal row shares, and learned-rule fits are exempt
from the refusal. `cross_validated_variance` read row shares while `fold_evaluated_covariance` only de-meaned,
so the covariance diagonal differed from the stored variance at unequal rows (0.04387 against 0.03976 on a
witness). Now each fold-evaluated estimate reads its own mass inside each fold and stores its per-cluster terms
(`fold_cluster_terms`), which `covariance()` and contrasts share. The first version used one equal mass per
cluster, which [implementation review b1](implementation-review-b1.md) found wrong for `targeting_scheme="fold"`.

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
