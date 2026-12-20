# X151-F5 0.2.12: implementation notes for steps 5a and 5b

2026-12-20. These notes go with `plan.md` (rev 4.1, section 9 decided). They record what the library branch
holds for step 5a, what the harness `d2_select.py` does for step 5b, every shared test that
changed, and each departure from the plan.

- Library: cleverly-tmle `claude/x151-f5-v0212` at `1fb0aea158a0c956f1f8e088592c877b8db78366`, built
  on `claude/x151-f18-calibrated-g` at `8e45c131`. No library PR is open.
- Harness: `d2_select.py`, beside this file. It imports `../../F18/d1/d1_select.py`.

## Step 5a: library

The constants that ship are today's: b = 0 (`ARM_LEVERAGE_ALLOWANCE`), κ = 2.42 with the bracket
shape (K0, `CLUSTER_ARM_SHAPE = "bracket"`), df-cap scope `"weighted"`, `ARM_LEVERAGE_EXACT = True`,
F = 20 and F_is = 160. Step 5c selects the shape, κ, scope and floors; step 6 writes them.

| item | what landed | witness |
| --- | --- | --- |
| C2, the per-arm factor | `influence.arm_leverage` and `ArmLeverage`: the traces A and B, c_S, and m = (1 + (1 + b)B)/(1 − 2A + B); `ARM_LEVERAGE_EXACT` switches back to the first-order form | `test_arm_leverage_derived.py`: `test_the_pieces_are_the_traces_a_and_b_and_the_kish_count_of_w_h`, `test_the_jackknife_level_matches_hc3_and_the_refit_jackknife_in_expectation`, `test_the_unbiased_level_is_exact_at_any_weights`, `test_the_librarys_weighted_fluctuation_refits_give_the_jackknife_ratio`, `test_the_first_order_switch_reproduces_todays_record` |
| count floor | where 1 − 2A + B < 1/2 the arm is held at 3 + b plus the clustered term, df = 1, labelled `sparse_arm_plugin` | `test_the_count_floor_labels_a_concentrated_arm_and_holds_its_factor` |
| df cap | `ARM_DF_CAP_SCOPE` ("weighted" or "every"): t(min(c_lab, c_S) − 1), with the clustered term K1 inside the scope | `test_the_df_cap_reads_the_satterthwaite_count_in_its_scope`, `test_one_t_penalty_inside_the_cap_scope`, `test_constant_weights_read_as_unweighted` |
| C3, contrasts | m = 1 + Σ s_a(m_a − 1) over residual shares; ATT leaves the P(A = 1) term out; log-RR reads γ = 1/μ | `test_a_contrast_combines_its_arms_by_their_residual_shares`, `test_the_att_residual_part_leaves_out_the_q_and_share_terms`, `test_the_log_risk_ratio_reads_gamma_one_over_mu` |
| post-fit contrasts | `influence.shared_leverage`: a contrast built after the fit (`ey1 - ey0`, `rr`, `or`) reads its inputs' arms at the delta-method gradient, so it takes the fitted ATE's factor | `test_a_contrast_built_after_the_fit_reads_the_fitted_arms` |
| clustered shapes K0, T, K1 | `CLUSTER_ARM_SHAPE` ("bracket", "transfer", "reference") in `_arm_leverage.cluster_arm_allowance` | `test_the_reference_shape_prices_only_the_t_term_the_reference_lacks`, `test_the_reference_shape_is_continuous_at_forty_clusters` |
| I10, compositions | static regimes take the arm factor and label, two static regimes the ATE's; dynamic regimes read their followers; overlapping dynamic contrasts, incremental tilts and the other compositions are labelled below the floor; sparse LTMLE histories are labelled (O-6); a continuous treatment is out of scope, and the docs say so | `test_arm_leverage_compositions.py` (7 tests) |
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
| `tests/studies/sparse_arm_support.py` | the library pins follow the new constants | 5a's pins |
| `tests/unit/test_sparse_arm_support.py` | the pins assertions follow | 5a's pins |
| `tests/unit/test_composite_missing_data.py` | `test_estimated_weights_on_a_guarded_composite_fit_withhold_the_interval` uses the `without_sparse_arm_label` fixture | the guard1 fit's in-sample composition count (about 26) is under F_is = 160, so the I10 label masked the status the test reads |
| `tests/unit/test_support_label.py` | `test_the_binary_arm_twin_still_reads_supported` uses the same fixture | an in-sample MSM composition under F_is (I10) |
| `tests/unit/test_longitudinal_msm.py` | the class fixture `known` sets `_arm_leverage.ARM_SUPPORT_FLOOR = 0` inside a `MonkeyPatch` context | the 120-row panel's histories fall under the floor, which O-6 labels |
| `tests/unit/test_rule_and_intervention_declarations.py` | `TestASampleThresholdRuleMisstatesTheVariance` reads the plug-in SE against its pins (0.0216636, `RATIO_PIN`) and checks that the corrected SE ratio stays under `THRESHOLD_UNDERSTATEMENT_BOUND` | a deterministic regime now takes the arm factor (I10); the pins and the bound are unchanged |

### Expected at regeneration

- `test_sparse_arm_support.py::test_the_committed_record_passes_every_gate_at_the_library_pins`
  fails until the sparse-arm study is regenerated under the selected constants (plan sections 7
  and 8). Its record was written under the old pins.

### Checks run (targeted only)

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
  becomes 76 (this commit still holds 70), and `RUN` and `D2_REV` are filled in.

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
  `runner-brief.md`, "Storage", proposes a slimmer block C record (0.75 or 0.62 of the size) that
  keeps every field `d2_select` reads, should the row thread want it.
- **Block C's width reading.** It reads the few-cluster clause 2 as the studies do: mean shown SE
  over the SD of the shown points (`few_cluster_moments.se_ratio`). It takes a 2,000-resample
  bootstrap 99% upper end per cell. A J-band counts as one cleared I1 red only when every family
  and estimand in it reads ≤ 1.20 there. The C-e SE/SD floor at J ∈ {40, 44} is read on the same
  ratio.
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
    the df cap. Weights constant within clusters would give c_lab about M = 20 times c_S on the
    clustered law (c_S 10, c_lab about 200), which is the plan's intended regime. That needs a law
    option in `sparse_arm_support_laws`, a library-repository change, so it is left to the review.

