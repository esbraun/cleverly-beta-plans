# PRIORITY: fix study

## Runner brief: Fix-9 regenerations of the moved studies (plan 5.3)

Row Fix-9. This brief is mechanical: follow it exactly and make no design choice. It regenerates
every registered study that section 5.3 of the plan lists as moved. Every run is at the
**declaration commit `58538bfa`** (`58538bfa7ce7a5395afa2137aa447db1b707e81e`) on
`claude/project-thread-3rxpsh`. `C2` runs the same package code as the stage code, so one commit
pins everything. Each run regenerates its whole study and commits only that study's artifacts, on
its own result branch.

(Correction, 2026-11-20: the local machine is down. Q3, Q9b, Q9c and Q10 now run in the cloud as
K4, K1, K2 and K3 of `runner-brief-cloud-regenerations.md`. Q2, Q4 to Q8 and Q9a need R and stay
in the local queue.)

The brief has three sections:
- **cloud parts G1 to G4**, one 4-core runner each, at most 55 CPU-h each;
- **local queue items Q1 to Q10**, which need R or the local Docker reference image, or exceed a
  cloud part and cannot be split under the declared run form;
- **row-thread bookkeeping** after each study lands.

## Budgets and why they are not re-timed by a smoke

Each figure below is the study's recorded declared-run cost (its `run.log`: wall seconds × cores)
where one exists, otherwise the plan's 5.3 figure. A one-draw smoke is not a useful re-timing
here, for two reasons:
- each driver's smoke form (`--replicates k --output <scratch>`) runs the primary phase only and
  skips the property families, and the property families carry most of each budget;
- a property one-draw needs a per-study harness that no driver has.

The cloud parts therefore carry a **projection guard** in place of a smoke: at 2 h, the runner
reports the driver's progress lines, and if the run projects past 20 h on 4 cores it reports and
waits for the row thread. The classifier-route cells that PR 4 moves gain a step column, which
the plan costs at 1.65 times per fit on the longitudinal stack. That factor is inside the margin
for every part below except where noted.

## Part list

| item | study (artifact directory) | where | driver form | CPU-h (source) | with 25% margin | wall | result branch |
| --- | --- | --- | --- | --- | --- | --- | --- |
| G1 | `dose-response` (`dose_response`) | cloud | declared | 44.6 (run.log: 40,115 s × 4) | 55.8 | 11.2 h on 4 | `fix9/regen-dose-response` |
| G2 | `hazard-mtp` (`hazard_mtp`) | cloud | declared | 42.9 (run.log: 9,655 s × 16) | 53.6 | 10.7 h on 4 | `fix9/regen-hazard-mtp` |
| G3 | `mtp-tuning` (`mtp_tuning`) | cloud | plain | 26 (plan 5.3) | 32.5 | 6.5 h on 4 | `fix9/regen-mtp-tuning` |
| G4 | checks: the `mtp-pricing-censored` one-draw check (RM18 moved to Q9c), the `sequential-pricing` and `dose-response` notebook re-executions | cloud | see G4 | about 5 | 6.3 | about 1.5 h on 4 | `fix9/regen-checks` |
| Q1 | `mtp-pricing` (`mtp_pricing`) | local (R `lmtp`) | plain | 148 (plan) | 185 | 9.3 h on 16 | `fix9/regen-mtp-pricing` |
| Q2 | `vector-mtp` (`vector_mtp`) | local (R `lmtp`) | plain | 124 (plan) | 155 | 7.8 h on 16 | `fix9/regen-vector-mtp` |
| Q3 | `mtp-policy-variance` (`mtp_policy_variance`) | local (no R; 106.6 CPU-h is over a cloud part, and the declared form cannot split) | declared | 106.6 (run.log: 23,981 s × 16) | 133 | 6.7 h on 16 | `fix9/regen-mtp-policy-variance` |
| Q4 | `mtp-boundaries` (`mtp_boundaries`) | local (R `lmtp`) | plain | 70 (plan) | 87.5 | 4.4 h on 16 | `fix9/regen-mtp-boundaries` |
| Q5 | `dose-response-npcausal` (`dose_response_npcausal`) | local (R `npcausal`) | declared | 58.5 (run.log: 13,171 s × 16) | 73 | 3.7 h on 16 | `fix9/regen-dose-response-npcausal` |
| Q6 | `canonical-stratified-incremental-msm` (`npcausal_stratified_incremental`) | local (R `npcausal`) | declared | 11.2 (run.log: 2,526 s × 16) | 14 | 0.7 h on 16 | `fix9/regen-stratified-incremental-msm` |
| Q7 | `longitudinal-mtp` (`longitudinal_mtp`) | local (R `lmtp`) | plain | 6 (plan) | 7.5 | 0.4 h on 16 | `fix9/regen-longitudinal-mtp` |
| Q8 | `longitudinal-sdr` (`longitudinal_sdr`) | local (R `lmtp`) | plain | 5 (plan) | 6.3 | 0.3 h on 16 | `fix9/regen-longitudinal-sdr` |
| Q9 | `policy-point-mtp` (`policy_point_mtp`) and `shift-policies` (`lmtp_shift`) | local (R `lmtp`) | plain | 4 + 4 (plan) | 10 | 0.5 h on 16 | `fix9/regen-policy-point-mtp`, `fix9/regen-shift-policies` |
| Q10 | `mtp-density-tails` assembly (`runner-brief-assembly.md`) | local | declared | 3 | 3.8 | under 1 h on 16 | `fix9/declared-assembly` |

