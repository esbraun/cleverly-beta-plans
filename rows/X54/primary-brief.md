# Runner brief: X54 (l) S-l1 primary run (`few-cluster-point-estimands`, declared run)

Run-only. Do not change code, seeds, thresholds, tests or outputs; do not rerun to change a result.
Report back to the X54 row thread ("Continue X54 part (l)") when done or blocked.

**What:** the declared primary of plan 5.1: stacked TMLE with an estimated mechanism, the ATT, on
`unequal_share` at 10 clusters, 3,000 draws (`tests/canonical/few_cluster_point_estimands/regenerate.py`).
The property record is already committed; the declared run reuses it and fits only the primary.
A smoke at 16 draws took 9 s on one core, so the whole run is about 15 to 30 CPU-minutes.

**Where:** one cloud runner. Commit `70253b475` on cleverly-tmle branch `claude/project-thread-9wjk78`.

## Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git fetch origin claude/project-thread-9wjk78 && git checkout -B claude/x54-l-primary 70253b475
git push -f -u origin claude/x54-l-primary   # the run guard needs HEAD equal to its upstream
uv sync --extra dev
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=.
SCRATCH=$HOME/x54-primary-scratch   # Scratch: deleted after the push
```

## Run

```bash
nohup .venv/bin/python tests/canonical/few_cluster_point_estimands/regenerate.py \
  --output "$SCRATCH" --jobs "$(nproc --all)" > primary.log 2>&1 &
```

Keep the session active the whole time: foreground `sleep 120` and check `primary.log` in a loop
(never end the turn mid-run). Cloud machines restart when a session idles, killing background
jobs. After a restart, run the same command with a new empty `--output` (the driver resumes from
its checkpoints and `run.log` records what it reused).

## Done when

- The driver prints `wrote ... artefacts and a manifest` and copies them into
  `tests/canonical/few_cluster_point_estimands/`. If the primary's gate fails, the driver still
  copies the run and then stops with its error: that is a result, push it and report it.
- Commit only that directory: `git add tests/canonical/few_cluster_point_estimands && git commit -m
  "X54(l): S-l1 declared primary run" && git push origin claude/x54-l-primary`.
  If `git push` fails on `commit_refs`, push the files with the GitHub contents API.
  Do not open a PR; the row thread merges the branch.
- Report: wall time, the `performance-tests.csv` row (coverage, its lower end, bias, SE ratio,
  passed), the lost fits, and `git status` clean. Then delete `$SCRATCH`.

## If something fails

- A refusal before the run starts (tree not clean, HEAD not pushed, a thread variable not 1): fix
  the environment as the message says and start again. Do not edit code.
- A traceback during the run: run the same command once more with a new `--output`. If it fails
  again, report the traceback.

## Update 12-04: commit 70253b475

Replicate 1241 has a constant arm cell, so the package withholds its interval (F41) and
`11a71d2cc` crashed on it. `70253b475` publishes that draw as a miss (the degenerate interval at
the point), as the plan's cell rule counts a withheld draw. Reset `claude/x54-l-primary` to
`70253b475`, force-push, and rerun the same command from the start.

## Update 12-04 (2): rerun at fda49c30c to record the full module list

The registered study names twelve more study-specific modules, so the manifest must record
their hashes. Nothing that sets a result changed (same seeds, same code paths). Reset
`claude/x54-l-primary` to `fda49c30c`, force-push, rerun the same command, and commit only
`tests/canonical/few_cluster_point_estimands/`. The primary's numbers must equal the 12-04
run (coverage 0.917); report any difference instead of committing.
