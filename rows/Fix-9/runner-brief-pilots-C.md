# PRIORITY: fix study

## Runner brief: mtp-density-tails pilots, set C (the re-pilot)

Row Fix-9, study `mtp-density-tails`. This brief is mechanical: follow it exactly and make no
design choice. It reruns, at a fixed commit, every pilot label that two changes made after sets A
and B move: the thin-stretch count's bound (`9debbd19`) and the classifier steps' one-sided
observed bound (`360eff5e`), plus one reproduction-check label. Commit `2e6a33b0` holds both,
and the driver's pilot sets, which fold set C after A and B and mark each earlier row of a rerun
label and replicate `superseded` (those rows stay committed). Nothing committed after `ed4be08e`
changes what a set-C label computes: the later commits add tests, fix a `hazard-mtp` study learner
that no set-C label imports, add refusals to `--collect`, which a runner does not run, and edit a
user-guide page. It has **two parts, C-1 and C-2, one runner each**; they can run at
the same time.

**Seeds.** The re-pilot uses the **same seeds** as sets A and B. A pilot draw's seed is
`stream_seed(STUDY, "pilot", label, replicate)`, which no declared cell reads, and the pilot rule
fixes it per label and replicate. Rerunning a label therefore refits the same data under the new
code, so each change is read draw by draw. A draw the changes do not move reproduces its old
`estimate`, `std_error` and `ratio_error`; `seconds` always differs, and set A's stored `covered`
predates the quadrature truths, so a reproduction check compares those three fields only (the
readings recompute coverage from the current truth). No fresh pilot stream is drawn. Because both
fixes were diagnosed on these draws, the set-C pass on the rerun labels is in-sample for the fix;
the reading reports the fresh-seed checks beside it.

| part | what runs | draws | CPU-h (pilot seconds) | CPU-h with 25% margin | wall at 4 cores | result branch |
| --- | --- | --- | --- | --- | --- | --- |
| C-1 | `calibration_LTMLE`, `calibration_SDR` | 800 | 31.6 | 39.5 | about 8 h | `fix9/pilots-c-1` |
| C-2 | `ic_gap_tail_C_n20000`, `ic_gap_C_n20000`, `classifier_G_n2000`, `classifier_C_n2000`, `classifier_S_n2000`, `classifier_Gcap_n2000` (reproduction check), `classifier_G_n20000`, `calibration_classifier_G`, `calibration_classifier_S` | 3,920 | 20.0 | 25.0 | about 5 h | `fix9/pilots-c-2` |

CPU-h per label, at the committed pilot's per-draw seconds:

- C-1: `calibration_LTMLE` 10.5 (400 draws x about 94 s); `calibration_SDR` 21.1 (400 x about
  188 s).
- C-2: `ic_gap_tail_C_n20000` 2.53 (3,000 draws); `ic_gap_C_n20000` 0.02; `classifier_G_n2000`
  0.89, `classifier_C_n2000` 0.90, `classifier_S_n2000` 0.83, `classifier_Gcap_n2000` 0.72;
  `classifier_G_n20000` 3.64; `calibration_classifier_G` 5.48; `calibration_classifier_S` 5.01.

Why these labels, and not others (for the reader; the runner does not act on it):

- The thin-stretch bound moves 163 rows of law C: 162 draws of `ic_gap_tail_C_n20000` and draw 25
  of `ic_gap_C_n20000`. Each label reruns whole: the driver takes one replicate range, and the
  unmoved draws reproduce their rows, which checks the claim that they do not move.
- The one-sided bound moves every undeclared classifier fit whose policy keeps or loses an observed
  edge step: G, C and S at 2,000, G at 20,000, the G and S classifier calibration arms, and
  the longitudinal default route (both continuous nodes). On the longitudinal labels a column scan
  of all 400 draws (`probes/rule-a/long_columns.py`) finds a retained step column whose held-out
  values differ from the old rule's on 14 `LTMLE` draws and 12 `SDR` draws, so both labels rerun. Full
  fits confirm it: on flagged `LTMLE` draws 81 and 173 the `up then history` estimands move by
  2.2e-5 and 7.2e-6 and their SE by under 1e-4 relative, while unflagged draws 0 to 2 are
  bit-identical (`probes/rule-a/ltmle_parent_*.txt`).
- `classifier_Gcap_n2000` does **not** move: under `Shift(1, cap=3.30)` the up piece's inside
  term already needs `x < cap`, so the upper bound the old rule read never binds, and the two rules
  give the same columns (`probes/rule-a/steps_identity.txt`). It reruns as a reproduction check
  (0.72 CPU-h): its `estimate`, `std_error` and `ratio_error` must match set A's.
- Not rerun: the T and Bp2 labels, `calibration_classifier_T` and `classifier_T_n20000`, which
  declare their support, so neither rule reads the observed range; `classifier_C_n20000` and
  `classifier_S_n20000`, which run without the steps only; every density, DR, `ic_gap` and
  cluster label of a law other than C, and C's other grid labels, which the bound does not move.

A `calibration_SDR` draw takes about three minutes and writes nothing until it finishes: that is
expected, not a hang.

## What a runner must never do

- Change code, seeds, thresholds, cell lists, draw counts or tests, or edit any file under
  `src/` or `tests/` except by copying the checkpoint files in "Where results go".
- Rerun a draw to change its result, delete a finished draw, or filter rows. A pilot row whose
  `refusal` field is not empty is a pilot finding: keep it.
- Pass `--draws` or `--replicates`, run `--collect` or `--readings`, run the declared run
  (`regenerate.py`), or run any label not listed in your part.
