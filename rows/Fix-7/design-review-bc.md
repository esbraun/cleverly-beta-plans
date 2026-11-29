# Fix-7 parts B and C: pre-queue design review

2026-11-29. Code: Part B `/tmp/claude-0/wt/b` (`claude/fix7-b` @ `65f5cf4`), Part C
`/tmp/claude-0/wt/c` (`claude/fix7-c` @ `cbe302d`), both off main `305c37c`. Plan rev 5. The
accepted items from plan reviews 1 to 5 are not raised again. Probes are in `/tmp/claude-0/dr-bc/`
(`seeds.py`, `sim.py`, `hajek.py`). They ran on committed artifacts only, and no study was run.

## Verdicts

| part | verdict |
| --- | --- |
| B, `weighted-ltmle` targeting family at R = 3,600 | **queue as is.** The code matches the declaration. The control can show its failure. The `--skip-reference` reuse is valid. No seed collides. Only nits are open. |
| C, `weighted-ltmle-crossfit` Hájek SE for every paired row | **queue after fixes.** The R change is correct and the readings declared in section 5 hold. Three should-fix items remain, and two of them would fail the fast suite after the run unless they ship in the same PR. One should-fix adds lines to section 5, so it changes the declaration text. None changes the run. |

Counts: 0 blockers, 4 should-fix (all in C), 4 nits (2 in B, 2 in C).

## Gated cells that change

| study | cell(s) | R at n | pass probability | control power | smallest cell |
| --- | --- | --- | --- | --- | --- |
| `weighted-ltmle` | `targeting_necessity/static__untargeted` (control) | 3,600 at 2,000 | discriminated with 0.995 to 0.999 at the fresh SD and its lower 99% end, and 0.960 at the upper end (test model); 0.981 at the upper end with the pooled SD | given the prefix: 0.960 to 0.999. The registered design's unconditional power was 0.719 | 3,600 |
| `weighted-ltmle` | `static__targeted`, `dynamic__targeted` (positives) | 3,600 at 2,000 | about 1.000 each (bootstrap from OW-C) | n/a | 3,600 |
| `weighted-ltmle` | `dynamic__untargeted` (control) | 3,600 at 2,000 | 1.000 (0.69 SD against 0.25) | 1.000 | 3,600 |
| `weighted-ltmle` | family clause (displacement ≥ 0.25 and all four pass) | 3,600 at 2,000 | displacement 1.000 (simulated mean 0.32 to 0.33, minimum 0.30). Family 0.983 with the OW-C fresh draws as drawn, 0.995 with the control recentred at `b_inf` | n/a | 3,600 |
| `weighted-ltmle-crossfit` | paired `ey_regimen[always]`, `[treat then continue if l2 positive]`, `[never]` | 800 at 2,000, same draws | about 1 given the draws (fixed draws; float drift only). Lower coverage bounds -0.0075, -0.0075, -0.01875 against -0.025 | n/a (no control) | 800 |
| `weighted-ltmle-crossfit` | paired `ate_regimen[always vs never]`, `[treat then continue … vs never]` (HT to Hájek, green today) | 800 at 2,000 | about 1 given the draws. Lower bounds -0.01125 and -0.00875 (today, under HT: -0.01375 and -0.01125) | n/a | 800 |

The C rows come from `hajek.py`. It swaps the committed `lmtp` rows' `std_error`, interval and
`covered` for the committed `reference-inference.csv.gz` Hájek column, then runs
`independent_performance_tests` and `equivalence`. On the native rows it reproduces the committed
`equivalence.csv`. Under Hájek all five paired rows are `equivalent`. The only booleans that flip
are `calibration_resolved`, `subject_not_inferior` and `passed` on the three mean rows. No `lmtp`
performance-row boolean flips.

## Part B checks

