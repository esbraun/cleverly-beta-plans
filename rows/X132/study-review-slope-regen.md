# X132 slope-warning regeneration: pre-run study design review (2026-12-03)

Reviewed: plan rev 8 section 5.4, `rows/X132/brief-slope-regen.md`, and cleverly-tmle at
`34e3ca96` (study code `tests/studies/calibration_slope_warning*.py`, driver
`tests/canonical/regenerate.py`, `src/cleverly/validation/nuisance.py`,
`src/cleverly/validation/_weight_calibration.py`). Fits and recomputations were run from a
throwaway worktree of `34e3ca96` with `PYTHONPATH=src:.`. No data file was printed.

## Verdict: fix then run

The design is right. The 7 `__rule` cells are exactly the cells the change moves. Keeping the 4
`fixed_band` controls and the reused primary is correct. `read()` uses the shipped family size on
every fit. All gates still pass with certainty at 2.4977, and no threshold changes. Four defects
in the brief and the study's run record need fixing before launch: the manifest text, the resume
path, the keepalive line and the finish step. Each fix is an edit to the brief or a one-string
edit to the study module.

Counts: 0 blockers, 4 should-fix, 4 minor, 3 nits.

## What was checked, with evidence

**The family size is traced in code and measured.**

- `read()` (`calibration_slope_warning.py:364-381`) takes `report._family_size`.
- `_family_size` (`nuisance.py:849-859`) is `len(_calibration_tested) + len(weight_calibration.tested)`.
- `_findings` (`nuisance.py:876-877`) passes that same property to `_calibration_parts`, which
  applies `_critical_value(m)` (`nuisance.py:340-342, 366-368`).
- `rule_covers` (`:384-387`) applies `_critical_value(reading.tested)`, so the `covered` column
  and the finding share one critical value on each fit.
- The members come from `_with_weight_calibration` → `members(slopes=len(_calibration_tested))`
  (`nuisance.py:1350-1367`). `_weight_calibration.py:778-801` gives two propensity arms, tested
  out of fold, and groups form on these laws.
- I refit replicates 0 to 39 of all 7 laws at `34e3ca96` (280 fits). `(len(_calibration_tested), _family_size) = (2, 4)` on every fit, with tested members `propensity[0], propensity[1]`.
- `read()` is per fit, so a fit with another m would use its own critical value. The brief's
  "m = 4" is a description, not a hard-coded constant.

**The fits are the committed fits.**

- On those 280 refits, the propensity slope and SE match `property-replicates.parquet` to at most
  6.6e-15.
- The old rule (m_slope = 2, z 2.2414), recomputed over both tested slopes, reproduces every
  committed `rejected` (0 mismatches).
- The `fixed_band` reading matches on 60 refits for each of the 4 controlled laws (0 mismatches).
- The seed streams (`stream_seed(STUDY, "property_sample", family, law, replicate)`) are
  unchanged and correct.

**Only the `__rule` cells move.**

- A finding needs `slope - c se > 0` and an interval that excludes 1. A larger `c` widens the
  interval, so it can only remove findings, never add one. The 280 refits lost 5 warnings and
  gained none.
- `fixed_band` rejects read `pooled_slope`, which does not depend on `c`. Only their `covered`
  column changes, and `warning_rate_verdicts` (`property_verdicts.py:509-525`) reads only
  `rejection_ci_*`.
- The primary rows use `TWO_SIDED = 1.959964` (`cleverly_rows`), not `m`.
- `--reuse-subject` (`regenerate.py:1253-1293`) checks the committed `replicates.parquet` against
  its manifest hash (it matches) and the 10,000 × n = 2000 budget (it matches).
- The expected changed files are `manifest.json`, `properties.csv` and
  `property-replicates.parquet`.

**Pass probabilities are recomputed from the committed rows, not assumed.**

- c_old = 2.2414 and c_new = 2.4977 (`norm.ppf(1 - 0.05/8)`). Rates are Clopper-Pearson 99%, as
  the study reads them. Ceiling = alpha + type_i_margin = 0.10. Power floor = 0.80.
- In the table, "prop-only" counts findings from the propensity slope alone. The committed
  parquet holds no outcome-slope SE, so the new rule rate lies between the prop-only rate at
  c_new (a lower bound) and the committed rate (an upper bound, by monotonicity).
