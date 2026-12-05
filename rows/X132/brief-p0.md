# X132 P0 runner brief (2026-12-03, rev 3)

Pilot P0 of `inverse-weight-calibration` (plan rev 13.1, section 5.2). Not a registered or declared
run: no run guard, no `regenerate.py`. Mechanical; no design judgment. Rev 3 reruns the whole pilot
at the commit that implements plan revs 9-13 (the exact redraw reference, and the new
`iw-L1-large` group that measures the large-call fallback 10,000 times at n = 10^5). The plan needs
only P0-c and P0-d new, but the reference change moves every inverse-weight reading and the summary
reads all groups from one records file, so every group runs again on the same seeds; it is about
3 to 4 CPU-hours. It goes to new branches (`claude/x132-p0b`, `claude/x132-p0b-ckpt`); the rev 8
results stay on `claude/x132-p0`.

**Report to:** the row thread "Deliver roadmap row X132". **Never** change code, thresholds,
seeds, laws or tests, and never rerun anything to change a result. A traceback stops the run:
report it to the row thread, do not patch.

**Placement.** One cloud runner, 4 vCPU (local queue not needed: Python only, no R).
Work, measured on a 4-vCPU cloud machine at the commit below (smoke, 8 keys a group, 4 workers,
seconds per key): fit-large 1.8 (2,000 keys), fit-LH 1.9 (300), bal-L0 0.5 (2,000), fit-L0-logit
0.6 (500), fit-L2 0.6 (300), fit-L0-oracle 0.4 (1,000), fit-L1 0.12 (1,500), member-alone groups
including iw-L1-large about 0.12 (38,000 keys), population part under a minute. Total about 3 to 4
CPU-hours, about 1 hour on 4 cores, plus about 1 hour to set up and push. Not sharded (the command takes `--shard i/k`; each
shard into its own `$O`, then one `merge` over all directories).

## Shell variables

Environment variables do not survive from one Bash call to the next (`cd` does). Every block below
starts with its own variables line; run each block in one call.

## Setup

`claude/x132-p0` and `claude/x132-p0-ckpt` hold the rev 8 run: do not touch them. This run creates
`claude/x132-p0b` (and `claude/x132-p0b-ckpt` at the first checkpoint). Never force-push or reset
an existing remote branch.

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x132-p0b a391964d6d12ad837d57674fb52466ca39a999e0   # from claude/project-thread-nzzhpp
git push -u origin claude/x132-p0b
test -z "$(git status --porcelain)" || { echo "tree dirty: stop"; exit 1; }
mkdir -p /tmp/x132-p0/run      # outside the repo; stdout goes beside it, never into it
```

## Run: three parts, in this order

The `fits` part reads `pop-L2`'s chunk (P0-f's chosen interaction) from `$O` and refuses
without it, so run the parts one after another, each to completion. Launch each part with this
block, setting `PART` to `population`, then `alone`, then `fits`:

```bash
cd /home/user/cleverly-tmle
PART=population
O=/tmp/x132-p0/run; P=tests.studies.inverse_weight_calibration_pilot; J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
nohup .venv/bin/python -m $P run --output $O --jobs $J --part $PART >> $O.stdout.log 2>&1 &
echo $! > $O.pid
```

Start the next part only when the process has exited and `run.log`'s last line reads
`finished part=population 4/4`, then `finished part=alone 316/316`. The run is done when it reads
`finished part=fits 226/226`.

Chunk counts: population 4 (one key each; `pop-L2` is the slowest), alone 316 (iw 56, iw-L1-large 100, balance 160), fits 226.

**Keepalive.** Cloud machines restart when a session sits idle. Keep the session active for the
whole run with foreground sleep-and-check polling every 3 to 5 minutes; never end the turn
mid-run. Each check prints one line:

```bash
O=/tmp/x132-p0/run
kill -0 $(cat $O.pid) 2>/dev/null && echo alive || echo stopped; ls $O/chunks | wc -l; tail -1 $O/run.log
```

`run.log` lines read `done <k>/<total> <group> <first>-<stop> <seconds>s`.

## Checkpoints, pushes and resume

- Each finished chunk is `$O/chunks/<group>__<first>-<stop>.parquet`, written atomically.
- At least hourly and after each finished part, push one tarball of the chunks and `run.log` to
  `claude/x132-p0b-ckpt` from a second worktree (never commit into the running tree). The first
  push creates the branch from the run branch; every later push and restore builds on
  `origin/claude/x132-p0b-ckpt` and never resets it:

  ```bash
  cd /home/user/cleverly-tmle
  O=/tmp/x132-p0/run; C=/tmp/x132-ckpt
  if [ ! -d $C ]; then
    git worktree prune
    if git ls-remote --exit-code origin claude/x132-p0b-ckpt >/dev/null; then
      git fetch origin claude/x132-p0b-ckpt
      git worktree add $C -B claude/x132-p0b-ckpt origin/claude/x132-p0b-ckpt
    else
      git worktree add --no-track $C -B claude/x132-p0b-ckpt origin/claude/x132-p0b
    fi
  fi
  mkdir -p $C/p0
  tar czf $C/p0/chunks.tgz --exclude='*.tmp' --warning=no-file-changed --warning=no-file-removed -C $O chunks run.log
  echo "tar exit $?"    # 1 is expected while the run writes; 2 is an error: report it
  cd $C && git add -f p0 && git commit -qm "X132 P0 checkpoint $(ls $O/chunks | wc -l) chunks" && git push -q origin claude/x132-p0b-ckpt
  ```

  Post each push's commit to the row thread. If `git push` fails server-side ("commit_refs"),
  push the tarball through the REST git data API (guide `environment.md`, cloud sessions).
- After a restart, restore and resume:

  ```bash
  cd /home/user/cleverly-tmle
  O=/tmp/x132-p0/run; C=/tmp/x132-ckpt
  git worktree prune
  git fetch origin claude/x132-p0b-ckpt
  git worktree add $C -B claude/x132-p0b-ckpt origin/claude/x132-p0b-ckpt
  mkdir -p $O && tar xzf $C/p0/chunks.tgz -C $O && ls $O/chunks | wc -l
  ```

  Then check `git status -s` prints nothing and run the Run block of the unfinished part into the
  same `$O`. It skips every finished chunk (its log line reads
  `start part=<part> ... todo=<remaining> of <total>`).

## Finish

Once the `fits` process has exited (`kill -0` fails) and `run.log` reads `finished part=fits 226/226`:

```bash
cd /home/user/cleverly-tmle
O=/tmp/x132-p0/run; P=tests.studies.inverse_weight_calibration_pilot; export PYTHONPATH=.
.venv/bin/python -m $P merge --output /tmp/x132-p0/merged $O
.venv/bin/python -m $P summary --output /tmp/x132-p0/merged
```

`merge` refuses a missing or doubled chunk; `summary` writes
`/tmp/x132-p0/merged/p0-summary.json` (every gate read by code) and prints one line with the
decisions (L1 interaction, sigma_b, L2 interaction, the redraw size and the S1N form) and the stop list. Nothing is running
now, so finish in the main tree (`/home/user/cleverly-tmle`, on `claude/x132-p0b`; a second
worktree cannot check that branch out): copy `p0-summary.json` to
`tests/studies/inverse_weight_calibration_p0.json` (the committed artifact path the design test
reads) and `p0-records.parquet`, `run.log`, `$O.stdout.log` to `p0/`; commit, push, and report
the commit and the printed line to the row thread. Do not edit any other file, do not open a PR;
the row thread reads the gates and writes the declaration.
