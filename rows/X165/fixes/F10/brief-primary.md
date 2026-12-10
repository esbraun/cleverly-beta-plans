# X165-F10 runner brief 2: SNMM cell-floor primary (gated arms, R = 2,400)

Run-only, Sonnet medium. Do not change code, thresholds, seeds, tests or artifacts, and do not
rerun a finished stage to change its result. Report to the X165 thread ("Deliver audit row X165").
Declaration: plan [rev 6](plan.md) ("What changed from rev 5" wins) and
`tests/studies/snmm_cell_floor.py` on cleverly-tmle branch `claude/x165-f10`. Tune and pilot are
done and committed; this brief runs only the primary.

PIN: cleverly-tmle commit `c9da6c5a` (branch `claude/x165-f10`). Machine: cloud, 4 cores.
Scratch: `/tmp/x165-f10-primary` and the worktree `/home/user/x165-ckpt` (delete both at the end).

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin claude/x165-f10 && git checkout --detach c9da6c5a
uv venv --python 3.13 && uv sync --locked --extra dev   # uv.lock gives scikit-learn 1.9.1
PY=/home/user/cleverly-tmle/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src:.
OUT=/tmp/x165-f10-primary && mkdir -p $OUT
C=tests/canonical/snmm_cell_floor
git worktree add /home/user/x165-ckpt origin/claude/x165-f10 -B x165-f10-results
git status --short   # must print nothing: a declared run refuses a dirty tree
```

## Command (resumable: rerun it unchanged after any restart)

```bash
nohup $PY -m tests.studies.snmm_cell_floor_run primary --tuning $C/tune/tuning.csv \
  --sizing $C/pilot/resized.json --output $OUT/primary --jobs $(nproc --all) \
  > $OUT/primary.log 2>&1 &
```

`resized.json` holds `rule` pooled, `replicates` 2,400, `family_cells` 144. The primary fits only
the three gated arms (`glm_k1`, `glm_k10`, `spline_k10`). Expected: about 24 to 32 CPU-h for the
family, about 2.9 for the `[2.5, 5)` screen, 2.4 to 3.0 for any other boundary band, about 1.7 of
top-up, and up to about 1 per boundary confirmation: roughly 8 to 11 hours on 4 cores.

**End.** The primary writes `decision.json`. If it stops with an unresolved cell, a boundary that
does not hold, or a return-to-review message, that is a result: commit it and report, do not rerun.

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Start the command in
the background, then keep the turn going: call

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid PID --log $OUT/primary.log \
  --checkpoint-cmd "$CKPT" --checkpoint-every 60 --max-minutes 50
```

with the Bash tool's timeout at 3300000, and call it again while it prints `running`. Never end the
turn while the stage runs. After a restart or `stopped`, rerun the setup (skip the worktree add if
it exists) and the same command; present chunks are never refitted.

## Checkpoints and results

Results go to cleverly-tmle `tests/canonical/snmm_cell_floor/primary/` on branch `claude/x165-f10`,
pushed from the second worktree, never from the run checkout:

```bash
CKPT='D=/home/user/x165-ckpt/tests/canonical/snmm_cell_floor/primary && mkdir -p $D \
  && cp -a /tmp/x165-f10-primary/primary/. $D/ && find $D \( -name "*.log" -o -name "*.partial" \) -delete \
  && cd /home/user/x165-ckpt && git add -f tests/canonical/snmm_cell_floor/primary \
  && (git diff --cached --quiet || git commit -qm "SNMM cell-floor primary checkpoint") \
  && git push -q origin HEAD:claude/x165-f10'
```

Run it hourly (wait_run does) and at the end. Commit every file the stage writes (chunks
included; `git add -f` because of `*.gz` ignores). End commit messages with the attribution lines
your session gives. If a single file passes 90 MB, stop and report. If `git push` fails server-side
("commit_refs"), push through the REST git data API (plans `guide/environment.md`). If the push is
rejected because the branch moved, `git pull --no-rebase origin claude/x165-f10` in the worktree
and push again. Do not open a PR: the X165 thread opens the tmle PR after reading.

## Report (once, at the finish or at a stop or failure)

To the X165 thread: the commit with the results, `decision.json` (chosen K, each band's
pass / fail / unresolved, topped-up cells, boundary screen and confirmation), CPU-h used, and
anything that refused or stopped. Then delete `/tmp/x165-f10-primary`, remove the worktree
`/home/user/x165-ckpt`, and the local branch `x165-f10-results`.
