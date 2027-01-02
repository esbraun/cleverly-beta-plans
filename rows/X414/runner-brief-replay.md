# X414 paired replay

Place: Google

Run only after X413 merges and the candidate exists. Compare that merge plus any intervening changes immediately before X414 with the integrated candidate. Record both SHAs. Use identical reviewed copies of tests/studies/cautions_replay.py and caution_counts.py and the same capability list on both sides. Check that replay still has the BASE snapshot, controls, planted_snapshots and main interfaces. Stop on drift until reconciled. Use the locked Python 3.13 environment, each tree's own src and root on PYTHONPATH, one numerical thread, MPLBACKEND=Agg and PYTHONHASHSEED=7. Verify the printed import and revision. Run no study.

For each i from 0 through 15 run the following in each tree with TREE set to before or after and fresh output per pair. Resume only identical revisions. Use at most three processes.

    python replay.py TREE-i.jsonl --shard i --shards 16 --random 400

Substitute names and integers throughout. Use the replay-only prefix [71304987,i] and then named_seed(71304987,"replay",law,i) as in cautions_replay.py:274. Confirm the capability fixtures use no registered draws. Stop on a collision. Compare in the candidate with

    python replay.py after-i.jsonl --against before-i.jsonl --shard i --shards 16 --random 400

Return revision and resource logs, paired files, controls and differences. Check every shard for exact membership, no duplicates and no unexamined matched exceptions. Check every 20 minutes. Require exact warnings, exports, plot text, annotations, assessments and refusals except for the named sensitivity changes in plan §2. Check each changed path against its target and rule before accepting it. Never waive a digest wholesale. Equality after losing an entire route fails. Confirm separately the sensitivity grid, licence and rung, documentation examples, nested private numerical fields and negative controls in plan section 4. A mismatch stops deletion.

BASE has 253 kinds. Three full sample snapshots took 6.43, 2.92 and 2.31 CPU seconds. At their mean, 2 × 653 snapshots take 1.41 CPU-hours before startup and slower capability fits. Reforecast from the first shard. This estimates workload, never a stopping rule.

Mandatory additional pair, once per tree, serial. Use the same grid.py. Run in order with the first output available to the second.

    python grid.py before > before.jsonl
    python grid.py after before.jsonl > after.jsonl

Require 144 missing-outcome and 144 complete fits, four targets each. With the interval and caution condition forced open, 247 tilt and 53 plain readings qualify. Before, 0 and 53 are licensed. After, 229 and 48. Remove only the caution condition and recover 18 and 5. Check all keys, rungs, numbers, cautions and warning classes. The after run patches _clear_interval in validation._interpretation. Look it up there at call time. A lost route, mismatched key, changed count or ineffective control fails. Report drift after X413 before proceeding. Also exercise the marginal bounds cases in §4. The grid is outside the 653 snapshots.

Only the longitudinal floor cut waits for X418. Replay it against its immediate parent after X418 confirms the threshold. Allow only the panel few_clusters changes predicted by that line and the corresponding bootstrap wording and flags. Check each affected target, including inherited cautions. Require identical estimates, intervals, withholding, reference distributions, other cautions and bootstrap limits. Earlier cuts have no panel allowance.
