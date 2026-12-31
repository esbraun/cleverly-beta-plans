# X338 declared run, shard 5 of 8

- Start 2026-12-31 08:13:20 UTC, end 11:37:17 UTC. One call, exit code 0, `complete: True`.
- 3.40 hours, 13.50 CPU-hours, peak memory 2.11 GB over all processes. 4 jobs on 4 cores (Intel Xeon 2.30 GHz), Linux 6.18.44.
- Commit ba043e627006ed15107854b74f3cadec5e528454, clean tree, on local branch `x338-run`.
- Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, pyarrow 26.0.1 (`uv sync --locked --extra dev`).
- 52,000 draws. Failed draws: none.
- `run_shard.py` was the version at the start of the run. The newer one from plans main was checked out into this branch while the run went on; it was never started.

Command, from the cleverly-tmle checkout:

    .venv/bin/python <plans>/rows/X338/run_shard.py 5/8 <out>

The archives `out-*.tar.gz` unpack in order into `<out>`.

Unpacking them also brings back `.started` markers of draws that were in flight at a checkpoint. All their results are in the later archives, and the live folder has no such marker.
