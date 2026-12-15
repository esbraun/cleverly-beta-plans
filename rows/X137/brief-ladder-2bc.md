# X137 parts 2b + 2c: ladder and equivalence runner brief

Row thread: "Finish X137 part 2a" (report there). Two run-only runners, Sonnet 5.5 medium, one
cloud session each (4 cores, 15 GB). Runner 1 runs lane `hz`; runner 2 runs lane `im` and then
the equivalence slices. Not a fix study's validation run; no study artifacts change.

## Commits

- cleverly-tmle base: `9bd704f0` (branch `claude/project-thread-4ejr6p`, part 2a).
- cleverly-tmle candidate: `be451029` (branch `claude/x137-part2c`, parts 2b + 2c).
- cleverly-beta-plans: branch `claude/project-thread-4ejr6p` at the commit that adds this brief
  (drivers `rows/X137/part2c/ladder.py`, `rows/X137/part2c/equivalence.py`, record probe
  `rows/X137/part2b/retained.py`, harness `external-review/library-audit-2026-12-06`).
- Results branch (plans): `claude/x137-ladder-2bc`; checkpoint pushes go to the same branch
  (nothing runs from a plans checkout's hashed tree, so no separate `-ckpt` branch is needed).

## Setup (both runners)

```bash
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-4ejr6p && \
  git checkout claude/project-thread-4ejr6p && git pull --ff-only
cd /home/user/cleverly-tmle && git fetch origin claude/project-thread-4ejr6p claude/x137-part2c
git worktree add /tmp/x137-base 9bd704f0
git worktree add /tmp/x137-cand be451029
uv sync --extra dev   # only if /home/user/cleverly-tmle/.venv is missing
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nproc --all   # expect 4; the ladder runs one cell at a time (n_jobs 1), equivalence uses --jobs $(nproc --all)
```

## Runner 1: lane hz

```bash
cd /home/user && nohup /home/user/cleverly-tmle/.venv/bin/python \
  /home/user/cleverly-beta-plans/rows/X137/part2c/ladder.py hz 13 \
  hz-R0 hz-p20 hz-n300k-p20 hz-pooled-n30k hz-pooled-n100k \
  hz-pooled-cf0-n10k hz-pooled-cf0-n30k hz-pooled-cf0-n100k hz-n300k \
  > /tmp/x137-ladder-hz.stdout.log 2>&1 &
```

Done when `/tmp/x137-ladder/hz.log` ends with `LANEDONE`. Expect roughly 8 to 12 hours
(`hz-n300k` last, one repeat, the longest).

## Runner 2: lane im, then equivalence

```bash
cd /home/user && nohup /home/user/cleverly-tmle/.venv/bin/python \
  /home/user/cleverly-beta-plans/rows/X137/part2c/ladder.py im 13 \
  im-R0 im-p20 im-n300k-p20 im-pooled-n30k im-pooled-n100k \
  im-pooled-cf0-n10k im-pooled-cf0-n30k im-pooled-cf0-n100k im-n300k \
  > /tmp/x137-ladder-im.stdout.log 2>&1 &
```

After `LANEDONE` in `/tmp/x137-ladder/im.log`, run the equivalence slices, base then candidate,
each from its own worktree:

```bash
for arm in base cand; do
  cd /tmp/x137-$arm && PYTHONPATH=/tmp/x137-$arm/src nohup \
    /home/user/cleverly-tmle/.venv/bin/python \
    /home/user/cleverly-beta-plans/rows/X137/part2c/equivalence.py run \
    --out /tmp/x137-eq/$arm --jobs $(nproc --all) > /tmp/x137-eq-$arm.stdout.log 2>&1
done
/home/user/cleverly-tmle/.venv/bin/python \
  /home/user/cleverly-beta-plans/rows/X137/part2c/equivalence.py compare \
  /tmp/x137-eq/base /tmp/x137-eq/cand > /tmp/x137-eq/compare.json
```

(Run the loop under `nohup bash -c '...' &` so it survives; it writes one file per study and
skips written ones, so a relaunch resumes.)

## Keepalive and relaunch

- Cloud machines restart when a session sits idle, killing background jobs. Keep the session
  active for the whole run: foreground sleep-and-check polling every few minutes (an `until`
  loop under a 10-minute tool timeout), never end the turn mid-run. Each check prints one line:
  process alive, cells done out of 9 (count `record.json` under both sides / 2) or studies done
  out of 17, last log line.
- After a restart: redo Setup (worktrees may be gone), restore checkpoints from the results
  branch into `/tmp/x137-ladder/` and `/tmp/x137-eq/` (copy the committed files back to the
  same paths), then relaunch the same command. Finished cells and studies are skipped. A cell
  that was mid-run restarts from scratch; delete its partial folder on both sides first if it
  has a `spec.json` but no `record.json`.

## Checkpoint pushes and results

From a second plans worktree (`git worktree add /tmp/x137-results -b claude/x137-ladder-2bc
origin/main`, or check out the branch if it exists), copy after each finished cell, at least
hourly:

- `/tmp/x137-ladder/{base,cand}/<cell>/` (spec.json, record.json, retained.json or
  retained.err) to `rows/X137/ladder-2bc/{base,cand}/<cell>/`;
- the lane log to `rows/X137/ladder-2bc/<lane>.log`;
- `/tmp/x137-eq/{base,cand}/*.csv.gz` and `*.failed.txt` to `rows/X137/eq-2bc/{base,cand}/`
  (`git add -f`, the plans `.gitignore` excludes `*.gz`), and `compare.json` to
  `rows/X137/eq-2bc/`.

Commit, `git push -u origin claude/x137-ladder-2bc`, and post the commit to the row thread. If
the push fails server-side ("commit_refs"), push the files through the REST git data API. Do not
open a PR; the row thread folds the results into its own plans PR.

Report to the row thread once, when both your lanes are done (or on a failure you cannot
resume): commit of the last push, cells done, any `retained.err` or `.failed.txt`, and for
runner 2 the `bitwise` and `regenerate` fields of `compare.json` per study. Do not interpret,
rerun to change a result, or edit code, drivers, cells or seeds.

## Scratch

Scratch: `/tmp/x137-ladder`, `/tmp/x137-eq`, `/tmp/x137-*.stdout.log`, worktrees `/tmp/x137-base`,
`/tmp/x137-cand`, `/tmp/x137-results`. Delete each (`git worktree remove --force` for the
worktrees) once the row thread confirms receipt.