- Before the change, every positive cell held about 0.026 of outcome-only warnings. That is about
  the nominal 0.025 per member at m = 2, so the outcome slope reads as calibrated. The expected
  new rule rates are about 0.013 plus the prop-only rate.

| cell | committed rej [99% CI] | prop-only at c_new [99% CI] | new `coverage` (exact) |
| --- | --- | --- | --- |
| calibrated_strong | 0.0539 [0.0482, 0.0600] | 0.0125 [0.0098, 0.0157] | 0.9875 |
| calibrated_weak | 0.0364 [0.0317, 0.0415] | 0.0050 | 0.9875 |
| correct_nested_weak | 0.0403 [0.0354, 0.0456] | 0.0036 | 0.8808 |
| correct_weak | 0.0225 [0.0189, 0.0266] | 0.0000 | 0.9943 |
| randomized | 0.0228 [0.0191, 0.0269] | 0.0000 | 0.5243 |
| overconfident_moderate (power) | 1.0000 [0.9995, 1] | 1.0000 [0.9995, 1] | 1.0000 |
| underconfident_strong (power) | 1.0000 [0.9995, 1] | 1.0000 [0.9995, 1] | 1.0000 |

- `warning_rate`: every committed upper bound is ≤ 0.060 < 0.10, and the new rates are no
  higher, so the ceiling passes with certainty.
- Power: all 10,000 replicates on each law still warn on the propensity slope alone at 2.4977.
  The smallest |slope − 1|/SE is 6.41 (overconfident) and 7.51 (underconfident), and the smallest
  lower limit is 0.20 > 0. The CI lower bound is 0.9995 ≥ 0.80, so the brief's claim holds.
- `fixed_band` controls are unchanged (lower bounds 0.25 to 0.99, all above 0.10). They remain
  the witnesses that the instrument can fail. Each gate still measures something.

**Thresholds are unchanged.**

- The margins recorded in the committed manifest equal the current `Margins()`. Only the key
  names differ in serialization; the values are equal, including alpha 0.05 and type_i_margin
  0.05.
- `MINIMUM_POWER = 0.80` and `FAILURE_BOUND = 0.01` are unchanged.

**Provenance.**

- The study is Python only (`reference_sha256` is empty), so `provenance-revisions.md` has no row
  to add.
- The module hashes all differ from the committed manifest, as expected. The run records the new
  ones, and they are not gated.
- `tests/unit/test_study_provenance.py` passes at `34e3ca96` (210 passed).

**Cost.** I measured 0.025 s per fit plus read at `34e3ca96`. 70,000 fits is about 0.5 CPU-hours,
which matches the brief and is well inside the plan's 4 CPU-hour budget.

**Smoke.** `generate_property_rows(replicates=20, n_jobs=4)` followed by `summarize_properties`
runs clean on all 11 cells. The CLI cannot smoke this run end to end: `--replicates` other than
10,000 skips the properties, and `--reuse-subject` then refuses the budget.

## Findings

### S1 (should-fix): the manifest will record "each fit tests two models (K = 2)"

- **Evidence.** `CONFIGURATION["fit"]` in `tests/studies/calibration_slope_warning.py` reads "the
  outcome learner returns the known regression, so each fit tests two models (K = 2)". The module
  docstring says the same. The committed manifest carries this text under `configuration.fit`, and
  the run will write it again.
- **Why it matters.** The run uses K = 4. Editing the string after the run leaves the manifest's
  configuration text false and its module hash describing bytes that never ran. The only cure
  would then be another regeneration.
- **Fix, before the run commit.** Change `CONFIGURATION["fit"]` (and the docstring sentence) to say
  each fit tests four members: the propensity and outcome slopes and the two propensity arms'
  inverse-weight members (K = 4, from `NuisanceDiagnostics._family_size`). Then repoint the
  brief's commit to the new head.
- **Out of scope here.** The README and the evidence-page prose stay with the row thread, as the
  brief says.

### S2 (should-fix): the resume path is refused or loses its checkpoints

