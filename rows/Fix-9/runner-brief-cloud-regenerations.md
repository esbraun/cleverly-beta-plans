# PRIORITY: fix study

## Runner brief: Fix-9 regenerations moved to the cloud (local machine down)

Row Fix-9. This brief is mechanical: follow it exactly and make no design choice. It moves to
cloud runners every item of the local queue in `runner-brief-regenerations.md` that can run
without R. Every run uses the **declaration commit `58538bfa`**
(`58538bfa7ce7a5395afa2137aa447db1b707e81e`) on `claude/project-thread-3rxpsh`, with one exception:
K2 runs at the row thread's merge of K1. Nothing in this brief changes code. No runner here needs
Docker or R.

## Runners

| runner | item (old queue id) | study (artifact directory) | form | CPU-h (source) | with 25% margin | wall on 4 cores | result branch | when |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| K1 | `shift-policies` (Q9b) | `lmtp_shift` | plain, `--skip-reference` | at most 4 (plan, includes the R side this run skips) | 5 | at most 1.25 h | `fix9/regen-shift-policies` | now |
| K2 | RM18 CD (Q9c) | `tests/diagnostics/rm18_comparator_density` | diagnostic | 1.2 (G4 attempt: 1,068 s on 4) | 1.5 | 0.4 h | `fix9/regen-rm18` | after the row thread merges K1 |
| K3 | `mtp-density-tails` assembly (Q10) | `mtp_density_tails` | declared | 3 | 3.8 | about 1 h | `fix9/declared-assembly` | now (all eleven parts have pushed) |
| K4 | `mtp-policy-variance` (Q3), as a relay of legs | `mtp_policy_variance` | declared | 106.6 (run.log: 23,981 s × 16) | 133 | 26.7 h (33 h with margin): legs K4.1, K4.2, and K4.3 if needed, each at most 16 h | `fix9/regen-mtp-policy-variance` (handoffs on `fix9/relay-mtp-policy-variance-<leg>`) | now; each leg after the previous one pushes |

Cloud total: 114.8 CPU-h (143.5 with margin). K1, K3 and K4.1 start the hour this brief goes out.
K2 waits for K1's artifacts to be merged and pushed. Each K4 leg waits for the previous leg's
handoff push. The wall time to the last cloud result is K4's: about 27 h, or 33 h with margin,
plus the gaps between legs.

K4's figure is the pre-Fix-9 run. Its classifier-route fits gain the step columns, which cost
1.6 times per point fit and up to 4 times per sequential fit (plan 3.6, measured 2026-11-19). The
plan bounds the cells that move at 28.4 CPU-h, so K4 may need a third or fourth leg. The relay
absorbs that, and each leg reports its projection.

## What stays local, and why

| item | study | CPU-h | why it cannot run in the cloud |
| --- | --- | --- | --- |
| Q2 | `vector-mtp` | 124 | R `lmtp` reference; its input is the Python fit's density ratios (below) |
| Q4 | `mtp-boundaries` | 70 | R `lmtp`, same reason; also declares `exactness.csv`, which `--skip-reference` refuses |
| Q5 | `dose-response-npcausal` | 58.5 | R `npcausal`; the declared form has no `--skip-reference` |
| Q6 | `stratified-incremental-msm` | 11.2 | R `npcausal`; the declared form has no `--skip-reference` |
| Q7 | `longitudinal-mtp` | 6 | R `lmtp`; the input is the Python fit's density ratios |
| Q8 | `longitudinal-sdr` | 5 | R `lmtp`, same |
| Q9a | `policy-point-mtp` | 4 | R `lmtp`, same |

Local total: 278.7 CPU-h (348 with margin), about 17.4 h at 16 jobs (21.8 h with margin), one
item at a time, largest first, as in `runner-brief-regenerations.md`.

The R studies stay local for three reasons:
- **The cloud cannot build the images.** `cleverly-lmtp-crossfit:1.5.4` and
  `cleverly-npcausal:0.1.0-56a5ac1` are built locally from `rocker/r-ver:4.5.2` by
  `install2.r` from CRAN plus a GitHub tarball, and cloud R package downloads are blocked. No
  registry holds either image, so neither can be pulled. A rebuild would not match anyway: the
  driver keys reference checkpoints by the image's content digest, and the digest is gated.
