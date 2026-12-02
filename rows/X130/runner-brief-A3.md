# X130 Part A3 runner brief: the `learner-assessment-reassignment` declared run (3 shards)

Runner: Sonnet medium, run only. The work is mechanical. Do not change code, thresholds, seeds,
tests, laws, pipelines, counts, constraints or artifacts. Never rerun to change a result. If
anything here does not work as written, stop and report to the X130 thread ("Continue X130 after
part A"). Do not improvise a fix.

**Placement: cloud, 3 runners, one shard each.** About 98 CPU-h measured (125 declared); one
4-core runner would need about 25 h, over the 24 h per-runner limit, so the study shards into 3.
Each shard is about 33 to 35 CPU-h measured (41.7 declared), about 8.5 to 10.5 h on 4 cores.

## What

- Repo `esbraun/cleverly-tmle`. Code commit **`59462249239a7317f53fa21ef53dd88b39996457`**
  (head of `claude/project-thread-vt4nh2-a3` after implementation reviews A3-1 and A3-2).
- Each runner gets one shard index **K** (0, 1 or 2) from the coordinator. Everything below uses
  that K.
- Measured seconds per fit (smoke): P-ok2 L1 n=1000 1.46, P-ok2 L1 n=4000 2.34, P-ok4 L1 n=4000
  2.54, P-ok3 L2 n=4000 1.85, P-ok4 L2 n=4000 1.91, P-ins 0.27, P-mis and P-qg 0.03 to 0.05.
  Per-sample overhead 2.4 / 3.8 / 4.6 s at n = 1000 / 2000 / 4000. `plan --shards 3` prints each
  shard's CPU-h; record its line for your K.
- If P-ok2 does not enter at L1 n=4000, the shard holding that arm skips it (about 27 CPU-h
  less). That is declared behaviour, not a failure.

## Branches (already created, all at the code commit)

- `claude/project-thread-vt4nh2-a3-run-base`: never moves; the run tree checks it out.
- `claude/project-thread-vt4nh2-a3-run-K`: your shard's checkpoint and result branch. Push to it
  from the push worktree only. Never push to another shard's branch.

## Setup

```
git clone https://github.com/esbraun/cleverly-tmle.git ~/a3 && cd ~/a3
git fetch origin claude/project-thread-vt4nh2-a3-run-base claude/project-thread-vt4nh2-a3-run-K
git checkout -b run-base --track origin/claude/project-thread-vt4nh2-a3-run-base
git rev-parse HEAD     # must print 59462249239a7317f53fa21ef53dd88b39996457
```

Install with the exact package versions every shard must share (the shards' provenance must be
identical or `combine` refuses). Copy `rows/X130/a3-run/constraints.txt` from
`esbraun/cleverly-beta-plans` main (via `gh api repos/esbraun/cleverly-beta-plans/contents/rows/X130/a3-run/constraints.txt -H "Accept: application/vnd.github.raw"`)
to `/tmp/a3-constraints.txt`, outside the repository:

```
uv venv --python 3.13.18 && uv pip install -e ".[dev]" -c /tmp/a3-constraints.txt
.venv/bin/python -V    # must print Python 3.13.18
git worktree add ~/a3-push origin/claude/project-thread-vt4nh2-a3-run-K -b run-push
git status -s          # must print nothing
```

If Python 3.13.18 is not available, stop and report (do not substitute another patch version).

Set every thread variable to 1 in every shell that runs Python:

```
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

## The run

From `~/a3`, results directory outside the repository:

```
cd ~/a3
PYTHONPATH=. .venv/bin/python -m tests.studies.learner_assessment_reassignment plan --shards 3
nohup env PYTHONPATH=. .venv/bin/python -m tests.studies.learner_assessment_reassignment run \
    --out /tmp/a3-shard-K --jobs $(nproc --all) --shard K/3 > /tmp/a3-shard-K.log 2>&1 &
```

- The shard runs its entries first (each entry travels with the arm it gates), applies the entry
  rule, then runs its arms longest first.
- Files in `/tmp/a3-shard-K`: `manifest.json` (provenance, shard spec, one session per start),
  `<entry>.jsonl` (one row per 100-draw chunk), `<arm>.jsonl` (one row per sample). Rows are
  fsynced as written. An exception becomes a final `status: "error"` row; leave it, it counts
  against the claim by design.
- A shard does not write `verdicts.json`; the X130 thread runs `combine` after all three shards.

## Keep the session alive

Cloud runner machines restart when a session sits idle, killing background jobs. Never end your
turn while the run is alive. Poll in the foreground every few minutes:

```
sleep 240; pgrep -f "learner_assessment_reassignment run" >/dev/null && echo alive || echo stopped; \
  wc -l /tmp/a3-shard-K/*.jsonl | tail -n 1; tail -n 2 /tmp/a3-shard-K.log
```

Print one short status line per poll. **Budget check:** after about an hour, compare progress
with your shard's `plan` CPU-h. If it is on track for more than 1.5 times that, post to the X130
thread and keep running unless told to stop.

## Push checkpoints as you go

At least every hour, and when the run ends, push the shard directory:

```
rsync -a --delete /tmp/a3-shard-K/ ~/a3-push/run-checkpoints/shard-K/
cp /tmp/a3-shard-K.log ~/a3-push/run-checkpoints/shard-K/run-console.log
cd ~/a3-push && git add -f run-checkpoints && \
  git commit -q -m "learner-assessment-reassignment shard K/3 checkpoints $(date -u +%FT%TZ)" && \
  git push -q origin HEAD:claude/project-thread-vt4nh2-a3-run-K
```

Never run git commands that change files in `~/a3` while the run is alive. If a push fails with
"commit_refs", use the REST git data API.

## Resume after a stop or restart

1. On a new machine, redo Setup exactly (same Python, same constraints file); skip nothing.
2. Restore the directory: `mkdir -p /tmp/a3-shard-K && rsync -a ~/a3-push/run-checkpoints/shard-K/ /tmp/a3-shard-K/`
   and remove `/tmp/a3-shard-K/run-console.log` from it.
3. Relaunch the **identical** run command on the same `--out` and `--shard K/3` (`--jobs` may
   change), with a new log name. The runner drops a line a kill cut short, skips written chunks
   and samples, and appends a session to the manifest.
4. If it stops with "records a different provenance" or a shard-spec refusal, stop and report.
   Do not delete or edit any file.

## When it finishes

1. Push the final checkpoints as above, then commit with the trailers:

   ```
   cd ~/a3-push && git add -f run-checkpoints
   git commit --allow-empty -m "learner-assessment-reassignment shard K/3 complete" \
     -m "Co-Authored-By: <your model> <noreply@anthropic.com>" -m "Claude-Session: <your session URL>"
   git push origin HEAD:claude/project-thread-vt4nh2-a3-run-K
   ```

2. Report to the X130 thread: the commit; the exit code; per-file row counts
   (`wc -l /tmp/a3-shard-K/*.jsonl`); how many rows have `status: "error"`
   (`grep -c '"status": "error"' /tmp/a3-shard-K/*.jsonl`); whether any entry did not enter
   (from the log); wall time and CPU-h; the last 30 lines of the log.

Do not run `combine`, open a pull request, register the study, or edit docs. The X130 thread does
that.
