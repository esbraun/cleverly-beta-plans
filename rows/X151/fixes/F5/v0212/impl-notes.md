# X151-F5 0.2.12: implementation notes for steps 5a, 5b and 5e

2026-12-20. These notes go with `plan.md` (rev 4.1, section 9 decided). They record what the library branch
holds for step 5a, what the harness `d2_select.py` does for step 5b, every shared test that
changed, and each departure from the plan.

- Library: cleverly-tmle `claude/x151-f5-v0212` at `0419733615182989efbbd3327f440ea5576bfa83` (after implementation review 1), built
  on `claude/x151-f18-calibrated-g` at `8e45c131`. No library PR is open.
- Harness: `d2_select.py`, beside this file. It imports `../../F18/d1/d1_select.py`.

## Step 5a: library

The constants that ship are today's: b = 0 (`ARM_LEVERAGE_ALLOWANCE`), κ = 2.42 with the bracket
shape (K0, `CLUSTER_ARM_SHAPE = "bracket"`), df-cap scope `"weighted"`, F = 20 and F_is = 160, and
the first-order factor: `ARM_LEVERAGE_EXACT = False` until 5e (implementation review 1, M6; plan
5.2, "today's defaults unchanged"). The derived factor, the count floor, C3 and the df cap sit
behind that switch, and the harness sets it to True explicitly for every candidate and for the
shipped fit it reads `cp` against. Step 5c selects the shape, κ, scope and floors; 5e flips the
switch and the pins with the regenerated record; step 6 writes them.

| item | what landed | witness |
| --- | --- | --- |
| C2, the per-arm factor | `influence.arm_leverage` and `ArmLeverage`: the traces A and B, c_S, and m = (1 + (1 + b)B)/(1 − 2A + B); `ARM_LEVERAGE_EXACT` switches back to the first-order form | `test_arm_leverage_derived.py`: `test_the_pieces_are_the_traces_a_and_b_and_the_kish_count_of_w_h`, `test_the_jackknife_level_matches_hc3_and_the_refit_jackknife_in_expectation`, `test_the_unbiased_level_is_exact_at_any_weights`, `test_the_librarys_weighted_fluctuation_refits_give_the_jackknife_ratio`, `test_the_first_order_switch_reproduces_todays_record` |
| count floor | where 1 − 2A + B < 1/2 the arm is held at 3 + b plus the clustered term, df = 1, labelled `sparse_arm_plugin` | `test_the_count_floor_labels_a_concentrated_arm_and_holds_its_factor` |
| df cap | `ARM_DF_CAP_SCOPE` ("weighted" or "every"): t(min(c_lab, c_S) − 1), with the clustered term K1 inside the scope | `test_the_df_cap_reads_the_satterthwaite_count_in_its_scope`, `test_one_t_penalty_inside_the_cap_scope`, `test_constant_weights_read_as_unweighted` |
| C3, contrasts | m = 1 + Σ s_a(m_a − 1) over residual shares; ATT leaves the P(A = 1) term out; log-RR reads γ = 1/μ | `test_a_contrast_combines_its_arms_by_their_residual_shares`, `test_the_att_residual_part_leaves_out_the_q_and_share_terms`, `test_the_log_risk_ratio_reads_gamma_one_over_mu` |
| post-fit contrasts | `influence.shared_leverage`: a contrast built after the fit (`ey1 - ey0`, `rr`, `or`) reads its inputs' arms at the delta-method gradient, so it takes the fitted ATE's factor | `test_a_contrast_built_after_the_fit_reads_the_fitted_arms` |
| clustered shapes K0, T, K1 | `CLUSTER_ARM_SHAPE` ("bracket", "transfer", "reference") in `_arm_leverage.cluster_arm_allowance` | `test_the_reference_shape_prices_only_the_t_term_the_reference_lacks`, `test_the_reference_shape_is_continuous_at_forty_clusters` |
| I10, compositions | static regimes take the arm factor and label, two static regimes the ATE's; dynamic regimes read their followers; overlapping dynamic contrasts, incremental tilts and the other compositions are labelled below the floor; a composition with no readable count (Riesz) is labelled; a policy reads only the arms it assigns; sparse LTMLE, SDR and longitudinal IPSI histories are labelled (O-6), a history no row follows included; a continuous treatment and `ContinuousLongitudinalTMLE` are exempt, and the docs say why | `test_arm_leverage_compositions.py` (24 tests): a sparse and a balanced fit for each of the six labelled compositions (learned rule, policies, MSM, effect modification, treatment observation, intermediate value), each failing under review 1's `_leveraged` mutation; hand counts of the two divided compositions; IPSI's label with a lifted floor and its engine-removal mutation; the continuous-time exemption pinned |
| I11 | `median_bands` standardizes each curve by its own critical SE | `test_median_bands_read_each_curves_own_standard_error` |
| I12 | `replicate._plugin_variance` reads the curve's own SE, before the supplement | `test_the_replicate_diagnostic_reads_the_curves_own_standard_error` |
| docs | `docs/technical-reference/inference.md`, the arm leverage section | the compositions module's scope-sentence test |