- **Conditional discrimination, recomputed independently** (`sim.py`). (a) Normal model with the
  committed prefix's own sum and sum of squares and a χ² SD for the new draws, so the margin uses
  the pooled empirical SD: P = 0.9961 at SD 0.064628, 0.9995 at 0.0623 and 0.9814 at 0.066923. (b)
  The test's own model: 0.9601 at the upper SD at 3,600 and 0.9201 at 3,200, so 3,600 is the
  smallest multiple of 400 at 0.95. That matches the plan's table and
  `test_the_declared_size_discriminates_the_control`. The test's model is conservative because it
  takes the prefix's SD to be the upper SD. (c) A nonparametric check: the committed 1,200-row prefix
  plus 2,400 draws resampled, paired across all four cells, from OW-C's 2,655 fresh rows. The control
  is discriminated with probability 0.983 as drawn (fresh mean -0.02131) and 0.995 recentred at
  `b_inf`. All four passed together with the same probability: the positives and the dynamic control
  never failed, and the displacement never fell below 0.30.
- **Family clause and positives.** The displacement is the minimum over labels of
  |mean(control) − mean(targeted)| / SD(targeted). Static is binding: 0.318 today, about 0.32 in
  the population. The dynamic label reads 0.87. The positives read 0.035 SD and -0.009 SD, and at
  R = 3,600 the half-width is 0.043 SD, so the 0.25 margin is far away.
- **The override moves nothing in the cross-fitted study.** `_payloads` is the only reader, and it
  is keyed by `record.slug`. `regenerate.main` keeps the slug through `dataclasses.replace`.
  `test_only_the_ordinary_studys_family_moves` pins 3,600 and 1,200. `longitudinal_sdr_properties`
  imports the common module but never calls `_payloads`.
- **Seed collisions** (`seeds.py`). The 2,400 new targeting seeds are unique. They miss every other
  `weighted-ltmle` payload seed and the `weighted-ltmle-crossfit` registered seeds. They miss BD-P
  pilot and paired seeds, FW-A, BD-3, OW-A (102,000), OW-B (12,800) and OW-C (2,655).
  `rm18_seeds.weighted_seeds()` now puts the new seeds in OW's `taken` set, so I re-derived the OW
  seeds under the old set: OW-A, OW-B and OW-C are unchanged.
  `test_rm18_ordinary_weighted_diagnostic.py` passes on branch B (44 passed together with the
  design test and `test_weighted_ltmle_method_study.py`).
- **`--skip-reference` reuse is valid.** `_reference_rows` (`regenerate.py:1733-1760`) takes the
  committed `ltmle-weighted` rows with `replicate < 3,200` and n = 2,000. All 3,200 × 5 rows exist
  at n = 2,000. `weighted-ltmle` declares no `extra_artifacts` or `reference_artifacts` hook, so
  neither refusal at `:2411-2427` fires. It commits no failures file, so no `PAIRED_INPUT_MISSING`
  refusal fires either. The primary law, seeds, n and code do not change. `reference_sha256` is
  recomputed from today's files, and every `weighted-ltmle` reference file already matches its
  recorded digest, so no ledger row is orphaned. The resume key (`run_key`) holds the declaration
  hash and git state, so a scratch left by an earlier run refuses rather than being reused.
- One refusal path remains, at `:1748`. It fires if a subject primary fit fails during the rerun,
  because `reference_input_from_fit` is set. The same seeds and code fitted 3,200 of 3,200 before,
  so this is unlikely. If it fires, the fix is a complete run with R, not a retry.

## Part C checks

- **The R is correct.** `row_for` builds `low`/`high` and `covered` from `hajek_standard_error`
  and writes it to `std_error`, and `native_std_error` keeps `standard_error`. For the EY rows,
  `hajek = sd(w·(eif − x))/√n`. For the ATE rows, `hajek = sd(w·((ic_l − ic_r) − contrast@x))/√n`,
  passed as the seventh argument, so the ATE intervals are Hájek too. The `ife` HT check at
  `:141` still guards `native = HT`. There are no syntax or argument-order errors.
