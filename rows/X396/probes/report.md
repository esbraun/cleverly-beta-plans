# X396 and X384 — ready for review

The joint [plan](../plan.md) is complete at 335 lines, with [reproducible probes](.). Both findings reproduce on the pinned main commit. **S2 is appropriate for both rows.**

## The rule

For AdaptiveIPTW, calculate hidden variance from each policy’s fitted residual contributions, using final mechanisms and reduced regressions for `targeted`, initial ones for `one_step`, and initial predictions for ordering. Apply X334’s skew-widened t and existing decision-count safeguards. Across repeated splits, take the median of each split’s complete variance plus squared displacement from the median estimate.

## What changes for users

Point estimates stay unchanged. Intervals and inverted tests account for uncertainty that currently disappears.

Keep today’s `experimental` labels. Under X413, the relevant cautions are `thin_data/few_rows` and `thin_data/few_events`, depending on the observed counts. The repair remains worthwhile because a warning cannot supply missing variance.

All 180 ordinary diagnostic fits changed interval width. Standard errors changed in 22 of 30 point-TMLE fits, no longitudinal fits, and no AdaptiveIPTW fits in that ordinary sample.

## Evidence

Truth included in the displayed 95% interval, out of 100 paired seeded fits per case.

| Case | Main | Proposed | Oracle floor |
|---|---:|---:|---:|
| Targeted, one split | 83 | 98 | 98 |
| One-step, one split | 85 | 99 | 99 |
| Targeted, five splits | 84 | 98 | 98 |
| One-step, five splits | 85 | 99 | 99 |
| Targeted, risk .3 | 95 | 98 | 98 |
| One-step, risk .3 | 93 | 96 | 96 |
| TMLE, one decision | 75 | 100 | 100 |
| LTMLE, two decisions | 68 | 100 | 100 |

These are diagnostic results, not validated coverage claims. The skew correction matters at higher risks.

## Hardest inputs

- **Stochastic policies.** Using initial values for a targeted fit changes the added variance from 0.00002629 to 0.00002281. Independent curve reconstruction agreed within \(3.56\times10^{-15}\).
- **Zero weights.** Removing all treated followers in the deciding subgroup produces an addition of 0.00050778, unchanged when weights are multiplied by 100.
- **Near cancellation across decisions.** One longitudinal interval widened 263-fold and recovered the truth. The median width multiplier across that law was 6.14. This cost deserves particular scrutiny.

## Studies and budget

The scripted audit examined 252 registered studies and matched changed intervals to 16 committed cells across four studies.

| Study | Recommendation |
|---|---|
| `adaptive-iptw` | Recorded before |
| `adaptive-iptw-repeats` | Recorded before |
| `adaptive-iptw-pairing` | Preserve the curve-only comparator |
| `longitudinal-repeated-crossfit` | Recorded before |

**Registered reruns recommended now: 0 CPU-hours.** The proposed independent screen costs approximately 0.94 CPU-hours per block, with 2 CPU-hours reserved. Eight shards fit comfortably within the requested limits.

The pairing study needs particular attention. Its comparison against `drtmle` must continue to measure curve agreement, while coverage reads the repaired interval.

## Open questions

- **Which lands first?** X352, following its review. X396 and X384 then extend its common variance calculation.
- **One aggregation rule or several?** One rule. Apply the several-decision safeguard within each split.
- **Restore `supported`?** No. Retain current labels through the transition to X413. No study solely to restore a label.

## What I could not check

The support scan completed 218 of 222 cases. Two G65 fits failed convergence, G68 lacked PyTorch, and T16 lacked a declared dose range.

Missing replicate tables prevented an exact all-draw recount of study movement. The unmerged X352 implementation and outstanding review decisions remain dependencies. The full proposed screen has not run.

`plans_check.py` reported **zero errors** and five archive-history warnings. The library worktree remains unchanged. No commit or push was made.
