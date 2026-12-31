# X338: runner brief for the pilot (run only)

You fit draws and push the results. You change no code, seed, size or limit, and you draw no conclusion.

**Start only when this row's thread has sent you the commit.** An independent reading of the study comes first, and a change after it would discard your draws.

## What runs

`python -m tests.studies.msm_cumulative_bound_pilot` in cleverly-tmle, at the commit that you were sent. 340,000 pairs of fits, about 118 CPU-hours. Stop and report before 170 CPU-hours in all.

Split it into 8 shards. A shard is about 15 CPU-hours, so 4 to 5 hours on 4 cores. Shards can run on any mix of machines.

## Setup of one machine

1. A lean checkout at the commit (`docs/development/contributing.md`, "Keep checkouts small"), with a clean tree. Then `uv sync --locked --extra dev`.
2. A plans branch `claude/x338-pilot-<i>` for shard `i`, cut from plans main.

## Run shard i

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -W ignore -m tests.studies.msm_cumulative_bound_pilot --output <out> --jobs 4 --shard <i>/8 >> <out>.log 2>&1
```

- The first line prints the digest of the code. **It must be the same on every machine.** If it differs, stop.
- The program stops by itself after 7 hours, at 21 CPU-hours of the shard, at 12 GB for all workers, or after more than 5 failed draws. It then prints the limit and returns 3. It also returns 3 when the last block brings the sixth failed draw. After the limit on hours, run the same command again. After any other limit, stop and report.
- It ends with `shard complete` and returns 0.
- The same command resumes and fits only missing blocks of 50 draws. Never delete or edit a block.

Checkpoint at least hourly: `tar` the finished pairs of `<block>.parquet` and `<block>.json` that are new since the last one, commit the archive to `rows/X338/evidence/pilot/shard-<i>/` with `git add -f`, and push. A shard gives about 50 MB in all. A lost machine unpacks the archives into `<out>/blocks` and runs the same command.

Never end your turn while a run is going. Wait in the foreground with commands under 10 minutes.

## At the end

1. On one machine, unpack all 8 shards into one `<all>/blocks`.
2. Run the command with `--output <all> --collect` in place of `--jobs` and `--shard`. It fits nothing. It returns 0 or 1, and both are results. If it raises, report the message and change nothing.
3. On a new branch `claude/x338-pilot`, push to `rows/X338/evidence/pilot/`: `gates.csv`, `readings.csv`, `terms.csv`, `ordinary.csv`, `failures.csv`, `decisions.csv`, `rows.parquet`, and `run.md` with commands, start and end in UTC, CPU-hours and peak memory of each shard, versions, commit and digest. No verdict. Keep the archives on the branches of the shards.
4. Report the branch to this row's thread. Open no pull request.
