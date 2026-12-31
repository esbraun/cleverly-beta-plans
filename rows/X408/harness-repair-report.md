# X408 harness repair

**Development checks passed. Final review is pending.** This edit follows plans commit `56c3cd30032ce2c5a554e5efcf418dd615220d16` on the same branch. The build remains at `041d48960a974c4531986168558d133f4d01c550` and the table base at `3992d44c4d10f80d4c2c4c945da856478d4489aa`. Neither library tree changed. “Harness commit pending” remains in the plan. I drew no reserved sample, never started final mode and made no commit or push.

## B1 ruling

Section 4 B1 item 3 and `evidence/harness/comparator.py` now apply one rule on every scale. **If the point or plug-in SE moved, each displayed public or diagnostic interval limit and p-value may differ by at most 1e-9 in absolute value. Otherwise each must match exactly.** There is no rounding term.

The ruling withdraws point 2 of the earlier review. The proposed bound assumed an identity interval. About a third of the earlier rehearsal results used `range_logit`, `skew_t` or `mover`. Adding a rounding term to that bound would still leave harmless p-value changes on those scales subject to exact equality.

The ruling reports that across 1,920 results from 96 development fits, moving the point by one floating-point step changed a limit by at most 4.4e-16 and a p-value by at most 2.2e-16. B1’s existing 1e-9 limit leaves over a million times that margin while still catching changes in reported inference. For example, a hazard point shift near 1e-10 can move a logit limit by 1e-8. That pair must fail.

The absolute point and SE limits remain 1e-9. For iterated means each gap must also be at most 1e-12 times the first SE, with exact equality at zero. Each display must reproduce its own point and SE. Variance and curve bytes, degrees of freedom, status, support, keys, marks and display metadata still require exact agreement. The worker’s handling of infinite Satterthwaite degrees of freedom, undefined diagnostic limits and zero-SE p-values is unchanged.

## Controls

All three scripts in `evidence/harness/` passed. Outputs and the updated rounding check are in `evidence/harness-repair/`.

- `break_comparator.py` accepted the library’s recomputed public and diagnostic displays after a one-step point change on all four scales. Each finite limit and p-value passed at a gap of 0.9e-9. Each failed with a 1.1e-9 perturbation after the step or a single floating-point change with fixed inputs.
- With a starting p-value of zero, both point-only and SE-only moves passed immediately below and exactly at 1e-9. The next representable value above failed. All 121 negative comparator controls rejected their mutations.
- The four cases from the reading still failed as required. They changed a hazard p-value from 0 to 0.75, replaced two undefined diagnostic limits with numbers, changed a non-full iterated-mean p-value and replaced the undefined zero-SE p-value with a number. The constructed 100-row difference with infinite effective degrees of freedom passed serialization, validation and comparison.
- `break_closed.py` passed 3,360 support comparisons, the empty-path checks and the one-draw-per-attempt check. It rejected all three mutations. `break_worker.py` caught the in-place change of 1e-13 and returned 0.0 for the historical log1p probe at seed 770401, index 26.
- `rounding-check.py` repeated 20,000 one-step changes of the point, SE or both with seed 1. Rejected limit cases fell from 8,665 to zero. No p-value case failed. The script now fails if either count is nonzero.

## Short development schedule

I ran the short schedule directly by shard, without the supervisor. I ran the three `closed.py` shards, twelve `worker.py` runs and four `comparator.py` runs sequentially in development mode to keep the process count within two, including Git revision checks. I checked each library import, all 19 exits and the summary counts. Python 3.13 used one numerical thread, Haswell, hash seed 88001 and disabled bytecode. Peak worker memory was 281,075,712 bytes.

Part A used 408993 and accepted four paths in each of 24 cells. All 576 primary comparisons passed on 96 paths. Part B used 408999 and 409000 with the short development index lists. All 44 triples passed. Every absolute and scaled gap was zero.

| Method | Full | Non-full | Paid | Estimate pairs | Function pairs | Changed | Retained |
|---|---:|---:|---:|---:|---:|---:|---:|
| Iterated mean | 16 | 10 | 0 | 1,971 | 1,677 | 88 | 335 |
| Hazard | 11 | 7 | 6 | 1,485 | 1,188 | 25 | 280 |

## Earlier full-size evidence

The earlier development rehearsal recorded 563,881 attempts, 515,881 survivors passed over, zero empty sets and 48,000 accepted paths. All 288,000 primary comparisons and 460 triples passed. Every gap was zero, so the ruling leaves those comparisons unchanged. I did not repeat that rehearsal.

| Method | Full | Non-full | Paid | Estimate pairs | Function pairs | Changed | Retained |
|---|---:|---:|---:|---:|---:|---:|---:|
| Iterated mean | 286 | 114 | 0 | 24,912 | 24,756 | 1,593 | 4,769 |
| Hazard | 40 | 20 | 12 | 3,978 | 3,759 | 148 | 837 |

## Verification limits

`tools/plans_check.py` reported zero errors and five warnings about unavailable archive commits. All three edited Python files passed the Ruff format check. Both edited control scripts passed Ruff lint. The lean library checkout lacks `tests/canonical/adaptive_iptw/property-replicates.parquet`, so I could not verify that study’s replicate evidence. No absent file blocked the requested controls or short schedule. I left `test_method_evidence.py` to CI and did not run the wider library suite.