Totals:
- cloud regenerations: 118.5 CPU-h (148 with margin);
- local queue: 537.3 CPU-h (672 with margin), about 33.6 h at 16 jobs (42 h with margin);
- `mtp-density-tails`' eleven declared parts (`runner-brief-declared.md`): 486.1 CPU-h more.

Two figures replace the plan's guesses with the recorded runs, which regenerate whole studies:
`dose-response-npcausal` (plan 3, recorded 58.5) and `stratified-incremental-msm` (plan 1.5,
recorded 11.2). `mtp-policy-variance` regenerates whole (106.6), not only its moved law-B cells
(plan: at most 28.4), because a declared run has no partial form.

## What can run in parallel, and the wall time

Every cloud part (G1 to G4, and `mtp-density-tails`' P1 to P11) is independent and can start the
hour this brief goes out. The local queue runs one item at a time, largest first (Q1 to Q9). Q10
waits for the eleven declared parts and goes next in the queue once they have all pushed.

Cloud wall time, longest-first onto N runners, for the fifteen cloud jobs (P1 to P11 at 8.1 to
13.0 h each, G1 11.2, G2 10.7, G3 6.5, G4 1.5; 151 runner-hours in all):

| cloud runners N | cloud wall | local queue (Q1 to Q9, then Q10) | total wall (the longer) |
| --- | --- | --- | --- |
| 15 | 13.0 h | 33.6 h + under 1 h | about 35 h |
| 11 | about 18 h | 33.6 h + under 1 h | about 35 h |
| 6 | about 27 h | 33.6 h + under 1 h | about 35 h |
| 4 | about 39 h | Q10 after the parts, about 40 h | about 40 h |

**The critical path is the local queue** at every N of 6 or more: about 34 h, or 42 h with
margin, and Q10 fits in it once the parts are in. With 4 runners or fewer, the cloud becomes the
path. Reading each study, its evidence page, the screen and the PR follow, about 1 day.

## What a runner must never do

- Change code, seeds, thresholds, cells, replicate counts or tests, or edit any file outside the
  study's artifact directory (G4: outside the paths named in G4).
- Pass flags other than those shown, pass `--fresh`, or run a smoke (`--replicates`) into the
  study directory.
- Rerun a study after it has written its artifacts, or edit or filter an artifact.
- Open a pull request, or push to any branch other than the item's result branch.
- If anything fails or does not match, stop, keep everything, and report back. Do not improvise.

## Common setup (every item)

1. Clone and check out the declaration commit on the item's result branch, then push that branch,
   so that `HEAD` equals its upstream as the declared run's guard requires:

   ```bash
   git clone https://github.com/esbraun/cleverly-tmle.git
   cd cleverly-tmle
   git fetch origin claude/project-thread-3rxpsh
   git checkout -B "$BRANCH" 58538bfa7ce7a5395afa2137aa447db1b707e81e
   git push -u origin "$BRANCH"
   ```

2. Install: `python -m venv .venv && .venv/bin/pip install -e '.[dev]'`. A local queue item uses
   the machine's existing environment and the local Docker reference image, as every R-reference
   regeneration does. Do not rebuild the image: its digest is gated.
3. **Run guard**, before every launch:

   ```bash
   test "$(git rev-parse HEAD)" = "58538bfa7ce7a5395afa2137aa447db1b707e81e" && echo "HEAD ok"
   test "$(git rev-parse HEAD)" = "$(git rev-parse '@{u}')" && echo "upstream ok"
   test -z "$(git status -s)" && echo "clean ok"
   ```

4. Environment:

   ```bash
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
          VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export PYTHONPATH="$PWD" JOBS="$(nproc --all)"     # local queue: JOBS=16
   export WORK="$(cd .. && pwd)/fix9-$ITEM"; mkdir -p "$WORK"
   ```

## Launch, by driver form

**Declared form** (`declared` in the table): a scratch `--output` outside the repository, empty.
The driver copies the record into the study directory when it finishes:

```bash
nohup .venv/bin/python "tests/canonical/$DIR/regenerate.py" --output "$WORK/declared" \
  --jobs "$JOBS" > "$WORK/regenerate.log" 2>&1 &
echo $! > "$WORK/pid"
```

**Plain form** (`plain`): the driver writes into the study directory itself:

```bash
nohup .venv/bin/python "tests/canonical/$DIR/regenerate.py" --jobs "$JOBS" \
  > "$WORK/regenerate.log" 2>&1 &
echo $! > "$WORK/pid"
```

Set `ITEM`, `DIR`, `BRANCH` from the item's section below before Setup.

## Keepalive, stall and projection guards

Keep the session active until the process exits. Run this as one foreground command, again and
again, and never end your turn while the run is unfinished:

```bash
sleep 240; kill -0 "$(cat "$WORK/pid")" 2>/dev/null && echo RUNNING || echo EXITED; tail -3 "$WORK/regenerate.log"
```

- **Stall rule.** If the log has not grown for 30 minutes while the process runs, report its last
  60 lines and `ps -eo pid,etime,pcpu,rss,args | grep -i python`. Do not kill the run.
- **Projection guard (cloud).** At 2 h of wall time, report the log's progress lines. If they
  project past 20 h on 4 cores, keep running and wait for the row thread's reply.

## Relaunch after a restart

Every driver checkpoints per replicate in its scratch (`~/.cache/cleverly/runs/<slug>/<key>/`,
printed as `run scratch:`), and an R reference checkpoints each group in the Docker volume
`cleverly-cache`. After a restart:
1. Rerun Setup steps 2 to 4 and the run guard. If a plain-form run wrote files into its study
   directory before the restart, restore them with `git checkout -- tests/canonical/$DIR/`, and
   remove new untracked files there (`git clean -n tests/canonical/$DIR/` first, then `-f`).
2. Run the same launch command again. In the declared form, use a **new, empty** `--output`
   (`"$WORK/declared-2"`). The driver prints the same `run scratch:` and resumes.
3. If it refuses with `another driver holds .../_lock` and no `regenerate.py` process runs,
   remove only that `_lock` file.

## Results (every regeneration item)

1. The run must exit 0. A gated study whose verdict fails still writes its record and then exits
   with the driver's error. Commit the record, and report the error with the failing cells.
   Any other non-zero exit, a traceback, or a `refused` line: stop, do not commit, and report
   the last 60 lines.
2. `git status --porcelain`: every changed or new file must be under `tests/canonical/$DIR/`.
   Anything elsewhere: stop and report.
3. Commit and push:

   ```bash
   git add "tests/canonical/$DIR/"
   git commit -m "Regenerate $ITEM on the Fix-9 code" \
     -m "Declaration commit 58538bfa7ce7a5395afa2137aa447db1b707e81e; jobs $JOBS; unmodified driver."
   git push origin "$BRANCH"
   ```

   **Push fallback**: if `git push` fails server-side (an error naming `commit_refs`), push the
   same files with the GitHub `push_files` tool to `esbraun/cleverly-tmle`, branch `$BRANCH`.

## Cloud parts

### G1: `dose-response`

`ITEM=dose-response DIR=dose_response BRANCH=fix9/regen-dose-response`. Declared form. 44.6 CPU-h,
about 11 h on 4 cores. Its density reading moves through PR 1 and the quadrature that now breaks
at the bin centres. Its margin (55.8) sits just over the part limit, so the projection guard
matters here. It still fits a 20 h runner.

### G2: `hazard-mtp`

`ITEM=hazard-mtp DIR=hazard_mtp BRANCH=fix9/regen-hazard-mtp`. Declared form. 42.9 CPU-h, about
10.7 h. Its density cells move through PR 1 and its classifier cells through rule (a).

### G3: `mtp-tuning`

`ITEM=mtp-tuning DIR=mtp_tuning BRANCH=fix9/regen-mtp-tuning`. Plain form. 26 CPU-h, about 6.5 h.

### G4: checks

`ITEM=checks BRANCH=fix9/regen-checks`. Common setup steps 1 to 4, then four steps in order. Each
step names the only paths it may change.

1. **RM18 CD regeneration: moved to Q9c** (correction, 2026-11-19). Its harness validation
   compares the refit Cb arm with `shift-policies`' committed `replicates.parquet` and
   `equivalence.csv` (R4, 1e-9), and Fix-9 moves those rows, so it cannot pass before Q9b lands.
   The G4 run at `58538bfa` read "harness not validated, no reading" (Cb rows 0.005838, excess
   0.052299); its commit `42bf01c5` is dropped. Skip this step.
2. **`mtp-pricing-censored` one-draw check** (5.3; about 0.2 CPU-h). Writes no repository file.
   Run the plans repo's `rows/Fix-9/probes/b1-shipped/pricing_censored.py` from the clone's root
   with `PYTHONPATH="$PWD"`. Every `estimate`, `std_error` and `initial_estimate` line must read
   `ok`, meaning a match to 1e-12. The interval limits may move by up to 0.9%, which main's
   screen already records. Report the output. A mismatch queues the study, and the row thread
   decides that.
3. **Notebooks** (plan 7, item 9; under 1 CPU-h). Paths: `docs/examples/sequential-pricing.ipynb`,
   `docs/examples/dose-response.ipynb` and their stamps.

   ```bash
   .venv/bin/python scripts/execute_notebook.py docs/examples/sequential-pricing.ipynb
   .venv/bin/python scripts/execute_notebook.py docs/examples/dose-response.ipynb
   pytest -q tests/unit/test_documentation_runtime.py -k "sequential-pricing or dose-response"
   ```

   Report every cell whose printed numbers moved (`git diff --stat`, and the moved output text).
   The row thread updates the prose numbers. The runner does not.
4. Results: as "Results" above, but `git status --porcelain` may list only the paths of steps 1
   and 3.

## Local queue (one item at a time, largest first)

Each item below follows Common setup, Launch, Keepalive and Results with its variables, at
`JOBS=16`, on the local machine with the Docker reference image. File each as a `TRACKER.md` queue
item at `58538bfa`. Q10 goes next in the queue as soon as all eleven declared parts have
pushed, ahead of any remaining Q item.

| item | variables | form |
| --- | --- | --- |
| Q1 | `ITEM=mtp-pricing DIR=mtp_pricing BRANCH=fix9/regen-mtp-pricing` | plain |
| Q2 | `ITEM=vector-mtp DIR=vector_mtp BRANCH=fix9/regen-vector-mtp` | plain |
| Q3 | `ITEM=mtp-policy-variance DIR=mtp_policy_variance BRANCH=fix9/regen-mtp-policy-variance` | declared |
| Q4 | `ITEM=mtp-boundaries DIR=mtp_boundaries BRANCH=fix9/regen-mtp-boundaries` | plain |
| Q5 | `ITEM=dose-response-npcausal DIR=dose_response_npcausal BRANCH=fix9/regen-dose-response-npcausal` | declared |
| Q6 | `ITEM=stratified-incremental-msm DIR=npcausal_stratified_incremental BRANCH=fix9/regen-stratified-incremental-msm` | declared |
| Q7 | `ITEM=longitudinal-mtp DIR=longitudinal_mtp BRANCH=fix9/regen-longitudinal-mtp` | plain |
| Q8 | `ITEM=longitudinal-sdr DIR=longitudinal_sdr BRANCH=fix9/regen-longitudinal-sdr` | plain |
| Q9a | `ITEM=policy-point-mtp DIR=policy_point_mtp BRANCH=fix9/regen-policy-point-mtp` | plain |
| Q9b | `ITEM=shift-policies DIR=lmtp_shift BRANCH=fix9/regen-shift-policies` | plain |
| Q9c | RM18 CD, after Q9b's artifacts are merged and pushed on `claude/project-thread-3rxpsh` (below) | diagnostic |
| Q10 | `runner-brief-assembly.md` | declared |

**Q9c: RM18 CD.** Runs only after the row thread has merged Q9b's `shift-policies` artifacts
into `claude/project-thread-3rxpsh` and pushed. No R; about 1.2 CPU-h (the G4 attempt took
1,068 s on 4 cores), so it may run on any machine. Check out that pushed commit (call it `$BASE`)
as `fix9/regen-rm18`, push the branch so that HEAD equals its upstream (the run refuses
otherwise), and run with the Setup environment:

```bash
git checkout -B fix9/regen-rm18 "$BASE" && git push -u origin fix9/regen-rm18
PYTHONPATH="$PWD" .venv/bin/python -m tests.diagnostics.rm18_comparator_density.run \
  --part CD --output "$WORK/rm18" --jobs "$JOBS"
```

`$WORK/rm18/cd-validation.csv` must read `holds` on both rows. If either reads `fails`, stop
and report; do not loosen `TOLERANCE` and do not commit. Otherwise copy `cd-reading.csv`,
`cd-validation.csv`, `cd-rows.csv.gz` and `run.log` over the files in
`tests/diagnostics/rm18_comparator_density/`, commit only that directory, and push. The row thread
then updates the registered-excess pin in `tests/unit/test_rm18_comparator_density_diagnostic.py`
and the roadmap's 0.064762 and 0.043925 to the regenerated `equivalence.csv` values.

`refuter_calibration_band` and `mtp-pricing-censored` do not regenerate (5.3). The latter
regenerates only if G4's check fails.

## Row-thread bookkeeping (not a runner step)

As each study's result branch lands, the row thread:
- merges its artifacts into `claude/project-thread-3rxpsh`;
- adds a `CURRENT` entry to `tests/studies/evidence/asymmetric_audit.py`: `"<slug>":
  "regenerated under the shipped intervals (Fix-9)"`;
- refreshes the study's screen row with
  `python -m tests.studies.evidence.asymmetric_audit <slug> --jobs 4`, which rewrites
  `tests/canonical/asymmetric-audit-screen.csv`;
- runs `pytest -q tests/unit/test_asymmetric_audit.py`, then reads the study's gates and routes
  any red cell by its declared reading.
- for a study with an `interval-audit.parquet` (the logit audit of `interval_audit.AUDITS`;
  `mtp-pricing` has one), removes the study from `AUDITS`, deletes the file, and refreshes the
  logit screen with `python -m tests.studies.evidence.interval_audit --screen`. Precedent: the
  module docstring's `learned-rule-arms`, which left the list when it was rerun under the shipped
  interval. Tests that read the audit or quote committed identity-interval coverage are updated
  to the regenerated rows (for `mtp-pricing`: `test_interval_audit.py`'s pricing tests,
  `tests/diagnostics/fix5_heavy_ratios/reading.csv` and `test_heavy_ratio_reading.py`, the
  roadmap rows `mtp-pricing-calibration` and `mtp-pricing-learned-density`, `red_cells.py` and
  `support_dispositions.py`).

At `mtp-density-tails`' registration (after Q10), the same commit adds its screen row. That
study is born under the shipped intervals, so its row reads current with nothing to refit.
After Q9c lands, the RM18 owner row in `docs/roadmap.md` is re-read and closed if the gap
closed.

## Report back

Report to the project thread **"Fix MTP density-ratio tail weighting"** when an item's push
lands, or when it stops on a failure. Give:
- the item, its result branch and commit SHA, and that the run tree was
  `58538bfa7ce7a5395afa2137aa447db1b707e81e`;
- the exit status and the last 30 lines of the log;
- for a gated study, the failing cells if any;
- the start and end times, `nproc --all` or `JOBS`, the restarts with their causes, and any
  step that failed, quoted exactly.
