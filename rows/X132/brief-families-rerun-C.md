# X132 Part C runner brief: full declared rerun of `learner_assessment_families` (2026-12-09)

PRIORITY: fix study (owed rerun: `tests/canonical/reruns-pending.md` row `learner_assessment_families`, Fix-21 fix 5, law CS; plus Part C's fold-wise grouping and members in the calibration check)

A declared rerun, unchanged in design, of the X130 Part D study `learner-assessment-families`
(`tests/canonical/learner_assessment_families/regenerate.py`) on the families PR's code. It
replaces the study's composite record (stage B and stage C targeted regenerations through
`family_regen.py`) with one producer. Design check: `study-review-families-rerun-C.md` (Opus
medium, "queue after fixes"; its fixes B1-B3 and S1-S6 are applied here). Mechanical: no design
judgment. Never change code, thresholds, seeds, tests or artifacts, never pass `--fresh`, never
rerun to change a result.

Why a full rerun, not law CS alone: Fix-21's censoring window moves every law CS fit (the owed
row), and the fold-wise grouping fix b3926b01 came after stage C, so the regenerated L1 and S keys
are stale too. Another targeted stage would stack a third composite on two stale ones. The
study's own declared run covers all of it and leaves no `family_regen/` composite.

## What is carried, and how a red cell is read

- **Carried unchanged as declared figures:** `SCREEN_RECORD` (screen at 42ffad19: ratios i 1.045,
  ii 10.88, iii 5.85, no candidate) and `PILOT_RECORD` (pilot at 1f2cac59: c1 40, c2 27, c3 27,
  g4 0.99997, separations ((40, 40), (0, 40))), with every count, seed (SEED 20271341) and bound
  (primary 0.01, property FAILURE_BOUND 0). Both were measured on older code. Re-piloting now
  would move thresholds after the X130 verdicts were seen, so it is excluded. The pilot's family
  pass product 0.986 describes the old code, not this run.
- **Red-cell rule (X130, `regenerate.py:58-64`):** a red gate goes to diagnosis and a report to
  Eric. No revert to the old artifacts, no further rerun to clear it.
- **Cells most exposed to the new code:** G7a (cap c2 on the P-gSL-CS family flag, which runs
  through the censoring fit), G6 (separation), G5 (oracle CS), and every printed `__slope` cell
  (calibration feeds no gate).

## Runners

Four runners, one shard each. The coordinator names the runner's shard number `n` (1, 2, 3 or
4) when it starts the runner. **Before running anything, replace every `<n>` in the blocks below
with that number**, so every path is literal (shell variables do not carry between commands).
Report to the row thread "X132 inverse-weight calibration" (thread of row X132).