**Not in step 5a:**

- I13 (stale C-TMLE derivative numbers and empty ledger keys) is deferred to step 6's PR. It moves
  no interval.
- I3, I4, I14 and I16 are left to the regeneration (step 7) or step 5e, as the plan routes them.

### Shared tests edited

Each edit follows a planned change. None lowers a threshold, skips a test or adds an xfail.

| test | change | why |
| --- | --- | --- |
| `tests/unit/test_arm_leverage.py` | the new constants and shapes; the `CLUSTER_ARM_LABEL` test deleted with the constant; reads `multiplier` and `df` from the correction | the API of 5a |
| `tests/studies/sparse_arm_support.py` | `PINS` are the committed record's seven constants again (review 1, M6), with `CLUSTER_ARM_TRANSFER` derived from `CLUSTER_ARM_SHAPE == "transfer"` and `CLUSTER_ARM_LABEL` false; the three new switches (`ARM_LEVERAGE_EXACT` False, shape `"bracket"`, scope `"weighted"`) are pinned beside them in `SWITCHES` | the record's pins must equal `PINS`, so the new keys cannot join it until 5e regenerates the record |
| `tests/studies/sparse_arm_support_laws.py` | the `weighted` law takes `wclust` (one weight a cluster); without it the draws are unchanged | review 1's clustered heavy cell |
| `tests/unit/test_sparse_arm_support.py` | the pins and switches assertions follow; `test_cluster_constant_weights_keep_the_other_laws_draws` added | as above |
| `tests/unit/test_composite_missing_data.py` | the floors-lifted test is renamed `..._with_the_floors_lifted` and keeps the `without_sparse_arm_label` fixture; `test_the_shipped_unguarded_composite_fit_takes_the_sparse_arm_label` reads the shipped fit's `sparse_arm_plugin` and `UNCORRECTED_ARM_REASON` (review 1, S11) | the guard1 fit's in-sample composition count (about 26) is under F_is = 160, so the I10 label masks the status the first test reads |
| `tests/unit/test_support_label.py` | `test_the_binary_arm_twin_reads_supported_with_the_arm_floors_lifted` keeps the fixture; `test_the_shipped_binary_arm_twin_takes_the_sparse_arm_label` reads the shipped label and reason (S11) | an in-sample MSM composition under F_is (I10) |
| `tests/unit/test_arm_leverage.py` | asserts `ARM_LEVERAGE_EXACT is False`; the single-arm test reads the first-order factor and the arm's own `factor()`; the clustered emulation test runs under both settings | M6 |
| `tests/unit/test_longitudinal_msm.py` | the class fixture `known` sets `_arm_leverage.ARM_SUPPORT_FLOOR = 0` inside a `MonkeyPatch` context | the 120-row panel's histories fall under the floor, which O-6 labels |
| `tests/unit/test_rule_and_intervention_declarations.py` | `TestASampleThresholdRuleMisstatesTheVariance` reads the plug-in SE against its pins (0.0216636, `RATIO_PIN`) and checks that the corrected SE ratio stays under `THRESHOLD_UNDERSTATEMENT_BOUND` | a deterministic regime now takes the arm factor (I10); the pins and the bound are unchanged |

