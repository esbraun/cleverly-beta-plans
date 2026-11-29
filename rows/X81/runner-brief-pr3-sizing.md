# Runner brief: X81 PR 3, `adaptive-iptw-repeats` sizing stage 1

This is a run-only task. Do not change code, seeds, frame ranges, thresholds, tests or artifacts
in cleverly-tmle, do not change the plan, and do not rerun anything to change a result. You fit
one shard of 1,000 frames and push it. You do not merge, declare or read the result: the X81
thread does that.

Four runners run this brief at once, each with its own number `k`:

| runner `k` | frames (`START:STOP`) | shard file | branch |
| --- | --- | --- | --- |
| 1 | `0:1000` | `sizing-shard-1.parquet` | `claude/x81-sizing-s1-1` |
| 2 | `1000:2000` | `sizing-shard-2.parquet` | `claude/x81-sizing-s1-2` |
| 3 | `2000:3000` | `sizing-shard-3.parquet` | `claude/x81-sizing-s1-3` |
| 4 | `3000:4000` | `sizing-shard-4.parquet` | `claude/x81-sizing-s1-4` |

Your `k` is given in the task that launched you. If it is not, stop and ask. Every shard file
lives in `tests/canonical/adaptive_iptw_repeats/`.

## Placement

Cloud, 4 cores. One frame costs about 8.62 CPU-s (measured), so a shard is about 2.4 CPU-h:
about 36 minutes of wall clock on 4 cores, plus about an hour to set up and push. A frame's seeds
depend only on its frame number, so the shards together equal one run of frames 0 to 3,999.

## Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle cleverly-tmle
cd cleverly-tmle
git checkout claude/x81-pr3
git rev-parse --short=9 HEAD     # must print 69db14fff
git status -s                    # must print nothing
git switch -c claude/x81-sizing-s1-<k>
```

If HEAD is not `69db14fff`, check out that commit (`git checkout -B claude/x81-sizing-s1-<k>
69db14fff`). Never run against another commit.

Build the venv. The container has `uv` and Python 3.13 but no venv:

```bash
uv venv --python 3.13
uv pip install -e ".[dev]"
```

Run these lines in every shell:

```bash
cd <cleverly-tmle checkout>
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
K=<k>; START=<start>; STOP=<stop>          # from the table, e.g. K=2; START=1000; STOP=2000
SHARD=tests/canonical/adaptive_iptw_repeats/sizing-shard-$K.parquet
nproc --all                                # record it; stop and report if below 4
```

Check the design before the run. If anything fails, stop and report:

```bash
python -m pytest -q tests/unit/test_adaptive_iptw_repeats_design.py 2>&1 | tail -2   # 38 passed
```

## Pilot

Fit the first 8 frames of your range into your shard file, and time the fit:

```bash
time python -m tests.studies.adaptive_iptw_repeats_sizing --frames $START:$((START+8)) --jobs 4 --output $SHARD
```

The run prints `8 frames in <shard>`. Compute the CPU seconds per frame as (user + sys) / 8 from
`time`. That figure includes about a second per frame of process start-up. **If it exceeds 12.9
(1.5 × 8.62), stop and report it.** Do not start the run. Otherwise keep the file: the run skips
those 8 frames.

## Keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run:

- Poll every 3 to 5 minutes with foreground sleep-and-check, a single `sleep 180; <check>`
  command per call.
- Never end your turn mid-run.
- After a restart, resume as described below.

Each check prints one short line: whether the process is alive, the last log line, and the frame
count. Never print a log tail.

```bash
sleep 180; pgrep -f adaptive_iptw_repeats_sizing >/dev/null && echo alive || echo stopped; \
  tail -n1 $HOME/x81-sizing-s1-$K.log; \
  python -c "import pandas as pd; print(pd.read_parquet('$SHARD', columns=['frame']).frame.nunique(), 'frames')"
```

## The run

```bash
nohup python -m tests.studies.adaptive_iptw_repeats_sizing --frames $START:$STOP --jobs 4 --output $SHARD \
  > $HOME/x81-sizing-s1-$K.log 2>&1 &
