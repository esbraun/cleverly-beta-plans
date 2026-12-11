# X167-F1 runner brief: guard calibration grid, R1 time cell, pin-vs-branch wall pair, held-out cells

Run-only threads, Sonnet 5.5 medium, one per job (B, C, D, H1 to H6), each on its own machine. Each
reports to the X167 implementation thread "Implement X167 Deep LTMLE memory fix"
(cmsg_01SGEzGjUnRawkmyRzYxJfL942XV9u2gAWaYe866EoizkY), once, at finish or failure. Do not change
code, seeds, scripts, specs, thresholds or tests, and do not rerun a finished cell to change a
result.

## What each job measures

- **B, calibration** (plan change 10): 20 grid cells, each twice (an RSS twin `-rss` and a traced
  twin `-traced`), plus one default-epoch control (RSS only): 41 cells. Every cell records, through the probe's sidecar, the joint phase's
  resident high-water (Linux `VmHWM`, reset at fit start), the traced NumPy peak (traced twins),
  summed PSS of the process tree and `/dev/shm` growth (the `n_jobs=4` cells), phase walls, and
  the shape counts (n, S, W, folds, rows, parameters, chunk rows). The X167 thread fits the
  memory guard's joint-fit term to these records afterwards.
- **C, R1 time** (plan change 11): one cold fit of the default Deep LTMLE route at R1
  (n = 100,000, p = 100, learner L1, default network, 10 folds, one job, torch on every core).
  The X167 thread decides from its wall whether F3 (time) is fixed in the F1 PR (over 4 h on 4
  cores).
- **D, pin-vs-branch wall pair**: the default route at n = 10,000 (default network, cold fit plus
  3 warm repeats) from the pinned tree and from the branch, back to back on one quiet machine.
  It states F1's time cost.

## Commits

- branch: cleverly-tmle `claude/x167-f1` at the commit named in the coordinator's start message
  (record `git rev-parse HEAD`).
- pin (job D only): cleverly-tmle `4b50873d`.
- scripts: cleverly-beta-plans at the commit named in the start message:
  `rows/X167/probes/deep_route.py`, `rows/X167/fixes/F1/guard/cells.py`, `guard/run.py`, and the
  audit harness under `external-review/library-audit-2026-12-06/`.

## Setup (all jobs)

```bash
nproc --all; lscpu | grep 'Model name'; free -g        # record all three
mkdir -p /tmp/x167-cal && cd /tmp/x167-cal
git clone https://github.com/esbraun/cleverly-beta-plans.git plans
git -C plans checkout <plans commit>
git clone https://github.com/esbraun/cleverly-tmle.git branch && cd branch
git fetch origin claude/x167-f1 && git checkout <branch commit>
git worktree add ../pin 4b50873d                       # job D only
cd /tmp/x167-cal
uv venv venv --python 3.13
uv pip install --python venv/bin/python -e "branch[dev,study]" psutil
uv pip install --python venv/bin/python torch --index-url https://download.pytorch.org/whl/cpu
source venv/bin/activate
python -c "import torch; print(torch.__version__)"     # must end in +cpu, else stop and report
G=/tmp/x167-cal/plans/rows/X167/fixes/F1/guard
```

Do NOT set `OMP_NUM_THREADS`, `MKL_NUM_THREADS` or `OPENBLAS_NUM_THREADS` for these jobs (unset
them if the environment sets them): the cells measure torch at its own thread defaults, as a user
runs it. The specs leave the harness's BLAS limit off for the same reason.

Check the tree once per tree you use; each must print a path inside its own tree, else stop and
report:

```bash
PYTHONPATH=/tmp/x167-cal/branch/src python -c "import cleverly, torch; print(cleverly.__file__, torch.__version__)"
PYTHONPATH=/tmp/x167-cal/pin/src python -c "import cleverly; print(cleverly.__file__)"   # job D only
```

Smoke (every job, about 30 s): `python $G/cells.py smoke /tmp/x167-cal/smoke && PYTHONPATH=/tmp/x167-cal/branch/src python $G/run.py /tmp/x167-cal/smoke`.
Both cells must print `completed`. Then `cat /tmp/x167-cal/smoke/*-rss/sidecar.jsonl`: it must
show `"hwm_reset": true` AND `hwm_baseline` smaller than `hwm_before_reset` (the reset really
lowered the high-water mark). If either check fails, stop and report the output.