After implementation review 2 (library `0492aac8489`), the known-rule reductions follow I10:

| test | change | why |
| --- | --- | --- |
| `tests/unit/test_learned_rule_contrast.py` | W-c2 compares variances with the regime fit's arm multiplier divided out; the known-regime bound limits read a regime fit without the correction (`_reduction(..., leveraged=False)`) | a deterministic regime fit is corrected and a learned-rule fit only labelled (I10); these had failed since `92e38123d` |
| `tests/unit/test_learned_rule_in_sample.py` | W-a1 the same; the T43 label check fits 1,200 rows | at 400 rows the in-sample count reads about 75, under F_is = 160 |
| `tests/unit/test_learned_rule_arms.py` | W-d4 the same; the `in_sample_parametric` T43 label check fits 1,200 rows | as above |
| `tests/unit/test_learned_rule_compositions.py` | the fold-targeted common rule compares SEs with the multiplier's root divided out | as above |

### Expected at regeneration

- None. `test_the_committed_record_passes_every_gate_at_the_library_pins` failed while the derived
  factor was the default; with the first-order default and the record's pins back (review 1, M6)
  it passes. It moves again at 5e, when the switch and the pins flip with the regenerated record.

### Checks run (targeted only)

After implementation review 2 (library `0492aac8489`):

- NM1: `test_one_arm_in_two_strata_stays_two_arms` (a sparse and a dense stratum; the contrast
  keeps `arm:1@s=1` and `arm:1@s=0` at gradients 1 and -1, multiplier 1.25 against the dense
  1.01). Reverting the key to `f"{kind}:{arm:g}"` fails it.
- m-new-1: `test_a_draw_without_a_count_labels_the_report` in both orders. Reverting the guard to
  `min(counts)` fails the finite-first order.
- 801 passed over the arm-leverage, contrast, regime, strata and learned-rule modules.
- 5,475 tests over the 151 learned-rule, regime, policy, incremental, IPSI, modifier,
  intermediate, stochastic, MTP, shift and MSM modules: the six learned-rule failures above
  are fixed. The other 25 (`test_incremental_binary_surface`, `test_ipsi_binary_surface`) failed
  only because that run's working directory was `tests/unit`; from the repository root both
  modules pass (55 passed).
- ruff and mypy on the changed files: clean. `nox -s docs` was not run; the one docstring
  change is `ArmLeverage.key`'s.

After implementation review 1 (library `04197336151`): 989 passed over the changed modules and
their neighbours, then 8,048 passed and 1 failed over a second set; the failure is
`test_every_finding_carries_a_judgment`, with the same four paragraphs the F18 base fails.
`sphinx-build -W` is clean. The rest of this section is the first round's record.

- The 35 neighbouring modules of the changed code: 2,428 passed, 2 failed. One is the
  expected-at-regeneration test above. The other is
  `test_documentation_prose::test_every_finding_carries_a_judgment`: its four findings are in
  unchanged text that this change did not touch (`inference.md` lines 452, 465 and 481 in the
  calibrated-propensity section, and `point-treatment-tmle.md:1053`), so they predate it on the F18
  base.
- About 40 longitudinal modules, then a rerun of every one that had failed: 466 passed.
- `test_test_tiers.py` and `test_parallel_budget.py`: 12 passed.
- mypy on the nine changed source files: clean.
- `nox -s docs` was not run: the session's disk was nearly full. Run it before the library PR.

## Step 5b: harness

`d2_select.py` implements blocks S′, W, C and H (plan 5.3), with:

- the record of plan 5.1;
- every candidate read on every fit, with the shipped candidate checked against the result's own
  interval;
