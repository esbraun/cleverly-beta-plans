# PRIORITY: fix study

## Runner brief: mtp-density-tails pilots, set A (density-grid-free)

Row Fix-9, study `mtp-density-tails`. This brief is mechanical: follow it exactly and make no
design choice. It runs pilot labels that do not read the density grid, at a fixed commit, with
their cells and seeds unchanged. It has **two parts, one runner each**. Each part has its own
section and its own result branch.

| part | labels | draws | CPU-h (smoke) | CPU-h with 25% margin | wall at 4 cores | result branch |
| --- | --- | --- | --- | --- | --- | --- |
| A-1 | `calibration_LTMLE`, `calibration_SDR` | 400 each | 41.4 | 52 | about 13 h | `fix9/pilots-a-1` |
| A-2 | `calibration_classifier_{G,T,S}` (400 each) and the ten `classifier_*` labels (20 draws at 2,000, 10 at 20,000) | 1,320 | 35.0 | 44 | about 11 h | `fix9/pilots-a-2` |

The CPU-h figures come from a smoke at the same commit: one process per fit, 3 to 4 processes on
4 vCPU. Per draw, in seconds: LTMLE 121, SDR 252, calibration classifier G 53, T 58, S 47,
`classifier_*_n2000` 132 to 190, `classifier_{G,T}_n20000` 1,475 and 1,604,
`classifier_{C,S}_n20000` 579 and 587.

## What a runner must never do

- Change code, seeds, thresholds, cell lists, draw counts or tests, or edit any file under
  `src/` or `tests/` except by copying the checkpoint files in "Where results go".
- Rerun a draw to change its result, delete a finished draw, or filter rows. A row whose
  `refusal` field is not empty is a pilot finding: keep it.
- Pass `--draws` or `--replicates`, run `--collect`, or run any label not listed in your part.
- Open a pull request, or push to any branch other than your part's result branch.
- If anything in this brief fails or does not match, stop the run, keep every checkpoint, and
  report back (see "Report back"). Do not improvise a fix.

## Setup (both parts)

1. Clone `https://github.com/esbraun/cleverly-tmle` and check out the exact commit:

   ```bash
   git clone https://github.com/esbraun/cleverly-tmle.git
   cd cleverly-tmle
   git fetch origin claude/project-thread-3rxpsh
   git checkout -B fix9/pilots-a-N b053ebca   # N is your part: 1 or 2
   ```

2. Install: `python -m venv .venv && .venv/bin/pip install -e '.[dev]'`.
3. **Run guard.** All three checks must pass before the first launch and before every relaunch:

   ```bash
   test "$(git rev-parse HEAD)" = "$(git rev-parse b053ebca^{commit})" && echo "HEAD ok"
   git branch -r --contains b053ebca | grep -q 'origin/claude/project-thread-3rxpsh' && echo "pushed ok"
   test -z "$(git status -s)" && echo "clean ok"
   ```

   HEAD must equal b053ebca, which is pushed upstream on `claude/project-thread-3rxpsh`, and
   `git status -s` must print nothing. The checkpoints are written outside the tree (below), so
   the tree stays clean for the whole run.
4. Environment, set in every shell that launches or checks the run:

   ```bash
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
          VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export JOBS="$(nproc --all)"
   ```

5. Checkpoint directory, a sibling of the clone (outside the tree):
   `CK="$(cd .. && pwd)/fix9-pilots-a-N/checkpoints"` with N your part. Each label appends one
   JSON line per reading of each draw to `$CK/<label>.jsonl`. A draw is that label's seed for
   its replicate number, so a resumed run reproduces exactly the draws it would have made.

## Part A-1: longitudinal default-route pilots

Result branch `fix9/pilots-a-1`. Launch (background, logged):

```bash
nohup .venv/bin/python -m tests.studies.mtp_density_tails_pilot --jobs "$JOBS" \
  --output "$CK" --labels calibration_LTMLE calibration_SDR \
  > "$CK/../run.log" 2>&1 &
```

Done when each of `calibration_LTMLE.jsonl` and `calibration_SDR.jsonl` holds replicates 0 to
399 (the check in "Completion check" prints `400` for each).

## Part A-2: classifier pilots

Result branch `fix9/pilots-a-2`. Launch (background, logged):

```bash
nohup .venv/bin/python -m tests.studies.mtp_density_tails_pilot --jobs "$JOBS" \
  --output "$CK" --labels calibration_classifier_G calibration_classifier_T \
  calibration_classifier_S classifier_G_n2000 classifier_T_n2000 classifier_C_n2000 \
  classifier_S_n2000 classifier_Gcap_n2000 classifier_Bp2_n2000 classifier_G_n20000 \
  classifier_T_n20000 classifier_C_n20000 classifier_S_n20000 \
  > "$CK/../run.log" 2>&1 &
```