- **Evidence: the scratch claim.** `_claim_scratch` (`regenerate.py:1147-1170`) refuses a scratch
  that holds `checkpoints/` without a `_key.json` equal to the current key. The brief pushes and
  restores only `checkpoints/`, so a relaunch on a new machine hits "refused: ... holds a run under
  another resume key". The brief then tells the runner to stop.
- **Evidence: the checkpoint branch.** The push snippet runs
  `git worktree add ... -B claude/x132-slope-regen-ckpt origin/claude/x132-slope-regen`. After a
  restart this recreates the checkpoint branch from the run branch, without the checkpoints, and
  the next push is rejected as non-fast-forward.
- **Fix: push.** Push `<scratch>/_key.json` with the checkpoints:
  `cp <scratch>/_key.json /tmp/x132-slope-ckpt/run-checkpoints/`.
- **Fix: restore.** Give explicit restore commands:

  ```bash
  git fetch origin claude/x132-slope-regen-ckpt
  git worktree add /tmp/x132-slope-ckpt -B claude/x132-slope-regen-ckpt origin/claude/x132-slope-regen-ckpt
  mkdir -p <scratch>
  cp -r /tmp/x132-slope-ckpt/run-checkpoints/checkpoints /tmp/x132-slope-ckpt/run-checkpoints/_key.json <scratch>/
  ```

  `<scratch>` is the recorded path. The key holds HEAD, the clean flag, the declaration and the
  Python and library versions, not `--output` or `--jobs`, so the path matches on the same image.

### S3 (should-fix): the keepalive status line cannot see death or progress

- **Evidence: liveness.** `pgrep -f calibration_slope_warning.regenerate` also matches the polling
  shell, whose own command line contains the pattern, so the poll prints `alive` after the run
  dies.
- **Evidence: progress.** Checkpoints sit at `checkpoints/<implementation>/properties/<id>.pkl.gz`
  (`replication.py:284-292`). `ls <scratch>/checkpoints | wc -l` therefore prints 1 for the whole
  run.
- **Fix.** Launch with `... & echo $! > $O.pid`. Poll with:

  ```bash
  kill -0 $(cat $O.pid) 2>/dev/null && echo alive || echo stopped
  find <scratch>/checkpoints -name '*.pkl.gz' | wc -l    # of 70000
  tail -n 1 $O.log
  ```

  As a smaller alternative, keep `pgrep` with the pattern `[c]alibration_slope_warning.regenerate`
  and fix only the count.

### S4 (should-fix): finish step 1 fails

- **Evidence.** `claude/x132-slope-regen` is checked out in `/home/user/cleverly-tmle`. Git refuses
  to switch the second worktree to it ("already checked out at ...").
- **Fix.** Once the run process has exited (`kill -0` fails and the log shows the artifacts
  written), copy the files from `$O` into
  `/home/user/cleverly-tmle/tests/canonical/calibration_slope_warning/` and commit there. Nothing
  is running, so the rule against committing into the running tree no longer applies.

### M1 (minor): give the row thread a mechanical witness that the new critical value took effect

- **Evidence.** The fits reproduce to about 1e-15, so the new `coverage` of each `__rule` cell is
  fixed by the committed estimates and SEs at 2.4977 (table above).
- **Fix: coverage check.** Add the expected coverage column to the brief. Each value must match to
  4 decimals, allowing a tie or two at a boundary.
- **Fix: rejection check.** Each new `rejected` rate must lie between the prop-only value and the
  committed value. It must also fall strictly below the committed value on `calibrated_strong`,
  `calibrated_weak` and `correct_nested_weak`.
- **Fix: on failure.** A failure means the run did not use m = 4: stop and report. This is the
  nonzero witness CLAUDE.md asks for.

### M2 (minor): finish step 3 says only "should be unchanged"

- **Fix: expected changes.** State the exact expected change set: `manifest.json`,
  `properties.csv`, `property-replicates.parquet`.
- **Fix: on any other change.** If any other file changes, or a failure file appears, stop and
  report. This covers `replicates.parquet`, `summary.csv`, `performance-tests.csv` and
  `equivalence.csv`, which are rewritten from the same rows and seeds.

### M3 (minor): restoring on another machine keeps the key only on the same environment

