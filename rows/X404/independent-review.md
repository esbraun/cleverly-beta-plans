# X404: independent review of the build

**Verdict: merge.** cleverly-tmle `codex/x404` at 7a7d062f, on main 3fc04a60. Merged as PR 1416 (8c0a110b), which replaced PR 1410 after a conflict in the release notes with a newer main.
Blockers 0, majors 0, minors 0. No hold, no study.

## The join with X396

Right. In `_difference_of_means` the adaptive pair is tried first, then the bounds, then the spacing. Only the point-treatment weighting
estimator (estimators/iptw.py:2114) attaches an adaptive record, and only the longitudinal result calls `linear_functional` with a spacing. So no
restricted mean reaches the adaptive branch, whose own test of the slopes knows only spacing 1. In `__post_init__`, X404's condition on the bounds stands
after the adaptive block and does not change it. At a moved end point the repair of `interval_reference` (PR 1401) still drops every record whose variance it has added.

## Checked

| check | result |
| --- | --- |
| units.py, boundary.py, cutoff.py and replay.py of my plan reviews, on the finished code | 120 comparisons, 300 pairs, 141 cutoff cases and both replays agree |
| probes/factor.py and probes/reference.py | pass; the shared-row variance enters once at d = 1 and d = 7 |
| [unchanged.py](review/unchanged.py): 216 estimates at spacing 1, and callbacks, against main | all numbers, rules, labels and reasons byte-identical. One difference, below |
| [mutations.sh](review/mutations.sh): seven planted faults | each fails at least one new test: d squared omitted in the correlation, in the hidden variance or in the test's grid; a stale kept variance; no kept variance; lost sign; multiplying before subtracting |
| three modules of tests (restricted means, interval_reference, policy ratios) | 210 pass |
| ruff on the changed files, docs impact with its four waivers | pass |
| thresholds, allow-lists, existing tests | none changed |

The one difference: two plans that agree at the first visit have equal risks, and their RMST difference now lists them in `components` in the order of the difference.
Before, it listed them the other way round. The interval is the same.

## Departures from the plan

All three are those of the second review. The builder also passes the sign of the weight, which settles the order of two nearly equal risks. That is better than my patch,
which tried both orders.

Not run here: the full suite and the docs build. Both passed in CI with `full-ci`, which was due because study summaries call `interval_reference`.
