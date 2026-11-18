# PRIORITY: fix study

## Runner brief: mtp-density-tails pilots, set B (the grid-reading pilots)

Row Fix-9, study `mtp-density-tails`. This brief is mechanical: follow it exactly and make no
design choice. It runs, at a fixed commit, every pilot label that set A did not run. It has **one part, B-1, and one runner**. The three
own-seed control streams are not piloted: they are declared-run draws and run only after the
declaration, in declared parts P4 and P7. Commit `e3c42ffa` holds the grid fix (a thin
outer stretch is cut only beyond three spans) and the frozen booster ceilings, which these
labels need; set A's labels do not read the grid and stay on `b053ebca`.

| part | what runs | draws | CPU-h (smoke) | CPU-h with 25% margin | wall at 4 cores | result branch |
| --- | --- | --- | --- | --- | --- | --- |
| B-1 | 51 pilot labels: `calibration_density_{G,T,C}`, `calibration_dr_{G,T}`, the 12 `ic_gap_*`, the 5 `ic_gap_tail_*_n20000`, the 5 `cluster_*`, the 8 `logistic_*`, the 10 `boosting_*`, the 4 `stacked_*`, `learned_{B,U}` | 33,000 | 42.3 | 53 | about 12 h | `fix9/pilots-b-1` |

CPU-h per item, at the smoke's per-draw seconds (one process per fit, 3 to 4 processes on 4 vCPU):

- B-1: `ic_gap_tail_*` 8.1 (3,000 draws x 2.25, 1.31, 1.27, 2.27, 2.58 s on G, T, C, B, U);
  `cluster_*` 2.0; `stacked_*` 24.5 (1.8, 1.7, 7 and 14 on G, T, C, S: about 1,300 s per draw on
  G and T, 5,000 s on C and 10,000 s on S); `boosting_*_n20000` 6.2 (450 to 645 s per draw);
  `boosting_*_n2000` 0.5 (about 15 s); `logistic_*` 0.3; `learned_*` 0.3 (about 29 s); the
  calibration and `ic_gap` labels 0.4 together.

A `stacked_C` or `stacked_S` draw runs one to three hours with no output: that is expected, not a
hang. Do not stop it.

## What a runner must never do

- Change code, seeds, thresholds, cell lists, draw counts or tests, or edit any file under
  `src/` or `tests/` except by copying the checkpoint files in "Where results go".
- Rerun a draw to change its result, delete a finished draw, or filter rows. A pilot row whose
  `refusal` field is not empty is a pilot finding: keep it.
- Pass `--draws` or `--replicates`, run `--collect` or `--readings`, run the declared run
  (`regenerate.py`), or run any label or stream not listed in your part.
- Open a pull request, or push to any branch other than your part's result branch.
- If anything in this brief fails or does not match, stop the run, keep every checkpoint, and
  report back (see "Report back"). Do not improvise a fix.

## Setup

1. Clone `https://github.com/esbraun/cleverly-tmle` and check out the exact commit:

   ```bash
   git clone https://github.com/esbraun/cleverly-tmle.git
   cd cleverly-tmle
   git fetch origin claude/project-thread-3rxpsh
   git checkout -B fix9/pilots-b-1 e3c42ffa   
   ```

2. Install: `python -m venv .venv && .venv/bin/pip install -e '.[dev]'`.
3. **Run guard.** All three checks must pass before the first launch and before every relaunch:

   ```bash
   test "$(git rev-parse HEAD)" = "$(git rev-parse e3c42ffa^{commit})" && echo "HEAD ok"
   git branch -r --contains e3c42ffa | grep -q 'origin/claude/project-thread-3rxpsh' && echo "pushed ok"
   test -z "$(git status -s)" && echo "clean ok"
   ```

   HEAD must equal e3c42ffa, which is pushed upstream on `claude/project-thread-3rxpsh`, and
   `git status -s` must print nothing. The checkpoints are written outside the tree (below), so
   the tree stays clean for the whole run.
4. Environment, set in every shell that launches or checks the run:

   ```bash
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
          VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export JOBS="$(nproc --all)"
   ```

5. Checkpoint directory, a sibling of the clone (outside the tree):
   `CK="$(cd .. && pwd)/fix9-pilots-b-1/checkpoints"` then `mkdir -p "$CK"`.
   A draw is its label's or stream's seed for its replicate number, so a resumed run reproduces
   exactly the draws it would have made.

## Part B-1: the grid-reading pilot labels

Result branch `fix9/pilots-b-1`. Each label appends one JSON line per reading of each draw to
`$CK/<label>.jsonl`. Launch (background, logged):

