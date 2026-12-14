# X151-F5 D4 declaration: the fresh selection and validation run

The fresh run of [the fix plan](../plan.md), rev 5.2, section 6b.5 (with 6b.6 for the
SuperLearner cells). Owner: X151. Status: declared and smoked, not run. Library: cleverly-tmle
`a8e33bfe` (full hash `a8e33bfe54560aaab0459c1cd89ac5bfeda4e109`), with no library change: the
correction of 6b.7 is formed by the study (reading R1). Plans run commits, recorded in
[runner-brief.md](runner-brief.md):

- `RUN`: the commit that holds `d4/` (driver, cells, laws, truths, rule, tests). It is committed
  before the routing step and before the first D4 replicate. Routing, phase A and phase SL run at
  it.
- `RUN_B`: the later commit whose only change under `d4/` is `calibration.json`, written by
  `d4_select.py calibration` after the selection. Phase B runs at it.

Runner brief: [runner-brief.md](runner-brief.md). Smoke record: [smoke.md](smoke.md).

The rule is the plan's: 6b.5, rules 1'-6', the selection, F_is and the twin test, and 6b.6's
calibration, as `d4_select.py` applies them. This file mirrors the plan and records what the plan
leaves to the implementation ("Readings"). Where the plan text and this file differ, the plan's
text wins and the difference is a defect of this file. Two points were amended before launch, after
the pre-run design review ("Pre-launch amendments" below): rule 3' (a) reads the law average, and
the emulated MOVER difference carries the df cap.

## Question

Which (b, F) in {0, 1, 2, 3, 4} × {10, 15, 20, 25}, taken b first and then F, is the first to
pass rules 1', 2' and 3' (a) and (b) on the three cross-fitted groups of fresh `C=1` library
fits, with the correction 1 + (2 + b)/c_fac and the df cap c_lab - 1? At that (b, F): which
in-sample floor F_is, which cells and bands are filed under rule 4', does the twin test trigger,
and does the default SuperLearner calibration cell raise b? If no candidate passes, the first that
does not fail is unresolved, the selection is b = 4, or a rule 6' condition holds, nothing ships
and the plan returns to review. No cell is rerun and no rule is reread to change that outcome.

## What is fixed before the run

- **Seed stream** `x151-f5-d4`. Replicate `rep` of cell `c` uses `SeedSequence(crc32("x151-f5-d4"),
  spawn_key=(crc32(c), rep))` (`d3.rep_seeds` with this prefix). Its two `spawn(2)` children seed
  the data draw and the learners' `random_state`. No D3 replicate is reused: the entropy differs
  from D3's `crc32("x151-f5-d3")`. The smoke used `x151-f5-d4-smoke` and the selection's bootstrap
  resamples use `x151-f5-d4-select`. The run guard refuses a smoke on the run's stream and the
  run's seed name off a smoke.
- **Laws** (`d4laws.py`, which reuses `d3laws.draw` and `d3laws.law_truths`): D3's, n = 2000.
  D4 adds no law family.