- the `select` and `forecast` modes;
- the block caps and the stop rule.

`python d2_select.py cells` lists 165 cells:

| block | cells |
| --- | --- |
| S′ | 37 |
| W | 10 |
| C | 114 |
| H | 4 |

**The candidates.** One hooked fit reads every candidate. The hook wraps `tmle.with_arm_leverage`
and re-runs it under each candidate's constants:

- the base set: 12 candidates at b = 0 ({none, K0 1.21, K0 2.42, T 2.42, K1 1.21, K1 2.42} × scope
  {weighted, every});
- the sweep: 36 more at b ∈ {−1, −0.5, 1} on the k20 fit of blocks S′, W and H (O-5's reported
  levels).

A record stores each distinct reading once, with a per-candidate index.

### Parity checks

- **Known g** (`parity-known 20`): equal10 at J = 10, 20 draws, every variant (raw, k1, k5, k10,
  k20). `drtmle_known`, `tmle_in_sample_known` and `tmle_stacked_known` gave 300 records each.
  There were 0 differences in psi, SE, df, interval, support label, floor reason or status.
- **S′ against S** (`parity-s 3`): 3 dev draws of each of the 37 cells, under
  `ARM_LEVERAGE_EXACT = False`, against the D-F18-2 records on `claude/x151-f18-d1-out-0` and `-1`.
  - The check covered 2,454 records.
  - Every field matched exactly on 35 cells.
  - On A3 and A3_0.12 (three-arm contrasts), the Satterthwaite df, and through it lo, hi and the
    SE, differs in the last bits: relative about 2e-16, absolute at most 5.7e-13 on the interval.
    That is floating-point summation order in the refactored count code, not a change of method.
  - With `ARM_LEVERAGE_EXACT` on, psi equals S's on every record.

### Timing smoke

The smoke ran on this 4-core machine with one thread per worker, in two passes:

- `d2_select.py smoke`: 2 dev draws of each of the 165 cells, about 12 core-minutes.
- A second pass over block C alone: 6 draws a cell, about 25 core-minutes, run after fixing the
  harness errors below.

Each projection multiplies the mean seconds a draw by the cell's declared draws (600 dev and 600
held). Held draws of the C-c strata cells skip `drtmle_known` (5.3), so their held cost leaves
that family's time out.

| block | projected core-h | cap | plan 5.8 |
| --- | --- | --- | --- |
| S′ | 12.2 | 26 | about 22 |
| W | 2.8 | 11 | about 9 |
| C | **73.8** | **70** | about 62 |
| H | 1.0 | 8 | about 5 |
| step 5b to 5c blocks | 89.8 | 130 (with the pilots, up to 13, and the smoke, about 2: about 105) | about 113 |

Block C by part: C-a 10.4, C-b 8.9, C-c 50.5, C-d 0.8, C-e 3.1, C-f 0.2. C-c runs over the plan's
42.8 because `drtmle_known` on the strata laws costs more than its probe figure.

**Block C projects over its cap at full size.**

- Descoping step 1 (the share and crd laws) saves 13.3 core-h and brings C to 60.5; the other steps
  would save 0 (step 2), 7.4 (step 3) and 11.9 (step 4).
- Plan 5.3 would apply step 1 without a new decision. But card O-1 chose full size because the
  dropped laws hold the sparse-share keys the floor table is derived on.
- So the run brief was first withheld, and the cost went back to the row thread for a decision:
  run descoped by step 1, or raise C's cap.
- `runner-brief.md` is now a **DRAFT** that assumes the card raises C's cap to 76 core-h at full
  size. It is pending that card and the implementation review. At finalization, `CAPS["C"]`
  is 76 (set in 85688a3), and `RUN` and `D2_REV` are filled in. Implementation review 2 passed (ready to run); D2_REV re-pinned to 36a770df for its P1 (block C keeps max_w and shift).

Checks:

- Candidate parity: 110,196 records, 0 mismatches. The shipped candidate's re-run equals the
  result's own interval on every record.