- Apply the extension rule. Extensions are decided when the coordinator reads the folded set, not
  by a runner; do not add draws to any label.
- Open a pull request, or push to any branch other than your part's result branch.
- If anything in this brief fails or does not match, stop the run, keep every checkpoint, and
  report back (see "Report back"). Do not improvise a fix.

## Setup

In what follows, `<part>` is `c-1` or `c-2`, lower case, as in your part's result branch.

1. Clone `https://github.com/esbraun/cleverly-tmle` and check out the exact commit:

   ```bash
   git clone https://github.com/esbraun/cleverly-tmle.git
   cd cleverly-tmle
   git fetch origin claude/project-thread-3rxpsh
   git checkout -B fix9/pilots-<part> 2e6a33b0
   ```

2. Install: `python -m venv .venv && .venv/bin/pip install -e '.[dev]'`.
3. **Run guard.** All three checks must pass before the first launch and before every relaunch:

   ```bash
   test "$(git rev-parse HEAD)" = "$(git rev-parse 2e6a33b0^{commit})" && echo "HEAD ok"
   git branch -r --contains 2e6a33b0 | grep -q 'origin/claude/project-thread-3rxpsh' && echo "pushed ok"
   test -z "$(git status -s)" && echo "clean ok"
   ```

   HEAD must equal 2e6a33b0, which is pushed upstream on `claude/project-thread-3rxpsh`, and
   `git status -s` must print nothing. The checkpoints are written outside the tree (below), so
   the tree stays clean for the whole run.
4. Environment, set in every shell that launches or checks the run:

   ```bash
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
          VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export JOBS="$(nproc --all)"
   ```

5. Checkpoint directory, a sibling of the clone (outside the tree), **empty at the first launch**:
   `CK="$(cd .. && pwd)/fix9-pilots-<part>/checkpoints"` then `mkdir -p "$CK"`.
   Never point `--output` at `tests/canonical/mtp_density_tails/pilot-checkpoints`: that is set
   A and B, and the driver would skip every draw already there.

## Part C-1: the longitudinal default-route labels

Result branch `fix9/pilots-c-1`. Launch (background, logged):

```bash
nohup .venv/bin/python -m tests.studies.mtp_density_tails_pilot --jobs "$JOBS" \
  --output "$CK" --labels calibration_LTMLE calibration_SDR \
  > "$CK/../run.log" 2>&1 &
```

Done when the completion check prints `400` replicates for each of the two labels.

## Part C-2: the law-C grid labels and the point classifier labels

Result branch `fix9/pilots-c-2`. Launch (background, logged):

```bash
nohup .venv/bin/python -m tests.studies.mtp_density_tails_pilot --jobs "$JOBS" \
  --output "$CK" --labels \
  ic_gap_tail_C_n20000 ic_gap_C_n20000 classifier_G_n2000 classifier_C_n2000 \
  classifier_S_n2000 classifier_Gcap_n2000 classifier_G_n20000 \
  calibration_classifier_G calibration_classifier_S \
  > "$CK/../run.log" 2>&1 &
```

Done when the completion check prints these replicate counts: `3000` for
`ic_gap_tail_C_n20000`; `30` for `ic_gap_C_n20000`; `20` for each `classifier_*_n2000`; `10` for
`classifier_G_n20000`; `400` for each `calibration_classifier_*`.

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
   `../fix9-pilots-<part>/stray/` (never delete them) until `git status -s` is empty, and say so
   in the report. Then rerun the run guard (Setup step 3).
4. Re-export the environment (Setup step 4) and `CK`, then run your part's launch command
   unchanged. The driver skips every draw already checkpointed. Its log must show it resuming
   (`wc -l "$CK"/*.jsonl` grows from where it stopped). If a checkpoint restarts from zero, stop
   and report.

## Completion check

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

Every label of your part must show the count stated for it, with replicates from 0 to the count
minus one, and no other label may appear. If a count is short, relaunch. A refused row does not
count as missing: keep it and report the count.

## Where results go

Each part commits its label checkpoints, unchanged, to the set-C directory and nothing else. The
directory name is fixed by the driver's pilot sets; do not use another:

```bash
mkdir -p tests/canonical/mtp_density_tails/pilot-checkpoints-c
cp "$CK"/*.jsonl tests/canonical/mtp_density_tails/pilot-checkpoints-c/
git add tests/canonical/mtp_density_tails/pilot-checkpoints-c/
git commit -m "Pilot checkpoints, mtp-density-tails set C part <N>" \
  -m "Labels: the labels of part C-<N>. Commit 2e6a33b0, jobs $(nproc --all), unmodified driver, same pilot seeds."
git push -u origin fix9/pilots-<part>
```

`<N>` is 1 or 2. The branch is cut from 2e6a33b0, as in Setup step 1. The two parts write
different files, so their branches merge without conflict. Do not run `--collect`: the coordinator
folds both parts into `pilot.csv.gz`, where the set A and B rows of these labels stay, marked
`superseded`. Do not open a pull request.

**Push fallback.** If `git push` fails server-side (an error naming `commit_refs`), push the same
files to the same branch with the GitHub `push_files` tool: repository `esbraun/cleverly-tmle`,
branch `fix9/pilots-<part>` (create it from 2e6a33b0 first if it does not exist), one entry per file
with its exact contents.

## Report back

Report to the project thread **"Fix MTP density-ratio tail weighting"** when the push lands, or
when you stop on a failure. Give:

- the part, the result branch and its commit SHA (or the `push_files` commit);
- the output of the completion check;
- `nproc --all`, the start and end times, and the number of relaunches, with the cause of each;
- any file moved by the relaunch trap, and any step of this brief that failed, quoted exactly.