The resume key includes `python_versions()` (Python, numpy, scipy, pandas, scikit-learn). Note in
the brief that a restore needs the same environment image. Otherwise the relaunch gets a new key
and starts clean, which is harmless but loses the checkpoints.

### M4 (minor): the REST fallback cannot carry 70,000 checkpoint files

- **Evidence.** There is one `.pkl.gz` per replicate. At about 15 to 20 minutes of wall time, the
  30-minute push may never fire.
- **Fix.** Push a single `tar czf checkpoints.tgz` of `checkpoints/` plus `_key.json`, so that both
  the git push and the REST fallback stay practical.

### N1 (nit): the docs will fail the fast suite until the row thread updates them

`docs/technical-reference/method-evidence/calibration-slope-warning.md` quotes 0.0539 in prose
(line 75) and in its claims table (line 99). It also holds generated cell tables and validation-grid
rows. All of this is the row thread's follow-up after the commit, as planned. It does not block the
run.

### N2 (nit): stale cost figure in the plan

Plan section 5.4 still says 0.08 s per fit and 1.6 CPU-hours. The measured figure is 0.025 s per
fit and about 0.5 CPU-hours. The budget of 4 is unaffected.

### N3 (nit): new module hashes over a reused primary

The manifest will stamp new module hashes over the reused primary. This is result-neutral:
`cleverly_rows` reads only the slope and SE, which reproduce to 1e-15. No provenance row is needed.

## Remediation (2026-12-03)

| id | resolution | where |
| --- | --- | --- |
| S1 | `CONFIGURATION["fit"]` and the docstring now say K = 4 (coordinator) | cleverly-tmle `12405ff5` |
| S2 | The push carries `_key.json` with the checkpoints. The checkpoint branch is created from the run branch only when the remote has none; later it is always rebuilt from `origin/claude/x132-slope-regen-ckpt` and never reset. Explicit fetch, worktree and untar restore to the recorded scratch path | brief rev 2, "Checkpoint push", "After a machine restart" |
| S3 | Launch writes `$O.pid`, and liveness is `kill -0`. Progress is `find "$S/checkpoints" -name '*.pkl.gz' \| wc -l` of 70,000 | brief rev 2, "Run", "Keepalive" |
| S4 | Finish in the main tree once `kill -0` fails and the log shows the artifacts written. No second-worktree checkout of the run branch | brief rev 2, "Finish" 1-2 |
| M1 | Witness script: the 7 `__rule` cells' `coverage` against the review's exact values (±0.0002), and `rejection_rate` within [prop-only, committed], strictly below committed on the 3 cells. Dry run on the committed rows FAILs the 5 `warning_rate` cells, as a deliberate-mutation control should | brief rev 2, "Finish" 4 |
| M2 | Exact change set: `manifest.json`, `properties.csv`, `property-replicates.parquet`. Any other change, a new file or a missing one stops the run | brief rev 2, "Finish" 3 |
| M3 | A restore keeps its key only on the same image. On a new key, report it and let the run continue clean | brief rev 2, "After a machine restart" |
| M4 | One `checkpoints.tgz` (checkpoints plus `_key.json`), pushed every 15 minutes. The REST fallback carries three blobs | brief rev 2, "Checkpoint push" |
| N1 | Evidence page's outcome row says four models (coordinator, `12405ff5`). The remaining prose, tables and grid rows stay with the row thread after the run | cleverly-tmle `12405ff5`; brief "Finish" 6 |
| N2 | Plan 5.4 cost line now reads about 0.5 CPU-hours at a measured 0.025 s per fit | `plan.md` 5.4 |
| N3 | No action: result-neutral, no provenance row | — |

## Repeat review (2026-12-03)

Reviewed: `brief-slope-regen.md` rev 2 and cleverly-tmle `12405ff5`, from a throwaway worktree of
that commit with the repository's `.venv` (Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1,
scikit-learn 1.9.1, pyarrow 26.0.1). The git commands ran against a local bare remote with a fake
scratch of real checkpoint files. No data file was printed.

### Verdict: fix then run

The science is unchanged and every gate still passes. S1, S3, S4, M1, M3 and M4 are resolved, and
S2 is resolved for a fresh machine. One blocker remains: the finish step's exact change set is
false on this image, so a runner that follows the brief stops after the full run and commits
nothing. Two should-fixes make the resume path and the shell variables safe. Each fix is an edit
to the brief only. No code change and no new commit are needed.

