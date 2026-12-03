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