```

Pass no other flag. The command writes every 20 frames: each chunk prints `frames A..B written
to <shard>`. At the end it prints `1000 frames in <shard>`.

**Checkpoint push.** At the first check that shows 500 frames or more, push the partial shard,
so that a lost container loses at most half the work:

```bash
git add $SHARD
git commit -m "Sizing stage 1, shard $K: partial checkpoint" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin claude/x81-sizing-s1-$K
```

If the frame count does not read, the file is mid-write. Push it at the next check instead.

**Resume.** If the process stops before `1000 frames`, run the run command again unchanged. It
fits only the frames the shard file lacks, so at most one 20-frame chunk is lost. Use the same
`START:STOP`. Never narrow the range to the missing frames.

- **The container was replaced.** Redo Setup, but check out your runner branch:
  `git fetch origin claude/x81-sizing-s1-$K && git checkout claude/x81-sizing-s1-$K`. Its
  parent must be `69db14fff`. Then run the run command.
- **The shard file does not read.** A kill can cut a write short.
  - If you made a checkpoint push, restore that copy with
    `git checkout origin/claude/x81-sizing-s1-$K -- $SHARD`, then rerun.
  - Otherwise, move the broken file to `$HOME/x81-broken-$K.parquet` and rerun. This starts the
    shard over.
  - Report it either way.

Count each restart and record it.

**CPU limit.** Stop and report where the run stands if it passes 3.6 CPU-h (1.5 × the expected
2.4). At 4 busy cores that is about 54 minutes of wall clock from the start of the run.

## When it finishes

1. Check the shard. Every line must hold:

```bash
python - <<EOF
import pandas as pd
d = pd.read_parquet("$SHARD")
print(d.shape)                                      # (40000, 8)
print(d.frame.min(), d.frame.max(), d.frame.nunique())  # $START $((STOP-1)) 1000
print((d.groupby("frame").size() == 40).all())     # True
print(int((d.converged == 0).sum()), "nonconverged; max rounds", int(d.rounds.max()))
EOF
git status -s        # only the shard file, nothing else
```

   If a line differs, stop and report it. Do not refit by hand.

2. Commit only the shard file on your branch, and push only that branch:

```bash
git add $SHARD
git commit -m "Sizing stage 1, shard $K: frames $START to $((STOP-1))" \
  -m "<wall time, CPU time, restarts>" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin claude/x81-sizing-s1-$K
```

   If `git push` fails server-side ("commit_refs"), push the same file to the same branch with
   the GitHub `push_files` tool. Do not open a pull request. Do not push `claude/x81-pr3` or any
   other branch.

3. In your final message, report to the X81 thread:
   - `k`, the branch and its head commit;
   - `nproc --all`;
   - the pilot's CPU seconds per frame;
   - the run's wall and CPU time;
   - restarts, and what was restored;
   - the four lines of the shard check, as printed.

## Stops

- Never edit code, tests or the plan. Never change seeds, `START:STOP`, `--chunk` or the shard
  path.
- Never fit frames outside your range, and never fit frame 4,000 or above: that is stage 2, and
  only the X81 thread starts it.
- Never run `--merge`, `--declare` or `--operating`. Never set or propose `R_CAL`.
- Never touch another runner's shard or branch.
- Never use `git stash`, a force push, or a pull request.

## After the four shards (the X81 thread, not the runner)

The thread checks the four reports, then merges in its `claude/x81-pr3` worktree:

```bash
for k in 1 2 3 4; do
  git fetch origin claude/x81-sizing-s1-$k
  git checkout origin/claude/x81-sizing-s1-$k -- tests/canonical/adaptive_iptw_repeats/sizing-shard-$k.parquet
done
python -m tests.studies.adaptive_iptw_repeats_sizing --merge \
  tests/canonical/adaptive_iptw_repeats/sizing-shard-{1,2,3,4}.parquet   # "4000 frames merged into ..."
python -m tests.studies.adaptive_iptw_repeats_sizing --declare
```

`--merge` refuses overlapping shards and frames short of their 40 rows. It writes
`tests/canonical/adaptive_iptw_repeats/sizing-replicates.parquet`. `--declare` prints the stage,
`R`, the reason, the `per_arm` and pooled `R`, the duplicate check and the diagnosed rows.

The thread then acts on the outcome:

- **It returns an `R` with a check of 0.95 or more, and no diagnosis is open.** Commit
  `sizing-replicates.parquet`, then `R_CAL` and the budget the declaration sets, in one commit.
  `test_the_study_is_declared_and_not_yet_registered` asserts that the file is absent, so update
  it in the same commit. Unstage the shard files and delete them; they are not committed.
- **It reports `per_arm no R` with no defect.** Stage 2 runs: frames 4,000 to 23,999, about
  48 CPU-h, under a separate brief.
- **The defect trigger fires, or the check falls below 0.95.** The family is a suspect. Declare
  nothing, and report to the plan.
