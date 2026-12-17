# X151 review: D13 Wald and T13 default band, "experimental pending reassessment"

Reviewer: Opus statistical-claim review, 2026-12-16. Read at `origin/main` 7deec9b9 (the local
`origin/main` ref; a fresh `git fetch` stalled, so anything merged after that commit is unseen).
A worked patch of every edit below, applied in a scratch worktree and checked against the
targeted tests, is at `rows/X151/d13-t13-review.patch`.

## Verdicts

| row | kind | now | recommendation |
| --- | --- | --- | --- |
| `D13` | `wald` | `experimental` through `SHORTFALLS[("D13", "wald")]` | **`supported`.** Delete the shortfall and state the SE ratio in the row's own `limits` |
| `T13` | `band` (default triple) | `experimental` through `SHORTFALLS[("T13", "band")]`, and missing from `BAND_CELLS` | **`supported`.** Map `tmle3_stratified:strata` in `BAND_CELLS`, add `band` to the row's kinds, delete the shortfall, and state the coverage in the row's `limits` |
| `T30` | `band` (side finding) | correctly `experimental`, but `UNMAPPED_BAND_CELLS` says its cell "passed after regeneration" | revert that reason text. The `default_bands:cde_z0` cell is still red: 0.9266, 99% interval 0.9118 to 0.9397, `passed=False` |

"Pending reassessment" gives no definite reason, and both labels were explicitly holds until this
review (the comment `The X151 handoff keeps the old licence until review`, and the docstring of
`test_the_foldwise_small_stratum_row_keeps_d13_wald_experimental`: "until the X151 0.2.12
follow-up re-reads the row"). So the choice is between a definite reason to stay experimental and
supported. For neither row could I find a definite reason that the evidence or the rules support.

## The rules that decide

- `SHORTFALLS` (docstring, `_support_rows.py`) is "the red cells that lie inside the
  configuration of one row". `MEASURED_LIMITS` is "the measured numbers of the red cells that
  leave a row supported with a stated limit". Both tables are for **red** cells. The
  dispositions in `tests/studies/evidence/support_dispositions.py` supply their decisions.
- A row licenses a kind where its study cells are green. For bands, `BAND_CELLS` maps each row to
  passing cells (`test_band_cell_mapping.py::test_the_committed_verdicts_move_every_row...`).
- In `method-benchmarking.md#red-cells` and `docs/architecture-invariants.md` (theory and
  comparators), a finite-sample limit with no defect is published as a limit. A missing comparator
  never blocks. Only missing fundamental theory blocks, and only the claim it affects.
- "Never game a test" prohibits moving margins, adding draws to cross a bound, and relabelling
  cells. Neither recommendation does any of these: no threshold or floor moves, and each verdict
  is read under its declared rule.
- `LIMIT_OWNERS`/`FLAGGED_EXPERIMENTAL` precedents. A finite-sample effect with no diagnosed
  defect gets a stated limit (`T15`, SE ratio 0.9316 to 1.0113 with a red worst case; `C10.in_sample`,
  coverage 0.9263 and SE ratio 0.9318; `D03` X8-drtmle-small-stratum, coverage 0.9000 and SE
  ratio 0.9388; `G03`, SE 0.9263; `D10.outcome`, 0.9342). An owner keeps a row experimental
  only on a red cell flagged by name: `T16.logit_binary`, SE ratio 0.78 to 0.94; X40 price_down,
  coverage 0.916 to 0.923; and `G08.in_sample`/`T30`, whose band cells are red.

## D13: stratified DR-TMLE, foldwise, Wald

### Evidence (`tests/canonical/stratified_drtmle_foldwise/`, regenerated 2026-12-11 for X151 F1+F5)

- The `ey[1][V=2]` truth row has 4,000 draws at n = 2,000. Stratum 2 holds about 400 rows.
  Bias 0.0013 to 0.0056, inside its margin of 0.0130. Coverage under the shipped logit interval is
  0.93975 (99% interval 0.9294 to 0.9490), against a floor of 0.90. SE ratio 0.9106 (0.8862 to
  0.9373), inside the declared sanity screen [0.80, 1.20]. `passed=True`. The row is not in the
  red ledger (`positive_red_rows`) and holds no disposition.
- Under the normal reference, the same estimates and SEs cover 0.92775 (lower 0.9166)
  (`interval-audit.parquet`).
- The other nine primary rows pass with SE ratios of 0.95 to 1.01, and all 32 ladder rows pass
  (X8-drtmle-one-sided-bias acceptance met).
- The low SE ratio in this stratum is shared with the comparator and with the pooled option.
  On the pooled study's 800 draws (`drtmle_stratified/performance-tests.csv`), R `drtmle` reads
  0.9205 (0.8666 to 0.9832) and the package's pooled fit reads 0.9692 (0.9097 to 1.0403). The
  pooled-versus-foldwise intervals overlap, so the data establish no difference between them.
- The study gated the SE ratio of a truth row only by the sanity screen. That is the declared
  design, not an omission. Under the calibration-cell rule (99% SE-ratio interval inside
  [0.93, 1.07]), this coordinate would be red. Its interval is not entirely below 0.93, so it would
  not be discriminated either. **SE calibration of the smallest-stratum bounded mean is therefore
  not established, but the Wald coverage claim is.**

### Assessment

1. Every declared gate passes, including the coverage gate that a Wald licence is about. The label
   rule licenses `wald` on green cells. `SHORTFALLS` is by its own docstring for red cells, so the
   D13 entry is outside the table's contract.
2. Keeping D13 experimental produces an inversion. The non-default pooled option (`D03`, the same
   law and stratum, coverage 0.9000 and SE ratio 0.9388 on a red cell) is supported with a stated
   limit. The shipped default, which reads better on every comparable number, would be
   experimental. A support label is per row, so one coordinate's SE ratio would mark all ten
   estimands of every default stratified fit experimental. The other nine rows calibrate.
3. The mechanism is a finite-sample one in a stratum of about 400 rows that the comparator shares.
   The influence-curve variance is the standard one, so no theory is missing. No defect is
   suspected. The declared reading sent a *red* `ey[1][V=2]` to a defect-suspect owner, and the
   row is green.
4. The best reason for caution is that the SE ratio (0.91) sits below the stated-limit precedents
   (about 0.93). But the user-facing object is the shipped logit interval, and it covers 0.940.
   The SE number belongs in a limit, where a user who reads `std_error` directly can see it.
   It does not belong in a label that hides nine calibrated estimands.

**Recommendation: supported, with the reading stated as a limit of the row.** The cell is green,
so the sentence belongs in the row's own `limits`, which the row note prints the same way. It does
not belong in `MEASURED_LIMITS`, whose contract and owner-tag prefix are for red-cell dispositions.

Optional, not a gate: a declared size ladder of `ey[1][V=2]` under `stratified_both_correct` at
n = 4,000 and 8,000 would show whether the SE ratio rises toward 1. That is the X8-logit-small-stratum
style of diagnosis. It would turn "finite-sample" from an inference into a measurement. Raise it as a
roadmap item if the owner wants that confirmation. It should not hold the label.

### Exact edits (D13)

`src/cleverly/_support_rows.py`

- Delete `SHORTFALLS[("D13", "wald")]`. The X40 comment block above it belongs to the
  `G39.*.tau5` entries, which it then sits on directly.
- Replace the first `limits` sentence of `point_row("D13", ...)` with:

  > "The smallest-stratum treated mean ey[1][V=2] (about 400 rows) covers 0.9398 (99% interval
  > 0.9294 to 0.9490) under the shipped logit interval, but its standard error is low: SE ratio
  > 0.9106 (99% interval 0.8862 to 0.9373), and the normal-reference interval on the same
  > estimates covers 0.9278 (stratified-drtmle-foldwise)."