Counts: 1 blocker, 2 should-fix, 2 minor, 2 nits.

### Status of S1 to S4 and M1 to M4

| id | status | evidence |
| --- | --- | --- |
| S1 | resolved | `CONFIGURATION["fit"]` and the module docstring say four models, K = 4, at `12405ff5`. The evidence page's outcome row also says four. Commit `82af435c`, which lies between, drops only an unread `Bands.finding` field in `sensitivity/_balance_bands.py`, which the slope fit does not use. `12405ff5` is on `origin` (ls-remote), and neither run branch exists there yet |
| S2 | resolved, with a caveat (S6 below) | Dry run: the first push creates the checkpoint branch from the run branch. A second push fast-forwards. A restore from a fresh clone recreates the worktree, untars `checkpoints/` and `_key.json` into the recorded path, and a push after the restore fast-forwards again. The scratch path is `runs_root()/slug/digest(key)[:12]`, and the key holds the declaration, `git_state()`, sizes and versions, so the path matches on the same image and HEAD |
| S3 | resolved | `kill -0` reads the pid file. A real 30-replicate run wrote one `.pkl.gz` per law and replicate (210 for 7 laws × 30), so the count runs to 70,000 |
| S4 | resolved | Finish runs in the main tree after exit. The run writes 7 files to `$O`: the probe wrote 4, and the property phase adds 3. Spool files go to the scratch, not to `$O`, so `cp $O/*` meets no directory |
| M1 | resolved | Recomputed from the committed `property-replicates.parquet`: coverage at 2.2414 reproduces the committed `coverage` exactly, and at 2.4977 it matches the brief's values to 4 decimals. The prop-only lower bounds (slope − c·SE > 0 and the interval excludes 1) also match. No replicate lies within 1e-6 of the critical value (11 lie within 1e-3), so the tolerance of 0.0002 is ample. The script runs: on the committed rows it FAILs the 5 `warning_rate` cells and passes the 2 power cells, which cannot witness the change. A refit of replicates 0 to 29 of all 7 laws at `12405ff5` matches the committed estimates to 1.8e-15. Its `covered` column agrees with the 2.4977 interval on all 210 rows, and it lost 3 warnings and gained none |
| M2 | **not resolved** | The form is fixed, but the content is false on this image. See B1 |
| M3 | resolved | Stated under "After a machine restart" |
| M4 | resolved | One checkpoint compresses to about 254 bytes in the tarball, so 70,000 make about 18 MB. That is below GitHub's 100 MB file limit and practical as one REST blob |

### B1 (blocker): finish step 3 rejects a correct run

- **Evidence.** At `12405ff5` I ran `regenerate --reuse-subject --primary-only --jobs 4` into a
  scratch `--output` (9 s). This writes the four primary files that the full run writes before its
  property phase.
  - `summary.csv` and `equivalence.csv` are byte-identical.
  - `replicates.parquet` differs only in its footer. The table is equal
    (`pq.read_table(...).equals` is True), but `created_by` reads `parquet-cpp-arrow version 26.0.1`
    where the committed file reads 25.0.0.
  - `performance-tests.csv` differs in the last digit of a few floats (for example
    `0.0017486681419985513` against `0.001748668141998551`). The committed run used Python 3.11.13,
    numpy 2.4.6, scipy 1.17.1 and pandas 3.0.5.
- **Why it blocks.** Step 3 requires exactly three changed files and names `replicates.parquet`
  and `performance-tests.csv` as stop cases. The runner will finish the 70,000 fits, see five
  changed files, stop, and commit nothing.
- **Do not revert the two files.** `write_manifest` records the raw sha256 of each file as
  written (the committed `replicates.parquet` hashes to its manifest entry byte for byte). The
  new manifest will therefore name the new bytes, and all five files must be committed together.
