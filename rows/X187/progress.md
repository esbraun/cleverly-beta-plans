# X187 progress

## Current state

- **State:** part A (label invariance, the wrong reference arm) is on cleverly-tmle main at `0ebd1067c`
  (#1272). Part B needs its plan.
- **Branches:** none with unmerged work.
- **Open PRs:** none.
- **Running jobs:** none.
- **Open decisions:** none.
- **Next step:** write part B's plan, replacing `plan.md`, from the facts below.

### Part B: what is known

`_conditional_centring` (`src/cleverly/estimators/tmle.py`) gives every ATT of a clustered point fit the
weights of all rows outside the reference arm, and every ATC those of the reference arm.

- **More than two arms.** `att[b vs a]` is E[Y^b - Y^a | A = b] (`targets/builtin.py:1067` at `bd9cb302`),
  so its curve is centred on arm b alone. Review 1 measured .027723 against .027568 for one contrast and
  .022254 against .022570 for the other.
- **Strata.** `att[s=1]` gets the treated rows of every stratum. SE .027143 against .027322 with the
  stratum's own mass.
- **To settle first.** Whether every stratum estimate has the same gap, the ATE and arm means included:
  they read the whole fit's row or weight mass, and their curves are centred on the stratum. Compare
  with `docs/technical-reference/inference.md`, "Clusters" (the row's centring coefficient c_i).
- **Why it is separate.** It changes a stated convention and may move measured cells of the few-cluster
  studies (kinds `stratum_*` and the three-arm ones). The plan lists each study it moves and applies
  [when a study reruns](../../guide/studies.md#when-a-study-reruns).
- **No longitudinal code** reads this mass, so X54 does not wait for part B.
- X238 (cleverly-tmle #1269) edits the `ClusterReference` call beside this code.