- **The CSV round trip is exact.** `study_collect` → `study_finish` writes with
  `write.csv(out, …)`, which formats doubles with the internal equivalent of `digits = 15`,
  whatever `options(digits = 17)` says. Both columns hold the same double, so they get the same
  text, and pandas parses that text the same way twice, so `np.array_equal` holds. A NaN would
  refuse, which the old `allclose(atol=0)` also did.
- **Resume and caches.** `leaf_key` hashes `run_study.R` and the harness, and the cached
  `reference-results.csv.key` holds that key. A changed runner cannot reuse an old reference phase
  or old R checkpoints: `_meta.json` mismatches refuse.
- **Other readers of `lmtp` `std_error`.**
  - `comparison.equivalence` and the performance tests read `std_error`, `ci_*` and `covered` from
    the primary rows, and they agree with section 5.
  - `red_cells.paired_legs` and the `_support_rows.py` G04 strings quote today's native legs. The
    plan rewrites them.
  - `test_weighted_ltmle_method_study::test_the_reference_inference_artifact_names_the_native_ht_mechanism`
    reads `reference-inference.csv.gz`. That file's three conventions do not change, so the test
    still passes.
  - `tests/diagnostics/rm18_boundary/paired.py` treats the primary `std_error` as `native`. It is
    the one reader that expects native (C1).
- **Section 5 readings hold.** Paired always and treat-then-continue: equivalent. Never: lower
  bound -0.01875, equivalent. `both_wrong` and the fixed-weights calibration cell read no `lmtp`
  SE, run on the same draws, and stay unchanged.

## Findings

### C1 (should-fix): BD diagnostic's `native` convention becomes Hájek after the run

`paired.committed_paired()` takes `lmtp` `std_error` from `replicates.parquet` and calls it
`native` (`paired.py:79-91`, `:103`). After the run that column holds Hájek.
`test_rm18_boundary_diagnostic.py::test_the_hajek_convention_moves_every_mean_row` then fails,
because native equals Hajek. `test_step_1_native_reproduces_the_committed_equivalence` passes, but
only vacuously: it compares Hájek with Hájek under the `native` label. A BD rerun would also label
Hájek as native. The plan lists `:165` but not the vacuous pass.

Smallest fix: `paired_rows` takes the `native` SE from the `reference-inference.csv.gz` `native`
rows and recomputes `covered` for it. Alternatively, freeze step 1 as a committed constant and
retire the two tests, with the reason stated. **Declaration unchanged.**

### C2 (should-fix): orphaned provenance-ledger rows after the rerun

`tests/canonical/provenance-revisions.md:75` (`run_study.R`, recorded `a3d2dc2e`) and `:54`
(`lmtp_crossfit/smoke_weighted.R`, recorded `31be4244`) explain digests that only the
`weighted_lmtp_ltmle` manifest records. After the run, that manifest records today's bytes, and
`test_method_evidence.py:219-223` ("no manifest records … any more … Remove it") fails. Rows 32, 40
and 59 are still recorded by other manifests and stay.

Smallest fix: delete rows 54 and 75 in the registration PR. **Declaration unchanged.**

### C3 (should-fix): section 5 does not declare the two ATE paired rows or the moved `lmtp` truth rows

The change moves the ATE rows from `ife`'s HT SE to Hájek, and it moves the published `lmtp`
truth-row readings. Neither is red today, so section 5 is silent on them. The "any other change
is a defect suspect" rule only covers verdict changes, not these readings.

Expected readings, from `hajek.py`:

- ATE paired rows stay `equivalent`: lower bounds -0.01125 and -0.00875, calibration excess
  upper 0.0140 and 0.0168.
