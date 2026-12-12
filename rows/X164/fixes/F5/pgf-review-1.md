# X164-F5 parametric-gformula: review 1 (implementation `8fd5e82c`, rerun brief)

Scope: `git diff 634a64bb 8fd5e82c` on `claude/x164-f5-pgf`, `dry-run-triage.md` section B,
`plan.md`, `pgf-rerun-brief.md`. An independent, adversarial read.

What I ran at `8fd5e82c` (clean tree):

- `pytest tests/unit/test_parametric_gformula_design.py`: 65 passed.
- `pytest tests/unit/{test_method_evidence,test_study_provenance,test_interval_audit,test_manifest_configuration}.py -k parametric`: 63 passed, 14 skipped.
- Real-fit probe, `run_fit_set("shared_g2", replicates=12)`: no failure. `target_g2_contrast__ltmle`
  was withheld on 8 of 12 replicates and `target_g2_treat_all__ltmle` on 1 of 12. Every NICE row
  was `influence_curve`. So a real withheld LTMLE fit passes the fit-level check and the
  per-parameter check.
- `run_fit_set(..., replicates=1)`: replicate 0 of `shared_g2` has a withheld contrast, and every
  row of replicate 0 of `shared_g1` is `influence_curve`.
- Collection of `tests/unit -k "parametric-gformula or parametric_gformula"`: 328 tests in 14
  modules.

## Answers to the questions asked

**Is it right to accept the status on the LTMLE arm only?** Yes. `_estimates` in
`src/cleverly/longitudinal/estimator.py` (around line 5366) passes `truncation="auto"` or
`"fixed"` only for LTMLE and SDR. Every other estimator, IPSI included, passes `"off"`, so IPSI can
never take `truncated_cumulative_plugin`, and keeping it strict costs nothing. NICE stays strict, and
a withheld NICE estimate still stops the run (`StatusMismatch`). The check
`supplies != (status == INFERENTIAL)` also refuses a shown status and an inconsistent claim.

**Can a gate read a withheld interval as valid inference?** No gate, verdict or roadmap witness
reads one. `shared_target` is in `REPORTED_FAMILIES`, so `passed` is forced to True. No rule in
`PROPERTY_RULES` reads it. The interval-audit screen reads only `role == "positive"` rows, and no
roadmap row cites a `shared_target` cell (`X45-finite-sample` holds an `interval_calibration`
cell). The **reading** is a different matter (M1). `document.py` prints bias, coverage and SE ratio
for each `shared_target` cell, pooled over withheld and inferential replicates, with no count.

**Should `shared_target` exclude or mark withheld rows?** Mark them; do not exclude them.
Dropping the withheld rows conditions on a data-dependent event, so the cell would describe a
selected subset. Pooling them without a count misleads (M1).

**Is a full regeneration correct and necessary?** Yes, and for a stronger reason than the brief
gives. The committed manifest records `cleverly_commit` `b778e4dd` (merged as `a957c09e`).
`a957c09e..8fd5e82c` holds 784 commits, 449 of which touch `src/`, among them g-formula changes such
as `6c7420cf` and `65457d01`. A targeted rerun would have to pass the "unchanged path" condition of
`testing-strategy.md` ("Targeted reruns") against that drift as well as have tooling it lacks. The
`--reuse-subject` flag would save only the primary phase (about 0.5 of 15.6 core-h) and would mix
two commits in one artifact. No cheaper correct path exists.

**Do the controls still measure their targets?** Yes, as far as F5 goes. The calibration controls
are derived from the NICE calibration arms (`calibration_derived`). The `ice_necessity` control is
the ICE fit in the paired sets, and `mc_removed` is a NICE re-reading. None of them reads LTMLE.
Library drift since `b778e4dd` is the only thing that could move them (M2).

**Do the `FIT_SET_PROBE` counts and pass probabilities still hold?** Yes. A withheld estimate is now
written rather than failed, so the probe's failure definition (a recorded `DataError`) is back to
the GLM separations alone. `shared_g1` runs at n = 2,000, where the auto bound is
min(0.01, 0.0147) = 0.01, so it is unchanged. `shared_g2` (800 draws, 0 failures) was measured
under the 0.01 bound. The bound changes only the targeting, not the GLM nuisance fits, and my
12-replicate probe at the new bound had no failure. The test's assertions (rate within
`FAILURE_BOUND`, `shared_g1` at 0.0067, zero in the gated set) still hold. See m7.

## Findings

### Blocker

None.

### Major