**Run commit (all shards):** cleverly-tmle `a21bc432a81c69f93e0ce24aa61e88ce0c98767e` (families
PR #1118's declared Part C code), frozen by the row thread as branch `claude/x132-lafam-run`
(already pushed). Never move that branch. Later #1118 commits touch only tests and docs.

| shard | first stdout line | keys | work at declared seconds | wall on 4 cores |
| --- | --- | --- | --- | --- |
| 1 | `shard 1/4: 4239 keys into /tmp/lafam-s1/out` | 4,239 property | about 17.3 CPU-h | about 5-7 h |
| 2 | `shard 2/4: 4236 keys into /tmp/lafam-s2/out` | 4,236 property | about 17.3 CPU-h | about 5-7 h |
| 3 | `shard 3/4: 4239 keys into /tmp/lafam-s3/out` | 4,239 property | about 17.3 CPU-h | about 5-7 h |
| 4 | `shard 4/4: 5236 keys into /tmp/lafam-s4/out` | 4,236 property + 1,000 primary | about 17.4 CPU-h | about 5-7 h |

The keys column is the progress denominator: one checkpoint file per finished key under
`/tmp/lafam-s<n>/out/checkpoints/`. Total 16,950 property keys plus 1,000 primary draws, about
69.4 CPU-h at the declared seconds per fit (ladder 51.8, direct 8.3, drift 5.3, history 2.0,
oracle 1.9, primary 0.09). The X130 run of the same design took 7,043 to 8,183 s of wall per
shard on 4 cores (about 33 CPU-h in all). Measured on this code: see "Smoke" below.

Placement: cloud (guide/studies.md "Where a study runs"): the local slot holds X141's selective
run (about 25 h) and every shard finishes in the cloud within 8 h.

**Scratch:** `/tmp/lafam-s<n>/` (output, logs, env file), `/tmp/lafam-ckpt` (checkpoint
worktree), `/tmp/lafam-restore`, `~/.cache/cleverly/runs/learner-assessment-families/`. Delete
all after the final checkpoint is pushed and the row thread confirms receipt.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/x132-lafam-run
git checkout -B claude/x132-lafam-run --track origin/claude/x132-lafam-run
test "$(git rev-parse HEAD)" = a21bc432a81c69f93e0ce24aa61e88ce0c98767e || echo "STOP: wrong HEAD"
test "$(git rev-parse HEAD)" = "$(git rev-parse @{u})" || echo "STOP: HEAD is not its upstream"
test -z "$(git status --porcelain)" || echo "STOP: tree not clean"
```

```bash
mkdir -p /tmp/lafam-s<n>
# The \$(nproc --all) escape is intended: JOBS is computed when env.sh is sourced.
cat > /tmp/lafam-s<n>/env.sh <<ENV
cd /home/user/cleverly-tmle
i=<n>; J=s<n>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
export JOBS=\$(nproc --all)
ENV
source /tmp/lafam-s<n>/env.sh
uv sync --locked --extra dev --python 3.13.14        # never `uv lock` or upgrade
test -z "$(git status --porcelain)" || echo "STOP: tree not clean after uv sync"
test "$(git rev-parse HEAD)" = a21bc432a81c69f93e0ce24aa61e88ce0c98767e || echo "STOP: wrong HEAD"
.venv/bin/python -c "import cleverly; print(cleverly.__file__)"   # this checkout's src/
.venv/bin/python -c "from tests.canonical.regenerate import python_versions; print(python_versions())"
nproc --all
```

Any `STOP` line: stop and report it; do not work around it. Keep the `python_versions` line for
the report: the run key holds the Python and library patch versions, and shards with different
versions cannot merge.

## Run

```bash
source /tmp/lafam-s<n>/env.sh
nohup .venv/bin/python -m tests.canonical.learner_assessment_families.regenerate \
  --shard <n>/4 --output /tmp/lafam-s<n>/out --jobs $JOBS > /tmp/lafam-s<n>/out.stdout.log 2>&1 &
echo $! > /tmp/lafam-s<n>/run.pid
```

A minute later, `head -1 /tmp/lafam-s<n>/out.stdout.log` must match the table's first stdout
line; if the key count differs, stop and report. The driver refuses a dirty or unpushed tree and
any thread variable other than 1; a refusal is a setup error: fix the setup, not the code.

## Keepalive

Keep the session active for the whole run: a foreground check every 3 to 5 minutes, never end
the turn mid-run (an idle cloud session restarts and kills background jobs). Each check:

```bash
P=$(cat /tmp/lafam-s<n>/run.pid); kill -0 $P 2>/dev/null && echo alive || echo stopped
find /tmp/lafam-s<n>/out/checkpoints -type f -not -name '*.tmp' 2>/dev/null | wc -l   # of the table's keys
tail -1 /tmp/lafam-s<n>/out.stdout.log
```

After the first hour, extrapolate the finish from the checkpoint count; if the shard is on track
to take more than 1.5 times the table's wall, tell the row thread once and keep going. A Python
traceback stops the run: report it, patch nothing.

## Checkpoints, pushes and resume

`/tmp/lafam-s<n>/out/` may hold only `shard.json`, `checkpoints/` and `run.log`; anything else is
a setup error to report. At least every 30 minutes and when the shard finishes, push one tarball
of the shard's output and its stdout log to `claude/x132-lafam-ckpt` from the second worktree
(never commit into the running tree). Each shard pushes its own file, so concurrent pushes only
need a rebase:

```bash
cd /home/user/cleverly-tmle
C=/tmp/lafam-ckpt
if [ ! -d $C ]; then
  git worktree prune
  if git ls-remote --exit-code origin claude/x132-lafam-ckpt >/dev/null; then
    git fetch origin claude/x132-lafam-ckpt
    git worktree add $C -B claude/x132-lafam-ckpt origin/claude/x132-lafam-ckpt
  else
    git worktree add --no-track $C -B claude/x132-lafam-ckpt origin/claude/x132-lafam-run
  fi
fi
mkdir -p $C/run
tar czf $C/run/s<n>.tgz --exclude='*.tmp' --warning=no-file-changed --warning=no-file-removed -C /tmp/lafam-s<n> out out.stdout.log
echo "tar exit $?"    # 1 is expected while the run writes; 2 is an error: report it
cd $C && git add -f run/s<n>.tgz && git commit -qm "X132 lafam s<n> checkpoint $(find /tmp/lafam-s<n>/out/checkpoints -type f | wc -l) keys" \
  && { git push -q origin claude/x132-lafam-ckpt || { git pull -q --rebase origin claude/x132-lafam-ckpt && git push -q origin claude/x132-lafam-ckpt; }; }
cd /home/user/cleverly-tmle
```

If `git push` fails server-side ("commit_refs"), push the tarball through the REST git data API
(plans guide `environment.md`, cloud sessions). If the tarball passes 95 MB, split it into 90 MB
parts (`split -b 90m`) and commit the parts.

**After a restart:** redo Setup (both blocks), then restore and resume:

```bash
cd /home/user/cleverly-tmle
C=/tmp/lafam-ckpt
git worktree prune
git fetch origin claude/x132-lafam-ckpt
[ -d $C ] || git worktree add $C -B claude/x132-lafam-ckpt origin/claude/x132-lafam-ckpt
cd $C && git reset -q --hard origin/claude/x132-lafam-ckpt && cd /home/user/cleverly-tmle
rm -rf /tmp/lafam-restore && mkdir -p /tmp/lafam-restore
tar xzf $C/run/s<n>.tgz -C /tmp/lafam-restore
rm -rf /tmp/lafam-s<n>/out && mv /tmp/lafam-restore/out /tmp/lafam-s<n>/out
find /tmp/lafam-s<n>/out/checkpoints -type f | wc -l
```

Then run the Run block again into the same `--output`. It resumes from the finished keys. If the
driver refuses the folder under another key, stop and report. Never `--fresh`.

## When it finishes

The last stdout line is `shard <n>/4 wrote /tmp/lafam-s<n>/out; complete: True`, and
`/tmp/lafam-s<n>/out/shard.json` holds `"complete": true` and the table's key count. Push the
final checkpoint (its commit message carries the full key count). Do not merge, do not open a PR.

Report once, at the end (or on a failure):

- exit code and the first and last 20 lines of stdout;
- from `shard.json`: `complete`, `keys`, `seconds`, `head`;
- `nproc --all` and the `python_versions` line from Setup;
- the checkpoint commit on `claude/x132-lafam-ckpt`.

## Merge (row thread, not a runner)

The row thread merges once all four shards report complete with equal `python_versions` and head
`a21bc432a8`. In a worktree on `claude/x132-lafam-run` at `a21bc432a8` (clean tree, HEAD =
`@{u}`, the same interpreter and `uv sync --locked`, all five thread variables at 1), it restores
the four tarballs and runs `regenerate --output <dir> --jobs <n> --merge <s1/out> .. <s4/out>`.
The merge fits nothing; it publishes into `tests/canonical/learner_assessment_families/` of that
tree and exits non-zero after the copy if a gate is red. The row thread commits only that
directory on `claude/x132-lafam-run`, pushes, brings the directory to the families PR branch, and
registers per `study-review-families-rerun-C.md` section 6 (delete `family_regen/`, retire the
`reruns-pending.md` row and its pending notes, rewrite the evidence page, compare gates with
X130).

## Smoke

Property smoke at `a21bc432a8` (`regenerate --property-smoke 0.01`, one job, row thread's cloud
session, 31 min wall, 2026-12-09): every group of the declared run fitted; the only failure is
the smoke's injected one (it exercises the failure accounting); the primary smoke wrote its rows.
Seconds per fit times the declared counts gives about 39.8 CPU-h (ladder 25.7, direct 7.0, drift
4.2, history 1.9, oracle 1.0, history_small 0.06), below the declared 69.4 CPU-h. One or two
fits per group, so the figure is rough; the table's 5-7 h wall per shard stands. No stop rule is
triggered: counts never change, and the budget is a cost estimate, not a gate.