Done when the completion check prints `400` for each `calibration_classifier_*`, `20` for each
`classifier_*_n2000` and `10` for each `classifier_*_n20000`.

## Keepalive (both parts)

The runner machine restarts when a session sits idle, and a restart kills background jobs. Keep
the session active for the whole run. Run this as one foreground command, again and again, and
never end your turn while the run is unfinished:

```bash
sleep 240; pgrep -fa mtp_density_tails_pilot | head -2; tail -2 "$CK/../run.log"; wc -l "$CK"/*.jsonl
```

Each call stays under the tool's 10-minute limit. When `pgrep` prints nothing, go to the
completion check. If the machine restarted, go to "Relaunch".

## Relaunch after a stop or restart (both parts)

1. Confirm no pilot process runs (`pgrep -fa mtp_density_tails_pilot` prints nothing).
2. Trim the last replicate block of each checkpoint. A kill can cut a draw's lines short, and the
   driver counts a replicate as done once any of its lines exist. Rows of a draw are written
   together, so dropping the final block reruns only that one draw with its same seed:

   ```bash
   .venv/bin/python - "$CK" <<'EOF'
   import json, sys, pathlib
   for path in sorted(pathlib.Path(sys.argv[1]).glob("*.jsonl")):
       lines = [l for l in path.read_text().splitlines() if l.strip()]
       good = []
       for line in lines:
           try:
               good.append(json.loads(line))
           except json.JSONDecodeError:
               break
       if good:
           last = good[-1]["replicate"]
           while good and good[-1]["replicate"] == last:
               good.pop()
       path.write_text("".join(json.dumps(row) + "\n" for row in good))
       print(path.name, "kept", len({row["replicate"] for row in good}), "replicates")
   EOF
   ```

3. **Relaunch trap.** The run key of a regenerate run hashes the tree, and a stray untracked file
   breaks the guard. This run writes nothing into the tree, but check anyway: if `git status -s`
   prints anything, move those untracked files to `../fix9-pilots-a-N/stray/` (never delete
   them) until `git status -s` is empty, and say so in the report. Then rerun the run guard
   (Setup step 3).
4. Re-export the environment (Setup step 4) and `CK`, then run your part's launch command
   unchanged. The driver skips every replicate already in a checkpoint. Its log must show it
   resuming: `wc -l` grows from where it stopped, not from zero. If a checkpoint restarts from
   zero, stop and report.

## Completion check (both parts)

```bash
.venv/bin/python - "$CK" <<'EOF'
import json, sys, pathlib
for path in sorted(pathlib.Path(sys.argv[1]).glob("*.jsonl")):
    rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    reps = {r["replicate"] for r in rows}
    refused = sum(1 for r in rows if r.get("refusal"))
    print(path.stem, len(reps), "replicates", min(reps), max(reps), "refused rows", refused)
EOF
```

Every label of your part must show the count stated in its section, with replicates from 0 to
the count minus one. If one does not, relaunch (above). A refused row does not count as missing:
keep it and report the count.

## Where results go (both parts)

Commit the checkpoint files the run wrote, unchanged, and nothing else:

```bash
mkdir -p tests/canonical/mtp_density_tails/pilot-checkpoints
cp "$CK"/*.jsonl tests/canonical/mtp_density_tails/pilot-checkpoints/
git add tests/canonical/mtp_density_tails/pilot-checkpoints/
git commit -m "Pilot checkpoints, mtp-density-tails set A part N" \
  -m "Labels: <your labels>. Commit b053ebca, jobs $(nproc --all), unmodified driver."
git push -u origin fix9/pilots-a-N
```

The branch is cut from b053ebca, as in Setup step 1. Do not run `--collect`: the coordinator folds
both parts and the other sets into `pilot.csv.gz`. Do not open a pull request.

**Push fallback.** If `git push` fails server-side (an error naming `commit_refs`), push the same
files to the same branch with the GitHub `push_files` tool: repository `esbraun/cleverly-tmle`,
branch `fix9/pilots-a-N` (create it from b053ebca first if it does not exist), and one entry per
`tests/canonical/mtp_density_tails/pilot-checkpoints/<label>.jsonl` with the file's exact contents.

## Report back

Report to the project thread **"Fix MTP density-ratio tail weighting"** when the push lands, or
when you stop on a failure. Give:

- the part, the result branch and its commit SHA (or the `push_files` commit);
- the output of the completion check;
- `nproc --all`, the start and end times, and the number of relaunches, with the cause of each;
- any file moved by the relaunch trap, and any step of this brief that failed, quoted exactly.
