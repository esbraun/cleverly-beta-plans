# X414 paired replay

Place: Google

Run only after X413 merges and the candidate exists. Compare that merge plus any intervening changes immediately before X414 with the integrated candidate. Record both SHAs. Use identical reviewed copies of tests/studies/cautions_replay.py and caution_counts.py and the same capability list on both sides. Check that replay still has the BASE snapshot, controls, planted_snapshots and main interfaces. Stop on drift until reconciled. Use the locked Python 3.13 environment, each tree's own src and root on PYTHONPATH, one numerical thread, MPLBACKEND=Agg and PYTHONHASHSEED=7. Verify the printed import and revision. Run no study.

For each i from 0 through 15 run the following in each tree with TREE set to before or after and fresh output per pair. Resume only identical revisions. Use at most three processes.

    python replay.py TREE-i.jsonl --shard i --shards 16 --random 400

Substitute names and integers throughout. Use the replay-only prefix [71304987,i] and then named_seed(71304987,"replay",law,i) as in cautions_replay.py:274. Confirm the capability fixtures use no registered draws. Stop on a collision. Compare in the candidate with

    python replay.py after-i.jsonl --against before-i.jsonl --shard i --shards 16 --random 400

Return revision and resource logs, paired files, controls and differences. Check every shard for exact membership, no duplicates and no unexamined matched exceptions. Check every 20 minutes. Require zero differences, including warnings, refusals, assessments, exports, plot text and annotations. Equality after losing an entire route fails. Confirm separately the sensitivity grid, licence and rung, documentation examples, nested private numerical fields and negative controls in plan section 4. A mismatch stops deletion.

BASE has 253 kinds. Three full sample snapshots took 6.43, 2.92 and 2.31 CPU seconds. At their mean, 2 × 653 snapshots take 1.41 CPU-hours before startup and slower capability fits. Reforecast from the first shard. This estimates workload, never a stopping rule.
