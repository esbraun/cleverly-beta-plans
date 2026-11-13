# PRIORITY: fix study. Runner brief: `asymmetric-wald` (Fix-3 PR 3)

Run exactly this brief. No design judgment: do not change code, thresholds, seeds, tests or
artifacts, and never rerun to change a result. Report back to the Fix-3 thread ("Fix small-strata
Wald intervals") through the coordinator when done or blocked.

**The held-out laws D1, D2, C1, C2 and C3 have never been fitted.** Only step 2 fits them, once.
Step 1 fits none of them by construction. If step 1 fails, STOP: do not start step 2, and report
to the Fix-3 thread. A crash after step 2 starts would leave held-out fits in the checkpoints and
make any fix a post-look commit.

## Commit

The declaration commit is `cd4ac53c225ae8208efd9b8b1bb63a2f5d4a67d4` on branch `claude/fix3-pr3` (pushed 2026-11-13). It
supersedes `65f052eb`, whose step 1 stopped (no held-out law fitted); no design number changed.
Every command below runs at that commit, not at a later one.

## Machine and keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run: start each long command in the background with its log
redirected to a file, then poll in the foreground (sleep a few minutes, check the log and the
process), and never end your turn mid-run. After any restart, relaunch with the same command
(below); the checkpoints resume the unfinished replicates.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/fix3-pr3
git checkout claude/fix3-pr3
git reset --hard cd4ac53c225ae8208efd9b8b1bb63a2f5d4a67d4   # local only; the run guard needs HEAD == pushed upstream
git status -s                         # must be empty
git rev-parse HEAD origin/claude/fix3-pr3   # both cd4ac53c225ae8208efd9b8b1bb63a2f5d4a67d4 (if origin moved on, see below)
uv venv --python 3.13 && uv pip install -e ".[dev,docs]"   # skip if .venv exists and imports work
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

If `origin/claude/fix3-pr3` is ahead of `cd4ac53c225ae8208efd9b8b1bb63a2f5d4a67d4`, check out a new local
branch `fix3-run-aw` at `cd4ac53c225ae8208efd9b8b1bb63a2f5d4a67d4`, push it as `fix3-run-aw`
(`git push -u origin fix3-run-aw`), and run from it so HEAD equals its pushed upstream.

## Step 1: the two smokes (non-held-out only; seconds to a few minutes)

Run every command from the repository root with `python -u -m` (a script path fails with
`ModuleNotFoundError: No module named 'tests'`).

```bash
SMOKE=/tmp/fix3-aw-smoke-2     # new empty directories outside the repo
SMOKE2=/tmp/fix3-aw-smoke2-2
.venv/bin/python -u -m tests.canonical.asymmetric_wald.regenerate --replicates 3 --output $SMOKE --jobs $(nproc --all) > /tmp/fix3-aw-smoke-2.log 2>&1; echo "exit $?"
.venv/bin/python -u -m tests.canonical.asymmetric_wald.smoke --output $SMOKE2 --jobs $(nproc --all) > /tmp/fix3-aw-smoke2-2.log 2>&1; echo "exit $?"
```

- The first is the driver smoke. With `--replicates 3` the driver fits only the primary scenario
  (`boundary_v2`, a diagnosis law) and writes empty property files; it fits no held-out law.
  Pass: exit 0 and a `manifest.json` in `$SMOKE`.
- The second drives the real post-fit path (fits, failure records, stamp, accounting, corrected
  summary, falsifier hook) on the nine non-held-out groups at 400 replicates each, with one
  `ho_hurdle` replicate made to raise on purpose. It refuses any held-out group. Pass: exit 0 and
  `smoke passed` as its last line. About 2 minutes on 4 cores.

If either exits non-zero, or a traceback appears in either log: **STOP.** Do not run step 2. Report
to the Fix-3 thread the failing command, its exit status and the last 40 lines of its log. Move
anything either smoke wrote inside the repository out of the tree (`git status -s` must be
empty). Smoke outputs are disposable; never commit them.

## Step 2: the declared run

```bash
git status -s   # must be empty
OUT=/tmp/fix3-aw-out-1   # a new empty directory outside the repo; use -2, -3 ... on each relaunch
mkdir -p $OUT
nohup .venv/bin/python -u -m tests.canonical.asymmetric_wald.regenerate --output $OUT --jobs $(nproc --all) > /tmp/fix3-aw-run-1.log 2>&1 &
echo $! > /tmp/fix3-aw.pid
```

A declared run accepts only `--output`, `--jobs` and `--fresh`. Never pass `--fresh` (it discards
checkpoints) and never pass `--replicates`. Expected wall time: about 15 minutes on 4 cores (about
0.8 CPU-hours, ±50%; the held-out groups were not timed, since timing them would fit them).
Budget cap: 12 CPU-hours; if the run passes it, stop and report.

Poll: `ps -p $(cat /tmp/fix3-aw.pid)`, `tail -n 5 /tmp/fix3-aw-run-1.log` (in a separate command,
never piped from the run). On exit, check the exit status in the log's last lines. A non-zero
exit after the manifest exists (a red gated row) still publishes the run: that is a result, not a
failure of the run. Record it as is.

### Relaunch after a stop

1. The run may have written primary artifacts into `tests/canonical/asymmetric_wald/` before its
   property phase ended, and the run key hashes the tree. Move any untracked or modified files
   there out of the tree (`git status -s`, then move them to `/tmp/fix3-aw-stale-<n>/`), and check
   `git status -s` is empty.
2. Relaunch with the same command and a new empty `--output` directory and log name.
3. Confirm the log reports reusing cached replicates (checkpoints under
   `~/.cache/cleverly/runs/asymmetric-wald/<key>/checkpoints`).

A crash with a traceback (not a red verdict) after the property phase started: do not patch
anything. Stop and report the traceback to the Fix-3 thread.

## Results

After the run exits with a manifest, it copies its artifacts into
`tests/canonical/asymmetric_wald/`. The publish step now copies the property failure files too
(`property-failures.csv`, `property-failure-accounting.csv`, `property-failure-witnesses.parquet`).
If any of the three is in `$OUT` but not in `tests/canonical/asymmetric_wald/`, copy it by hand.

Expected written files: `replicates.parquet`, `summary.csv`, `equivalence.csv`,
`performance-tests.csv`, `property-replicates.parquet`, `properties.csv`, `falsifiers.csv`,
`primary-shipped.csv`, `manifest.json`, `run.log` (plus the three failure files when a property
fit failed; H2 is expected to lose about 6 fits).

Check the manifest hashes against the committed files:

```bash
.venv/bin/python - <<'EOF'
import hashlib, json, pathlib
here = pathlib.Path("tests/canonical/asymmetric_wald")
named = json.loads((here / "manifest.json").read_text())["sha256"]
for name, recorded in sorted(named.items()):
    path = here / name
    got = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else "missing"
    print(("OK  " if got == recorded else "BAD ") + name)
skip = {"manifest.json", "run.log", "regenerate.py", "smoke.py", "__init__.py", "__pycache__"}
for path in sorted(here.iterdir()):
    if path.name not in skip and path.name not in named:
        print("UNNAMED " + path.name)
EOF
```

Every artifact the manifest names must print `OK`. Any `BAD` or `UNNAMED` line: stop and report,
do not edit the manifest.

Commit every file the run wrote under `tests/canonical/asymmetric_wald/`, with message
"Record the asymmetric-wald declared run" and these trailers:

```
Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
```

(plus the Claude-Session trailer your harness gives). Push to the branch you ran from
(`claude/fix3-pr3`, or `fix3-run-aw`). If `git push` fails server-side
("commit_refs"), push the files with the GitHub `push_files` tool. Do not open a PR.

## Report

To the Fix-3 thread via the coordinator:

- the result commit SHA and branch, wall time, CPU time if shown, and exit status;
- step 1's two exit statuses and the smoke script's last line;
- the count of failed fits per cell (from `property-failure-accounting.csv` if present) and H2's
  `expected_failed`;
- for every gated cell (`d1_ey1`, `d1_ate`, `d2_ey0`, `d2_ate`, `c1_ey1`, `c1_ate`, `c2_ey1`,
  `c3_ey1`, `c3_ate`, `ho_sparse_treat_ate`, `ho_hurdle_ey1`, `lognormal06_ey1`), from
  `properties.csv`: `passed`, `lower_leg_ci_lower`, `leg_shown_ci_upper`, `below_count`,
  `above_count`, `below_ci_lower`, `above_ci_lower`, `failed_replicates`; for `c3_ey1` and
  `c3_ate` also `width_ratio` and `width_ratio_upper`; for the three owner cells `gain_b` and
  `gain_c`;
- every row of `falsifiers.csv` (falsifier, cell, value, threshold, fired), copied verbatim;
- the two witness rows (`sign_flip_witness`, `mover_swap_witness`): `passed`;
- the verdict lines printed at the end of the run log, copied verbatim.

Do not interpret the results.