- **The committed reference rows cannot be reused.** Each of these `lmtp` studies writes the
  Python fit's `ratio__<plan>__<node>` and `shift__...` columns into the sample archive
  (`pairing_columns` in each `tests/studies/canonical_*.py`), and the R adapters
  (`lmtp_mtp_adapter.R`, `lmtp_sdr_adapter.R`, `lmtp_vector_adapter.R`) fit `lmtp` on those
  supplied ratios. Fix-9 changes those ratios, so the reference must refit. The `cleverly-cache`
  volume cannot serve either, because its leaf key includes the samples' content hash.
- **`shift-policies` is the exception.** Its sample is the drawn frame alone, and its
  `run_study.R` computes the true density ratio itself, so its reference rows do not depend on
  the Python fit. Its study code is unchanged since the last merge of `main`. A two-replicate
  smoke at `58538bfa` with `--skip-reference` and no Docker daemon (2026-11-20) reproduced the
  committed `lmtp` rows exactly and moved the `cleverly` rows by at most 6.2e-4.

Q3 cannot be split into parallel parts: its property module has no part or stream selector, and
a declared run takes only `--output`, `--jobs` and `--fresh`. It can run in sequence. Every
finished key is an atomic checkpoint file in the run's scratch, so K4 is a relay: each leg runs
the unchanged declared command for at most 16 h, stops, packs the scratch, and pushes it. The next
leg restores the scratch on a fresh runner with the same library versions, and the same command
resumes. A cloud restart already leaves the scratch in that state. `runner-brief-assembly.md`
uses the same restore.

## What a runner must never do

- Change code, seeds, thresholds, cells, replicate counts or tests, or edit any file outside the
  item's artifact directory (K4 handoffs: outside `fix9-relay/`).
- Pass flags other than those shown, pass `--fresh`, or run a smoke into the study directory.
- Rerun a study after it has written its artifacts, or edit, filter or delete an artifact or a
  checkpoint.
- Open a pull request, or push to any branch other than the item's result or handoff branch.
- If anything fails or does not match, stop, keep everything, and report back. Do not improvise.

## Common setup (every runner)

1. Clone, check out the run commit on the result branch, and push the branch, so that `HEAD`
   equals its upstream as the run guard requires:

   ```bash
   git clone https://github.com/esbraun/cleverly-tmle.git
   cd cleverly-tmle
   git fetch origin claude/project-thread-3rxpsh
   git checkout -B "$BRANCH" "$RUN_COMMIT"
   git push -u origin "$BRANCH"
   ```

   `RUN_COMMIT=58538bfa7ce7a5395afa2137aa447db1b707e81e` except for K2. If the push is
   rejected because the remote branch already exists at another commit, stop and report.
2. Install: `python -m venv .venv && .venv/bin/pip install -e '.[dev]'`. K4 legs after the
   first install differently (K4, "Later legs").
3. **Run guard**, before every launch and every relaunch:

   ```bash
   test "$(git rev-parse HEAD)" = "$RUN_COMMIT" && echo "HEAD ok"
   test "$(git rev-parse HEAD)" = "$(git rev-parse '@{u}')" && echo "upstream ok"
   test -z "$(git status -s)" && echo "clean ok"
   ```

4. Environment, in every shell that launches or checks a run:

   ```bash
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
          VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export PYTHONPATH="$PWD" JOBS="$(nproc --all)"
   export WORK="$(cd .. && pwd)/fix9-$ITEM"; mkdir -p "$WORK"
   ```

Set `ITEM`, `BRANCH` and `RUN_COMMIT` from the runner's section before Setup.

## Launching, the 2-hour limit, and keepalive

**Launch every run detached, from an ordinary foreground command.** The tool's own background
option stops its task after 2 hours, and part P8 lost its run that way. Start the run with
`nohup ... < /dev/null &` inside a normal foreground call, as each section shows, and write its
PID to `$WORK/pid`. Do not add `setsid`: in the tool's shell it forks, and `$!` then names a
process that has already exited. Never pass the run to the background option, and never wait on it
with a background waiter.

**Keepalive.** Cloud machines restart when a session sits idle, and a restart kills the run.
Keep the session active until the run exits. Run the runner's check command as one foreground
command, again and again, and never end your turn while the run is unfinished. Each call stays
under the tool's 10-minute limit.

