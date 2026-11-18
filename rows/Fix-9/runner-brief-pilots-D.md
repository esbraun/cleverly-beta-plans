# PRIORITY: fix study

## Runner brief: mtp-density-tails pilots, set D (calibration extensions)

Row Fix-9, study `mtp-density-tails`. This brief is mechanical: follow it exactly and make no
design choice. The declared extension rule calls for 400 more draws on two calibration arms whose
plug-in pass probability at R = 3,200 is below 0.90 after their 400 set-C draws:
`calibration_classifier_G` (plug-in 0.878) and `calibration_LTMLE` (plug-in 0.162). The rule
allows at most three extensions per arm. To save round trips this part runs one extension block
for `calibration_classifier_G` (replicates 400 to 799) and all three for `calibration_LTMLE`
(replicates 400 to 1,599). The design test reads the rule block by block (0:400, 0:800, and so
on), stops at the first block where it decides, and ignores every draw past that stop, so running
blocks ahead is the same as running them one at a time. **Later `LTMLE` blocks may go unused**: if
the rule stops at 800 or 1,200, the draws beyond it are committed but never read. It has **one
part, D-1, and one runner**, at commit `c258b9be`. That commit holds sets A to C folded and the
block-by-block reading, and runs the same code set C ran: `src/` and the study's fit and law
modules are unchanged since `2e6a33b0`.

**Seeds.** An extension block draws the next 400 replicates of the arm's own pilot stream,
`stream_seed(STUDY, "pilot", label, replicate)`, as the pilot rule and the driver's docstring
state (`--replicates 400:800`, and so on). These are fresh draws for these arms: no earlier set
holds them.

| part | what runs | draws | CPU-h (pilot seconds) | CPU-h with 25% margin | wall at 4 cores | result branch |
| --- | --- | --- | --- | --- | --- | --- |
| D-1 | replicates 400 to 799 of `calibration_classifier_G`; replicates 400 to 1,599 of `calibration_LTMLE` | 1,600 | 38.7 | 48.4 | about 10 h | `fix9/pilots-d-1` |

CPU-h per label at set C's per-draw seconds: `calibration_classifier_G` 4.84 (400 draws, a
median of about 44 s each); `calibration_LTMLE` 33.8 (1,200 draws, a median of about 99 s
each). An `LTMLE`
draw writes nothing for about a minute and a half: that is expected, not a hang.

## What a runner must never do

- Change code, seeds, thresholds, cell lists, draw counts or tests, or edit any file under
  `src/` or `tests/` except by adding the checkpoint files in "Where results go".
- Rerun a draw to change its result, delete a finished draw, or filter rows. A pilot row whose
  `refusal` field is not empty is a pilot finding: keep it.
- Change the launch command's replicate ranges, or pass `--draws`; run `--collect` or
  `--readings`; run the declared run (`regenerate.py`); or run any other label.
- Stop early because some `LTMLE` blocks may go unused. Run every listed draw.
- Decide on a further extension. The coordinator reads the folded pilot and decides.
- Open a pull request, or push to any branch other than `fix9/pilots-d-1`.
- If anything in this brief fails or does not match, stop the run, keep every checkpoint, and
  report back (see "Report back"). Do not improvise a fix.

## Setup

1. Clone `https://github.com/esbraun/cleverly-tmle` and check out the exact commit:

   ```bash
   git clone https://github.com/esbraun/cleverly-tmle.git
   cd cleverly-tmle
   git fetch origin claude/project-thread-3rxpsh
   git checkout -B fix9/pilots-d-1 c258b9be
   ```

2. Install: `python -m venv .venv && .venv/bin/pip install -e '.[dev]'`.
3. **Run guard.** All three checks must pass before the first launch and before every relaunch:

   ```bash
   test "$(git rev-parse HEAD)" = "$(git rev-parse c258b9be^{commit})" && echo "HEAD ok"
   git branch -r --contains c258b9be | grep -q 'origin/claude/project-thread-3rxpsh' && echo "pushed ok"
   test -z "$(git status -s)" && echo "clean ok"
   ```

   HEAD must equal c258b9be, which is pushed upstream on `claude/project-thread-3rxpsh`, and
   `git status -s` must print nothing. The checkpoints are written outside the tree (below), so
   the tree stays clean for the whole run.
4. Environment, set in every shell that launches or checks the run:

   ```bash
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
          VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export JOBS="$(nproc --all)"
   ```

5. Checkpoint directory, a sibling of the clone (outside the tree), **empty at the first launch**:
   `export CK="$(cd .. && pwd)/fix9-pilots-d-1/checkpoints"` then `mkdir -p "$CK"`. `CK` must be
   exported, because the launch reads it inside `sh -c`. Never point
   `--output` at a directory under `tests/canonical/`.

