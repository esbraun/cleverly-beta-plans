# RM36 implementation review

Reviewer: implementation reviewer (read-only). Worktree `cleverly-tmle-beta-rm36`, branch
`agent/beta-rm36` at `4acc8579`, reviewed as `git diff origin/main...HEAD` (merge base
`6a55f038` = origin/main). Nothing was edited or committed in the worktree. Scratch scripts are in
`%TEMP%/rm36rev_*.py`.

Verdict: **mergeable after the two Major ownership/diagnostic fixes (findings 1 to 3).** The red-cell
routing is legitimate (policy commits precede every re-run; re-runs reproduce), the finite-sample
readings are credible and reproduce exactly from the committed rows, provenance is sound, and
registration is complete. No blocker. No study needs to be regenerated for any fix below.

---

## What was verified (no finding)

| check | result |
| --- | --- |
| policy before re-run (git order) | strata route `4a3781df` (12:30) precedes the re-run whose manifest records `4a3781df` (`a5e16028`), and the later runner re-run records `efdd54b2`. Survival route `a0a69a5c` (15:37) is the commit the survival manifest records. `default-simultaneous-bands` was `reporting` in the declaration commit. The declaration commit was amended twice within 4 minutes (`8b07ba81` -> `824b8257` -> `8689b70d`); the amends only drop "RM36 plan" wording from docstrings and the matching provenance hashes. The strata law (A 1.0, V 0.9) is already in `8b07ba81` |
| re-runs reproduce | strata `a5e16028` -> `e03513dd`: only `manifest.json` and the runner differ in the study dir |
| existing rows untouched | every pre-existing row of `properties.csv` and `property-replicates.csv.gz` in `ltmle`, `ltmle_survival`, `lmtp_ltmle_competing`, `multi_arm_tmle3` is identical to origin/main (only `simultaneous_coverage` rows added) |
| manifest module hashes | for all six regenerated manifests, every `study_module_sha256` entry equals the sha256 of the LF blob at the recorded `cleverly_commit`, and every artifact hash equals the HEAD blob. No `src/` file changes in the PR |
| oracle readings | recomputed from committed rows as `mean(estimate <= c*)`: strata 0.9121 / 0.9258, survival 0.9241, categorical 0.9267, categorical cross-fit 0.9325, CDE Z=0 0.9200. Package coverage recomputed as `mean(estimate <= std_error)` equals the `covered` column in each cell. All match the pages |
| provenance-revisions | 57 rows with recorded/current hashes: 54 `current` hashes equal the HEAD LF blob and every `recorded` hash equals the study's manifest. The 3 mismatches are the pre-existing `omitted-variable-bound-se` rows (stale on origin/main already; `property_verdicts.py` is framework code and free per CLAUDE.md) |
| LF / hygiene | all 134 changed files are `i/lf` or `-text`; `git grep RM36` finds nothing outside notebook base64; `ruff check` and `ruff format --check` clean; `python -m tests.prose` reports only three pre-existing paragraph findings, no unjudged or stale rows |
| registration | registry (`CANONICAL_STRATIFIED_TMLE` after multi-arm, `DEFAULT_SIMULTANEOUS_BANDS` last), two new grid rows plus updated rows, the `evidence.md` strata entry, red-cell ledger and counts (42 / 12 studies), `KNOWN_GAPS` removal for survival/competing, `_BIAS_GATED` and thresholds for `stratum_targeting_necessity` |
| roadmap | RM36 row and section deleted; tier f shows "no open row"; X8 dependency and X14 text no longer name RM36 |
| tmle3 runner | name/estimate alignment is by parsed `| V=<label>` names; the per-row weight check is sound; paired 9/9 equivalent, which would fail under any label scramble |

Full fast suite: 13790 passed, 185 skipped, 0 failed (finding 12).

---

## Findings

### 1. Major: X14 is not a valid owner of the survival `all_reported` band

- Evidence: `docs/roadmap.md` X14 acceptance lists exact-law witnesses, a monotonicity test and "a
  registered study with joint coverage over the horizons" for the *new* hazard/one-step estimators.
  It neither requires nor could cause `canonical-ltmle-survival`'s
  `simultaneous_coverage/all_reported__simultaneous_band` to pass: the study is deterministic, and
  re-declaring its law or budget after the verdict is refused by the Red-cell owners rules. X14 is
  priority 1.9 in the beta group. When it is delivered its section leaves the roadmap, the `X14`
  row leaves Red-cell owners, `_OWNER_ANCHORS["X14"]` (`tests/studies/evidence/red_cells.py`) points
  to a deleted anchor, and `tests/unit/test_red_cell_ledger.py` fails on an orphaned red row. The
  owner therefore cannot close the cell and breaks on its own delivery.