**Stall rule.** If the log and the checkpoint count have not grown for 30 minutes while the
process runs, report the log's last 60 lines and `ps -eo pid,etime,pcpu,rss,args | grep -i python`.
Do not kill the run.

**Relaunch.** If the process is gone (a restart, the 2-hour stop, or anything else) and the run
had not finished:
1. Confirm that no run process remains: `pgrep -fa '[r]egenerate\.py|[r]m18_comparator'`
   prints nothing. The brackets keep the pattern from matching your own command line. Never
   `pkill -f`.
2. Leave the checkpoints as they are. Each key is written through a temporary file and an atomic
   rename, and the driver clears its own markers when it resumes.
3. **Relaunch trap.** A plain-form run (K1) writes artifacts into its study directory before it
   ends, and the run key hashes the tree. If `git status -s` prints anything, move those files to
   `$WORK/stray/` (never delete them) until it prints nothing, and say so in the report.
4. Rerun Setup steps 3 and 4, then the same launch command. A declared run (K3, K4) needs a
   **new, empty** `--output` each time (K3: `declared-2`, `declared-3`, ...; K4:
   `declared-$LEG-r2`, `declared-$LEG-r3`, ..., appending to the same log with `>>` and leaving
   `$WORK/leg-start` as it is). The log must print the
   same `run scratch:` path and report reused checkpoints. If it starts from zero, stop and
   report.
5. If the driver refuses with `another driver holds .../_lock` and no run process exists, remove
   only that `_lock` file.

## Results and push (K1, K2, K3, and K4's last leg)

1. The run must exit 0. A gated study whose verdict fails still writes its record and then exits
   with the driver's error. Commit the record and report the error with the failing cells. Any
   other non-zero exit, a traceback, or a `refused` line: stop, do not commit, and report the
   last 60 lines of the log.
2. `git status --porcelain` must list only paths under the item's artifact directory. Anything
   elsewhere: stop and report.
3. Commit with the message the section gives, and push to `$BRANCH`.
4. **Push fallback.** If `git push` fails server-side (an error naming `commit_refs`), push the
   same files with the GitHub `push_files` tool to `esbraun/cleverly-tmle`, branch `$BRANCH`, in
   batches of at most 200 files, and say how many batches in the report.

## K1: `shift-policies`

`ITEM=shift-policies BRANCH=fix9/regen-shift-policies RUN_COMMIT=58538bfa7ce7a5395afa2137aa447db1b707e81e`.
Plain form, at the declared 800 replicates. `--skip-reference` reuses the committed `lmtp` rows
and failure records, so no container starts and Docker is not needed.

```bash
nohup .venv/bin/python tests/canonical/lmtp_shift/regenerate.py --skip-reference \
  --jobs "$JOBS" > "$WORK/regenerate.log" 2>&1 < /dev/null &
echo $! > "$WORK/pid"
```

Check command:

```bash
sleep 240; kill -0 "$(cat "$WORK/pid")" 2>/dev/null && echo RUNNING || echo EXITED; tail -3 "$WORK/regenerate.log"
```

If the run refuses with `--skip-reference cannot pair the committed reference rows with this
run`, a Python fit failed and the reference must refit on the new samples. Stop, commit nothing,
and report: the item returns to the local queue.

Commit:

```bash
git add tests/canonical/lmtp_shift/
git commit -m "Regenerate shift-policies on the Fix-9 code" \
  -m "Declaration commit 58538bfa7ce7a5395afa2137aa447db1b707e81e; jobs $JOBS; unmodified driver with --skip-reference: the lmtp rows are the committed ones, whose input does not depend on the Python fit."
```

The manifest does not record that the reference was reused, so the commit message and the
report must say so.

## K5: `hazard-mtp` with the gated untruncated cells (added 2026-11-21)

`ITEM=hazard-mtp BRANCH=fix9/regen-hazard-mtp-gated RUN_COMMIT=336bac14303ac013267fa74db01d99da1c1e5f22`.
This is the exception to the declaration commit above. `336bac14` is hazard-mtp's own
declaration under plan 7 step 13: on the Fix-9 code the untruncated density route's IC gap halves,
so `untruncated_density` is gated with two calibration cells (4,400 draws each, on a fresh stream).
It is a declared run of the whole study, about 19.4 CPU-h, about 5 h at 4 jobs. No R, no Docker.
Common setup, then:

```bash
nohup .venv/bin/python tests/canonical/hazard_mtp/regenerate.py \
  --output "$WORK/declared" --jobs "$JOBS" > "$WORK/regenerate.log" 2>&1 < /dev/null &
echo $! > "$WORK/pid"
sleep 60; grep -m1 "run scratch" "$WORK/regenerate.log"
```

Use K1's check command. At each check, also count the busy loky workers
(`ps -eo pid,pcpu,args | grep -c "[l]oky"`, or the Python children of `$(cat "$WORK/pid")`). After a
session restart, or whenever fewer than `$JOBS` are busy outside the last few minutes, stop the
process group and relaunch the same command with a new `--output` (`declared-r2`, ...). The resume
reuses every checkpoint. The driver halves its workers on each pool break and never raises them
again. Record each relaunch for the commit message.

When it exits 0, commit only the study's directory:

```bash
git add tests/canonical/hazard_mtp/
git commit -m "Regenerate hazard-mtp with the gated untruncated density cells" \
  -m "Declaration commit 336bac14303ac013267fa74db01d99da1c1e5f22 (plan 7 step 13); jobs $JOBS; unmodified driver; relaunches: <list or none>."
```

Report `properties.csv`'s `passed` column for the two `untruncated_density__correctly_specified`
cells, and any row whose `passed` is False. A red row is not a reason to rerun or change anything:
report it.

## K2: RM18 CD

Runs only after the row thread has merged K1's artifacts into `claude/project-thread-3rxpsh` and
pushed. The row thread names that commit in the thread; set `RUN_COMMIT` to it and
`ITEM=rm18 BRANCH=fix9/regen-rm18`. No R, no Docker. Common setup, then:

```bash
nohup .venv/bin/python -m tests.diagnostics.rm18_comparator_density.run \
  --part CD --output "$WORK/rm18" --jobs "$JOBS" > "$WORK/rm18.log" 2>&1 < /dev/null &
echo $! > "$WORK/pid"
```

Use K1's check command with `rm18.log`. When it exits, `$WORK/rm18/cd-validation.csv` must read
`holds` on both rows. If either reads `fails`, stop and report; do not loosen `TOLERANCE` and do
not commit. Otherwise copy `cd-reading.csv`, `cd-validation.csv`, `cd-rows.csv.gz` and `run.log`
from `$WORK/rm18/` over the files in `tests/diagnostics/rm18_comparator_density/`, and commit
only that directory:

```bash
git add tests/diagnostics/rm18_comparator_density/
git commit -m "Regenerate the RM18 CD reading on the Fix-9 shift-policies rows" \
  -m "Run commit $RUN_COMMIT (58538bfa plus the merged shift-policies regeneration); jobs $JOBS; unmodified diagnostic."
```

The row thread then updates the registered-excess pin in
`tests/unit/test_rm18_comparator_density_diagnostic.py` and the roadmap's 0.064762 and 0.043925.

## K3: `mtp-density-tails` assembly

Follow `runner-brief-assembly.md`, which now runs in the cloud or locally.

## K4: `mtp-policy-variance`, a relay

`ITEM=mtp-policy-variance BRANCH=fix9/regen-mtp-policy-variance RUN_COMMIT=58538bfa7ce7a5395afa2137aa447db1b707e81e`.
Declared form, no comparator, no container. The run checkpoints about 82,400 keys (14,400
primary, 68,000 property). The row thread numbers the legs 1, 2, 3, and so on, and names the
leg in the runner's message; `export LEG=<that number>` with the other variables.

### The scratch snippet (every leg)

This prints the declared run's scratch directory and writes the resume key the driver will
compute, without running anything:

```bash
.venv/bin/python - <<'PY' > "$WORK/scratch.txt"
import dataclasses, json, os, sys
from pathlib import Path
sys.argv = ["regenerate"]
from tests.canonical import regenerate as driver
from tests.studies import canonical_mtp_policy_variance as study
here = Path("tests/canonical/mtp_policy_variance").resolve()
arguments = driver._arguments(study, here, None)
declared = dataclasses.replace(study.STUDY, replicates=arguments.replicates, n=arguments.n,
                               scenario_n=driver._declared_sizes(study.STUDY, arguments.n))
key = driver.run_key(declared, driver.reference_environment(study))
Path(os.environ["WORK"], "key.json").write_text(
    json.dumps(driver.canonical(key), sort_keys=True, indent=1) + "\n", encoding="utf-8", newline="\n")
print(driver.runs_root() / declared.slug / driver.digest(key)[:12])
PY
export SCRATCH="$(cat "$WORK/scratch.txt")"; echo "$SCRATCH"
```