## Part D-1

The driver takes one replicate range per call, so the launch chains two calls in one background
job: `LTMLE` first, then classifier G. Launch (background, logged):

```bash
nohup sh -c '
  .venv/bin/python -m tests.studies.mtp_density_tails_pilot --jobs "$JOBS" \
    --output "$CK" --replicates 400:1600 --labels calibration_LTMLE &&
  .venv/bin/python -m tests.studies.mtp_density_tails_pilot --jobs "$JOBS" \
    --output "$CK" --replicates 400:800 --labels calibration_classifier_G
' > "$CK/../run.log" 2>&1 &
```

Done when the completion check prints `1200` replicates, from `400` to `1599`, for
`calibration_LTMLE`, and `400` replicates, from `400` to `799`, for `calibration_classifier_G`.

## Keepalive

The runner machine restarts when a session sits idle, and a restart kills background jobs. Keep
the session active for the whole run. Run this as one foreground command, again and again, and
never end your turn while the run is unfinished:

```bash
sleep 240; pgrep -fa 'mtp_density_tails_pilot' | head -2; tail -2 "$CK/../run.log"; wc -l "$CK"/*.jsonl | tail -1
```

Each call stays under the tool's 10-minute limit. When `pgrep` prints nothing, go to the
completion check. If the machine restarted, go to "Relaunch".

## Relaunch after a stop or restart

1. Confirm no run process remains (`pgrep -fa 'mtp_density_tails_pilot'` prints nothing).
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

3. **Relaunch trap.** If `git status -s` prints anything, move those untracked files to
   `../fix9-pilots-d-1/stray/` (never delete them) until `git status -s` is empty, and say so
   in the report. Then rerun the run guard (Setup step 3).
4. Re-export the environment (Setup step 4) and `CK` (`export CK=...`, Setup step 5), then run the launch command
   unchanged. The driver skips every draw already checkpointed. Its log must show it resuming
   (`wc -l "$CK"/*.jsonl` grows from where it stopped). If a checkpoint restarts from zero, stop
   and report.

## Completion check

```bash
.venv/bin/python - "$CK" <<'EOF'
import collections, json, sys, pathlib
for path in sorted(pathlib.Path(sys.argv[1]).glob("*.jsonl")):
    rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    reps = {r["replicate"] for r in rows}
    keys = collections.Counter((r["replicate"], r["reading"]) for r in rows)
    refused = sum(1 for r in rows if r.get("refusal"))
    print(path.stem, len(reps), "replicates", min(reps), max(reps),
          "duplicate rows", sum(v > 1 for v in keys.values()), "refused rows", refused)
EOF
```

Each label must show the count and range stated in Part D-1 and no duplicate rows, and no other
label may appear. If a count is short, relaunch. A refused row does not count as missing: keep it and
report the count.

## Where results go

Commit the two checkpoints, unchanged, beside set C's rows of the same labels. Use the new names
below so that set C's files are not touched; the fold reads each row's own label:

```bash
cp "$CK/calibration_classifier_G.jsonl" \
  tests/canonical/mtp_density_tails/pilot-checkpoints-c/calibration_classifier_G-ext1.jsonl
cp "$CK/calibration_LTMLE.jsonl" \
  tests/canonical/mtp_density_tails/pilot-checkpoints-c/calibration_LTMLE-ext1-3.jsonl
git add tests/canonical/mtp_density_tails/pilot-checkpoints-c/
git commit -m "Pilot checkpoints, mtp-density-tails set D part 1" \
  -m "Extensions: replicates 400-799 of calibration_classifier_G, 400-1599 of calibration_LTMLE. Commit c258b9be, jobs $(nproc --all), unmodified driver."
git push -u origin fix9/pilots-d-1
```

Do not run `--collect`: the coordinator folds the extension into `pilot.csv.gz`. Do not open a
pull request.

**Push fallback.** If `git push` fails server-side (an error naming `commit_refs`), push the same
two files to the same branch with the GitHub `push_files` tool: repository
`esbraun/cleverly-tmle`, branch `fix9/pilots-d-1` (create it from c258b9be first if it does not
exist), one entry per file with its exact contents.

## Report back

Report to the project thread **"Fix MTP density-ratio tail weighting"** when the push lands, or
when you stop on a failure. Give:

- the result branch and its commit SHA (or the `push_files` commit);
- the output of the completion check;
- `nproc --all`, the start and end times, and the number of relaunches, with the cause of each;
- any file moved by the relaunch trap, and any step of this brief that failed, quoted exactly.