- psi gap across the variants: 0 on every draw.
- Errors: none per draw. One family error remains: `C:C-c:unequal_share:plain:j6` rep 10000, a
  singular GLM in three estimated families on that draw. It is a property of the draw and is recorded
  as such.
- Witness J = 6: 24 of 24 fits shown and unlabelled. That is over half, so J = 6 keeps 600 draws a
  block.
- Heavy-weight cells: at the smoke's sig = 2.0, the smallest arm c_S per record had quantiles (min,
  median, max) of 3.2/7.8/9.3 on `W_heavy` and 4.1/6.7/10.2 on `W_heavy_cl`. sig is now 0.9
  (`HEAVY_SIG`, chosen by `heavy-probe`; see "W_heavy" below).
- The first smoke pass found three harness errors, all fixed before the C pass:
  - A withheld estimate (fewer than 3 effective clusters, or an arm with too few rows) raised on
    `std_error`. It now reads as not shown.
  - The arm-means study's reference check rejected C-e's J = 40 and 44 fits, where F1 sets no
    reference by design. The harness now skips that check at J ≥ 40 and records `ref_df`.
  - The block C width reading still expected the full record format. It now reads the compact
    records (see the departures below).

The select path was run end to end on the smoke rows. With a few draws a cell it falls back
("no eligible candidate"), as it must at that n. The run found and fixed two more bugs:

- Known-g families, which fit once, dropped out of the k re-read at k ≠ 20. They now read their
  k20 record at every k.
- An owned red that no reading reached counted as cleared. It now needs a reading.

The mar law's truths gained the rr and or contrasts that I8 reads, derived from the arm means.

### After implementation review 2 (select only)

These change `cap_stops`, `sas_run_hours`, `evaluate` and `select` only. Compared with
`36a770df` by function, `run`, `_unit`, `compact`, `unit_path`, `units`, `shard`, `spent`,
`one_draw`, `read` and `main` are byte-identical, so `RUN` and `D2_REV` stand.

- **R1.** `cap_stops` drops an entry whose unit has its `.jsonl.gz` checkpoint, and keeps any
  entry it cannot parse. Checked on the smoke root with a stop file naming one finished unit,
  one partial unit and one missing unit: the finished one is dropped.
- **R2.** 5.6 (d) is the ratio of the sized cost to the declared cost on the study's `COST`
  basis, at most 2 (`SAS_RUN_RATIO`), stated in plan 5.6 (d). On the smoke it reads 15.3
  against 8.5 core-h, 1.79.
- **R3.** `b_reported` reads k20 whatever k is.
- The smoke `select` runs end to end ("return to review: 710 unread validity readings", as on
  smoke data), and `selftest` passes.

## Step 5e: library constants (2026-12-21)

Eric chose "Corrected rule on the same draws" at 16:06Z. Rule v3 (`results-v3.md`) chose no
clustered term, the weighted scope and b = 0, with F 20, F_att 24 (D-5) and F_is 160 (D-6) and
k_min 20. Library `claude/x151-f5-v0212` at `96d25cc5a922a92cb3005d010d42cfc53523874d` ships them.

- **`_inference_status.py`:** `ARM_LEVERAGE_EXACT = True`; `CLUSTER_ARM_ALLOWANCE = 0.0`. Unchanged
  values: `CLUSTER_ARM_SHAPE` `"bracket"` (inert at κ 0, kept so the shapes replay),
  `ARM_DF_CAP_SCOPE` `"weighted"`, `ARM_LEVERAGE_ALLOWANCE` 0.0, the floors 20, 24 and 160. Each
  constant's comment states where it came from. D-5 and D-6 are named as declared post-hoc calls,
  and the disclosure is `diagnosis-5c.md`.