- The plan's section 5.4 named X14; the plan was wrong on this point.
- Required fix: move this cell to the same finite-sample band owner as the three
  `default-simultaneous-bands` cells (finding 3 suggests the id). Remove the `X14` owner row and the
  `X14` entry of `_OWNER_ANCHORS`. Keep the X14 cross-reference as prose only (the survival page and
  the X14 section already say part (b) supplies a different band). Regenerate the ledger
  (`red-cells.md` owner counts change).

### 2. Major: the owners' diagnostic readings are not reproducible in the repository

- Evidence: the oracle-band numbers (0.9121, 0.9258, 0.9241, 0.9267, 0.9325, 0.9200), the design
  critical values, and the "source pointwise calibration" figures are quoted on three study pages,
  two study-module docstrings and three Red-cell owner rows, but were computed in scratch
  (`%TEMP%/rm36-refused/...`). No test rebuilds them. The roadmap's own precedent for diagnosed
  finite-sample owners is that "each diagnostic directory and its `tests/unit/test_rm18_*` test
  rebuild the reading from the committed rows" (roadmap, Red-cell owners intro). CLAUDE.md requires
  each material claim to name its test or artifact. I reproduced every number, so they are correct,
  but nothing keeps them so.
- A further nuance the reading should state: for the 25 default shapes the "oracle" `c*` comes from
  `design_correlation`, i.e. from the package's own influence curves averaged over ten fits. That
  oracle is independent of the multiplier but not of the curves, so it cannot exclude a curve
  defect; the source studies' pointwise calibration cells are the evidence for the curves. The
  exact-law cells (strata, survival) do not have this caveat.
- Required fix: add one fast-tier test (for example `tests/unit/test_band_shortfall_reading.py`)
  that, for every red joint cell, reads the committed `property-replicates.csv.gz`, takes `c*` from
  `EXACT` / `design(design_correlation(label), ...)`, recomputes the oracle coverage
  (`estimate <= c*`) and the package coverage, and asserts the published values at the printed
  precision and that the oracle coverage sits below 0.95. Cite that test in the owner rows and on
  the pages, and add the caveat above to the default-band page's Result paragraph.

### 3. Major: the new owner rows' acceptance is not a closure condition, and the owner set should be consolidated

- Evidence: both new rows and the X14 row read "a registered band cell that passes at the declared
  budget". The owned cells cannot meet it (deterministic re-run; no post-verdict re-declaration).
  For `strata-boundary-mean` it also names a band cell while the row owns two primary truth rows
  and a calibration cell.
- Do these rows block the beta? No. Red-cell owners are not rows of the Remediation queue (which now
  reads "The queue has no open row"), and the RM18 owners are the precedent for standing,
  diagnosed finite-sample records. They should not block: `tmle3` shows the identical 0.9170
  coverage on the same draws, bias is inside margin, SE ratio 0.985, and the oracle band also
  under-covers. A remediation row would have no defect to fix.
- Required fix:
  1. Keep two owners, each a standing reading like the RM18 rows:
     - `strata-boundary-mean`: the two primary `ey[1][V=2]` rows, `v2_ey1__correctly_specified`, and
       both strata bands. Reading: Wald interval of an arm mean of 0.9358 with about 157 treated
       rows and about 9 expected non-events in stratum V=2 at n=2,000 (exact: `P(A=1|V=2)=0.3938`);
       `tmle3` identical.
     - one band owner (rename `default-band-shortfall` to e.g. `band-finite-sample`): the three
       default-band cells plus the survival `all_reported` cell from finding 1.
  2. Rewrite the acceptance column as the reading plus a real closure: "closes when a re-declared
     cell (law or size declared before its run) or a small-sample interval correction with its own
     registered study passes; until then the cell stays published red under `reporting`".
  3. Add one sentence to the Red-cell owners intro, beside the RM18 paragraph, saying these owners
     are standing finite-sample readings, naming the test from finding 2, and that they do not gate
     the beta.

### 4. Minor: the multiplier is "not the main cause", not "not the cause"

- Evidence: in every joint cell the package critical value averages below the design `c*`
  (regimens 2.4906 vs 2.501; survival curve 2.221 vs 2.232; survival all 2.605 vs 2.622; competing
  2.642 vs 2.645 and 2.453 vs 2.457; strata 2.816 vs 2.846; cross-fit strata 2.750 vs 2.778). Part
  of this is the `np.quantile` order-statistic bias at 1,000 draws (position 949.05 of 1,000, an
  expected level near 0.949), the rest finite-sample covariance error. In the strata band the gap
  is worth 0.0075 of the 0.045 shortfall (0.9046 vs 0.9121).
- Required fix: on the strata, survival and default-band pages say "the oracle band also
  under-covers, so the multiplier is not the main cause" and give the package-minus-oracle gap.
  No code change; the band ships as measured.

