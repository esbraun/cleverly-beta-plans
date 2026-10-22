# X21 runner brief (run-only thread, Sonnet medium) — run 2

Run 2 (2026-10-22): declared at da527b4f after the run-1 diagnosis (fold-wise reduced regression,
X21-red-cell-diagnosis.md, X21-impl-review-3.md). It overwrites the run-1 artifacts of bc68e3e5.
Projected about 7.3 core-hours, roughly 2 h wall at 4 jobs.

Owner thread: "Ratio trim on the hazard path" (now X21, adaptive-propensity IPTW),
cmsg_01SGEzGjUnRawkmyRzYxJfL9TUizRaHsTzcorrmbLWc6BF. Report back there with message_thread when
done or blocked. Do not edit code, docs or tests, and make no judgment on the results.
Pre-queue design review passed after fixes (X21-study-design-review.md; plan rev 3.9, Rev4.0).
TRACKER Study queue row 47.

## Setup (cloud container, 4 vCPU, 15 GB)

    cd /home/user/cleverly-tmle      # clone of esbraun/cleverly-tmle (or wherever it is cloned)
    git fetch origin claude/project-thread-alognj
    git checkout claude/project-thread-alognj && git reset --hard origin/claude/project-thread-alognj
    git log -1 --format=%H           # must start da527b4f (or a later commit the owner names)
    uv venv --python 3.13 && uv pip install -e ".[dev,docs]"   # if .venv is missing
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
    export PYTHONPATH=$PWD/src:$PWD     # run 1 failed without it
    mkdir -p /home/user/x21-runs/logs

The tree must stay clean and HEAD must equal its upstream until step 1 ends (the declared-run guard
refuses otherwise). Make no commit before step 1 ends. Run step 1 as a tracked background Bash
task with output redirected to a log and check its exit code (never pipe into tail or head).
Arm a ~35-minute send_later keepalive while it runs. Do not write to /mnt/project-files (full).
The R comparator is pending: the run starts no R and needs no Docker.

## Steps

1. Python gate study (about 7.3 CPU-h, about 2 h wall at 4 jobs):

       .venv/bin/python tests/canonical/adaptive_iptw/regenerate.py --output /home/user/x21-runs/run-1 --jobs 4 > /home/user/x21-runs/logs/run-1.log 2>&1; echo "exit $?"

   Resume after an interruption: run the same command at the same commit with a new empty
   `--output` (run-2, run-3, ...). Checkpoints live in `~/.cache/cleverly/runs/adaptive-iptw/<key>`.
   Never pass `--fresh` unless the owner asks. If `~/.cache` is lost, the run restarts from zero.
2. Check that the run copied its artifacts into the repo: `git status --short` should list
   files under `tests/canonical/adaptive_iptw/` (and nothing outside that study's artifact
   directory). Report anything else instead of committing it.
3. Line endings: `git ls-files --eol tests/canonical/adaptive_iptw` after `git add` shows no crlf.
4. Commit those artifact files only, message "X21: run 2 of the adaptive-iptw gate study (fold-wise reduced regression)", ending with:

       Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>
       Claude-Session: https://claude.ai/code/session_01U4FyNMMa1YmPCCP7ieAFBk

   Then `git push -u origin claude/project-thread-alognj` (retry up to 4 times on network errors,
   2/4/8/16 s). The permission check may block the push until Eric types an OK in the runner
   thread; if so, say so there once and wait.

## Report to the owner thread

The artifact commit; exit code and wall time of each command; the run.log path and its last 30
lines; the count of rows in properties.csv (and the primary table) with passed false, listing
property, cell, role and passed for each; any failure records. On any error: stop, do not rerun
with other options or edit anything, and report the error text.
