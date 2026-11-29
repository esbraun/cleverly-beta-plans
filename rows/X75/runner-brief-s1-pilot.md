# Runner brief: X75 S1 `mtp-tuning-extensions` (calibration pilot and extension)

This is a run-only task. Do not change code, thresholds, seeds, tests or artifacts in
cleverly-tmle beyond committing what the pilot writes, do not change the plan, and do not rerun
anything to change a result. Do not read the results against the plan: report the numbers, and
the owner thread ("Build MTP data-tuned caps and policy extensions", row X75) reads them, writes
the declaration commit and briefs the full run separately.

## Placement

Cloud, one runner. Work: the 800-draw pilot of 7 calibration cells is about 3 CPU-h (plan rev 5,
CPU budget); the extension refits up to 1,200 more draws on each arm the sizing lists, at most
about 4.5 CPU-h. On 4 cores that is about 1 to 2 hours of wall clock, plus about an hour to set
up and push. The laptop holds queue item 63 until about 2026-12-01. No R runs.

## Setup

Use a fresh clone of cleverly-tmle with its own `.venv` (`uv sync --extra dev`). Create the pilot
branch from the reviewed commit and push it:

```bash
git fetch origin claude/project-thread-8g37jr
git checkout -b claude/x75-s1-pilot d85344c
git push -u origin claude/x75-s1-pilot
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
L=$(nproc --all)
P=$HOME/x75-s1-pilot-parts   # outside the repo; keep it for the whole session
```

## Keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run with foreground sleep-and-check polling every 3 to 5 minutes
(a single `sleep 240; <check>` command per call), never end your turn mid-run. Each check prints
one short line: process alive, the last log line, and the count of `part-*.csv.gz` files under
`$P`. Never print a log tail. The parts are written atomically and reused on restart: after a
stop, run the same command again with the same `$P`; it resumes.

## Step 1: the calibration pilot

```bash
nohup python -m tests.studies.mtp_tuning_extensions_properties calibration --parts $P --jobs $L > $HOME/x75-s1-pilot.log 2>&1 &
```

Pass no `--draws` and no `--labels` (either makes it a smoke run). It writes
`$P/calibration-pilot.json`, which holds a `sizing` block. If it writes
`calibration-pilot-smoke.json` instead, stop and report.

## Step 2: the extension

Read the list `sizing.extend` from `$P/calibration-pilot.json`:

```bash
E=$(python -c "import json;print(' '.join(json.load(open('$P/calibration-pilot.json'))['sizing'].get('extend', [])))"); echo "extend: $E"
```

If `$E` is empty, skip this step. Otherwise run, with exactly those labels and the same `$P`:

```bash
nohup python -m tests.studies.mtp_tuning_extensions_properties extension --parts $P --jobs $L --labels $E > $HOME/x75-s1-extension.log 2>&1 &
```

It writes `$P/calibration-pilot-extension.json`.

## Commit and push

```bash
D=tests/studies/mtp_tuning_extensions_pilot
mkdir -p $D
cp $P/calibration-pilot.json $D/
test -e $P/calibration-pilot-extension.json && cp $P/calibration-pilot-extension.json $D/
tar -czf $D/parts.tar.gz -C $P --exclude='*.json' .
git status -s   # only files under tests/studies/mtp_tuning_extensions_pilot/
git add $D
git commit -m "X75 S1: calibration pilot and extension of mtp-tuning-extensions" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin claude/x75-s1-pilot
```

If `git push` fails server-side ("commit_refs"), push the same files with the GitHub `push_files`
tool to the same branch. Do not open a pull request.

## Report

In your final message: the commit; `nproc --all`; wall and CPU time of each step; any restarts;
the `sizing` block (`R`, `rule`, `plug_in`, `extend`); for each arm of the pilot its `se_ratio`,
`coverage`, `draws` and `seconds`; and for each extended arm its `se_ratio`, `interval` and
`confirmed`, as printed. Stop and report if the two steps together pass 10 CPU-h.