**M1. The `shared_target` LTMLE readings pool plug-in diagnostics with inference and print no
count.** `properties.csv` and the generated evidence table give `coverage`, `SE ratio` and `bias`
for `target_g2_contrast__ltmle` from every row. After the rerun, about 950 of 1,200 of those rows
(the triage refit) will be withheld plug-in intervals. The description's new clause says that a
withheld replicate "contributes its plug-in interval", but a reader cannot tell whether that is 1%
or 79% of the cell. The precedent is in `document.py`: `fold_variance_calibration` prints "shown
coverage" beside "all-draw coverage". Recommendation: add a per-cell `withheld_replicates` count to
the summary (and optionally a shown-only coverage) and print it in the measured string. Decide this
**before** the rerun, because `properties.csv` is written by the regeneration driver, and no
summary-only path exists to rewrite it afterwards without new tooling.

**M2. The comparison step cannot show that only the expected things moved.**

- The expectation is too coarse. The bound is unchanged at n = 2,000, so every `shared_g1` number
  should be bit-identical, with only the new `inference` labels added. Only the two `shared_g2`
  LTMLE cells (`target_g2_contrast__ltmle`, `target_g2_treat_all__ltmle`) should move. The NICE
  rows of `shared_g2` should be identical.
- The script misses moves. It compares `properties.csv` numeric columns only. `NaN - x` is `NaN`,
  and `NaN > 1e-9` is False, so a NaN-to-value change is never flagged. `passed` is bool, which
  `select_dtypes("number")` excludes. String columns are not compared.
- No row-level compare of `property-replicates.parquet` or `replicates.parquet`.
- No comparison of `summary.csv`, `equivalence.csv`, `performance-tests.csv`,
  `property-failures.csv` or `property-failure-accounting.csv`.
- The brief pins only scikit-learn. numpy, scipy, pandas and joblib float against the manifest's
  2.5.3 / 1.18.1 / 3.0.5 / 1.6.0, and the 449 `src/` commits since `b778e4dd` make drift
  plausible.
- No decision rule says what to do when something unexpected moves.

Recommendation:

- Pin all five libraries to the manifest versions, or record the versions and declare a tolerance
  before the run.
- Compare rows exactly, keyed by (property, cell, replicate), for every row outside the two G2
  LTMLE cells. Diff every CSV, NaN-aware (`compare` or `equals`), including bool and string
  columns.
- Check the per-cell withheld counts exactly against the triage refit: G2 treat_all 255,
  contrast 950. For G1, 18 replicates.
- Any other move: report it and do not commit.

**M3. No committed-artifact test gates the new `inference` column.** The committed parquet has no
`inference` column, and every test passes. After the rerun, nothing asserts that
`property-replicates` has `ROW_COLUMNS`, that every non-LTMLE row is `influence_curve`, or that the
withheld counts are what the prose quotes. The results commit should add that test, with pinned
nonzero per-cell withheld counts as the witness. CLAUDE.md asks for a witness of a component that
can vanish.

### Minor

- **m1.** The unit tests relabel through `_Relabelled` with the fit-level status forced to
  `influence_curve`. The real fit-level path is witnessed only by the `budget=1` declared-cells
  test, which happens to hit a withheld `shared_g2` contrast at replicate 0. That test asserts only
  `<=`, so a mutation that stops withholding from ever firing would pass. Pin replicate 0's
  `target_g2_contrast__ltmle` as `WITHHELD` there.
- **m2.** IPSI's strictness is witnessed only by the `BASELINE_STATUSES` dict literal. This is
  acceptable, because IPSI passes `truncation="off"`. A one-line comment citing that would stop a
  future reader from loosening it.
- **m3.** `generate_property_rows` uses `fillna(study.INFERENTIAL)`, which fails open: any row that
  lost its label becomes `influence_curve`. Set the label explicitly on the `calibration_controls`
  output and assert that no value is missing.
- **m4.** The `require_status` docstring says "a withheld estimate is never read as an interval".
  The row does read its plug-in interval into `ci_lower`, `ci_upper` and `covered`. Say that it is
  never read as *inference*.
- **m5.** The brief is not fully mechanical:
  - `<cleverly-tmle remote>` is a placeholder, and "environment as README.md says" names no
    commands.
  - `PUSHED_HEAD` is unused.
  - Section B's blocks rely on the working directory carrying over from block to block. Put an
    explicit `cd /root/pgfruns-push` in each.
  - Push a `pip freeze` with the first checkpoint, so that a restarted machine can match the resume
    key instead of guessing it.
- **m6.** Polling: with `--checkpoint-every 8 --max-minutes 9`, the checkpoint starts at minute 8,
  leaving about 1 minute before the 600000 ms cap. I measured about 540 B per 8-row key, and
  233,800 rows put the tarball at roughly 20 MB, so the push should fit. Still, `--checkpoint-every
  6 --max-minutes 8` leaves real margin. About 25 tarball versions will stay in the branch history
  (a few hundred MB) after the final commit removes the file.