Tests

- `tests/unit/test_support_dispositions.py`: rename
  `test_the_foldwise_small_stratum_row_keeps_d13_wald_experimental` to
  `test_the_foldwise_small_stratum_row_states_its_se_ratio_on_d13`. Keep the two red-ledger
  asserts, which still fail if the cell turns red with no decision. Replace the SHORTFALLS assert
  with `("D13", "wald") not in SHORTFALLS` and an assert that the D13 row limits contain
  `"SE ratio 0.9106 (99% interval 0.8862 to 0.9373)"`.
- `tests/unit/test_support_rows.py::TestDefaultStratifiedDRTMLE::test_a_default_cross_fitted_stratified_fit_reads_d13`:
  the labels become `{"supported"}`, `(point, wald) == ("supported", "supported")`, and the Wald
  support's `limits` contain `"SE ratio 0.9106"`.
- `tests/unit/test_drtmle_foldwise_fix6_results.py`: update the docstring of
  `test_the_small_stratum_row_passes_but_the_se_ratio_still_excludes_one`. Its artifact asserts
  (coverage 0.93975, SE ratio 0.9106, upper end below 1) already pin the numbers the sentence quotes.

Docs

- `docs/technical-reference/method-evidence/stratified-dr-tmle-foldwise.md`, Limitations, first
  row, second cell: "the mean SE for `ey[1][V=2]` falls about 9% below the empirical SD (SE ratio
  0.9106, 99% interval 0.8862 to 0.9373). The shipped logit interval still covers 0.93975, and the
  normal-reference interval on the same estimates covers 0.92775. Support row `D13` supports the
  default stratified fit's Wald intervals and states this reading as a limit".
