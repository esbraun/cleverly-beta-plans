# X132 slope-warning regeneration runner brief (2026-12-03, rev 3)

Plan rev 8, section 5.4: regenerate the `calibration-slope-warning` property cells after the
joined Bonferroni family. Rev 2 resolved study review S2 to S4 and M1 to M4, and rev 3 resolves the repeat review's B1,
S5, S6, M5, M6 and N5 (`study-review-slope-regen.md`). Commit `12405ff5` carries S1: the manifest text now says K = 4.
This work is mechanical and needs no design judgment.

**Report to:** the row thread "Deliver roadmap row X132".

- **Never** change code, thresholds, seeds, laws or tests.
- Never rerun anything to change a result.
- If you hit a traceback, a refusal or a failed check below, stop and report it to the row thread.
  Do not patch anything.
- Never pass `--fresh` or `--allow-failures`.

## What moves and why

On every slope law, each fit now tests K = 4 members: two slopes and two inverse-weight members
(`NuisanceDiagnostics._family_size`). The review measured this on 280 refits. The slope rule's
critical value moves from 2.2414 to 2.4977.

**The cells that move are the 7 `__rule` cells:**

- `warning_rate`: `calibrated_weak`, `calibrated_strong`, `correct_weak`,
  `correct_nested_weak`, `randomized`;
- `power`: `overconfident_moderate`, `underconfident_strong`.

The rest stays fixed:

- **The 4 `fixed_band` controls** read `pooled_slope`, which does not depend on the critical value.
  Their `rejected` values and verdicts do not move. Only their `covered` column is rewritten.
- **The primary** `replicates.parquet` (1.959964) is reused through `--reuse-subject`.
- **The gates** all pass with certainty at 2.4977, as the review showed: every `warning_rate`
  upper bound is at most 0.060 against a ceiling of 0.10, and the power lower bounds are 0.9995
  against a floor of 0.80.

## Placement and budget

Use one cloud runner with 4 vCPU. The run is Python only, with no R and no Docker.

- **Measured cost:** 0.025 s per fit plus read, at `34e3ca96`, measured both by me and by the
  review.
- **Work:** 70,000 property fits, about 0.5 CPU-hours. That is about 10 to 20 minutes of wall time
  on 4 cores, plus about 45 minutes to set up and push. The budget is 4 CPU-hours.
- **Budget check:** if the run is on track for more than 1.5 times this estimate, post that to the
  row thread and keep running.

## Shell variables

Environment variables do not survive from one Bash call to the next; `cd` does.

- Run **Setup and Run in one call**.
- Start every later block with the variables line it shows. Use `run-2` (and so on) after a
  restart.
- A block that uses `S` checks that it is not empty first.

## Setup and Run (one call)

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x132-slope-regen 12405ff59641c3c34deec8c5d8f6898f5c4f286f   # from claude/project-thread-nzzhpp
git push -u origin claude/x132-slope-regen
test -z "$(git status --porcelain)" || { echo "tree dirty: stop"; exit 1; }
J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
O=/tmp/x132-slope/run-1   # a new empty directory outside the repo; run-2 after a restart
mkdir -p $O
nohup .venv/bin/python -m tests.canonical.calibration_slope_warning.regenerate \
    --reuse-subject --jobs $J --output $O > $O.log 2>&1 &
echo $! > $O.pid
```

**Keep `--output` outside the repository.** This avoids the relaunch trap:

- The resume key includes the tree's state.
- A run that writes into the repository and then dies leaves the tree dirty.
- A relaunch from a dirty tree gets a new key and loses every checkpoint, or the guard refuses it.

**Record the scratch path.** The log prints `run scratch: <path>` only after the imports, under
`~/.cache/cleverly/runs/calibration-slope-warning/`. Record it in a later call, once that line is
there:

```bash
O=/tmp/x132-slope/run-1
grep -q '^run scratch:' $O.log && grep -m1 '^run scratch:' $O.log | cut -d' ' -f3- > $O.scratch
S=$(cat $O.scratch 2>/dev/null); test -n "$S" && echo "scratch $S" || echo "not yet: rerun this block in a minute"
```

### Keepalive

Cloud machines restart when a session sits idle. Never end your turn while the run is alive. Poll
in the foreground every 3 to 5 minutes and print one line per poll. A foreground `sleep` is
blocked in Claude Code, so wait with `timeout 240 tail -f /dev/null || true` between polls:

```bash
O=/tmp/x132-slope/run-1; S=$(cat $O.scratch); test -n "$S" || { echo "no scratch path"; exit 1; }
kill -0 $(cat $O.pid) 2>/dev/null && echo alive || echo stopped; \
  find "$S/checkpoints" -name '*.pkl.gz' | wc -l; tail -n 1 $O.log    # count of 70000
