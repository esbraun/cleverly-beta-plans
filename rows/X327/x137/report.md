# X137 equivalence run

base `eccc61e2`, candidate `95610a2b` (replaces the brief's `05080b46`, on the row thread's word).

## Result

62 phases compared: **58 agree, 4 differ**, 31 bitwise identical. `hazard-multinode--primary` is
bitwise, as expected. Largest gap among agreeing phases: 1.5e-10 relative. 3 more phases fail on
both commits.

## Disagreements

In all four only the interval columns exceed the tolerance. Estimates differ by at most 2.8e-14 and
standard errors by at most 1.9e-15 (absolute). `covered` is identical. No rerun was made.

| phase | column: max relative gap | max absolute gap | rows |
| --- | --- | --- | --- |
| snmm-near-floor primary | ci_lower 5.9e-6, ci_upper 3.7e-6 | 2.5e-6 | 160 |
| snmm-near-floor property | width 4.3e-5 | 7.5e-5 | 1060 |
| structural-nested-mean primary | ci_lower 3.5e-6, ci_upper 2.6e-6 | 1.3e-6 | 610 |
| structural-nested-mean-repeated primary | ci_lower 8.4e-6, ci_upper 6.2e-6 | 3.4e-6 | 290 |

In the three primary phases, the multiplier (ci_upper - ci_lower) / (2 std_error) differs by more
than 1e-9 on one estimand only (39, 20 and 20 rows; `blip[A2:1:intercept]` or
`blip[A2:1.0:intercept]`), by up to 4.8e-5 relative. The cause was not investigated. Rows of the four
phases from both commits are committed in `base/` and `cand/`.

## Fail on both commits, same last line

- `few-cluster-arm-means` property: GLM `DataError` (separation) at replicate 2.
- `few-cluster-floor-tmle` property: GLM `DataError` (separation) at replicate 0.
- `structural-nested-mean` property: `MethodConfigurationError` (one split of 2 folds).

These three phases are not covered by the comparison.

## Count

466 phases, 463 counted. The counters selected 62. The plan has 65: those, the
`hazard-multinode` primary control, and `structural-nested-mean` and `few-cluster-floor-tmle`
property, added by hand (they fail before the counters are written). Not counted:
`few-cluster-point-estimands` property (no generator, not applicable) and those two phases.

Three phases carry a `note` (`long-horizon-ltmle`, `-categorical-ltmle`, `-sdr` property): the later
summary step raised `CapabilityError` after the capped loop.

No timeouts.

## Departures from the brief

- `eq.py` at `f84bc81b` replaced the first version, which could not run generators without a
  replicate argument. Failed phases were counted again with it.
- The candidate worktree moved from `05080b46` to `95610a2b` during the first count pass, so the
  counts mix the two.
- `drtmle-foldwise` and `multi-arm-drtmle-foldwise` property need at least 2 replicates; both were
  counted with 2 (0 GLM and 0 hazard calls).
- PyTorch 2.15.0 (CPU wheel) was added to the venv for `deep-ltmle-stack`.

## Machine and wall time (UTC, 2026-12-24/25)

Cloud container, 4 cores, 15 GB, Python 3.13.14. At most four processes. Count 23:35 to 01:49, base
01:50 to 02:48, candidate 02:48 to 04:02. The worker process restarted several times; the runs
continued.

## After PR 1317 merged

PR 1317 added `clustered-arm-reference` and reran the clustered studies. Three more phases ran, ten
replicates each, on main at `9d282be4` and on the same tree with X137 merged in. All three agree:
`clustered-arm-reference` primary is bitwise and property within 1e-13 relative, and
`few-cluster-floor-stacked` property is bitwise.