- `docs/roadmap.md`, `X8-drtmle-small-stratum` row: replace "so support row `D13` keeps Wald
  intervals experimental pending reassessment." with "which support row `D13` states as a limit of
  its supported Wald intervals."
- Leave `docs/development/release-notes-0.2.5.md` as it is: it is a historical record. Add a
  release-note line for the next release saying that default stratified `DRTMLE` Wald intervals
  are now supported.

## T13: in-sample TMLE with baseline strata, default band

### Evidence (all regenerated for X151 F1+F5, 2026-12-11 to 12)

| measurement of the default (Mammen, logit, normal) band on T13's configuration | draws | n | joint coverage (99% interval) | rule [0.92, 0.98] |
| --- | ---: | ---: | --- | --- |
| `tmle3_stratified:strata__simultaneous_band` (the registered licence cell, 24 parameters) | 2,400 | 2,000 | 0.9350 (0.9209 to 0.9473) | pass |
| `band_t_reference:strata__normal_reference_control` | 5,600 | 2,000 | 0.9469 (0.9387 to 0.9543) | inside |
| `band_t_reference:strata_n8000__normal_reference_control` | 5,600 | 8,000 | 0.9491 (0.9410 to 0.9563) | inside |
| `band_t_reference_held_out:strata_n1000__normal_reference_control` | 5,600 | 1,000 | 0.9417 (0.9332 to 0.9495) | inside |

Before F5, the paired band-finite-sample rerun read this cell at 0.93375 (0.9196 to 0.9462): red by
0.0004 at the lower end (`band-rerun-decision.json`). F5 is a library change, the sparse-arm
leverage correction, with a declared regeneration. It is not a draw top-up and it moves no margin,
so the green verdict is legitimate under the no-gaming rule. It is knife-edge, though: about four
replicates in 2,400.

### Assessment

1. The registered cell passes its declared rule, which is all a band licence asks for. The
   knife-edge margin is the reason to look at the replications, and they agree. Three independent
   5,600-draw measurements of the same configuration's default band (n = 1,000, 2,000 and 8,000)
   lie well inside [0.92, 0.98], with lower ends from 0.933 to 0.941. The 2,400-draw cell and the
   5,600-draw control at n = 2,000 differ by 0.012 (z of about 2.0), which is consistent at the
   99% level. Pooled, they give about 0.943.
2. The shortfall is a mild finite-sample one that closes with n (0.947 to 0.949 from n = 2,000 to
   8,000). It matches the supported band rows near 0.94: `default_bands:cde_z1` at 0.9441 and
   `categorical_ltmle_crossfit` at 0.9420. T14, the cross-fitted twin of T13, is supported at 0.9521.
3. The `t` band on this row covers 0.9555 and 0.9516 and stays supported. A user who wants
   coverage nearer nominal on small strata already has a supported alternative.
4. Keeping the band experimental would require a red reading. None exists, and the
   `band_shortfall_problems` contract requires every band shortfall to "state a red reading of the
   default band". The current T13 sentence states a passing one, so it already strains that contract.

**Recommendation: supported, with the measured coverage stated in the row's `limits`.** This is
not a `MEASURED_LIMITS` entry, because the cell is green.

### Exact edits (T13)

`src/cleverly/_support_rows.py`

- `point_row("T13", ...)`: add `kinds=_WALD | {"band"}`. Without it `_with_shortfalls` lists only
  the `t` triple (`options or (T_BAND_OPTION,)`) and the default band stays unlisted. Replace
  `limits` with:

  > "The default band over the 24 parameters covers 0.9350 jointly (99% interval 0.9209 to 0.9473)
  > at n = 2,000 (canonical-stratified-tmle, strata), inside [0.92, 0.98] but below 0.95; on the
  > same configuration over 5,600 draws it covers 0.9469 at n = 2,000 and 0.9491 at n = 8,000
  > (band-t-reference, normal-reference controls). band_reference='t' covers 0.9555 and 0.9516."

- `BAND_CELLS`: add, after `T14`,
  `"T13": (_band("tmle3_stratified", "strata"),),` with a comment naming
  `stratified_tmle_properties._calibration` with `crossfit=False`.
- Delete `SHORTFALLS[("T13", "band")]` and its comment.
- `UNMAPPED_BAND_CELLS`: delete the `_band("tmle3_stratified", "strata")` entry, because a cell
  cannot be both mapped and unmapped (`test_an_unmapped_cell_is_published_has_a_reason_and_licenses_nothing`).
- `BAND_OPTION_DRAWS` docstring: replace "The regenerated T13 cell passes and awaits review.
  ``T30`` and ``T13`` license the ``t`` band alone" with "``T30`` licenses the ``t`` band alone".
- Side fix for T30: set the `_band("default_bands", "cde_z0")` reason back to "... which licenses
  the t band alone, and it is red; the row carries the reading as a band shortfall." Commit
  0d2e4bce changed it to "passed after regeneration", which is false against
  `default_bands/properties.csv`.