```bash
nohup .venv/bin/python -m tests.studies.mtp_density_tails_pilot --jobs "$JOBS" \
  --output "$CK" --labels \
  calibration_density_G calibration_density_T calibration_density_C calibration_dr_G \
  calibration_dr_T ic_gap_G_n2000 ic_gap_G_n20000 ic_gap_T_n2000 ic_gap_T_n20000 \
  ic_gap_C_n2000 ic_gap_C_n20000 ic_gap_S_n2000 ic_gap_S_n20000 ic_gap_B_n2000 ic_gap_B_n20000 \
  ic_gap_U_n2000 ic_gap_U_n20000 ic_gap_tail_G_n20000 ic_gap_tail_T_n20000 \
  ic_gap_tail_C_n20000 ic_gap_tail_B_n20000 ic_gap_tail_U_n20000 cluster_C_n20000 \
  cluster_G_n2000 cluster_G_n20000 cluster_T_n2000 cluster_T_n20000 logistic_G_n2000 \
  logistic_T_n2000 logistic_C_n2000 logistic_S_n2000 logistic_G_n20000 logistic_T_n20000 \
  logistic_C_n20000 logistic_S_n20000 boosting_G_n2000 boosting_T_n2000 boosting_C_n2000 \
  boosting_S_n2000 boosting_B_n2000 boosting_U_n2000 boosting_G_n20000 boosting_T_n20000 \
  boosting_C_n20000 boosting_S_n20000 stacked_G stacked_T stacked_C stacked_S learned_B \
  learned_U \
  > "$CK/../run.log" 2>&1 &
```

Done when the completion check prints these replicate counts: `400` for each
`calibration_density_*` and `calibration_dr_*`; `80` for each `ic_gap_*_n2000` and `30` for each
`ic_gap_*_n20000`; `3000` for each `ic_gap_tail_*` and each `cluster_*`; `20` for each
`boosting_*_n2000`, `logistic_*_n2000` and `learned_*`; `10` for each `boosting_*_n20000` and
`logistic_*_n20000`; `5` for each `stacked_*`.

## Keepalive

The runner machine restarts when a session sits idle, and a restart kills background jobs. Keep
the session active for the whole run. Run this as one foreground command, again and again, and
never end your turn while the run is unfinished:

```bash
sleep 240; pgrep -fa 'mtp_density_tails_pilot' | head -2; tail -2 "$CK/../run.log"; find "$CK" -type f | wc -l
```

Each call stays under the tool's 10-minute limit. When `pgrep` prints nothing, go to the
completion check. If the machine restarted, go to "Relaunch".

## Relaunch after a stop or restart

1. Confirm no run process remains (`pgrep -fa 'mtp_density_tails_pilot'` prints
   nothing).
2. Trim the last replicate block of each checkpoint. A kill can cut a draw's lines
   short, and the driver counts a replicate as done once any of its lines exist. Rows of a draw
   are written together, so dropping the final block reruns only that one draw with its same
   seed:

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

3. **Relaunch trap.** If `git status -s` prints anything, move those untracked files to
   `../fix9-pilots-b-1/stray/` (never delete them) until `git status -s` is empty, and say so in
   the report. Then rerun the run guard (Setup step 3).
4. Re-export the environment (Setup step 4) and `CK`, then run your part's launch command
   unchanged. The driver skips every draw already checkpointed. Its log must show it resuming
   (`wc -l "$CK"/*.jsonl` grows from where it stopped). If a checkpoint restarts from zero, stop and report.

## Completion check

Part B-1:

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

Every label must show the count stated in Part B-1, with replicates from 0 to the count minus
one. If one does not, relaunch. A refused row does not count as missing: keep it and report the
count.

## Where results go

Part B-1 commits the label checkpoints, unchanged, and nothing else:

```bash
mkdir -p tests/canonical/mtp_density_tails/pilot-checkpoints
cp "$CK"/*.jsonl tests/canonical/mtp_density_tails/pilot-checkpoints/
git add tests/canonical/mtp_density_tails/pilot-checkpoints/
git commit -m "Pilot checkpoints, mtp-density-tails set B part 1" \
  -m "Labels: the 51 labels of part B-1. Commit e3c42ffa, jobs $(nproc --all), unmodified driver."
git push -u origin fix9/pilots-b-1
```

The branch is cut from e3c42ffa, as in Setup step 1. Do not run `--collect`: the coordinator
folds every part into `pilot.csv.gz`. Do not open a pull request.

**Push fallback.** If `git push` fails server-side (an error naming `commit_refs`), push the same
files to the same branch with the GitHub `push_files` tool: repository `esbraun/cleverly-tmle`,
branch `fix9/pilots-b-1` (create it from e3c42ffa first if it does not exist), one entry per file
with its exact contents.

## Report back

Report to the project thread **"Fix MTP density-ratio tail weighting"** when the push lands, or
when you stop on a failure. Give:

- the part, the result branch and its commit SHA (or the `push_files` commit);
- the output of the completion check;
- `nproc --all`, the start and end times, and the number of relaunches, with the cause of each;
- any file moved by the relaunch trap, and any step of this brief that failed, quoted exactly.
