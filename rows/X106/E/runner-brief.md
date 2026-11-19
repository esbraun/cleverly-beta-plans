# X106 part E runner brief: cell A at 300k and 1m

A mechanical brief for a run-only runner thread (Sonnet 5.5 medium). Do not change code,
thresholds, scripts, seeds or tests, and do not rerun to change a result. Report back to the part
E thread "Speed up adaptive TMLE model selection" (cmsg_01SGEzGjUnRawkmyRzYxJfL9KVuN7qGSRKcXxUDuFuresD).

## What and why

Paired wall-time and memory comparison of adaptive TMLE between baseline cleverly-tmle `ace81996`
and candidate `b560dcbc` (branch `claude/project-thread-r8p41x`), cell A of
`rows/X106/E/comparison-plan.md` section 3, at n = 300,000 and n = 1,000,000. 7 acceptance
pairs at each n (the count the 100k pilot gives under plan section 4: pilot ratio 4.49, upper-80%
SD of log ratios 0.098). Estimated time: about 25 minutes at 300k and 85 minutes at 1m.

## Setup (once)

```bash
nproc --all                      # record it in your report
cd /home/user/cleverly-beta-plans && git fetch -q origin && git checkout -q origin/claude/project-thread-r8p41x
cd /home/user/cleverly-tmle && git fetch -q origin claude/project-thread-r8p41x main
uv venv -q --python 3.13 && uv sync --locked --extra all --extra dev
git worktree add /home/user/wt-base ace81996
git worktree add /home/user/wt-cand b560dcbc
mkdir -p /home/user/x106e-results
```

Nothing else may run on the machine during the comparison (no tests, no builds, no other study).
The harness sets every thread variable to 1 itself.

## Commands, in order

```bash
cd /home/user/cleverly-beta-plans/rows/X106/E/evidence/2026-11-14
python3 compare.py run --cell A --n 300000 --pairs 7 --label accept \
  --out /home/user/x106e-results/accept-A-large.jsonl \
  --baseline /home/user/wt-base --candidate /home/user/wt-cand \
  --python /home/user/cleverly-tmle/.venv/bin/python
python3 compare.py run --cell A --n 1000000 --pairs 7 --label accept \
  --out /home/user/x106e-results/accept-A-large.jsonl \
  --baseline /home/user/wt-base --candidate /home/user/wt-cand \
  --python /home/user/cleverly-tmle/.venv/bin/python
/home/user/cleverly-tmle/.venv/bin/python compare.py summary --gain 2.0 \
  --out /home/user/x106e-results/accept-A-large.jsonl > /home/user/x106e-results/accept-A-large-summary.jsonl
```

Each completed pair is appended to the `.jsonl` file and printed as one line. Write outputs only
under `/home/user/x106e-results/`, never inside a git checkout, and run no git command in the
plans clone while a run is going.

## Keepalive, checkpoints and relaunch

The cloud machine restarts when the session sits idle, which kills background jobs. Start each
command in the background, then keep the session active with foreground sleep-and-check polling
every few minutes (`tail -n 3` of the command's output, `wc -l` of the `.jsonl`) until it ends.
Never end your turn mid-run. After any restart, redo the setup steps whose results are missing
and rerun the same command: `compare.py run` counts the pairs already in the `.jsonl` for that
cell and n and resumes at the next pair. A run killed mid-pair loses only that pair.

A pair whose status is not `completed` for both arms (`timed out`, `memory-guarded`, `failed`,
`refused`) is a result, not something to retry: let the command finish and report it.

## Where results go

1. Copy `/home/user/x106e-results/accept-A-large.jsonl` and `accept-A-large-summary.jsonl`
   into `rows/X106/E/evidence/2026-11-14/results/` of the plans clone, on a new branch
   `claude/x106-e-runner` from `origin/claude/project-thread-r8p41x`, commit, and push that branch
   (no PR).
2. Message the part E thread with the branch SHA, `nproc --all`, every pair's statuses, and the
   summary lines for both n (fit_s ratio and 95% bounds, `cell_verdict`, `all_outputs_equal`).
