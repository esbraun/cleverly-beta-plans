# X338: runner brief for the declared run (run only)

You fit draws and push the results. You change no code, seed, size or limit, and you draw no conclusion.

**Start only when this row's thread has sent you the commit.**

## What runs

`tests/canonical/msm_cumulative_bound/regenerate.py` in cleverly-tmle, 416,000 pairs of fits and 400 primary fits. The pilot's times give 131 CPU-hours. Stop and report before 200 CPU-hours in all.

Split it into 8 shards of about 16.5 CPU-hours, 4 to 5 hours each on 4 cores. Shards can run on any mix of Linux machines.

## Setup of one machine

1. A lean checkout at the commit (`docs/development/contributing.md`, "Keep checkouts small"), with a clean tree. Then `git sparse-checkout add 'tests/canonical/msm_cumulative_bound/**'` and `uv sync --locked --extra dev`.
2. A plans branch `claude/x338-run-<i>` for shard `i`, cut from plans main.

## Run shard i

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD"
python -W ignore tests/canonical/msm_cumulative_bound/regenerate.py --output <out>/shard-<i> --jobs 4 --shard <i>/8 >> <out>/shard-<i>.log 2>&1
```

- `<out>` is outside the repository. Never pass `--replicates`.
- The run refuses an unclean or unpushed tree and other thread settings. Repair the machine, not the check.
- It ends with `complete: True`. The same command into the same folder resumes and fits only missing draws.
- A failed draw does not stop the run. Report it at once with its stream, number and message. Never repeat it.
- Stop and report at 25 CPU-hours of the shard or 12 GB for all workers. The program does not enforce these two, so read them from the system at each checkpoint.

Checkpoint at least hourly: `tar` the new files under `<out>/shard-<i>` since the last checkpoint, with a compression, each archive below 90 MB. Commit them to `rows/X338/evidence/run/shard-<i>/` with `git add -f` and push. A lost machine unpacks the archives and runs the same command.

Never end your turn while a run is going. Wait in the foreground with commands under 10 minutes.

## At the end of a shard

Push the last archive with `shard.json`, `run.log` and `run.md` (start and end in UTC, CPU-hours, peak memory, versions, commit, failed draws). Report the branch to this row's thread. Open no pull request, and don't merge the shards: the row's thread does that and reads the result.
