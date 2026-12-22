# X316: Calibrate the arm risks that no study scored

Since X221 Part A (cleverly-tmle #1264), an estimate on a curve fit reads `supported` only when a gated
cell of its row's study scored that target. Many everyday arm risks now read `experimental`, though the
study's own fits already compute them. This row measures them, so that a label returns to `supported`
where the evidence passes.

## What is unmeasured

These are the risks (levels) of each study's own plans that no declaration covers, read from the
declarations at `2d05ab21`. The matching differences are often unmeasured too: list them from the same
source when planning.

| row | risks without a gated cell |
| --- | --- |
| `G15`, `G31.weighted`, `G31.weighted_per_horizon`, `G32.survival_per_horizon`, `G55.sample_size.survival` | both arms, visits 1 to 5 |
| `G14.three_arm`, `G31.three_arm` | every arm or plan, visits 1 to 3 |
| `G17.three_arm` | arm 1, visits 1 to 3 |
| `G14.continuous_time` | both arms, visits 1 to 4 |
| `G14.end_of_study` | both arms |
| `G16`, `G31.clustered`, `G31.clustered_per_horizon` | arm 0 at visits 1 to 4, arm 1 at visits 1 to 5 |
| `G24.survival.cross_fitted`, `G24.competing` | every plan (and cause), visits 1 to 2 |
| `G31.competing`, `G32.competing` | both arms, both causes, visits 1 to 4 |
| `G34.competing` | every tilt, both causes, visits 1 to 3 |
| `G63.multinode.cross_fitted` | every plan, visits 1 to 3 |
| `G61.cross_fitted`, `G63.held.cross_fitted` | the reference plan at visits 1 to 5, the other plan at visits 1 to 4 |
| `G51.*` | both arms, visits 1 to 4 |
| `G55.scaled_var.survival` | arm 0 at visits 1 to 5, arm 1 at visits 1 to 4 |
| `G14.competing`, `G30.competing` | both arms, both causes, visit 1 |
| `G45.*`, `G68` | both arms or plans, visits 1 to 2 |
| `G37.bounded`, `G38.continuous` | every plan, visits 1 to 2 |
| `G31.isotonic` | never at visit 2, always at visit 1, the rule at both |
| `G29.g3` | never treat everywhere, always treat for relapse at visit 1 and for death at visits 1 to 3 |
| `G11.nodes4`, `G12.nodes4` | the Wald interval of both plans, visits 1 to 4 |
| `G50.*`, `G65.*` | point estimates of the remaining plans and visits |

## Notes for the plan

- A bias that two arms share cancels in their difference, so a passing difference is no evidence for the
  risks. `G15` and `G17.three_arm` already state a finite-sample shortfall on their difference.
- The two ends of a visit range are enough: the rule counts visits between two scored ones.
- A failing cell leaves its target undeclared, or declared with the shortfall stated. It is never a
  reason to change the threshold.
- A new cell is placed in `tests/unit/test_measured_target_inventory.py`, and its target is declared in
  `_measured_targets` of `src/cleverly/_support_rows.py`.
- The end-of-study rows are not in this table. X221 Part B takes their inventory first.
- First question for the plan: one new study over these fits, or new cells in the studies that own them.

## Acceptance

Every risk in the table is either declared on evidence that passes, declared with its shortfall stated,
or named as left unmeasured with a reason. No other label moves, and no estimate changes.