```

## Checkpoints, pushes and resume

### Checkpoint push

Push one tarball holding the checkpoints and `_key.json`, plus the scratch path and the log.

- **When:** every 15 minutes while the run is alive.
- **Where:** branch `claude/x132-slope-regen-ckpt`, from a second worktree. Never commit into the
  running tree.
- **First push:** creates the branch from the run branch.
- **Later pushes and restores:** always build on `origin/claude/x132-slope-regen-ckpt`. Never
  reset that branch.

```bash
cd /home/user/cleverly-tmle
O=/tmp/x132-slope/run-1; S=$(cat $O.scratch); C=/tmp/x132-slope-ckpt
test -n "$S" || { echo "no scratch path"; exit 1; }
if [ ! -d $C ]; then
  git worktree prune
  if git ls-remote --exit-code origin claude/x132-slope-regen-ckpt >/dev/null; then
    git fetch origin claude/x132-slope-regen-ckpt
    git worktree add $C -B claude/x132-slope-regen-ckpt origin/claude/x132-slope-regen-ckpt
  else
    git worktree add --no-track $C -B claude/x132-slope-regen-ckpt origin/claude/x132-slope-regen
  fi
fi
mkdir -p $C/run-checkpoints
tar czf $C/run-checkpoints/checkpoints.tgz --exclude='*.tmp' --exclude='*.started' \
    --warning=no-file-changed --warning=no-file-removed -C "$S" checkpoints _key.json