At `58538bfa` on a clean tree this printed `.../cleverly/runs/mtp-policy-variance/9f7a7caeee5a`
on the row thread's machine. The last twelve characters depend on the library versions, so
another value is not an error by itself.

### Leg 1

1. Common setup steps 1 to 4. Then save the exact library set for the later legs:
   `.venv/bin/pip freeze --exclude-editable > "$WORK/freeze.txt"`.
2. Run the scratch snippet. `$SCRATCH` must not exist yet (`test ! -e "$SCRATCH" && echo fresh`).
   If it exists, stop and report.
3. Record the leg's start and launch:

   ```bash
   date -u +%s > "$WORK/leg-start"
   nohup .venv/bin/python tests/canonical/mtp_policy_variance/regenerate.py \
     --output "$WORK/declared-1" --jobs "$JOBS" > "$WORK/regenerate-1.log" 2>&1 < /dev/null &
   echo $! > "$WORK/pid"
   sleep 60; grep -m1 "run scratch" "$WORK/regenerate-1.log"
   ps -o pid=,pgid=,args= -p "$(cat "$WORK/pid")"
   ```

   The printed `run scratch:` path must equal `$SCRATCH`, and `ps` must show the Python process
   with its PID equal to its process group (the handoff stops the group). If either check fails,
   stop the run (the handoff's step 1) and report.

### Later legs (2, 3, ...)

1. Common setup step 1 with the same `BRANCH` and `RUN_COMMIT`. The remote branch already exists
   at `58538bfa`, so the push prints that it is up to date. Any other answer: stop and report.
2. Fetch and check the previous leg's handoff (`PREV=$((LEG - 1))`):

   ```bash
   git fetch origin "fix9/relay-mtp-policy-variance-$PREV"
   mkdir -p "$WORK/in"
   git archive "origin/fix9/relay-mtp-policy-variance-$PREV" fix9-relay | tar -x -C "$WORK/in"
   (cd "$WORK/in/fix9-relay" && sha256sum -c SHA256SUMS)
   ```

   Every line must read `OK`.
3. Install the same library set as leg 1, then the package without resolving anything:

   ```bash
   python -m venv .venv
   .venv/bin/pip install -r "$WORK/in/fix9-relay/freeze.txt"
   .venv/bin/pip install --no-deps -e .
   cp "$WORK/in/fix9-relay/freeze.txt" "$WORK/freeze.txt"
   ```

   If the runner's `python` is another version than leg 1's, the next step's key check fails.
4. Common setup steps 3 and 4, then the scratch snippet. `$SCRATCH` must not exist yet. Restore
   the scratch and check the key:

   ```bash
   test ! -e "$SCRATCH" && echo fresh
   mkdir -p "$(dirname "$SCRATCH")"
   cat "$WORK/in/fix9-relay"/scratch.tar.* | tar -x -C "$(dirname "$SCRATCH")"
   cmp "$WORK/key.json" "$SCRATCH/_key.json" && echo "key ok"
   find "$SCRATCH" -name '*.pkl.gz' | wc -l      # must equal the previous leg's reported count
   ```

   If `cmp` reports a difference, the library versions or the commit differ from leg 1: stop
   and report. Do not edit `_key.json`.
5. Record the start and launch as in leg 1, with `declared-$LEG` and `regenerate-$LEG.log`:

   ```bash
   date -u +%s > "$WORK/leg-start"
   nohup .venv/bin/python tests/canonical/mtp_policy_variance/regenerate.py \
     --output "$WORK/declared-$LEG" --jobs "$JOBS" > "$WORK/regenerate-$LEG.log" 2>&1 < /dev/null &
   echo $! > "$WORK/pid"
   sleep 60; grep -m1 "run scratch" "$WORK/regenerate-$LEG.log"; grep -m3 "reusing" "$WORK/regenerate-$LEG.log"
   ```

   The `run scratch:` path must equal `$SCRATCH`, and the log must report reused checkpoints. If
   it starts fitting from zero, stop the run and report.

### Check command (every leg)

```bash
sleep 240; kill -0 "$(cat "$WORK/pid")" 2>/dev/null && echo RUNNING || echo EXITED; tail -2 "$WORK/regenerate-$LEG.log"; find "$SCRATCH" -name '*.pkl.gz' | wc -l; echo "leg hours: $(( ($(date -u +%s) - $(cat "$WORK/leg-start")) / 3600 ))"
```

Write the count and the time into `$WORK/progress.txt` once an hour.

**Projection.** At 2 h into each leg, report the count, the keys finished per hour over the last
hour, and the projected number of legs left (about 82,400 keys in all; property keys run slower
than primary keys, so report the rate, not a finish time).

### The handoff rule

At **15.5 h** of leg time, if the run is still going: when the remaining keys at the last two
hours' rate would take under 3 h, let it finish and go to "Results and push". Otherwise hand off:

1. Stop the run and its workers:

   ```bash
   kill -TERM -- -"$(cat "$WORK/pid")"; sleep 30
   pgrep -g "$(cat "$WORK/pid")" && kill -KILL -- -"$(cat "$WORK/pid")"
   sleep 10; pgrep -g "$(cat "$WORK/pid")" || echo stopped
   ```

2. Pack the scratch, without its lock, into pieces under GitHub's file limit:

   ```bash
   mkdir -p "$WORK/handoff"
   tar -C "$(dirname "$SCRATCH")" --exclude=_lock -cf - "$(basename "$SCRATCH")" \
     | split -b 90m -d -a 3 - "$WORK/handoff/scratch.tar."
   cp "$WORK/freeze.txt" "$WORK/regenerate-$LEG.log" "$WORK/handoff/"
   find "$SCRATCH" -name '*.pkl.gz' | wc -l > "$WORK/handoff/count.txt"
   (cd "$WORK/handoff" && sha256sum scratch.tar.* freeze.txt count.txt > SHA256SUMS)
   ```

3. Commit the handoff on its own branch from `58538bfa`. It is never merged:

   ```bash
   git checkout -b "fix9/relay-mtp-policy-variance-$LEG" 58538bfa7ce7a5395afa2137aa447db1b707e81e
   mkdir fix9-relay && cp "$WORK/handoff/"* fix9-relay/
   git add -f fix9-relay/
   git commit -m "mtp-policy-variance declared run, relay leg $LEG" \
     -m "Declaration commit 58538bfa7ce7a5395afa2137aa447db1b707e81e; jobs $JOBS; $(cat fix9-relay/count.txt) keys; unmodified driver."
   git push -u origin "fix9/relay-mtp-policy-variance-$LEG"
   ```

   `push_files` cannot carry 90 MB pieces. If the push fails, keep `$WORK` and `$SCRATCH`, stay
   in the keepalive loop, and report. The row thread decides.
4. Report (below) and end the leg. The row thread starts the next leg.

### The last leg

When the run exits 0, follow "Results and push" on `fix9/regen-mtp-policy-variance` (switch back
with `git checkout fix9/regen-mtp-policy-variance` if a handoff branch is checked out; the tree
must still be clean):

```bash
git add tests/canonical/mtp_policy_variance/
git commit -m "Regenerate mtp-policy-variance on the Fix-9 code" \
  -m "Declaration commit 58538bfa7ce7a5395afa2137aa447db1b707e81e; jobs $JOBS; unmodified driver, run as $LEG relay legs resuming one scratch (fix9/relay-mtp-policy-variance-1 to -$((LEG - 1)))."
```

`run.log` records only the last leg's wall time. The report gives every leg's.

## Report back

Report to the project thread **"Fix MTP density-ratio tail weighting"** when a push lands, when a
K4 leg hands off, or when a runner stops on a failure. Give:
- the runner (and K4 leg), its branch and commit SHA, and the run commit (`58538bfa...`, or K2's);
- the exit status and the last 30 lines of the log;
- for a gated study, the failing cells if any;
- K1: that the `lmtp` rows were reused through `--skip-reference`;
- K4: the `run scratch:` line, the `reusing` lines, the key count at the start and end of the leg,
  the handoff branch, the sha256 lines, and the projection;
- the start and end times, `nproc --all`, every relaunch with its cause, every file moved by the
  relaunch trap, and any step that failed, quoted exactly.
