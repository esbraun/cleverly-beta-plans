# X338 declared run, shard 4 of 8: run record

Run only: no code, threshold, seed or test was changed, and no result was judged.

- Commit: cleverly-tmle `ba043e627006ed15107854b74f3cadec5e528454`, fresh lean worktree on the local branch `x338-run` that tracks `claude/project-thread-v9m2dt`, clean tree, fresh `uv sync --locked --extra dev`. Nothing taken from the pilot.
- Command, from the checkout: `run_shard.py 4/8 <out>`, without `--limits`, `--smoke` or `--lost-hours`.
- Start 2026-12-31T08:15:48Z, end 2026-12-31T12:52:44Z, exit 0, `complete: True`, 52,000 of 52,000 draws.
- CPU-hours 16.80, hours charged 4.43, peak memory of all processes 2.14 GB, as in `shard-4.limits.json`.
- Linux, 4 cores, 15 GiB. Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, pyarrow 26.0.1.
- Failed draws: Rare draws 1667, 1690, 1764, 1864 and 1901, the five named for this shard. No other.

## Interruption and script

- The cloud environment restarted at about 11:20 UTC and ended the processes. The same command ran again into the same folder at 11:32:24 UTC. 30,350 finished draws were reused. Four draws that were in flight carry a `.kills` file.
- The first call ran `run_shard.py` as at plans main when the branch was cut (stop at the first failed draw). The second call ran the file of plans main 4af540fc (the 21 named draws), taken onto this branch. The file of 4433701b was on the branch between the two and ran no call.

## Files

`files-01.tar.gz` to the last, unpacked in order into one folder, give the files of `<out>` without the lock. `shard.json` and `run.log` are the run's own; `run_shard.out` is what `run_shard.py` printed, with the start and exit lines of the calls.
