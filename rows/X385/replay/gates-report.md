# X385 sampled gates

## Fixed-size question resolved

The [withheld-draw ruling](../evidence-review/withheld-draws/README.md) replaces the earlier full-count check after deliberate omissions. See the [current report](withheld-report.md) and [runner brief](runner-brief.md). The implementation and tests below describe the prior build.

## Implementation and departures

No replay result was accessed or inferred. Neither library worktree changed. No full gate fit, commit, push or network operation ran. The isolated fits stayed well below half a CPU-hour.

I made no change to the rule, thresholds, seeds, laws, gates or floors. The following implementation choices matter for review.

- `worst.py` is unchanged. I used its block, window, ratio and displacement-column helpers directly. Its combined reader includes the old verdict, loses the least-ratio convergence signal and leaves the summary counts unchanged for S2/S3. BASE reads those counts. The reducer updates them, evaluates red readings independently and leaves cycles open. Maximum SD uses zero weight on the mean. Empirical and reported efficiency use SD and mean SE respectively. Each ladder uses its own rungs and their separate counts.
- Omission uses the study clauses with zero additional lost draws. Refusal shares use all attempts. Other clauses use reported rows while retaining original IDs through the study's renumbering. Bootstrap endpoints use the sets selected for the point statistic. The largest ratio remains a 45-start search and displacement an outer bound.
- All 20 paired gates also read non-inferiority legs. Step 1 records the paired bias checks and sends the full comparison to step 2. Exact omissions remove both sides. Misses affect cleverly coverage only, since the reference fit has no rule change.
- The 145 private gates use the study summaries, paired removals, RMS ratios where declared and additional withheld counts. For width and withheld fractions I maximize the kept ratio of sums by sorting numerator minus current ratio times denominator. The learned-regimen study stream uses the published performance seed for coverage and SE calibration. Its interval count comes from the same-ID primary property attempts because BASE strips `shown` from the primary file. Property gates use the study's own summary seed.
- `reduce` seals the assessment, queue, shard metadata and reduction version. `extend` accepts no selectors. It observes the frozen probes with their status effects suppressed, fits each remaining key once, and uses only flags to reread committed rows. It reuses the screen prefix, shares work across gates and checkpoints each draw in SQLite. Price is remaining keys times the larger of 1.1 seconds and sampled mean on-side CPU time. The original ledger, reservations and 160 CPU-hour cap apply.

## Files changed

Under `plans/rows/X385/replay/` I changed `replay.py`, `reduce_gates.py`, `checks.py` and `runner-brief.md`. I added `sampled.py`, `other_readers.py`, `extend.py`, `run-readers.json`, `test_sampled.py`, `test_checkpoint.py` and this `gates-report.md`.

Under `plans/rows/X385/` I updated `build-report.md`, `plan.md`, `replay-gates.md`, `draws-check.md`, `floor-count.md` and `row.md`. I marked the older sampled proposal in `independent-plan-review-rev5.md` as superseded.

## Verification and mutations

`replay/test_sampled.py` passed **33 cases** on BASE. Every mutation below failed its test in memory and the restored case passed. Names omit the `test_` prefix.

| Test | Mutation detected |
| --- | --- |
| binary, rejection | Removed the reversed sort, then read coverage in place of rejection |
| bias, sd | Used one bias direction, then only the minimum SD window |
| ratio, both forms | Repeated the low set for mean SE or the high set for RMS |
| cycle | Accepted an unstable least-ratio set |
| displacement, linked_exact | Used minimum SD, then left gaps in the paired survivor IDs |
| ladder, both forms | Used one direction for all sizes for SE or spread |
| width | Replaced ratio ordering with numerator ordering |
| closed, open | Disabled closure, then retained hits in the miss reading |
| red_summary, red | Reinstated the red early return, then removed red classification |
| paired, real_pair | Kept flagged pairs, then erased subject coverage before BASE comparison |
| regimen | Suppressed additional withheld attempts |
| primary_regimen | Removed ID agreement, replaced the performance seed, or skipped misses |
| thin, replicate_width | Skipped paired removals in each projection reader |
| events | Skipped the extra withheld indicators |
| cap | Disabled the midstream reserve check or retried a saved key |
| fail | Continued past a failed exact reading |
| original_ids | Matched flags to renumbered survivors |
| queue | Dropped the screened flags |
| order | Sorted by name or admitted an unaffordable stream |
| separate_clauses | Replaced the registered performance seed |
| budget | Failed to credit the current reservation when computing headroom |
| sealed_reduction | Left the queue digest out of the seal |
| pipeline | Set the first reduction's loss to zero |
| parts | Ignored missing manifest parts or read only the first part |

The subset tests enumerate small binary samples, bias ends, SD, both ratios, width, the displacement bound and both slope directions. The supplied `worst_test.py` reproduced the 400-case record. No bias, SD, upper-ratio or fixed lower-ratio result was beaten. The ordinary lower search stabilized in 320 cases and had six shortfalls without the fixed-point requirement. `worst_big.py` reproduced 20 of 20 stable minima and zero best single-swap gain for the maxima.

`checks.py` and `test_band.py` passed, including wrong members, changed controls and a split band verdict. Two isolated probe fits matched BASE rows, including the documented band draw 1082. Synthetic frames exercised the 775 ordinary and paired declarations and 145 private declarations. A fit-free enumeration checked consecutive remaining indices on 186 eligible streams. Committed `longitudinal_sdr` rows exercised performance, calibration and ladder readers.

`git diff --check` passed. `tools/plans_check.py` reported zero errors and five warnings for unavailable commits in `archive/INDEX.md`.

## Restart

The former compatibility check and transfer instructions are withdrawn. Start from empty output with the reviewed driver. Shards from the earlier build are invalid.

## Limits

The lean BASE checkout lacks `tests/canonical/*/replicates.parquet` and `property-replicates.parquet` for most relevant studies. That prevented committed paired checks in `npcausal_incremental` and `npcausal_stratified_incremental`, private checks in `learned_regimen_fold_covariance` and `working_model_few_events`, and complete band and thin-node reductions in `default_bands` and `thin_node_supplement`. The five and two `property-replicates.part-*.parquet` files in `projection_thin_cells` and `replicate_thin_projections` were absent. Split-file tests used temporary Parquet fixtures.

Linux must verify exclusive nonblocking locks, SQLite contention and durability, CPU-limit enforcement, retained crash reservations and restart on the shared volume. No live replay verdict, full-gate verification or merge clearance is claimed.