- **Docs:** `docs/technical-reference/inference.md` ("Arm leverage correction") states that the
  derived factor ships, that κ = 0, why, and the disclosure. `docs/user-guide/inference.md` says
  the few-cluster widening still reads wide at six or fewer clusters (O-2). Roadmap F44 records
  the 0.2.12 selection. Three paragraphs on the calibrated variance propensity, flagged by
  `tests.prose`, were split; one in `point-treatment-tmle.md` is accepted in the ledger.
  `sphinx-build -W` is clean.

### Shared tests edited (5e)

| test | change | why |
| --- | --- | --- |
| `tests/unit/test_arm_leverage.py::test_the_constants_are_the_d5_selection` | pins κ 0.0 and `ARM_LEVERAGE_EXACT is True` | the shipped constants |
| `tests/unit/test_arm_leverage.py::test_the_cluster_arm_term_reads_its_shape_and_the_within_cluster_treatment` | the default-reads-the-constant check monkeypatches κ to 4.0 (bracket) and checks the transfer too | at κ 0 the check was vacuous; a nonzero witness |
| `tests/unit/test_arm_leverage.py::test_a_fit_corrects_each_arm_estimate_at_its_weights_count` | the reported multiplier is the derived factor written out from w and h, the first-order factor its mutation, and `cap_count` is c_S | the derived factor ships; a weighted fit is inside the cap scope |
| `tests/unit/test_arm_leverage_derived.py::test_one_t_penalty_inside_the_cap_scope` | sets κ to the D6 value explicitly | the test compares the shapes at a nonzero κ |
| `tests/unit/test_arm_leverage_derived.py::_half_width` (the 40-cluster continuity test) | sets κ to the D6 value explicitly | same |
| `tests/unit/test_sparse_arm_support.py::test_pins_are_the_library_constants` | κ pin 0.0; `ARM_LEVERAGE_EXACT` True | the study follows the library |
| `tests/studies/sparse_arm_support.py` | `PINS["CLUSTER_ARM_ALLOWANCE"]` 0.0; `SWITCHES["ARM_LEVERAGE_EXACT"]` True; docstring | same |
| `tests/unit/test_few_cluster_arm_means_design.py:684`, `tests/unit/test_few_cluster_floor_stacked_design.py:289` | strict xfail reasons re-declared (plan I4) | below |

**The two live witnesses (plan I4).** Re-run at 5e on both modules (same witness draw): the
declared-auto-bounds side reads **2.32 SD** (under the 3 SD bound; 2.71 under the old constants),
but the exact-bounds side reads **1.48 SD**, not above 10 (1.98 under the old constants). With the
calibrated variance propensity off (`TMLE._calibrates_variance = False`) the exact side reads 905
SD and the declared side 3.11. So the draw no longer witnesses the bounds under the shipped
calibration, and the old reasons ("3.63 SD") were already stale at `RUN`. The xfails stay strict
and are re-declared with these values; the witness is re-chosen with the step 7 regeneration.

**Expected failure until step 7.**
`tests/unit/test_sparse_arm_support.py::test_the_committed_record_passes_every_gate_at_the_library_pins`
fails: the committed record ran at κ 2.4207 and the first-order factor, and the pins now read 0.0
(`{'CLUSTER_ARM_ALLOWANCE': 2.4207294103470627} != {'CLUSTER_ARM_ALLOWANCE': 0.0}`). Step 7
regenerates the record at the new pins; no threshold or pin was relaxed to pass it.

**The A0 mutation (diagnosis review 1, B-1).** `MUTATIONS["A0"]` replays κ = 0.0, now the shipped
value, so it cannot fire. 5e leaves it in place; the step 6 declaration replaces it
(`diagnosis-5c.md` section 8).

### Checks run (5e, targeted only)

- `test_arm_leverage`, `test_arm_leverage_derived`, `test_arm_leverage_compositions`,
  `test_sparse_arm_support`, `test_support_label`, `test_composite_missing_data`,
  `test_few_cluster_arm_means_design`, `test_few_cluster_floor_stacked_design`, `test_contrasts`,
  `test_learned_rule_contrast`, `test_inference_status_registry`, `test_inference_status_reach`:
  903 passed, 2 xfailed (the witnesses), 1 failed (the record-pins test above).