- **m7.** The brief should state that `property-failures.csv` must show 0 failures in `shared_g2`
  (`FIT_SET_PROBE`) and 8 in `shared_g1`, and that any other count is a finding to report.
- **m8.** Test list: the brief runs only the design tests and `test_method_evidence -k
  parametric`. Run `pytest -q -n auto tests/unit -k "parametric-gformula or parametric_gformula"
  -m "not slow"`. It adds `test_interval_audit` (the screen row `parametric-gformula,neutral,14,0`),
  `test_study_provenance`, `test_manifest_configuration`, `test_canonical_line_endings` and
  `test_documentation_links`.
- **m9.** Prose (rule 3): the failure counts (10 in all, 8 in `shared_g1`) and the
  `target_g1_treat_all__nice` witness (1.0022, R = 1,192) should come back unchanged. The real gap
  is the one the triage recommended: nothing writes the withheld counts into the README or the
  evidence page. Put that on the row's post-rerun checklist, together with M1.

### Nit

- The return value of `require_status` is unused by both callers.
- The descriptions and evidence page now describe withheld rows that the committed artifact does not
  contain. The branch must not merge without the results commit.

## Rules

- **No threshold, seed, replicate, cell or arm change:** confirmed in the diff.
- **No gaming of a gate:** the accepted status is confined to a reported arm with no verdict, and
  NICE still stops the run. The change keeps the NICE rows of draws where LTMLE withholds, which is
  more data in a diagnostic family, not a looser gate.
- **Prose updates:** see m9 and M1.

## Verdict

**Implementation (`8fd5e82c`): approve, with M1 decided and m1, m3 and m4 applied before the
rerun.** The core logic is correct and the unit tests kill the obvious mutations: a NICE arm
accepting the status, a hard-coded label, and a dropped supplies check.

**Rerun brief: revise before launch.** M2 (exact expectations, a row-level and NaN-aware compare of
every artifact, pinned libraries, a stop rule) and m5 to m8 are required. M3 lands with the results
commit. Full regeneration is the right path; no blocker.

## Remediation

The code fixes are in `7223401a` on `claude/x164-f5-pgf`, and the brief is revised to name that
commit.

| finding | fix |
| --- | --- |
| M1 | `summarize_properties` gives each `shared_target` `LTMLE` cell five new columns (`WITHHELD_COLUMNS`): `withheld_replicates`, `shown_replicates`, and the shown coverage with its Clopper-Pearson interval. The withheld rows stay in the cell and are marked by `inference`. `document.py` prints "k of R replicates withheld, shown coverage lo to hi". The description and the evidence page's controls table say so, and the generated block is refreshed. Two unit tests cover the counts and the printed string. |
| M2 | Brief section 0 pins all five libraries and asserts them. Brief B2 compares every CSV and parquet, keyed, exact and NaN-aware, including booleans and text. It allows only the two `shared_g2` `LTMLE` cells to move and only the new columns to appear. It checks the withheld counts (18/0/0/950/255), the failure counts, the manifest and the evidence-page lines. Deliberate mutations showed that it catches each case. The stop rule is stated. |
| M3 | `test_the_committed_rows_label_their_inference` is in the code now. It skips only while the manifest records `b778e4dd`, and then it also asserts that the `inference` column is absent. On any other commit it requires `ROW_COLUMNS`, no missing status, NICE and the other arms at `influence_curve`, the pinned withheld counts, and the matching `properties.csv` columns. Brief B3 requires it to pass, not skip. |
| m1 | The `budget=1` test pins every status of replicate 0, including the `target_g2_contrast__ltmle` withheld status. |
| m2 | A comment on `BASELINE_STATUSES["ipsi"]` cites `truncation="off"`. |
| m3 | The label is set explicitly on the `calibration_controls` rows. A row without a status raises an error, and a test covers it. |
| m4 | The docstring says that the estimate is never read as *inference*, and that the row carries its plug-in interval as a labelled diagnostic. |
| m5 | The brief gives a real clone URL and explicit `uv` commands. `PUSHED_HEAD` is gone, and every block has its own `cd`. A `uv pip freeze` and the Python version go up with each checkpoint, and a resume installs from them and requires an empty diff. |
| m6 | The wait uses `--checkpoint-every 6 --max-minutes 8`. The brief notes the size of the tarball history. |
| m7 | The brief states the failure counts (`shared_g1` 8, `paired_g1` 2, `shared_g2` 0, 10 in all), and `compare.py` checks them. |
| m8 | B3 runs `tests/unit -k "parametric-gformula or parametric_gformula" -m "not slow"`. |
| m9 | "After the rerun" in the brief: write the withheld counts into the README and the prose, and confirm that the figures 10, 8, 1.0022 and R = 1,192 are unchanged. |
| nits | `require_status` returns `None`. The brief forbids merging without the results commit. |
