# X169-F2 runner brief: regenerate `survival-ctmle` on the F2 code

PRIORITY: fix study (audit row X169, gates release 0.2.11).

Placement: cloud, one unsharded runner. Cost from the smoke on the F2 head (10 replicates per
gated cell, 4 jobs): about 7 core-seconds per gated replicate for all three arms, so 11,200 gated
replicates are about 22 core-hours, and the 4,000 reported-cell replicates about 8 more: about
30 core-hours, 45 with margin, or about 8 to 11 hours on 4 cores.

Why: the selection-move comparison (`compare/comparison.md`, plans #1595) found the selection
differs between the old and new code on 188 of 30,400 records. The F2 plan's study-impact rule
says the study then regenerates on the new code. The design, cells, seeds, gates and red-cell
readings are unchanged: this is the declared run of the committed study at the F2 head.

Run-only. Do not change code, thresholds, seeds, cells or tests, and do not rerun to change a
result. Report once, at the end or on a failure you cannot recover from, to the thread
"Implement X169 survival C-TMLE fixes" (cmsg_01SGEzGjUnRawkmyRzYxJfL95Pn4k4gDb1qLEMZAaDHnsW).

Scratch: `/tmp/x169-regen` (output, checkpoints and logs; deleted after the results are pushed).

## Setup

Shell variables do not persist between Bash calls: every block below starts by setting `S`.

```bash
S=/tmp/x169-regen; HEAD_SHA=7d1beb65adc0e6790e6d823e91ed4a45f343f186
cd /home/user/cleverly-tmle && git fetch origin claude/project-thread-67n30p
git checkout -B claude/x169-f2-regen $HEAD_SHA && git push -u origin claude/x169-f2-regen
uv venv --python 3.13 && uv sync --locked --extra dev
mkdir -p $S
# checkpoint worktree on plans (never the tmle tree the run uses); FIRST launch only
cd /home/user/cleverly-beta-plans && git fetch origin main
git worktree add -f -B claude/x169-f2-regen-ckpt $S/ckpt origin/main
```

The declared run refuses a dirty tree or a HEAD that differs from its upstream, which is why the
branch is pushed before the run. `.venv` is ignored, so `uv sync` leaves the tree clean.

## Command

```bash
S=/tmp/x169-regen
cat > $S/run.sh <<'EOS'
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd /home/user/cleverly-tmle || exit 1
OUT=/tmp/x169-regen/out-$(date +%s)
echo $OUT > /tmp/x169-regen/last-out
rc=0
.venv/bin/python -m tests.canonical.survival_ctmle.regenerate --output $OUT --jobs $(nproc --all) || rc=$?
echo "exit $rc" > /tmp/x169-regen/EXIT
EOS
rm -f $S/EXIT
nohup bash $S/run.sh > $S/run.log 2>&1 &
echo $! > $S/pid
```

The driver checkpoints each replicate under `~/.cache/cleverly/runs/<key>/checkpoints`. Never
pass `--fresh`.

### After a restart

Redo the tmle part of Setup (same branch and HEAD; `uv sync` again if `.venv` is gone), but NOT
the `worktree add ... origin/main` line, which would reset the checkpoint branch. Instead:

```bash
S=/tmp/x169-regen; mkdir -p $S ~/.cache/cleverly
cd /home/user/cleverly-beta-plans && git fetch origin claude/x169-f2-regen-ckpt && git worktree prune
git worktree add -f -B claude/x169-f2-regen-ckpt $S/ckpt origin/claude/x169-f2-regen-ckpt
cat $S/ckpt/rows/X169/fixes/F2/regen-ckpt/runs.tgz.part-* > /tmp/runs.tgz
tar -C ~/.cache/cleverly -xzf /tmp/runs.tgz && rm /tmp/runs.tgz
```

Then relaunch the same Command. Each launch takes a new empty `--output`, and the driver reuses
the checkpoints (its `run.log` says what it reused).

## Keep the session active; checkpoints

Never end the turn mid-run: cloud runner machines restart when a session sits idle, killing
background jobs. Each check is one foreground call with the Bash timeout at `3300000`:

The checkpoint archives only the newest run key and splits it into 90 MB parts (GitHub's file
limit is 100 MB); it replaces the parts each time.

```bash
S=/tmp/x169-regen
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $S/pid) \
  --log $S/run.log --done-file $S/EXIT --max-minutes 50 --checkpoint-every 60 \
  --progress-cmd "tail -2 $S/run.log" \
  --checkpoint-cmd "D=$S/ckpt/rows/X169/fixes/F2/regen-ckpt && mkdir -p \$D && rm -f \$D/runs.tgz.part-* && K=\$(ls -t ~/.cache/cleverly/runs | head -1) && tar -C ~/.cache/cleverly -czf - runs/\$K | split -b 90m - \$D/runs.tgz.part- && du -sh \$D && cd $S/ckpt && git add -A -f rows/X169/fixes/F2/regen-ckpt && (git diff --cached --quiet || git commit -qm 'X169-F2 regen: checkpoint') && git push -q -u origin claude/x169-f2-regen-ckpt"
```

If the long timeout is refused, use `--max-minutes 9` with timeout `600000` and say so in the
report. If a push fails server-side ("commit_refs"), push through the REST git data API (plans
`guide/environment.md`).

## At the end

A gated study whose verdict fails still copies its artifacts into
`tests/canonical/survival_ctmle/` and then stops with the driver's error; commit them either way.

```bash
S=/tmp/x169-regen; cat $S/EXIT
cd /home/user/cleverly-tmle && git status --short
git add -A tests/canonical/survival_ctmle
git commit -m "X169-F2: regenerate survival-ctmle on the blocked censoring fit"
git push origin claude/x169-f2-regen
```

Do not open a PR. Report once: the exit code, the last 30 lines of the driver's `run.log`
(the copy in `tests/canonical/survival_ctmle/run.log`), the commit SHA, the cores and the wall
time. (The implementer, not the runner, then refreshes the method-evidence page and runs
the checks before merging this into the F2 PR.) Then remove the checkpoint worktree (`git worktree remove --force $S/ckpt`), delete the
`claude/x169-f2-regen-ckpt` branch on origin, and delete `/tmp/x169-regen`. Leave
`~/.cache/cleverly/runs` in place.
