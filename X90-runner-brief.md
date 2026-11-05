# X90 runner brief (adaptive TMLE studies)

Machine: local queue (16 cores). Model: Sonnet 5.5, effort medium. Mechanical: no judgment calls,
no edits to code, tests, thresholds or seeds. Report to thread if3miw
(cmsg_01SGEzGjUnRawkmyRzYxJfL9C3ndsQAXFS1gWyfDnKpYgw) after each phase.

## Setup

```
git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout claude/project-thread-if3miw   # e10a1166 or later
# build the venv per README
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
N=$(nproc --all)
```

## Phase 1: sizing pilots (about 60 core-hours, about 4 wall-hours)

```
python -m tests.canonical.adaptive_tmle_trial.pilot --replicates 800 --jobs $N > /tmp/x90-pilot-trial.json
python -m tests.canonical.adaptive_tmle_trial.pilot --study selective --replicates 400 --jobs $N > /tmp/x90-pilot-sel.json
```

Send both JSON files (contents) back to thread if3miw, then STOP and wait. Do not pin anything:
the row thread pins the pilot in the design test and pushes, then sends Phase 2.

## Phase 2: declared runs (only after the row thread says go, at the commit it names)

```
git pull origin claude/project-thread-if3miw
python -m tests.canonical.adaptive_tmle_trial.regenerate --output /scratch/x90-trial --jobs $N
python -m tests.canonical.adaptive_tmle_selective.regenerate --output /scratch/x90-sel --jobs $N
```

Run them one at a time. The run guard needs a clean tree with HEAD equal to its upstream.
If a driver prints "independent performance gates failed" or a control failure, STOP and report
the printed tables. Never edit thresholds or rerun for another draw. Keep both scratch
directories and checkpoints until the PR merges.

Commit everything the drivers copy into `tests/canonical/adaptive_tmle_trial/` and
`tests/canonical/adaptive_tmle_selective/` (artifacts, reported.csv, controls.csv, manifest.json,
run.log), unedited, commit/stash between the two studies, push to
`claude/project-thread-if3miw` (never force), and report the commit and each gate's verdict to
thread if3miw. Do not open a PR: the row PR carries the results.
