# X158-F6 acceptance study: runner brief (4 shards)

PRIORITY: fix study.

**Placement (guide "Where a study runs"): four cloud runners.** Work: about 105 CPU-h (smoke:
about 63 s per replicate over the ten cells, R = 6,000). Cloud estimate: four shards of about
26 CPU-h; on a 4-core runner about 6.5 h of fitting plus about an hour of setup and pushes, less
on a larger runner. Local estimate: the local Study queue holds Fix-21 and X141 items ahead of it,
so a wait of a day or more before about 105 / (16 x 1/3) = 20 h of fitting. Cloud wins. Each
shard is well under 24 hours, so four shards.

Runner: Sonnet 5.5, medium effort, run only. Do not change code, thresholds, seeds, tests or the
declaration, and do not rerun anything to change a result. Declaration:
`external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/declaration.md` (driver, law and reader beside it).

Scratch: `$HOME/f6acc` (driver output, smoke, logs, pid and done files), `$HOME/f6acc-run.sh`,
`$HOME/f6acc-chunks.txt`, `$HOME/ckpt.sh`.

## Commits

- cleverly-tmle `dd485959139d3e001104aa11ccadea9274032db8`, on the pinned run branch
  `claude/x158-f6-run` (it stays at this commit). The driver
  refuses any other `HEAD` or a dirty `src/` or `tests/studies/`. Never commit into this checkout.
  It must be at `/home/user/cleverly-tmle` (the driver's `law.TMLE_ROOT`).
- cleverly-beta-plans `70aabb5e` on `claude/project-thread-gkxxdp` (the study files are pinned there; after setup, `git diff --quiet 70aabb5e HEAD -- external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance ':!external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/runner-brief.md' && echo PINNED` must print PINNED, else stop and report) (the acceptance
  folder). Do not edit any file in it: `driver.py`, `law.py` and `truths.py` are hashed
  into every record, and `read.py` holds the rules that read them.

## Setup (shard K = 1, 2, 3 or 4, given by the coordinator)

```bash
cd /home/user/cleverly-tmle && git fetch origin claude/x158-f6-run && git checkout -B claude/x158-f6-run origin/claude/x158-f6-run
git rev-parse HEAD   # must start with dd485959
python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"   # skip if .venv already works
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-gkxxdp \
  && git checkout -B claude/x158-f6-acc-s$K origin/claude/project-thread-gkxxdp
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
J=$(nproc --all); echo "J=$J"
python -c "import platform,numpy,scipy,pandas,sklearn; print(platform.python_version(), numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__)"
```

Record `J` and the versions for the report. Always run with the venv active and the thread
variables exported.

## Smoke (about 3 minutes; the driver refuses chunks without it)

```bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance
mkdir -p $HOME/f6acc && python driver.py --smoke --out $HOME/f6acc > $HOME/f6acc-smoke.log 2>&1; tail -5 $HOME/f6acc-smoke.log
```

It must end with every check `PASS` and write `$HOME/f6acc/smoke/smoke_passed.json`. If any check
fails, stop and report the log tail to the row thread; launch nothing.

## Launch

```bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance
python driver.py --list-chunks 250 | awk -v k=$K '(NR-1)%4==k-1' > $HOME/f6acc-chunks.txt
wc -l $HOME/f6acc-chunks.txt   # 60 chunks
cat > $HOME/f6acc-run.sh <<EOF
#!/bin/bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance
source /home/user/cleverly-tmle/.venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
xargs -P $J -L1 sh -c 'python driver.py --cell "\$0" --start "\$1" --count "\$2" --out $HOME/f6acc' < $HOME/f6acc-chunks.txt && touch $HOME/f6acc.done
EOF
chmod +x $HOME/f6acc-run.sh
nohup $HOME/f6acc-run.sh > $HOME/f6acc.stdout.log 2>&1 &
echo $! > $HOME/f6acc.pid
```

Each chunk writes `$HOME/f6acc/<cell>/chunk_<start>_<count>.jsonl` and its `.ckpt`, one line
per finished fit.

## Checks and checkpoints

Write `$HOME/ckpt.sh` (pushes results to your shard branch; never to
`claude/project-thread-gkxxdp`) with `K` set in the shell:

```bash
cat > $HOME/ckpt.sh <<EOF
#!/bin/bash
set -e
R=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/results
for d in $HOME/f6acc/*/; do c=\$(basename \$d); [ "\$c" = smoke ] && continue; mkdir -p \$R/\$c; cp \$d/chunk_* \$R/\$c/ 2>/dev/null || true; done
cd /home/user/cleverly-beta-plans && git add -f external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/results && (git diff --cached --quiet || git commit -qm "X158-F6 acceptance shard $K checkpoints") && git push -q -u origin claude/x158-f6-acc-s$K
EOF
cat $HOME/ckpt.sh   # check: the shard number and the home path are filled in; $d, $c, $R are not
```

Each check is one call, with the
Bash tool's timeout at `3300000`:

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $HOME/f6acc.pid) \
  --log $HOME/f6acc.stdout.log --done-file $HOME/f6acc.done \
  --progress-cmd "cat $HOME/f6acc/*/chunk_*.ckpt 2>/dev/null | wc -l" \
  --checkpoint-cmd "bash $HOME/ckpt.sh" --checkpoint-every 60 --max-minutes 50
```

- `running`: call it again. `finished`: run `bash $HOME/ckpt.sh`, then report.
- `ckpt-failed`: run `bash $HOME/ckpt.sh` by hand and fix the push (a `commit_refs` failure:
  push the files with the GitHub REST git data API).
- Keepalive: the cloud machine restarts when the session sits idle and kills background jobs.
  Keep the session active for the whole run: call `wait_run.py` again each time it returns, never
  end the turn mid-run. If the long timeout is refused, use `--max-minutes 9` with timeout
  `600000` and say so in the report.
- `stopped`, or after any restart: if `$HOME/f6acc` is gone, restore it from your shard branch
  (`results/<cell>/` holds the chunk `.jsonl` and `.ckpt` files: copy each into
  `$HOME/f6acc/<cell>/`) and rerun the smoke step (it is cheap and re-creates the marker). Then
  relaunch with the same `nohup $HOME/f6acc-run.sh ...` line. Each chunk resumes from its
  `.ckpt`; finished chunks skip every fit. Never delete a `.ckpt`.
- A chunk that exits with `ValidityError`, "the run stops", or any other error: the driver
  stopped on purpose. Push what exists, do not relaunch, and report the `$HOME/f6acc.stdout.log`
  tail (the lines naming the cell and seed) to the row thread.

## Report

When `$HOME/f6acc.done` exists and the last push is in, send one report (no progress reports
before then) to the row thread "Implement X158-F6 dose-curve fix" with: shard K, the shard
branch and its last commit, the number of fit lines (`cat results/*/chunk_*.ckpt | wc -l`; 15,000
expected: 60 chunks of 250), wall time, `J`, and the versions recorded at setup.

Cleanup after the final push: `rm -rf $HOME/f6acc $HOME/f6acc-run.sh $HOME/f6acc-chunks.txt
$HOME/ckpt.sh $HOME/f6acc*.log $HOME/f6acc.pid $HOME/f6acc.done`.