- `lmtp` `ey_regimen[always]` moves from coverage 0.9625 and SE ratio 1.0897 to 0.9300 and 0.9226.
- `[never]` moves from 0.94875 and 1.0316 to 0.9400 and 0.9990.
- `[treat then continue]` moves from 0.97125 and 1.1109 to 0.94125 and 0.9604.
- ATE always moves from 0.9375 and 0.9810 to 0.9350 and 0.9756.
- ATE treat-then-continue moves from 0.9475 and 0.9888 to 0.9450 and 0.9832.
- All ten truth rows still pass.

Smallest fix: add these lines to section 5, and state that an `lmtp` SE ratio near 0.92 is a
published comparator reading with no gate. **This changes the declaration text only.**

### C4 (should-fix): the hook does not check the primary interval

The hook checks `std_error == hajek_std_error`, but not that `ci_lower`, `ci_upper` and `covered`
were built from it. `covered` is what the coverage leg reads. A runner that wrote the Hájek SE
with a native interval would pass the hook. Only the source-string test
(`test_the_runner_builds_the_primary_interval_from_the_hajek_form`) would catch it.

Smallest fix: in `reference_artifacts`, after the `hajek` frame is built, refuse unless
`rows["covered"]` equals that frame's `covered` and the CIs agree to rtol 1e-12. Add a hook
mutation test with a native interval. **Declaration unchanged.**

### B-n1 (nit): diagnostic constant tied to the shared default

`rm18_ordinary_weighted/run.py:66` sets `REGISTERED_FAMILY_REPLICATES =
weighted.NECESSITY_REPLICATES`. After B, that is the cross-fitted default, not this study's
registered size. It is still 1,200, so nothing moves.

Fix: make it the literal `1_200`. **Declaration unchanged.**

### B-n2 (nit): the design test's SD model differs from the run's margin

The design test uses one SD for both the new draws and the margin. The run's margin uses the
pooled empirical SD, which includes the prefix's 0.0634, so the test is conservative (0.960
against 0.981 at the upper SD). Say so in the docstring. **Declaration unchanged.**

### C-n1 (nit): "uncentred" wording

The comments say lmtp's native SE is "uncentred". `sd(w·eif)` is centred at mean(w·eif). The
difference is weighted versus unweighted centring of `eif − x`. The accepted wording can stay. A
precise phrase would be "centred at the weighted-EIF mean rather than at the estimate".
**Declaration unchanged.**

### C-n2 (nit): page prose beyond `:34` and `:125` goes stale

The cross-fitted page's lines 120-160 will be stale. They include "two paired comparisons conclude
equivalence", the underpowered table and "`lmtp` covers 0.94875 with a native standard-error ratio
of 1.0316". `docs_impact` flags only the generated tables. Rewrite them with C3's numbers.
**Declaration unchanged.**

## Would the declared run refuse or need repeating?

- B: no refusal on the cloud with `--skip-reference`, except the subject-fit-failure path noted
  above.
- C: `--skip-reference` is refused by design, so C needs the local R run. That run does not
  refuse. Its runner hash is new, so it cannot resume over stale checkpoints. None of the above
  forces a repeat. C2 and C1 are fast-suite edits made after the run.

## Fast tests expected to fail until the artifacts regenerate

- B, before the run: none in what I ran. After the run, until the same PR updates them:
  - the red-cell and owner tables (`red_cells.py` keys for the four targeting cells,
    `support_dispositions`, the `_support_rows.py` G03 strings);
  - the generated tables of the ordinary weighted page, which `docs_impact` lists.
- C, now on the branch: `test_method_evidence.py::TestArtifacts::test_the_manifest_hashes_every_published_result[weighted-ltmle-crossfit]`
  ("`run_study.R` changed again after its judgement"; confirmed). After the run, until the same PR
  updates them:
  - `test_method_evidence` ledger test (C2);
  - `test_rm18_boundary_diagnostic.py::test_the_hajek_convention_moves_every_mean_row` (C1);
  - the red-cell and owner tables for the three paired cells (`RM18-boundary` loses two and
    `RM18-fixed-weights` loses one), the G04 support strings and the page.
