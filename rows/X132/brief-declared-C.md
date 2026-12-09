# X132 Part C declared-run runner brief (2026-12-09, rev 1)

Three declared runs at one commit, all through the sharded declared-run form
(`tests/canonical/sharded_run.py`). Mechanical; no design judgment.

| study | driver module (`R`) | shards (`K`) | keys per shard | declaration |
| --- | --- | --- | --- | --- |
| C: `inverse-weight-calibration-families` | `tests.canonical.inverse_weight_calibration_families.regenerate` | 4 | 10,750 (shard 4: 11,750 with the primary phase) | `declared-C.md` rev 2 (study review C remediated) |
| A: `inverse-weight-calibration` (full rerun) | `tests.canonical.inverse_weight_calibration.regenerate` | 4 | 27,375 (shard 4 adds the primary phase's 1,000) | Part A's declaration, unchanged; rerun because the fold fix moves its learned groups (`declared-C.md` section 6) |
| B: `inverse-weight-calibration-longitudinal` (full rerun) | `tests.canonical.inverse_weight_calibration_longitudinal.regenerate` | 6 | 20,672 / 20,670 / 20,658 / 20,672 / 20,670 / 20,658 (shard 6 adds 1,000 primary) | `declared-B.md` rev 2.1, unchanged; rerun as A |

If the container has no `.venv`, create it with `uv sync --extra dev --extra study` (changes no
repo file).

**Commit:** `7f60fe2863` (full sha below, on `claude/project-thread-ht43c5`). **Branches:** the run
creates `claude/x132-partc-run` (the runs and their results) and `claude/x132-partc-run-ckpt`
(checkpoint tarballs only). Never force-push or reset an existing remote branch. Runners may
commit and push results to `claude/x132-partc-run`, and checkpoints to
`claude/x132-partc-run-ckpt`; open no PR.

**Report to:** the row thread "Finish X132 Part C" (the thread that wrote this brief). **Never**
change code, thresholds, seeds, laws or tests, and never rerun anything to change a result. A
traceback, a refusal, or a red cell stops nothing that has already been decided: report it to the
row thread with the log tail, do not patch, do not rerun. A gated study whose verdict fails still
publishes its run (the merge copies the artifacts, then exits with the driver's error): commit
and push it as below and report. Report once when your job finishes or fails, not per checkpoint.

**Scratch:** `/tmp/x132c-run`, `/tmp/x132c-ckpt` (the checkpoint worktree). Delete both at the end
of the job, after the final pushes (`git worktree remove --force /tmp/x132c-ckpt; rm -rf
/tmp/x132c-run`). Never write to `/mnt/project-files`.

## Placement and work

Cloud, Python only (no R, no container). **Ten runners, 4 vCPU each**, in parallel:

| runner | job | work | wall on 4 cores |
| --- | --- | --- | --- |
| 1 to 4 | study C shard `i/4`, then study A shard `i/4` | C about 12.5 CPU-h a shard (probe medians), A about 2.25 | about 4 to 5 h |
| 4 also | after all C shards and all A shards are complete: the C merge, then the A merge | fits nothing | minutes |
| 5 to 10 | study B shard `j/6` (runner 5 takes shard 1, ..., runner 10 shard 6) | about 20 CPU-h a shard | about 5 to 8 h |
| 10 also | after all six B shards are complete: the B merge | fits nothing | minutes |

Each key's checkpoint is about 1 KB, so a shard's tarball is tens of MB. If a tarball exceeds
90 MB, split it (`split -b 90m`) and restore with `cat ... | tar xz`; report that you did.

**The run guard** (refuses before fitting): a clean tree, `HEAD` equal to its pushed upstream,
`cleverly` imported from this tree's `src`, and every thread variable (`OMP_NUM_THREADS`,
`OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS`, `NUMEXPR_NUM_THREADS`) equal
to 1. So never commit into the running tree: checkpoints go through a second worktree. All shards
of a study must run at the same commit; the merge refuses otherwise.

## Shell variables

Environment variables do not survive from one Bash call to the next (`cd` does). Every block below
starts with its own variables line; run each block in one call. Set, for the shard at hand:
`S` (study letter `C`, `A` or `B`), `R` (its driver module from the table), `K` (its shard count)
and `I` (the shard index).

## Setup (each runner)

```bash
cd /home/user/cleverly-tmle
git fetch origin
if git ls-remote --exit-code origin claude/x132-partc-run >/dev/null; then
  git checkout -B claude/x132-partc-run origin/claude/x132-partc-run
else
  git checkout -B claude/x132-partc-run 7f60fe2863cbad36234ddfbc410e86f92651a0e8
  git push -u origin claude/x132-partc-run
fi
git branch --set-upstream-to=origin/claude/x132-partc-run
test "$(git rev-parse HEAD)" = "7f60fe2863cbad36234ddfbc410e86f92651a0e8" || { echo "wrong commit: stop"; exit 1; }
test -z "$(git status --porcelain)" || { echo "tree dirty: stop"; exit 1; }
mkdir -p /tmp/x132c-run      # outside the repo
```

## Run one shard

```bash
cd /home/user/cleverly-tmle
S=C; R=tests.canonical.inverse_weight_calibration_families.regenerate; K=4; I=1
O=/tmp/x132c-run/$S-shard-$I; J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
nohup .venv/bin/python -m $R --output $O --jobs $J --shard $I/$K >> $O.stdout.log 2>&1 &
echo $! > $O.pid
```

The first stdout line reads `shard $I/$K: <keys> keys into $O`, with the count from the table. The
shard is done when the process has exited, stdout's last line reads `shard $I/$K wrote $O;
complete: True`, and `$O/shard.json` has `"complete": true`. `complete: False`, or a traceback,
stops the runner: report it.

**Keepalive.** Cloud machines restart when a session sits idle, killing background jobs. Keep the
session active for the whole run with foreground sleep-and-check polling (one check every 3 to 5
minutes, or `tools/wait_run.py`-style long blocking checks of at most 10 minutes); never end the
turn mid-run. Each check prints one line:

```bash
S=C; I=1; O=/tmp/x132c-run/$S-shard-$I
kill -0 $(cat $O.pid) 2>/dev/null && echo alive || echo stopped; find $O/checkpoints -type f -name '*.pkl.gz' | wc -l; tail -1 $O.stdout.log
```

## Checkpoints, pushes and resume

- Each finished key is one file under `$O/checkpoints/`, written atomically.
- At least every 30 minutes and when the shard finishes, push one tarball of the shard's output
  and its stdout log to `claude/x132-partc-run-ckpt` from the second worktree (never commit into
  the running tree). Each shard pushes its own file, so concurrent pushes only need a rebase:

  ```bash
  cd /home/user/cleverly-tmle
  S=C; I=1; O=/tmp/x132c-run/$S-shard-$I; C=/tmp/x132c-ckpt
  if [ ! -d $C ]; then
    git worktree prune
    if git ls-remote --exit-code origin claude/x132-partc-run-ckpt >/dev/null; then
      git fetch origin claude/x132-partc-run-ckpt
      git worktree add $C -B claude/x132-partc-run-ckpt origin/claude/x132-partc-run-ckpt
    else
      git worktree add --no-track $C -B claude/x132-partc-run-ckpt origin/claude/x132-partc-run
    fi
  fi
  mkdir -p $C/run
  tar czf $C/run/$S-shard-$I.tgz --exclude='*.tmp' --warning=no-file-changed --warning=no-file-removed -C /tmp/x132c-run $S-shard-$I $S-shard-$I.stdout.log
  echo "tar exit $?"    # 1 is expected while the run writes; 2 is an error: report it
  cd $C && git add -f run/$S-shard-$I.tgz && git commit -qm "X132 C run $S shard $I checkpoint $(find $O/checkpoints -type f | wc -l) keys" \
    && { git push -q origin claude/x132-partc-run-ckpt || { git pull -q --rebase origin claude/x132-partc-run-ckpt && git push -q origin claude/x132-partc-run-ckpt; }; }
  ```

  If `git push` fails server-side ("commit_refs"), push the tarball through the REST git data API
  (plans guide `environment.md`, cloud sessions).
- After a restart, restore and resume:

  ```bash
  cd /home/user/cleverly-tmle
  S=C; I=1; C=/tmp/x132c-ckpt
  git worktree prune
  git fetch origin claude/x132-partc-run-ckpt
  git worktree add $C -B claude/x132-partc-run-ckpt origin/claude/x132-partc-run-ckpt
  mkdir -p /tmp/x132c-run && tar xzf $C/run/$S-shard-$I.tgz -C /tmp/x132c-run && find /tmp/x132c-run/$S-shard-$I/checkpoints -type f | wc -l
  ```

  Then check `git status -s` prints nothing and `HEAD` is the commit above, and run the Run block
  again into the same `$O`. It resumes from the finished keys. Never pass `--fresh` to a shard
  that holds finished keys.

## Merges and finish

Runner 4 merges C, then A; runner 10 merges B. Wait until every shard of the study has pushed its
final tarball (its commit message carries the full key count from the table). Then, for study `S`
with `K` shards, restore all of them and merge:

```bash
cd /home/user/cleverly-tmle
S=C; R=tests.canonical.inverse_weight_calibration_families.regenerate; K=4; C=/tmp/x132c-ckpt; J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
cd $C && git pull -q origin claude/x132-partc-run-ckpt && cd /home/user/cleverly-tmle
for i in $(seq 1 $K); do tar xzf $C/run/$S-shard-$i.tgz -C /tmp/x132c-run; done
for i in $(seq 1 $K); do grep -q '"complete": true' /tmp/x132c-run/$S-shard-$i/shard.json || { echo "shard $i incomplete: stop"; exit 1; }; done
test -z "$(git status --porcelain)" || { echo "tree dirty: stop"; exit 1; }
.venv/bin/python -m $R --output /tmp/x132c-run/$S-merged --jobs $J \
  --merge $(for i in $(seq 1 $K); do printf '/tmp/x132c-run/%s-shard-%s ' $S $i; done) \
  2>&1 | tee /tmp/x132c-run/$S-merge.stdout.log
```

The merge refuses unless every shard is complete, ran at this commit under this run's key, and
the shards hold every key once. It fits nothing: it joins the checkpoints, writes the artifacts,
the manifest and `run.log`, and copies them into the study's `tests/canonical/<study>/`
directory. It exits non-zero if a gated cell is red, after the copy.

**Finish in the main tree** (on `claude/x132-partc-run`, nothing else running in this tree):
commit everything the merge wrote into that study's directory, and nothing else:

```bash
cd /home/user/cleverly-tmle
D=tests/canonical/inverse_weight_calibration_families   # A: inverse_weight_calibration; B: inverse_weight_calibration_longitudinal
git status -s                       # only paths under $D/
git add $D
git commit -m "X132 declared run of $(basename $D) at 7f60fe2863"
git pull -q --rebase origin claude/x132-partc-run && git push origin claude/x132-partc-run
```

The other runner's merge may have pushed first; the rebase only adds its directory. If
`git status` shows a path outside `$D`, stop and report. Do not edit any file, do not open a PR.

Report to the row thread once per merge: the results commit, the merge's last stdout lines,
`gates.csv` (each cell's count, rate, bound and verdict), and each shard's `seconds` from
`shard.json`.