- **Fix.** Expect up to five changed files. `manifest.json`, `properties.csv` and
  `property-replicates.parquet` must change. `replicates.parquet` and `performance-tests.csv` may
  change only as the check below allows. `summary.csv` and `equivalence.csv` must not change. Any
  new file, a failure file among them, still means stop. Insert this check before the witness. I
  ran it on the probe's files, where it printed PASS. As a mutation control, I added 1e-6 to one
  `bias` value, and it printed FAIL.

  ```bash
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

### S5 (should-fix): a restart that keeps the repository breaks the restore and the push

- **Evidence.** A restart wipes `/tmp` but can keep `/home/user/cleverly-tmle`, with its
  `.git/worktrees` entry for `/tmp/x132-slope-ckpt`. In that case both the restore and the push
  block's `git worktree add ... -B claude/x132-slope-regen-ckpt` fail with
  `fatal: 'claude/x132-slope-regen-ckpt' is already used by worktree at '/tmp/x132-slope-ckpt'`
  (reproduced). The brief then tells the runner to stop.
- **Fix.** Run `git worktree prune` before each `git worktree add`, in the restore step and inside
  the push block's `if [ ! -d $C ]` branch. With it, the restore and the next push succeeded in the
  dry run. On a fresh clone the command does nothing.

### S6 (should-fix): the blocks depend on shell variables that do not survive between calls

- **Evidence.** In a Claude Code runner, environment variables do not persist from one Bash call
  to the next, though `cd` does. The blocks share `J`, `O`, `S` and `C` and the thread exports.
  - **Run.** If Setup and Run go in separate calls, the Run gets `--jobs --output`, and argparse
    refuses it. Worse, `> $O.log` and `echo $! > $O.pid` then write `.log` and `.pid` into the
    repository root. Neither name is gitignored, so the tree becomes dirty for the next attempt's
    resume key.
  - **Scratch line.** `S=$(grep -m1 '^run scratch:' ...)` run straight after the launch can come
    back empty, because the line prints only after the imports. The keepalive then counts
    `/checkpoints` silently as 0, and the push's `tar -C ""` fails.
- **Fix.** Run Setup and Run in one call. Start every later block with
  `O=/tmp/x132-slope/run-1; S=$(cat $O.scratch); C=/tmp/x132-slope-ckpt`, using `run-2` after a
  restart. Write `$O.scratch` only once `grep -q '^run scratch:' $O.log` succeeds, and check
  `test -n "$S"` before polling or pushing.

### M5 (minor): tar exits 1 while the run writes

- **Evidence.** Archiving a directory while files are renamed into it exits 1 with
  `file changed as we read it` and `File removed before we read it` (reproduced). The archive is
  still sound: each checkpoint is written to `.tmp` and moved into place with `os.replace`, so any
  `.pkl.gz` in the archive is complete. The commit still runs, because the tar line is not
  chained. A runner told to stop on errors may still stop here.
- **Fix.** Add `--exclude='*.tmp' --exclude='*.started' --warning=no-file-changed --warning=no-file-removed` to the tar
  command, and say that exit status 1 from tar during the run is expected.

### M6 (minor): nothing checks that the 4 `fixed_band` controls did not move

The brief states that their `rejected` values and verdicts are unchanged, but the witness reads only
the `__rule` cells. Add a loop that compares `rejection_rate` and `passed` of the four
`__fixed_band` rows with `git show HEAD:.../properties.csv`. It is cheap, and it fails if the run
read the band through the new critical value.

### N4 (nit): the docstring's line break

The module docstring at `12405ff5` breaks after "``K = 4``).  The", which leaves a short line.
This is cosmetic. Leave it until after the run: editing it now changes nothing in the results, but
it costs a commit and a repoint.

### N5 (nit): the first push's upstream

`git worktree add -B claude/x132-slope-regen-ckpt origin/claude/x132-slope-regen` sets the
checkpoint branch to track the run branch. This is harmless, because every push names
`claude/x132-slope-regen-ckpt` explicitly, and the dry run's pushes landed on that branch.
Add `--no-track` for tidiness.

### Remediation of the repeat review (2026-12-03)

| id | resolution | where |
| --- | --- | --- |
| B1 | Finish step 3 expects up to five changed files. Three must change; `replicates.parquet` and `performance-tests.csv` may change only as the reviewer's script allows, and are committed, never reverted; `summary.csv` and `equivalence.csv` must not change; any new file stops. The reviewer's script is inserted verbatim. Its dry run on the committed tree prints `CHANGESET PASS` | brief rev 3, "Finish" 3 |
| S5 | `git worktree prune` runs before each `git worktree add`, both in the push block's first-time branch and in the restore | brief rev 3, "Checkpoint push", "After a machine restart" 1 |
| S6 | Setup and Run form one block, run in one call. Every later block re-derives `O`, `S` and `C`. `$O.scratch` is written only after `grep -q '^run scratch:'` succeeds, and `test -n "$S"` guards the keepalive and the push | brief rev 3, "Shell variables", "Setup and Run", the scratch, keepalive and push blocks |
| M5 | tar takes `--exclude='*.tmp' --exclude='*.started' --warning=no-file-changed --warning=no-file-removed`. The brief says exit 1 is expected while the run writes and exit 2 is an error | brief rev 3, "Checkpoint push" |
| M6 | The witness script now also compares `rejection_rate` and `passed` of the 4 `__fixed_band` rows with `HEAD`'s `properties.csv` and prints `CONTROLS PASS`/`FAIL`. Its dry run on the committed rows finds 4 controls, prints `CONTROLS PASS`, and FAILs the 5 `warning_rate` witnesses | brief rev 3, "Finish" 4 |
| N4 | Left until after the run, as advised | — |
| N5 | The first push uses `git worktree add --no-track` | brief rev 3, "Checkpoint push" |
| brief-p0 | Rev 2 for a partial rerun. Fixes applied: pid-file liveness in place of `pgrep`; the variables line repeated in each block; `worktree prune`; the checkpoint branch created only if absent and never reset; one tarball of the chunks with tar's exit 1 expected; an explicit fetch, worktree and untar restore; finish in the main tree after exit; a note to take the partial rerun's commit and branch from the row thread and never force-push | `brief-p0.md` rev 2 |

## Repeat review 2 (2026-12-03)

Reviewed: `brief-slope-regen.md` rev 3 against cleverly-tmle `12405ff5`, with the repository's
`.venv` (Python 3.13.14). Every bash block was extracted from the brief and run as written, each in
its own shell call. Only the paths were changed: the repository became a clone whose `origin` is a
local bare copy, `/tmp/x132-slope*` moved under a scratch directory, and `LOCALAPPDATA` pointed the
run scratch away from `~/.cache`. The real launch command ran for about 45 s per attempt and was
then killed. The full study was not run. No data file was printed.

### Verdict: run

B1, S5, S6, M5, M6 and N5 are resolved. Every block runs as written, through a first push, a
later push, a simulated restart, a restore, a relaunch that reuses the checkpoints, a push after
the restore, and the finish checks. No blocker and no should-fix remain. Three minor points and
two nits can be fixed in the brief, but none of them stops the run.

Counts: 0 blockers, 0 should-fix, 3 minor, 2 nits.

### Status of the repeat review's findings

| id | status | evidence |
| --- | --- | --- |
| B1 | resolved | Step 3 holds the reviewer's script verbatim. The killed run had already rewritten its 4 primary files into `$O`. After `cp $O/*` (with the committed property files standing in for the 3 the property phase writes), `git status -s` listed ` M performance-tests.csv` and ` M replicates.parquet` only, and the script printed `CHANGESET PASS`. `summary.csv` and `equivalence.csv` came out byte-identical again |
| S5 | resolved | A worktree entry was left stale (`/tmp` wiped, repository kept, `git worktree list` showing it `prunable`). The restore block pruned it, recreated the worktree from `origin/claude/x132-slope-regen-ckpt`, untarred 2,079 checkpoints and `_key.json`, and printed `restored` |
| S6 | resolved | Setup and Run in one call launched the run, and the process survived the end of that call. The scratch block wrote `$O.scratch` once the line appeared. The keepalive printed `alive`, the count and the last log line. With `$O.scratch` missing, the keepalive and the push stop with `no scratch path` |
| M5 | resolved | Both pushes made during the run printed `tar exit 1`, with no warning text, and then committed and pushed. The archive holds only `.pkl.gz` files, the 3 directories and `_key.json`: 668 checkpoints took 193 KB, so 70,000 take about 20 MB |
| M6 | resolved | On the committed rows the script finds 4 controls and prints `CONTROLS PASS`. With 1e-4 added to the `rejection_rate` of `calibrated_weak__fixed_band` it prints `CONTROLS FAIL ['calibrated_weak__fixed_band']` |
| N5 | resolved | The first push's `worktree add --no-track` sets no upstream. Both pushes landed on `claude/x132-slope-regen-ckpt` and fast-forwarded |

### What else ran

- **Setup and Run.** The checkout, the push of the run branch and the clean-tree check passed. On
  the relaunch, the push reported `Everything up-to-date`. The log reads `run scratch: ...`, then
  `reusing the committed cleverly-calibration-slope-rule rows`. The run tree stayed clean after
  each kill. `nproc --all` gives 4 here, the same as `nproc`.
- **Throughput.** About 2,600 checkpoints in the first 43 s on 4 jobs, with the host's load average
  near 10 from other work. That puts 70,000 at about 20 minutes, inside the brief's estimate.
- **Restore and resume.** The run-2 relaunch got the same scratch path (`76f48726e757`), and its
  log printed `cleverly-calibration-slope-rule/properties: reusing 2079 checkpointed replicates`.
  The push after the restore built on the remote branch and fast-forwarded (`5cfc0a5`, on top of
  `14ee54d` and `817ce33`).
- **Witness.** On the committed rows it FAILs the 5 `warning_rate` cells and passes the 2 power
  cells, as before. Rows edited to the expected coverages, with rejection rates inside their
  bounds, print `WITNESS PASS`. The committed `overconfident_moderate__rule` coverage is 0.9999,
  within the tolerance of the expected 1.0000. The `passed` column exists and is `True` on all
  11 cells.

### M7 (minor): the keepalive does not say how to wait

The runner must poll every 3 to 5 minutes without ending its turn. In a Claude Code session a
foreground `sleep` is blocked. A runner that tries `sleep 240` gets a refusal, and the brief says
to stop on a refusal. **Fix:** name the wait. For example, use the Monitor tool with an until-loop
on the pid file, or run `timeout 240 tail -f $O.log > /dev/null` before each poll.

### M8 (minor): the finish scripts depend on the cwd

The two Python checks in steps 3 and 4 use `.venv/bin/python` and `git show HEAD:` relative to the
cwd, and they do not `cd`. A Claude Code cwd carries over only inside the session's working
directories. A thread with a reset cwd also loses it, and the last push block leaves the cwd at
the checkpoint worktree. Run from the wrong directory, the scripts fail loudly, so nothing is
committed by mistake. **Fix:** start each of the two blocks with `cd /home/user/cleverly-tmle`.

### M9 (minor): a tar exit of 2 still commits and pushes

The tar line is not chained, so an exit of 2 prints `tar exit 2` and the block goes on to commit
and push the broken archive over the last good one. The brief says to report this, but by then the
push has happened. The branch history still holds the earlier tarball, so nothing is lost.
**Fix:** replace the `echo` line with
`rc=$?; echo "tar exit $rc"; [ $rc -le 1 ] || { echo "tar error: stop"; exit 1; }`.

### N6 (nit): finish step 1 can name the log line

The run ends with `wrote <N> artefacts and a manifest to <output>` (`regenerate.py:2744`). Naming
that line makes "the log shows the artifacts written" mechanical.

### N7 (nit): the restore assumes a wiped `/tmp`

If the checkpoint worktree directory survives (a session restart on the same machine),
`git worktree add $C` fails with "already exists". The brief then says to stop. In that case the
scratch survives too, so the right move is simply to relaunch. A stale `_lock` in a surviving
scratch is removed by `host_lock` when its pid is dead on the same host (`vm`).
**Fix (optional):** prefix the restore with `[ -d $C ] && { echo "worktree kept: skip the restore"; exit 0; }`.

### Remediation of repeat review 2 (row thread, 2026-12-03)

| finding | outcome |
| --- | --- |
| M7 | fixed: keepalive names `timeout 240 tail -f /dev/null` as the wait |
| M8 | fixed: both finish checks start with `cd /home/user/cleverly-tmle` |
| M9 | fixed: the push block stops when tar exits above 1 |
| N6, N7 | left: the log line and a surviving worktree are visible to the runner and fail loudly |
