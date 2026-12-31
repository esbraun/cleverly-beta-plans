# X338: runner brief for the declared run (run only)

You fit draws and push the results. You change no code, seed, size or limit, and you draw no conclusion.

**Start only when this row's thread has sent you the commit.**

## What runs

`tests/canonical/msm_cumulative_bound/regenerate.py` in cleverly-tmle, 416,000 pairs of fits and 400 primary fits, in 8 shards. The pilot's times give 131 CPU-hours, so about 16.5 a shard and 4 to 5 hours on 4 cores. Shards can run on any mix of Linux machines.

## Limits

[run_shard.py](run_shard.py) starts a shard and stops it at any of these. It reads them every 10 seconds and stops slightly below each value (19.9, 6.95, 11.5), so that a late reading stays inside.

| Limit of one shard, over all its calls | Value |
| --- | --- |
| CPU-hours | 20, so 160 for the run. The row's thread adds up the eight |
| Hours | 7 |
| Memory of all its processes | 12 GB |
| Failed draws | stops at the first, except for 21 draws of the stream Rare that are named in the script, which it records and prints ([why](rare-failures.md)) |

## Setup of one machine

1. A lean checkout of cleverly-tmle (`docs/development/contributing.md`, "Keep checkouts small") on a local branch that tracks the pushed branch and stands at the commit. A detached checkout is refused:

   ```bash
   git fetch origin claude/project-thread-v9m2dt
   git switch -c x338-run --track origin/claude/project-thread-v9m2dt
   git rev-parse HEAD   # must be the commit you were sent, else stop and report
   git sparse-checkout add 'tests/canonical/msm_cumulative_bound/**'
   uv sync --locked --extra dev
   ```

   Don't fetch this branch again during the run.
2. A plans branch `claude/x338-run-<i>` for shard `i`, cut from plans main.

## Run shard i

From the cleverly-tmle checkout:

```bash
.venv/bin/python <plans>/rows/X338/run_shard.py <i>/8 <out>
```

`<out>` is outside both repositories. Never pass `--smoke`, and `--limits` only as the table below says. The program refuses an unclean or unpushed tree and other thread settings. Repair the machine, not the check.

| Exit code | Meaning | What you do |
| --- | --- | --- |
| 0, and `shard-<i>.log` ends with `complete: True` | Finished | Go to the end of the shard |
| 3 | A limit was reached | Push what is there and report the printed line. If the limit was CPU-hours or hours, run the same command once more with `--limits 9 24.9 11.5` at its end (section 5 of the plan, second allowance). If it was memory, or if this second call stops too, wait |
| 5 | Another call holds this shard | Leave that call alone |
| 4 | A fit failed and was recorded, and it isn't one of the 21 named draws of Rare | The same. The draw is never repeated or replaced |
| Any other | An exception. A failed comparison of the study's second calculation ends this way | The same, with the last 40 lines of the log. It is a defect stop: don't start the shard again |
| No code, because the machine or the shell died | Interrupted | Run the same command into the same folder at once. It ends any worker that is left, charges the time since the last reading, and fits only the missing draws |

Apart from that one case, a shard that stops with 3, 4 or another code goes on only when this row's thread says so. Tell it at once, because the other shards may have to stop too.

Checkpoint at least hourly: `tar` the new files under `<out>` since the last checkpoint, `shard-<i>.limits.json` and the log included, with a compression, each archive below 90 MB. Commit them to `rows/X338/evidence/run/shard-<i>/` with `git add -f` and push. After a lost machine, first make sure that it is gone. Unpack the archives in order on the new one and run the same command once with `--lost-hours <hours since the last archive>`.

Never end your turn while a run is going. Start the program in the background and wait in the foreground with commands under 10 minutes.

## At the end of a shard

Push the last archive with `shard.json`, `run.log` and `run.md` (start and end in UTC, CPU-hours, peak memory, versions, commit, failed draws). Report the branch to this row's thread. Open no pull request, and don't merge the shards: the row's thread does that and reads the result.