- Neighbours: `test_cluster_interval_floors`, `test_cluster_status`, `test_few_cluster_reference`,
  `test_interval_reference`, `test_replicate_weights`, `test_weighted_estimand`,
  `test_rule_and_intervention_declarations`, `test_longitudinal_msm`, `test_estimand_floors`,
  `test_support_rows`, `test_learned_rule_arms`, `test_learned_rule_compositions`,
  `test_case_control`, `test_rule_widened_interval`, `test_summary_contract`,
  `test_known_score_att`, `test_cluster_limits`: 5,536 passed.
- `test_documentation_prose`: 25 passed. Ruff check and format clean on the changed files;
  `sphinx-build -W --keep-going` clean.

## Step 6: the revision F18 declaration (draft, 2026-12-21)

The library commits `c6cacf52` to `51c2c10e` on `claude/x151-f5-v0212` amend the
`sparse-arm-support` study to revision F18 and change nothing under `src/`. The shared-test edits
(pre-approved) are listed in `../../F18/step6/declaration.md` section 9: six tests updated, one
replaced (`wrong_arm`'s coverage reading by its labelled-share drop) and seven added. The record
test stays red until step 7, as at 5e. The A0, raw and wrong_arm replacements and their re-reads
are in that declaration's section 4.

## Departures from the plan

- **The heavy C2 witness.** The plan's heavy design (A ≈ 0.36) falls under the count floor
  (1 − 2A + B < 1/2). The witness therefore uses A ≈ 0.347, where a first-order 1 + 2A − B misses
  by about 0.44, not 0.6. The b = −1 identity is still checked to 1e-10 on it.
- **I7** is read on its P-ok2 primary law (`H:la_L1_1000`).
- **One fit for C-a and C-b.** Where the property-study ladder applies, C-a and C-b fit each
  family once with the plain estimand set (arm means and ATE), not with separate arm-means fits.
  The arm-means studies' ey0, ey1 and ATE come from the same targeting. Their equality with a
  separate am fit has not been checked draw by draw.
- **No b sweep on block C.** Block C reads b = 0 only; the sweep runs on S′, W and H. Block C
  reads shape, κ and scope, and O-5 fixed b at 0.
- **Compact block C records.** Each block C record stores, per candidate, the distinct
  `[SE, covered, labelled, concentrated]` row read against the truth at fit time. The SE is the
  half-width over the t quantile. The k20 record keeps the interval and counts in full. On the smoke
  that is about 7.5 KB of gzip a draw.
- **Storage.** On the smoke's records, the run writes about 1.2 GB of gzip over both shards: S 146,
  W 25, H 8 and C 1,024 MB. That is about 600 MB a shard, in about 3,960 files of at most 0.35 MB.
  Uncompressed it would be 6.9 GB, so `_unit` now gzips each unit as soon as its 25 draws are in
  (through a `.tmp` name, so a kill never leaves a torn `.gz` that reads as complete).
  Review 1's disposition: the lossless slimming only. The k20 compact record drops `lo`, `hi`,
  `label`, `ref_df` and the per-variant `c`, which nothing reads; the SE is not rounded further.
  `select` reads `psi`, `sup`, `cp`, `i` and `u` there, and the smoke's checks `lab` and `sup`.
- **Block C's width reading.** It reads the few-cluster clause 2 as the studies do: mean shown SE
  over the SD of the shown points (`few_cluster_moments.se_ratio`), with a 2,000-resample
  bootstrap SD per cell. Since review 1 (M1, B1) each reading that holds an F5 ledger key
  (`red_cells.CLAIMS["X151-F5"]`, matched on family, estimand, law and J) gets clause 2's plug-in
  forecast at its owning study's registered R. A J-band counts as one cleared I1 red only when
  every keyed reading in it forecasts at least 0.90; I3 counts once from the point-estimands keys,
  I5 from C-f's fold-evaluated cluster-covariate fit on the calibration clauses. The IID controls'
  clause 1 needs the IID SE, which block C does not fit: it is not forecast, and step 7 reads it.
  The C-e SE/SD floor at J ∈ {40, 44} is read on the same ratio.
- **W_heavy and W_heavy_cl: sig = 0.9, and the plan's design premise does not hold.** Plan 5.3
  asks for c_S 8-15 "at c_lab in the hundreds", so that the df cap binds on supported fits.
  - In the library the label count is `arm_variance_share(w/g)` = (Σh²)²/Σh⁴ with h = w/g, and
    c_S = 1/Σq² with q ∝ w²/g² = h². **On row-level weights the two are the same number.** No sig
    gives c_S in 8-15 with c_lab above F = 20.
  - `heavy-probe 0.8,0.9,1.0,1.1 24` (24 draws a cell and sig, 2.4 core-min; output in
    `HEAVY_PROBE` in the harness) picks sig = 0.9. It puts the median c_S of the smaller arm (the
    ATE's count, the control arm) at 12.4 unclustered and 11.7 clustered. The treated arm reads
    37 and 28.
  - At that sig, 67% (unclustered) and 79% (clustered) of the smaller arm's fits carry the
    `sparse_arm_plugin` label. The unlabelled ones have c_lab ≥ 20 and so c_S ≥ 20, where the cap
    is not tight. The clustered cell's c_S counts clusters while c_lab counts rows, so there the
    cap can bind (c_S 28 against c_lab 42 on the treated arm).
  - So the unclustered cell's 5.5 coverage and SE/SD bars read few supported fits and cannot test
    the df cap. **W_heavy therefore reads the labelled regime** (review 1): c_lab = c_S by
    construction, so it measures the label's coverage, not a multiplier.
  - **W_heavy_cl now has cluster-constant weights** (review 1): the law option `wclust` in
    `sparse_arm_support_laws` draws one weight a cluster. On J = 40 clusters of M = 100 (k = 12
    high clusters, C4's 30%; n = 4,000), `heavy-probe <sigs> 24 4 W_heavy_cl` (`HEAVY_PROBE_CL`)
    picks sig = 0.4: the smaller arm reads c_S median 11.7 (q10 7.0, q90 15.0) at c_lab 123, the
    treated arm c_S 21 at c_lab 418, and no fit is labelled. That is the plan's regime, c_S 8-15
    with c_lab in the hundreds. On J = 100 of M = 20 an arm has 4-18 rows a cluster and c_lab read
    only 10-30 at every sig; on J = 20 of M = 100, c_S read 4.5-11 at sig 0.3.
- **Review 1 disagreements.**
  - M6 suggested keeping the three new switch keys inside `PINS`. The committed record's pins hold
    the old seven keys and the test reads `pins["library"] == PINS`, so the switches sit beside them
    in `SWITCHES`, checked by `check_pins`.
  - S2, the learned rule: its regime indicator is already the out-of-fold rule, so its followers
    are the evaluation-fold followers the plan names; no change.
  - S2, policies: a single-arm shift policy on a binary treatment is refused (the treatment is read
    as continuous), so the witness that a policy reads only the arms it assigns is a unit test on
    `_regime_rows` plus a fitted `RiskRatioTilt`, not a fitted single-arm policy.
  - B1's upper-clause formula: the review wrote Φ((bound − r)/(sd·√(n/R)) − 2.576); the harness
    uses `sparse_arm_support.p_ratio`'s predictive form mirrored, Φ((bound − r − Z·sf)/√(sd² + sf²))
    with sf = sd·√(n/R), the "same formula as the gated readings" plan 5.5 names. It is slightly
    more conservative; the review's two synthetic cases fail under both.
  - I8 and I9 read both sides of the calibration verdict (SE ratio in [0.93, 1.07], coverage in
    (0.92, 0.98)), where plan 5.5's table names only their upper ratio end: their owning verdict is
    the two-sided calibration verdict, and 5.5 asks for every clause it gates.