rc=$?; echo "tar exit $rc"    # 1 is expected while the run writes; 2 is an error: report it
[ $rc -le 1 ] || { echo "tar failed: stop and report"; exit 1; }
cp $O.log $C/run-checkpoints/run.log; cp $O.scratch $C/run-checkpoints/scratch-path.txt
cd $C && git add -f run-checkpoints && git commit -qm "X132 slope regen checkpoint $(find "$S/checkpoints" -name '*.pkl.gz' | wc -l)" && git push -q origin claude/x132-slope-regen-ckpt
```

- **Why tar can exit 1.** Each checkpoint is written to a `.tmp` file and moved into place, so
  every `.pkl.gz` in the archive is complete. An exit of 1 ("file changed as we read it") is
  expected while the run writes.
- **After each push:** post its commit to the row thread.
- **If `git push` fails server-side** ("commit_refs"): push the same files through the REST git
  data API (guide `environment.md`, cloud sessions). That is three blobs, with the tarball at
  about 18 MB.

### After a machine restart

A restore keeps its key only on the same environment image: the same Python, numpy, scipy, pandas
and scikit-learn. On another image the relaunch gets a new key and starts clean. That is harmless,
but it loses the checkpoints, so report it.

1. Restore the checkpoints:

   ```bash
   cd /home/user/cleverly-tmle
   C=/tmp/x132-slope-ckpt
   git worktree prune
   git fetch origin claude/x132-slope-regen-ckpt
   git worktree add $C -B claude/x132-slope-regen-ckpt origin/claude/x132-slope-regen-ckpt
   S=$(cat $C/run-checkpoints/scratch-path.txt); test -n "$S" || { echo "no scratch path"; exit 1; }
   mkdir -p "$S" && tar xzf $C/run-checkpoints/checkpoints.tgz -C "$S" && echo restored
   ```

2. Run the "Setup and Run" block again in one call, at the same commit, with
   `O=/tmp/x132-slope/run-2`. Use `run-2` in every later block. `--jobs` may differ.
3. Record the scratch path as above, and check that it equals the restored one. Check that the log
   reports the reused checkpoints. If the path differs, the key changed: report it and let the run
   continue clean.

## Finish

Finish in the main tree, after the process has exited. Nothing is running at that point, so the
rule against committing into the running tree no longer applies.

1. **Wait for the run to exit.** Wait until `kill -0 $(cat $O.pid)` fails and the log shows the
   artifacts written. A refusal or a traceback means stop and report.
2. **Copy the artifacts in.**

   ```bash
   cd /home/user/cleverly-tmle
   O=/tmp/x132-slope/run-1     # the last run-N
   cp $O/* tests/canonical/calibration_slope_warning/
   git status -s
   ```

3. **Check the change set.** `git status -s` must list only modified files (`M`) in
   `tests/canonical/calibration_slope_warning/`:
   - **Must change:** `manifest.json`, `properties.csv` and `property-replicates.parquet`.
   - **May change:** `replicates.parquet` and `performance-tests.csv`, as the check below allows.
     The manifest names the new bytes of both, so **commit them, never revert them**.
   - **Must not change:** `summary.csv` and `equivalence.csv`.
   - **Any new file**, such as a failure file, means stop and report, and commit nothing.

   Then run this check (the repeat review's tested script). It must print `CHANGESET PASS`:

   ```bash
   cd /home/user/cleverly-tmle
   .venv/bin/python - <<'EOF'
   import io, subprocess
   import numpy as np, pandas as pd, pyarrow.parquet as pq
   d = "tests/canonical/calibration_slope_warning/"
   def old(name):
       return io.BytesIO(subprocess.run(["git", "show", f"HEAD:{d}{name}"], capture_output=True, check=True).stdout)
   table = pq.read_table(old("replicates.parquet")).equals(pq.read_table(d + "replicates.parquet"))
   a, b = pd.read_csv(old("performance-tests.csv")), pd.read_csv(d + "performance-tests.csv")
   num = a.select_dtypes("number").columns
   perf = (list(a.columns) == list(b.columns) and a.shape == b.shape
           and a.drop(columns=num).equals(b.drop(columns=num))
           and bool(np.allclose(a[num], b[num], rtol=1e-12, atol=1e-15, equal_nan=True)))
   print("replicates.parquet same table:", table, "| performance-tests.csv same to rounding:", perf)
   print("CHANGESET", "PASS" if table and perf else "FAIL")
   EOF
   ```

4. **Run the witness and the controls.** This confirms the run used K = 4 and left the
   `fixed_band` controls alone. It prints only the cells' checks, never the file. It must print
   `WITNESS PASS` and `CONTROLS PASS`:

   ```bash
   cd /home/user/cleverly-tmle
   .venv/bin/python - <<'EOF'
   import io, subprocess
   import pandas as pd
   path = "tests/canonical/calibration_slope_warning/properties.csv"
   p = pd.read_csv(path).set_index("cell")
   q = pd.read_csv(io.BytesIO(subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True, check=True).stdout)).set_index("cell")
   # cell: (expected coverage, rejection lower = prop-only at 2.4977, committed rejection, must fall)
   W = {
       "calibrated_strong__rule": (0.9875, 0.0125, 0.0539, True),
       "calibrated_weak__rule": (0.9875, 0.0050, 0.0364, True),
       "correct_nested_weak__rule": (0.8808, 0.0036, 0.0403, True),
       "correct_weak__rule": (0.9943, 0.0000, 0.0225, False),
       "randomized__rule": (0.5243, 0.0000, 0.0228, False),
       "overconfident_moderate__rule": (1.0000, 1.0000, 1.0000, False),
       "underconfident_strong__rule": (1.0000, 1.0000, 1.0000, False),
   }
   bad = []
   for cell, (cov, low, old, fall) in W.items():
       c, r = float(p.at[cell, "coverage"]), float(p.at[cell, "rejection_rate"])
       ok = abs(c - cov) <= 0.0002 and low - 1e-9 <= r <= old + 1e-9 and (r < old if fall else True)
       print(f"{cell}: coverage {c:.4f} (expect {cov:.4f}), rejection {r:.4f} in [{low:.4f}, {old:.4f}]", "ok" if ok else "FAIL")
       bad += [] if ok else [cell]
   print("WITNESS", "PASS" if not bad else f"FAIL {bad}")
   controls = [c for c in q.index if c.endswith("__fixed_band")]
   moved = [c for c in controls
            if float(p.at[c, "rejection_rate"]) != float(q.at[c, "rejection_rate"])
            or str(p.at[c, "passed"]) != str(q.at[c, "passed"])]
   print(f"{len(controls)} fixed_band controls checked")
   print("CONTROLS", "PASS" if len(controls) == 4 and not moved else f"FAIL {moved}")
   EOF
   ```

   - **Coverage:** must match to 4 decimals. The tolerance of 0.0002 allows two boundary ties in
     10,000.
   - **Rejection:** each rate must lie between the prop-only value and the committed value, and
     fall strictly below the committed value on `calibrated_strong`, `calibrated_weak` and
     `correct_nested_weak`.
   - **Controls:** the 4 `__fixed_band` rows must keep `rejection_rate` and `passed` exactly.
   - **On any FAIL:** stop and report, and commit nothing.

5. **Commit and report.** Commit every changed file with your own trailers, and run
   `git push origin claude/x132-slope-regen`. Report to the row thread:
   - the commit;
   - the `git status -s` list;
   - the CHANGESET, WITNESS and CONTROLS output;
   - each cell's `passed`.
6. **Leave the rest to the row thread.** Do not edit any README, doc or study module, and do not
   open a PR. The row thread updates the prose, the generated cell tables and the validation grid
   (review N1). The fast suite fails on those docs until then.

## Smoke

The CLI cannot smoke this run end to end: `--replicates` other than 10,000 skips the properties,
and `--reuse-subject` then refuses the budget. The review instead ran `generate_property_rows`
with 20 replicates and then `summarize_properties`, clean on all 11 cells, and refit 280
replicates that reproduce the committed slopes and SEs to 6.6e-15.
