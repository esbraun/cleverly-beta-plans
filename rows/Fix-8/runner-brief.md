# Fix-8 runner brief: the six X76 option studies

PRIORITY: fix study.

Two run-only cloud runners share this brief. Runner 1 runs five short studies in order; runner 2
runs the long LTMLE study. You run exactly what is below. You may commit the files a declared run
writes and push them to the branch named here. You never change code, thresholds, seeds, tests or
artifacts, and you never rerun a study to change its result. Report back to the row thread
"Add studies for X76 options" (the coordinator relays), with the numbers listed under "Report".

## Branch and commit

- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-vd8dst`, declaration commit
  `51c8758a2b` (all six studies are declared at this commit).
- `git fetch origin claude/project-thread-vd8dst && git checkout -B claude/project-thread-vd8dst origin/claude/project-thread-vd8dst`.
  Confirm `git log --oneline -1` shows `51c8758a2b` or a later commit that only adds results under
  `tests/canonical/option_*/` from the other runner.

## Environment

- Build the venv per the repo's `README.md` / `docs/development/contributing.md`
  (`uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`), then check
  `.venv/bin/python -c "import cleverly; print(cleverly.__file__)"` points into this checkout's `src`.
- Before every study: `export PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- Job count: `J=$(nproc --all)`.

## Keepalive (read this)

Cloud runner machines restart when a session sits idle, killing background jobs. Keep your session
active for the whole run: start each study in the background with output redirected to a log, then
poll in the foreground (`sleep 240; tail -3 <log>` style, each check under 10 minutes) until it
exits. Never end your turn while a study runs. After any restart, resume from checkpoints (below).

## Before each study (both runners)

1. `git pull --rebase origin claude/project-thread-vd8dst` (the other runner may have pushed results; they touch disjoint directories).
2. `git status -s` must print nothing, and `git rev-parse HEAD` must equal `git rev-parse origin/claude/project-thread-vd8dst`. The run guard refuses otherwise.
3. Make a new empty output directory outside the repo, e.g. `OUT=$(mktemp -d /tmp/fix8-<slug>-XXXX)`.

## Commands

Runner 1, in this order, one at a time (never two at once):

| # | study | command | budget (4 vCPU) |
| ---: | --- | --- | --- |
| 1 | `option-stopping-point` | `.venv/bin/python tests/canonical/option_stopping_point/regenerate.py --output $OUT --jobs $J` | about 4 CPU-h, 1 to 1.5 h wall |
| 2 | `option-treatment-adjustment` | `.venv/bin/python tests/canonical/option_treatment_adjustment/regenerate.py --output $OUT --jobs $J` | about 1.2 CPU-h |
| 3 | `option-outcome-by-arm` | `.venv/bin/python tests/canonical/option_outcome_by_arm/regenerate.py --output $OUT --jobs $J` | about 1 CPU-h |
| 4 | `option-markov-order` | `.venv/bin/python tests/canonical/option_markov_order/regenerate.py --output $OUT --jobs $J` | under 1 CPU-h |
| 5 | `option-ratio-trim` | `.venv/bin/python tests/canonical/option_ratio_trim/regenerate.py --output $OUT --jobs $J` | under 1 CPU-h |

Runner 2:

| # | study | command | budget (4 vCPU) |
| ---: | --- | --- | --- |
| 1 | `option-stopping-ltmle` | `.venv/bin/python tests/canonical/option_stopping_ltmle/regenerate.py --output $OUT --jobs $J` | about 15 CPU-h, about 4 h wall |

Redirect each to a log outside the repo: `... > /tmp/fix8-<slug>.log 2>&1 &`, then poll. A declared
run refuses `--cache` and `--replicates`; do not pass them.

## After each study

1. Check the exit status (from the log's last lines or `wait`). Nonzero: stop and report the last
   50 log lines; do not retry with changes.
2. The run copies its artifacts into `tests/canonical/<study_dir>/` (6 artifacts, `manifest.json`,
   `run.log`; failure CSVs only if a fit raised). `git status -s` should list only files under that
   directory. Check line endings are LF.
3. `git add tests/canonical/<study_dir>/ && git commit -m "Run the <study> study at 51c8758a2b"` with
   the trailers the harness gives you, then `git pull --rebase origin claude/project-thread-vd8dst && git push origin claude/project-thread-vd8dst`.
   If `git push` fails server-side ("commit_refs"), push the files with the GitHub `push_files`
   tool to the same branch.
4. Run that study's design test and report its result:
   `.venv/bin/python -m pytest -q tests/unit/test_option_<name>_design.py` (`stopping_point`,
   `stopping_ltmle`, `treatment_adjustment`, `outcome_by_arm`, `markov_order`, `ratio_trim`).
   Its `gating_findings` test reads the committed tables. Report failures verbatim; do not act on
   them.

## Resume after a stop or restart

- Scratch and checkpoints live under `~/.cache/cleverly/runs/<slug>/<key12>/`. Rerun the same
  command with a new empty `--output` from the same commit, clean tree and library versions; the
  run reuses finished work. Any change to the tree starts a fresh run.
- Relaunch trap: a run writes primary artifacts into `tests/canonical/<study_dir>/` before its
  property phase ends, and the run key hashes the tree. Before relaunching, move those untracked
  files out of the tree, check `git status -s` is empty, and confirm the log reuses the cached phase.

## Report (per study)

Commit SHA of the results, wall time, exit status, the design-test result, and the
`gating_findings` lines if any. Do not interpret red cells; the row thread reads them.
