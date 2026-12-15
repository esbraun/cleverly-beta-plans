# X171-F7 regeneration runner brief: `continuous_time_longitudinal` (2026-12-10)

PRIORITY: fix study (gates release 0.2.11; audit row X171, TRACKER 9v)

Declared rerun, unchanged in design, of the `continuous_time_longitudinal` study after the
X171-F7 window change (cleverly-tmle branch `claude/x171-minors`): the baseline window's
`A(s_{-1})` filler moves from 0 to 0.5 and the first-visit indicator `1{k = 0}` joins every
nuisance design, so every fit of the study moves. Design check: [regen-review.md](regen-review.md)
(Opus medium). Mechanical: no design judgment. Never change code, thresholds, seeds, tests or
artifacts, never pass `--fresh`, never rerun to change a result.

This is the same command form, cells and shard split as Fix-21 batch 1 jobs L1..L3
([../../../Fix-21/brief-batch-1.md](../../../Fix-21/brief-batch-1.md)); only the commit, branch
names and scratch paths differ.

Each runner takes **one job**; the coordinator names it when it starts the runner. Report to the
row thread "Implement X171 cost and memory fixes".

**Run commit (all jobs):** cleverly-tmle `627986d341` (the F7 minors branch with the review
remediated), frozen as branch `claude/x171-f7-run`. Never move that branch.

| job | study (`D`) | command form | work | wall on 4 cores |
| --- | --- | --- | --- | --- |
| G1..G3 | `continuous_time_longitudinal` | `--shard i/3` | about 53 CPU-h per shard | about 10-13 h each |

(The Fix-21 shards ran 9.3-10.4 h wall each at `7f92b9e292`.) Placement: cloud (guide/studies.md
"Where a study runs"): each shard finishes in the cloud within 15 h.

Per job, with `J` = `g1`, `g2` or `g3` and `i` = 1, 2 or 3:

- checkpoint branch: `claude/x171-$J-ckpt`
- **Scratch:** `/tmp/x171-$J/` (output, logs, env file), `/tmp/x171-$J-ckpt` (worktree),
  `~/.cache/cleverly/runs/<study slug>/`. Delete all after your final checkpoint is pushed and
  the row thread confirms receipt.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x171-f7-run --track origin/claude/x171-f7-run
git status -s                                 # must be empty
git rev-parse HEAD @{u}                       # both 627986d341...
```

```bash
mkdir -p /tmp/x171-$J
cat > /tmp/x171-$J/env.sh <<ENV
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
export JOBS=\$(nproc --all)
ENV
source /tmp/x171-$J/env.sh
uv sync --locked --extra dev                  # never `uv lock` or upgrade
git status -s                                 # still empty
.venv/bin/python -c "import cleverly; print(cleverly.__file__)"   # this checkout's src
```

## Run

```bash
source /tmp/x171-$J/env.sh
nohup .venv/bin/python -m tests.canonical.continuous_time_longitudinal.regenerate --shard $i/3 \
  --output /tmp/x171-$J/out --jobs $JOBS > /tmp/x171-$J/out.stdout.log 2>&1 &
echo $! > /tmp/x171-$J/run.pid
```

The first lines name the run scratch; put that path in your first report.

## Keepalive

Keep the session active for the whole run: a foreground check every 3 to 5 minutes (or
`tools/wait_run.py` from the plans repo with an hourly status line), never end the turn mid-run
(an idle cloud session restarts and kills background jobs). Each check prints:

```bash
kill -0 $(cat /tmp/x171-$J/run.pid) 2>/dev/null && echo alive || echo stopped; \
  find /tmp/x171-$J/out ~/.cache/cleverly/runs -path '*checkpoints*' -type f 2>/dev/null | wc -l; \
  tail -1 /tmp/x171-$J/out.stdout.log
```

At the first hourly checkpoint, compare progress with the table's wall estimate; if the run is
on track to take more than 1.5 times as long, tell the row thread once and keep going. A Python
traceback stops the run: report it, patch nothing. Report only at the finish or a failure.

## Checkpoints (hourly and at the end)

Push the shard's `--output` folder (its checkpoints and `shard.json`) from a second worktree,
never committing into the running tree.

```bash
SRC=/tmp/x171-$J/out
git fetch -q origin; git worktree prune
git worktree add /tmp/x171-$J-ckpt -B claude/x171-$J-ckpt origin/claude/x171-$J-ckpt 2>/dev/null \
  || git worktree add --detach /tmp/x171-$J-ckpt 627986d341
cd /tmp/x171-$J-ckpt && git checkout -q -B claude/x171-$J-ckpt
rm -rf $J && mkdir -p $J && cp -r $SRC/. $J/data/ && cp /tmp/x171-$J/out.stdout.log $J/
git add -f -A $J && git commit -qm "X171-F7 $J checkpoint: $(find $J -type f | wc -l) files"
git push -q -u origin claude/x171-$J-ckpt; git log --oneline -1; cd /home/user/cleverly-tmle
```

If a single file is over 95 MB, pack the folder into `tar` parts of 90 MB
(`tar -cf - -C $SRC . | split -b 90m - $J/data.tar.part-`) instead of copying it. If `git push`
fails on `commit_refs`, push the files with the GitHub contents API instead.

**After a restart:** redo Setup, restore `SRC` from the newest checkpoint commit
(`mkdir -p /tmp/x171-restore && git archive origin/claude/x171-$J-ckpt $J | tar -x -C /tmp/x171-restore`),
copy its `data/` back to `/tmp/x171-$J/out` (or, if the tar-parts path was used,
`cat /tmp/x171-restore/$J/data.tar.part-* | tar -x -C /tmp/x171-$J/out`), and relaunch the same command into the **same** `--output`. If the
driver refuses the scratch under another key, stop and report. Never `--fresh`.

## When it finishes

`shard.json` reports every key fitted. Push the final checkpoint. The row thread runs `--merge`
from all three checkpoint branches and registers the record on `claude/x171-minors`.

Report: exit code, the last 20 lines of stdout, wall seconds (`shard.json`), the checkpoint
branch and commit. Do not open a PR.