- **Learners**: `LogisticRegression(C=1)` for g and Q (D2's) in phase A, with D3's fit settings
  (`d3.fit`). The SuperLearner cells use the library's default `TMLE()`. The library's default
  bounds apply throughout.
- **Cells** (`d4cells.py`; `python d4cells.py` prints them and writes `cells.json`):

| phase | block | cells | R a cell | unit | fit |
| --- | --- | --- | --- | --- | --- |
| A | the D3 laws | all 43 D3 phase A `C=1` cells, D3 names, estimands and settings (158 cell-estimands) | 2000 | 250 | cross-fitted, except W, W0.16, A3, A3_0.12 in sample |
| A | weighted and in-sample (8) | W_cf (W law cross-fitted, report-only); W_w1 (W's propensity law, w = 1, in sample); W0.02, W0.03, W0.08, W0.1 (in sample); IS_L0.02_noid, IS_L0.05_noid (in-sample twins of the ladder) | 2000 | 250 | as named |
| A | in-sample top rung (2) | IS_S0.03_3; IS_iid_equal100_noid | 2000 | 250 | in sample |
| A | ATT controls (6) | ATT30_0.9_noid (k 30, hi 0.9, lo 0.02); ATT6_0.9_noid (k 6); ATT15_0.7_noid, ATT15_0.85_noid; SATT0.015_3, SATT0.02_4 (smooth mirrors) | 2000 | 250 | cross-fitted |
| A | unclustered control (1) | iid_equal100_noid | 2000 | 250 | cross-fitted |
| SL | residual cell | SL_S0.01_4, default `TMLE()`, report-only (ATE, EY1, EY0, ATT) | 600 | 10 | default |
| SL | pre-pilot extension | SLpre_L0.015_noid, SLpre_L0.02_noid (ATE, EY1) | 10 | 10 | default |
| B | calibration cell | SLcal_noid: k 30, hi 0.9, no id, at the lo in `calibration.json` (ATE, EY1) | 600 | 10 | default |

  Phase A has 60 cells (43 + 17), 220 cell-estimands, 480 units and 120,000 fits. The new no-id
  and in-sample cells read the ATE, EY1, EY0 and ATT; the weighted cells read EY0, EY1 and the ATE.
  Phase SL has 62 units and 620 fits; phase B 60 units and 600 fits.
- **Truths** (`truths.json`, `python d4.py truths`): D3's quadrature truths per law. The weights
  are independent of (W, Y^a), so the weighted truths equal the unweighted ones, and the mix truths
  do not depend on lo, so the calibration cell's truths are fixed now.
- **Checkpoints, keyed on commit**: each unit (replicates [a, b) of a cell) is written atomically
  to `DIR/<plans commit[:10]>_<cleverly commit[:10]>/<cell>/<a>-<b>.csv.gz`. A restart at the same
  commits skips every unit whose file exists. Phase B's key is on `RUN_B`.
- **Run guard** (`d4.py run` without `--smoke`): refuses unless the plans files the run reads (this
  folder, `d3/`, D2's `d2.py`, `cells.py`, `family.py`, `truths.json`, S1's `_law.py`) are a clean
  checkout with no untracked files, cleverly-tmle is at `a8e33bfe` with `src` clean, and no
  `--reps`, `--cells`, `--unit` or seed name is passed. Phase A refuses until `routing.json`
  exists under the key; phase B refuses until `calibration.json` is committed. Every unit row
  records the plans and cleverly commits and the seed name; each shard writes its provenance JSON
  beside the units.
- **Load check** (`d4_select.py` without `--smoke`): it reads the phase's pin from
  [runner-brief.md](runner-brief.md) and refuses if the pin is unset, any declared unit is missing,
  any other unit file exists, a (cell, rep, estimand) row repeats, or any row's provenance differs
  from (pin, `a8e33bfe…`, `x151-f5-d4`).

## Stored per fit

Per replicate and estimand the unit file stores (`d4.py`, `d4laws.py`):

- psi, the truth, the shipped SE, lo and hi, the interval scale, the reference df and the
  effective df, the library's label and grid row, the error text and the CPU time;
- c_lab and c_fac (6b.3), and per arm vs and vs_cl (`vs_a{j}`, `vscl_a{j}`, and `_att` for the ATT
  weight), the Kish count, the bound share, the share of unbounded h² mass the bound removes, the
  σ-weighted count and the derived weighted count `wd` (6b.7 item 3);
- per contrast the share-weighted count and the pooled-H count, and the variance share;
- the estimand-level summaries `c_kish`, `c_sigw`, `c_wd`, `c_bs` (max over arms), `c_um` (max);
- the true-g counts under the fit's bounds (`t_vs_*`, `t_vscl_*`, `t_c_lab`, `t_c_fac`);
- `const_cl`, whether the treatment is constant within every cluster of two or more rows
  (clustered fits; the twin test's discriminator);
- for each b in 0..4, the corrected interval `lo_b{b}`, `hi_b{b}` (reading R1), the df cap `cap`,
  the df it used `df_c` (infinity for z) and its scale; and the literal 6b.7 variant `xlo_b{b}`,
  `xhi_b{b}`, report-only.

F enters only through c_lab, so every F of the grid is read from these columns without a refit.
The library's own label is stored and not read by any rule (the label of 6b.7 has not landed).

## The rules (plan 6b.5, as `d4_select.py` applies them)

**Counts.** On a weight vector h over an arm's rows (h = w/g on the treated rows for EY1, w/(1 - g)
on the control rows for EY0, w g/(1 - g) on the control rows at the ATT bounds for the ATT):
vs = (Σh²)²/Σh⁴, and vs_cl the same with the denominator summed over clusters. c_lab is vs, the
minimum over the arms an estimand involves; c_fac is vs_cl for a clustered fit and c_lab otherwise.
The multiplier on the variance is 1 + (2 + b)/max(c_fac, 1.01); the df cap is max(c_lab - 1, 1).
A fit is supported at F when it is unerrored and c_lab ≥ F. Coverage at b: the truth inside
[lo_b, hi_b]; a missing interval is not covered.

**Routing.** A cross-fitted reading is routed when the first percentile of its t_c_fac (the
declared factor count on the true bounded g) is at least 400. `d4.py routing` computes it from the
draws alone (no fit, no outcome) on the `x151-f5-d4` seeds before phase A and writes
`routing.json`. The clustered controls are always gated; the in-sample and report-only cells are
never routed. `d4_select.py` recomputes p1 of t_c_fac from the units and refuses on any difference.

**Groups.** Cross-fitted contrasts, cross-fitted arm means, cross-fitted ATT (clustered fits pooled
into their group on c_lab), and one in-sample group with every in-sample reading gated.

- **Rule 1'.** Per gated cell-estimand, the bands [F, 2F), [2F, 4F), [4F, ∞) on c_lab, the
  near-floor band [F, 4F/3), and, for a clustered cell-estimand, its supported fits with c_fac < F.
  Each band of at least 200 fits gives P(X ≤ x) under Binomial(n, 0.935) and Φ((r̂ - 0.94)/ŝ), with
  r̂ = mean((hi_b - lo_b)/2 / t₀.₉₇₅(df_c)) / sd(psi) and ŝ the sd of r̂ over 2000 resamples seeded
  per band. Holm at 0.01 over all of them.
- **Rule 2'.** Per group, the gated supported fits pooled in the c_lab bands, merged from the top
  down: a band under 400 merges into the band below; a group with no merged band of 400 is
  unresolved. Holm at 0.01 over the merged bands' P(X ≤ x) under Binomial(n, 0.95); every merged
  band's 99% Clopper-Pearson lower end at least 0.92; the group's near-floor band [F, 4F/3), pooled,
  CP99 lower end at least 0.92 when it holds at least 2000 fits (reported otherwise; not merged, not
  in the Holm family).
- **Rule 3'.** (a) Per estimand, the law average of the share of unerrored fits with c_lab ≥ F is at
  least 0.99: the iid_equal100 law's share over iid_equal100 and iid_equal100_noid pooled (4000
  fits) and ct_equal100's share (2000 fits), averaged with equal weight. The per-cell shares are
  printed. (b) On iid_equal100_noid the multiplier on the half-width
  ((hi_b - lo_b)/(hi - lo)) over all its fits has median at most 1.02 and p90 at most 1.06.
  (c) The clustered controls' width multiplier (median and p90 per estimand), reported.
- **Selection.** On the three cross-fitted groups: the first (b, F), smallest b then smallest F,
  whose outcome is not fail. Pass there is the selection. Unresolved there, or b = 4, is rule 6'.
- **Rule 4'.** At the selection, filed at blocker severity (the cell stays supported): every gated
  cross-fitted cell-estimand whose CP99 lower end of corrected coverage over its supported fits is
  under 0.92; every rule 1' band with point coverage under 0.92 that a Holm step at 0.05 rejects
  over all rule 1' bands (one-sided Binomial against 0.95). The list is printed; the selection does
  not read it.
- **Rule 5.** At the selection, each routed reading's corrected coverage over its supported fits;
  a CP99 lower end under 0.92 is marked as a separate finding. The residual families of 6b.4
  (`RESIDUAL` in `d4_select.py`) are printed per cell-estimand.
- **F_is.** With the selected b, the smallest rung r in {F, 2F, 4F, 8F, 16F} at which the
  in-sample group, restricted to c_lab ≥ r, passes rules 1' and 2'. If none passes: a resolved
  top band labels every in-sample IPW point fit; an unresolved one is rule 6'.
- **Twin test.** At the selection. Stratum: the supported fits with c_fac < F of the 12 `_id`
  cells (L-id, ATT30-id, mix6_id). Twins: the same law's no-id cell, supported fits, matched on
  (law, estimand, fine c_lab bin), edges F + {0, 1, 2, 3, 4, 5, 7, 9, 11, 13, 15, 20, 25, 35, 45},
  then ∞. Statistic d = Σ w_k (x_s/n_s - x_t/n_t)_k with w_k = n_s,k/Σn_s; SE from the pooled rate
  per key, sqrt(Σ w_k² p_k(1 - p_k)(1/n_s,k + 1/n_t,k)); triggers when d + z₀.₉₉ SE < 0. A stratum
  key without a twin is dropped and the matched count printed. On a trigger the fits that are
  clustered, supported, c_fac < F and `const_cl` = 0 are labelled and removed, rules 1' and 2' are
  re-read, rule 4' is re-filed, the share of supported fits lost is printed per clustered cell, and
  a failed re-read is rule 6'.
- **Rule 6'.** No (b, F) passes; the selection has an unresolved group; the selection is at b = 4;
  the in-sample top band is unresolved with no rung passing; the twin test triggers and the re-read
  fails. Phase B can raise b to 4, which is rule 6' too (6b.6).

**Calibration (6b.6).** After a regular selection, `d4_select.py calibration` picks the lo whose
SuperLearner treated-arm vs median (`vs_a1`) is nearest 1.5 F_sel among the six pre-pilot rungs: D3's
lo 0.03, 0.04, 0.05 and 0.07 (medians 39.2, 50.4, 63.7, 93.2, from
`d3/result/units/63c4ee0f3c_a8e33bfe54`) and D4's lo 0.015 and 0.02. It writes `calibration.json`.
`d4_select.py calibrate` reads phase B: on the ATE and EY1, over supported fits at the selected b,
b is raised one step if the CP99 upper end of coverage is under 0.95 or r̂ + 2.576 ŝ is under 0.94,
and the `C=1` rules are re-read at b + 1. A CP99 lower end above 0.95 is reported as over-coverage.

## Controls, and what each can show failing

| control | what it shows failing |
| --- | --- |
| rule 3' (a): iid_equal100 (with iid_equal100_noid), ct_equal100 | F too high for well-supported fits: a law-average share under 0.99 with c_lab ≥ F |
| rule 3' (b): iid_equal100_noid | the correction is not inert on a well-supported unclustered fit (b too large for the width cap) |
| rule 3' (c): the clustered controls | the width cost of reading the factor on vs_cl (reported) |
| twin test, with its witness (test 17 on `twin_fixture.json`) | the clustered stratum with c_fac < F covering below its unclustered twins at matched c_lab: the cluster-level count does not carry the correction there |
| routing check in `d4_select.py` | routing.json computed on other draws or another law than the units |
| W_cf (report-only) against W | the weighted residual under cross-fitting |
| W_w1 against W | the effect of the sampling weights at the same propensity law, in sample |
| IS_L0.02_noid, IS_L0.05_noid against L0.02_noid, L0.05_noid | in-sample overfitting at the same law |
| IS_S0.03_3, IS_iid_equal100_noid | an unresolved in-sample top band [16F, ∞) |
| the ATT controls | an ATT group too thin to resolve, or the ATT count misplacing the floor |
| the literal variant `xlo_b`, `xhi_b` (report-only) | what 6b.7 item 1 as written would do at this library commit (reading R1) |
| SL_S0.01_4 (report-only) | whether the steep-tail shortfall is made by the `C=1` learner |
| SLcal_noid (phase B) | an allowance b too small under the default learner |
| deliberate mutations in `test_d4_select.py` | the twin statistic's sign, weighting and pooled SE; `const_cl`'s singleton and two-row handling and the c_fac discriminator; the rule 2' merge; Holm's order |

## Readings (where the plan leaves a choice)

- **R1. The correction is emulated, not shipped.** 6b.5 says the library change of 6b.7 lands
  first and the runner evaluates each b through `interval_reference(estimate, std_error=se_b)` with
  the estimate's capped `reference_df`. At `a8e33bfe` the change has not landed, and 6b.7's claim
  that `interval_reference` "needs no change" does not hold: setting `reference_df` on an
  unclustered estimate turns a range-logit or MOVER interval into an identity-scale t interval.
  `d4.emulate` therefore forms the corrected interval through `interval_reference` on a copy of the
  estimate, with the variance times the multiplier and the shipped scale kept. Clustered:
  `reference_df` = min(reference_df, cap). Unclustered: `curve_t_reference` on and
  `small_sample_df` = cap, so the interval is a t at max(cap, 5) on the shipped scale (the library
  floors the curve t at 5; for a supported fit cap ≥ F - 1 ≥ 9, so the floor never binds). A MOVER
  difference scales each component's variance by the difference's multiplier, gives each the
  difference's cap, and forms the correlated MOVER limits over the components' own t-referenced
  range-logit limits (`d4._mover_t`, with the library's `implied_correlation` and `mover_ci`). At
  `a8e33bfe` the library's `_mover_interval` reads normal component limits whatever their
  reference, so `interval_reference` alone would store the shipped z interval with df_c = cap on
  every unclustered contrast (pre-launch amendment 2). A changed scale raises, and is recorded as an
  error. The literal reading
  (`reference_df` on every estimate) is stored as `xlo_b`, `xhi_b` and reported only. The library
  change must reproduce `emulate` before the registered study: it must keep the range-logit, MOVER
  and skew-t shapes under the cap rather than bail to an identity t when `reference_df` is set, and
  its MOVER must read each component's t reference.
- **R2. SE ratio df.** df_c is the df the corrected interval used (the cap on clustered fits, the
  curve t df on unclustered ones; ∞ for z). It depends on c_lab only, so one df_c serves every b.
  The asymmetric half-width is (hi_b - lo_b)/2. sd(psi) has ddof 1. A band whose sd(psi) is 0 or
  undefined reads as a rejection (p = 0).
- **R3. Bootstrap seeding.** ŝ uses 2000 resamples of the band's fits seeded by
  `SeedSequence(crc32("x151-f5-d4-select"), spawn_key=crc32 of the band's parts)`; the same
  resamples serve every b.
- **R4. W_w1** is D3's mix law at (30, 0.9, 0.05), the W law's propensity with w = 1, in sample.
- **R5. Duplicate laws.** ATT30_0.9_noid is L0.02_noid's law and ATT6_0.9_noid is mix6_noid's law
  (plan 6b.5 names them as ATT controls). Their names differ, so their seeds and draws do: they add
  fresh replicates of those laws, read as separate cell-estimands.
- **R6. Names.** The new in-sample twins carry an `IS_` prefix so that the twin test's `_noid`
  name matching never reaches them.
- **R7. The pre-pilot extension always runs.** 6b.6 runs it when 1.5 F_sel is under 39. Every F
  of the grid gives 1.5 F ≤ 37.5, so it runs in phase SL, before the selection.
- **R8. The calibration count** is `vs_a1`, the treated-arm vs, as D3's pre-pilot recorded it
  (the ATE and EY1 bind on the treated arm in this law).
- **R9. σ² in the σ-weighted and share-weighted counts** is Q̄_a(1 - Q̄_a) from the initial outcome
  fit.
- **R10. New cells' estimands.** The new no-id and in-sample cells read the ATE, EY1, EY0 and ATT;
  the weighted cells read EY0, EY1 and the ATE.
- **R11. Rule 2' pools every gated supported fit** of the group into its band, not only the fits
  of rule 1' bands of 200 or more (as `probes/r52_oc.py` did). The bands merge top-down; a leftover
  under 400 at the bottom joins the last merged band.
- **R12. One rule 2' Holm family** across the three groups' merged bands, as `r52_oc.py` read it.
- **R13. Holm rejects at p ≤ α/(m - i)** (step i from 0).
- **R14. Selection** takes the first candidate that is not fail; an unresolved one there is rule 6'
  (the plan's "selected (b, F) has an unresolved group").
- **R15. F_is bands** are read relative to the rung r: [r, 2r), [2r, 4r), [4r, ∞), near-floor
  [r, 4r/3). The top band [16F, ∞) is the rung 16F's pooled group.
- **R16. Rule 4' in sample.** The same filing is applied to the in-sample group at F_is.
- **R17. Twins** are the D3 cross-fitted `_noid` cells only (the twin of `<law>_id` is
  `<law>_noid`). The stratum is every estimand of the 12 cells, routed or gated (none is routed on
  the smoke's routing).
- **R18. Rule 3' (a) reads the unerrored fits.**
- **R19. Errors.** An errored replicate is never supported and never covered. A cell above 0.5%
  errored replicates is printed for diagnosis before the selection; the flag stops nothing.
- **R20. Rule 5** reads corrected coverage over supported fits at the selected (b, F) (F_is for the
  in-sample residual cells).
- **R21. Calibrate.** The SE ratio's 99% upper end is r̂ + 2.576 ŝ (normal reference on the
  bootstrap). A raise to b = 4 is rule 6'.
- **R22. No funding gate.** Phase SL runs with phase A; the plan's 59 CPU-hours include it.
- **R23. Storage.** `wd` is stored per arm (it equals vs when w = 1); `vscl` is NaN on unclustered
  fits.

## Pre-launch amendments (design review of d4)

Made at the pre-run design review, before any draw from the `x151-f5-d4` stream
([plan-review-1.md](../plan-review-1.md), "Design review of d4"). Both change the `RUN` pin.

1. **Rule 3' (a) reads the law average.** As first declared, rule 3' (a) read each control
   cell-estimand on its own 2000 fits. On D3, iid_equal100's ATT share with c_lab ≥ F is 0.9945,
   0.9865, 0.971 and 0.960 at F = 10, 15, 20 and 25 (vs_att of
   `d3/result/units/9c733212db_a8e33bfe54/iid_equal100`); ct_equal100's is 1.000, 1.000, 1.000 and
   0.9885. The plan's figures (0.993 at 15, 0.986 at 20, 0.974 at 25) and its operating
   characteristics (`probes/r52_oc.py` line 124) read the controls pooled per estimand, so the
   per-cell rule was not the rule the plan's numbers describe: simulated with the OC's plug-in
   truths, it sends the run to rule 6' in 0.981 of runs (0.994 under D3 - 0.005). The amendment
   reads, per estimand, the iid law's share (iid_equal100 and iid_equal100_noid pooled, the same
   law with and without the cluster id; c_lab does not read the id) and ct_equal100's, averaged
   with equal weight, against 0.99. This is the probe's per-estimand pooling with each law weighted
   once, so adding iid_equal100_noid as a third control does not tilt the reading toward the iid
   law. The bar 0.99, the controls and F's grid are unchanged. With the OC's simulation and the
   amended rule 3' (a) (scratch of the review, the OC's seed), the probability of a rule 6'
   outcome is 0.012 under the plug-in truths (0.017 in the plan's OC), 0.168 under D3 - 0.005 and 0
   under calibration. The test `test_rule3a_law_average` checks the reading, with the per-cell and
   equal-cell-pooling readings as mutations.
2. **The emulated MOVER difference carries the df cap** (reading R1). Before, `d4.emulate` passed
   the t-referenced components to `interval_reference`, whose MOVER reads normal component limits:
   every unclustered contrast stored its z interval with df_c = cap, so rule 1' would have read a
   t ratio against a z interval. `test_emulate_keeps_shape_and_caps_df` checks that the emulated
   interval reproduces the shipped one at a large cap and widens at cap 9, with the library's own
   MOVER as the mutation that does not.

## Smoke (smoke.md)

Routing on 300 draws a cell, phase A on all 60 cells at 300 replicates (18,000 fits, 0 errors),
`d4_select.py select --smoke` end to end, phase SL at 2 replicates a cell, `calibration --smoke
--assume`, and the tests of `test_d4_select.py` (23 after the pre-launch amendments). Timings are
in smoke.md. After the amendments the review reran routing and phase A at 6 replicates a cell on
the smoke stream (0 errored fits) and `select --smoke` end to end.

## Cost

Measured at `a8e33bfe` on 4 cores (smoke.md): `C=1` 0.22 s a replicate cross-fitted (0.14-0.29
by cell) and 0.14 s in sample; the default SuperLearner 158 s a replicate (156-163 by cell)
(`d4cells.COST`).

| phase | units | fits | CPU-hours | plan |
| --- | --- | --- | --- | --- |
| routing | | 120,000 draws (no fit) | under 0.1 | |
| A, `C=1` | 480 | 120,000 | 6.8 | about 8 |
| SL (residual and pre-pilot) | 62 | 620 | 27.2 | about 25.8 |
| B (calibration) | 60 | 600 | 26.3 | about 25 |
| total | | | 60.3 | about 59 |

## After the run

1. The row thread checks that every shard reports finished and that the units are on the branch.
   The commits between `RUN` and `RUN_B` change nothing under `d4/` except `calibration.json` and
   the markdown files: `git diff --stat RUN RUN_B -- rows/X151/fixes/F5/d4 ':!*.md'`.
2. `python d4_select.py select > result/select-output.txt`. The `SELECTED:` and `RULE 6':` lines
   are final.
3. On a regular selection: `python d4_select.py calibration` writes `calibration.json`. Commit it,
   set `RUN_B` in runner-brief.md to that commit, run phase B, then `python d4_select.py calibrate >
   result/calibrate-output.txt`.
4. File the rule 4' and rule 5 findings, write `result/result.md`, and take (b, F, F_is) to 6b.7's
   library constants and the registered study.