Tests

- `tests/unit/test_band_reference.py::test_the_licensed_rows_support_the_t_band`: change the
  parameter to `("T13", False)` and delete the `if row_id == "T13"` block, so the generic
  `("red for the default band" in reason) is shortfall` applies to every row.
- `tests/unit/test_band_cell_mapping.py`:
  - `TestBandShortfallsReadTheDefaultBand`: point the two mutation controls at rows that keep a
    band shortfall. In `test_a_shortfall_that_does_not_name_the_default_band_fails`, use `T30`. In
    `test_a_shortfall_without_its_default_band_cell_fails`, filter on `row G08\.in_sample` and
    expect `"G08.in_sample: no unmapped default-band cell carries the shortfall"`.
  - Replace `test_t14_licenses_the_default_band_from_the_committed_cross_fitted_cell` with
    `test_t13_and_t14_license_the_default_band_from_their_own_committed_cells`. It asserts
    `BAND_CELLS["T14"] == (crossfit cell,)` and `BAND_CELLS["T13"] == (strata cell,)`, that both
    cells pass, and that `("T13", "band") not in SHORTFALLS`. This keeps the guard against an
    in-sample cell licensing the cross-fitted row.
  - `test_the_committed_verdicts_move_every_row_and_the_rows_list_the_default` and
    `test_each_row_reads_the_draws_its_cells_measured` then pin T13's `band_option_draws` as the
    default plus the `t` triple at 10,000. Both fail if the `kinds` edit is missed, which I checked.

Docs

- `docs/technical-reference/inference.md`:
  - Delete "The regenerated `strata` cell for `T13` passes, but the default band remains
    experimental pending reassessment."
  - Change the last cell of the `T13` table row to `` `supported` ``.
  - Change the following paragraph's sentence to "The registered `T13` band covers 0.9350 (99%
    interval 0.9209 to 0.9473), inside the declared range $[0.92, 0.98]$ but below nominal
    coverage, so `BAND_CELLS` maps it to the row and the row states the reading in its limits."
  - Change "On these three rows `band_reference="t"` gives a `supported` band." to "On
    `G08.in_sample` and `T30`, `band_reference="t"` gives the only `supported` band. On `T13` both
    bands are `supported`."
- `docs/technical-reference/method-evidence/band-t-reference.md`, Limitations row "The default band
  has its own evidence": "... `categorical_ltmle` and `cde_z0` remain red. The `strata` cell of the
  [stratified point-treatment study](stratified-point-treatment-tmle.md) passes after regeneration
  and licenses the default band of `T13`".
- `docs/roadmap.md` `strata-boundary-mean` row: it is already accurate. Optionally add "and licenses
  row `T13`'s default band".

## Pending regenerations and the ATT floor change

- `tests/canonical/reruns-pending.md` lists neither `stratified_drtmle_foldwise`,
  `tmle3_stratified`, `band_t_reference` nor `default_bands`. Every artifact above is the X151
  F1+F5 regeneration (2026-12-11 and 12). The regen inventory
  (`rows/X151/fixes/regen/inventory.md`) has both studies as done (S2 and S1).
- `ATT_ARM_FLOOR` 40 to 24 (patches in `rows/X151/fixes/F5/registered/repin/`) cannot move either
  reading. `estimand_floor` raises the floor to `ATT_ARM_FLOOR` only for `att`/`atc` names
  (`_arm_leverage.py`, `max(floor, ATT_ARM_FLOOR)`).
  - D13 reports `ey` and `ate` only.
  - T13 does report `att` (its band covers 24 parameters, including the ATT), but it is in-sample.
    Its floor is `ARM_SUPPORT_FLOOR_IN_SAMPLE` = 160, and `max(160, 40) == max(160, 24)`.
  - Neither repin patch touches either study or `_support_rows.py`.

## Verification

I applied all of the above in a scratch worktree of 7deec9b9 (`/tmp/x151-review`), then ran these
targeted tests:
`tests/unit/test_band_cell_mapping.py tests/unit/test_band_reference.py tests/unit/test_support_dispositions.py tests/unit/test_drtmle_foldwise_fix6_results.py tests/unit/test_support_rows.py`.
826 passed. A second batch also passed: `test_band_defaults`, `test_band_family_gates`, `test_band_shortfall_reading`, `test_band_rerun`, `test_support_label`, `test_support_measurement`, `test_support_review_fixes`, `test_support_row_citations`, `test_support_surfaces`, `test_support_key`, `test_option_support`, `test_repeated_band_support` and `test_sparse_arm_support`. That was 477 passed and 2 skipped; the skips are shallow-history tests in `test_band_rerun`.
`nox -s docs` and `python -m tests.docs_impact` were not run. The patch is
`rows/X151/d13-t13-review.patch`.