### 5. Minor: an unsupported claim on the inference page

- Evidence: `docs/technical-reference/inference.md` (new paragraph after the refusal text) says
  that with one seed "the Monte Carlo error of the critical value is then correlated across its
  replications". With fresh i.i.d. rows per replication, one fixed sign matrix induces little
  correlation in the quantile error; no artifact measures it.
- Required fix: keep the verifiable fact (every fit with one `random_state` draws the same sign
  matrix, and the cells measure the band as shipped) and drop or measure the correlation claim.

### 6. Minor: strata page misstates why the law moved

- Evidence: the page says "at the first declared values ... the marginal-fluctuation control could
  not move in the outer strata". `tests/studies/stratified_law.py` records -0.69 SD in stratum 0
  and 1.34 SD in stratum 2, so only stratum 0 was short.
- Required fix: "could not move 1 SD in stratum 0". Optional: the pre-declaration change itself is
  legitimate (law in `8b07ba81`, reason recorded in the module, plan 2.9 allowed it), but it moved
  `ey[1][V=2]` from 0.857 to 0.936, which made the red primary row predictable. State the expected
  event count in the Result reading (finding 3) so the reader sees the cause.

### 7. Minor: `cleverly_worktree_clean: false` and the "not fixable" statement

- Evidence: 38 of 47 manifests on origin/main record `false`; no test or doc requires `true`
  (`method-benchmarking.md` only says to read it). The progress log's "not fixable by me" is
  inaccurate: `tests/canonical/declared_run.py` writes to a scratch `--output` and copies, and then
  records `true`, but it refuses unless `HEAD` equals its upstream, which needs a push. The
  module-hash check above shows the executed study modules equal the recorded commits.
- Required fix: none in code. In the PR body, state that the flag is the driver's
  write-before-status ordering and that every recorded module hash equals the recorded commit's
  LF blob.

### 8. Minor: primary artifact moves are larger than "1 ULP" and undocumented

- Evidence: in `ltmle` and `ltmle_survival` only `cleverly` rows moved (6,026 and 10,549 rows;
  `estimate`, `std_error`, CI, `initial_estimate`), max absolute change 5.0e-16 (about 2 ULP at
  these magnitudes), summary max 3.6e-15, no verdict or non-numeric change. Cause: the previous run
  was `c355a275` under numpy 2.4.6 / scipy 1.18.0 / scikit-learn 1.9.0 / cleverly 0.1.0; this run
  used numpy 2.5.3 / scipy 1.18.1 / scikit-learn 1.9.1 / cleverly 0.1.2.
- Required fix: list the moved primary artifacts, the bound (<= 5e-16 per replicate) and the cause
  in the PR body. Correct "<= 1 ULP" in the progress record.

### 9. Minor: the multi-arm DR-TMLE bound audit is off without a count

- Evidence: `a0a69a5c` adds `require_unbounded=False` for the `multi_arm_drtmle` shape after a
  pre-verdict crash. This is not a hidden defect: the source guard protects the source study's
  published `bound_active=False` column, and `g_bounds` truncation is the shipped behavior the band
  must be measured under. The change came after the declaration commit, but before any verdict, and
  it is recorded in the module and page. The number of bound-active replications is not recorded.
- Required fix: record how many of the 2,400 replications activated the bound (a page sentence from
  a one-off count, or a diagnostic column). The band passes (0.9408), so nothing else moves.

### 10. Minor: the default-band README gives a command that runs out of memory

- Evidence: `tests/canonical/default_bands/README.md` says `--jobs 16`. The progress log records an
  OOM at 16 workers (`shift_grid` about 1.9 GB per fit) and the published run used `--jobs 8`.
- Required fix: give `--jobs 8` and one sentence on the memory need.

### 11. Info: deviations accepted

| deviation | judgement |
| --- | --- |
| new `default-simultaneous-bands` study instead of piggybacks; drtmle, clustered, regimes not regenerated | accepted (orchestrator amendment A1-A3); the source modules only gained a default-`False` keyword, recorded in provenance-revisions, and their rows did not move |
| strata law coefficients changed before declaration | legitimate (finding 6) |
| necessity family restricted to outer strata | implementer amendment A6, made before declaration, with the reason and the exact-law score witness recorded; acceptable, though no reviewer saw it before the run |
| `stratified_influence_exact` is an identity at fitted values, not an exact-law truth check | the `evidence.md` entry says so; the strata study supplies the truth |

### 12. Full fast suite

`pytest -q -n 8 --dist loadgroup` at `4acc8579` (another worktree's job was running, so not
`-n auto`): **13790 passed, 185 skipped, 0 failed** in 12 min, exit 0. Log: `RM36-review-fast.log`
in this directory. This closes the implementer's open item that the full suite was not rerun
after the last fix. The worktree stayed clean.