Job D also smokes the pin: `python $G/cells.py smoke-plain /tmp/x167-cal/smoke-pin && PYTHONPATH=/tmp/x167-cal/pin/src python $G/run.py /tmp/x167-cal/smoke-pin`
must print `completed`.

## Job B: calibration (41 cells, one at a time)

```bash
python $G/cells.py calibration /tmp/x167-cal/out
cd /tmp/x167-cal && nohup env PYTHONPATH=/tmp/x167-cal/branch/src python $G/run.py /tmp/x167-cal/out > /tmp/x167-cal/run-b.log 2>&1 &
```

Expected: about 4 to 7 h in all (tiny-network cells under a minute each; the default-network
cells at 30,000 and the default-epoch control `...-full-rss` are the longest, traced twins about
twice the RSS twin). Nothing else may run on
the machine during the job (RSS readings). One cell at a time is part of the design: never start
a second `run.py`.

## Job C: R1 time cell (exactly 4 cores)

The decision rule is about 4 cores. If `nproc --all` is below 4, stop and report. If it is above
4, prefix the `run.py` command with `taskset -c 0-3` (the sidecar's `counts.torch_threads`
records what torch used; report it).

```bash
python $G/cells.py time-r1 /tmp/x167-cal/out
cd /tmp/x167-cal && nohup env PYTHONPATH=/tmp/x167-cal/branch/src [taskset -c 0-3] python $G/run.py /tmp/x167-cal/out > /tmp/x167-cal/run-c.log 2>&1 &
```

Expected 3 to 4.5 h (wall budget 6 h). When it finishes, read the cold wall: for status
`completed`, `record.json` `fits[0].wall`; for status `timed_out`, `unfinished_fits[0].seconds_so_far`
(a timed-out cell is a result: it ran past 6 h). If the wall is within 15% of 1 h (51 to 69 min)
or of 4 h (204 to 276 min), also run `python $G/cells.py time-r1-repeat /tmp/x167-cal/out` and the
same `run.py` line (two more runs, one after the other, same machine; this can add about 9 h).
Otherwise stop after one run. Nothing else may run on the machine.

## Job D: pin-vs-branch pair (same machine, back to back)

```bash
python $G/cells.py pair10k /tmp/x167-cal/out-pin
python $G/cells.py pair10k /tmp/x167-cal/out-branch
cd /tmp/x167-cal
nohup sh -c 'PYTHONPATH=/tmp/x167-cal/pin/src python '$G'/run.py /tmp/x167-cal/out-pin; \
             PYTHONPATH=/tmp/x167-cal/branch/src python '$G'/run.py /tmp/x167-cal/out-branch' \
  > /tmp/x167-cal/run-d.log 2>&1 &
```

Expected about 2 to 3 h per tree (cold fit plus 3 warm repeats; wall budget 8 h per tree).
Nothing else may run on the machine.

## Job H: held-out cells (H1 to H4, then the A7 replacements H5 and H6)

Run after the implementation review, from the branch commit in the start message (99b2c364 or
later for H1-H4; H5 and H6 run at the refit commit the start message names; record it). Same setup and smoke as above (no pin), with one change: install torch as
`uv pip install --python venv/bin/python torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu`
(the version job B ran); if `torch.__version__` is not `2.15.0+cpu`, stop and report. Four
run-only threads, each on its own quiet machine, one set each:

| job | set | cells | expected |
| --- | --- | --- | --- |
| H1 | `heldout-1` | 10k tiny-network cells (one count off the grid each, folds 1 and 2, four jobs), the 5k default-network batch-256 cell, the 10k ensemble with 10 folds and with 1 fold: 20 cells | 3 to 8 h |
| H2 | `heldout-2` | the default network at n = 100,000, one job and four jobs: 2 cells | 4 to 12 h |
| H3 | `heldout-3` | the tiny network at n = 100,000 (p 20, 100, 300) and n = 300,000: 8 cells | 2 to 6 h |
| H4 | `heldout-4` | the stacked initial with the R1 learners at n = 100,000, and R2 (n = 100,000, p = 300, L1): 2 cells | 4 to 12 h |
| H5 | `heldout-5` | plan A7 replacements, tiny network: 20k at four jobs and 100k at p 400 (rss and traced each), and the 10k two-fold four-job replication (RSS only): 5 cells | 2 to 5 h |
| H6 | `heldout-6` | plan A7 replacements, default network: 100k at p 400 with the R1 learners, and the 5k batch-256 replication (RSS only): 2 cells | 4 to 12 h |

H5 and H6 are rule-5 replications too, so their machine must match the original job H machines: 4 vCPU (`nproc` 4), an Intel Xeon like `results/H1/README.md` records (any clock speed: the readings are memory, not time), torch 2.15.0+cpu; record the CPU model in the README. Record `lscpu` model name and flags in the README. If the CPU is not Intel, stop and report before running.

Before starting, `free -g` must show at least 14 GiB total (H2 to H6 hold the largest
panels); otherwise stop and report. A cell that ends `memory_guarded` or `memory_budget` is a
result, not a failure: record it.

```bash
python $G/cells.py heldout-<k> /tmp/x167-cal/out          # <k> = 1 to 6
cd /tmp/x167-cal && nohup env PYTHONPATH=/tmp/x167-cal/branch/src python $G/run.py /tmp/x167-cal/out > /tmp/x167-cal/run-h.log 2>&1 &
```

Nothing else may run on the machine; never start a second `run.py`. The fold, ensemble, stack
and 300k cells are meant to differ from the calibration grid; run them like any other cell.

When `run.py` exits, write the guard records (no learner is fitted; a few minutes):

```bash
PYTHONPATH=/tmp/x167-cal/branch/src python $G/collect.py /tmp/x167-cal/out /tmp/x167-cal/out/held-cells.jsonl held-
```

Copy `held-cells.jsonl` into `results/H<k>/` with the cell directories. Results branch:
`claude/x167-heldout-<k>-results`, into `results/H<k>/`.

## Polling, restart and checkpoints (all jobs)

Keep the session active for the whole run: after starting the job with `nohup ... &`, poll in the
FOREGROUND (`sleep 300; tail -n 5 /tmp/x167-cal/run-*.log`) until `run.py` has exited (`pgrep -f
guard/run.py` prints nothing). Never end the turn mid-run. The checkpoint is a finished cell
directory: after a machine restart, redo the setup if `/tmp/x167-cal` is gone (then the cells
restart), else rerun the same `run.py` command. `run.py` skips finished cells and reruns an
interrupted cell from scratch (it deletes the stale sidecar first). A cell that ends with any
status other than `completed` (the harness writes `rejected`, `refused`, `memory_guarded`,
`error`, `memory_error`, `timed_out`, `memory_budget`, `killed`) is a result, not something to
rerun: record it with the record's `exception.message` if any.

Push checkpoints during the run: after every few finished cells (B) or each finished cell (C, D,
H1 to H6),
copy the finished cell directories (all small JSON files) into
`plans/rows/X167/fixes/F1/guard/results/<job>/` and push to the job's plans branch:
B `claude/x167-cal-results`, C `claude/x167-time-results`, D `claude/x167-pair-results`
(D: `results/D/pin/` and `results/D/branch/`), H<k> `claude/x167-heldout-<k>-results`. Push the
run log with them.

## Results

When the job ends, add `results/<job>/README.md`: machine, `nproc`, CPU model, memory, the
commits, the start and end times, and one line per cell (status, `peak_rss`, the walls `run.py`
printed). Commit the cell directories, the log and the README to the job's branch and open a
results PR into cleverly-beta-plans main. Report to the X167 thread once: the PR link, the cell
statuses, and for C the cold wall in minutes (and the repeats if run), for D the cold and warm
walls of each tree, for H each cell's status and `peak_rss`. Do not interpret them.

## Scratch

Scratch: /tmp/x167-cal (thread container only). Delete it at job end, after the results PR is
pushed.
