# X151-F5 D5 declaration: the fresh selection and validation run, with the pooled ATT label count

The fresh run of [the fix plan](../plan.md), rev 5.2 with the rev 5.3 addendum, section 6b.5 (with
6b.6 for the SuperLearner cells). Owner: X151. Status: declared and smoked, not run. D4 returned
rule 6' (`SELECTED: none`; [../d4/review-rule6.md](../d4/review-rule6.md)), with 3' (a) failing on
the ATT alone at F = 20. D5 is D4 with the ATT and ATC label count re-derived from theory and a
fresh seed stream. "What changed from D4" lists every difference; everything else is carried over
verbatim from [../d4/declaration.md](../d4/declaration.md). Library: cleverly-tmle
`a8e33bfe` (full hash `a8e33bfe54560aaab0459c1cd89ac5bfeda4e109`), with no library change: the
correction of 6b.7 is formed by the study (reading R1). Plans run commits, recorded in
[runner-brief.md](runner-brief.md):

- `RUN`: the commit that holds `d5/` (driver, cells, laws, truths, rule, tests). It is committed
  before the routing step and before the first D5 replicate. Routing, phase A and phase SL run at
  it.
- `RUN_B`: the later commit whose only change under `d5/` is `calibration.json`, written by
  `d5_select.py calibration` after the selection. Phase B runs at it.

Runner brief: [runner-brief.md](runner-brief.md). Smoke record: [smoke.md](smoke.md).

The rule is the plan's: 6b.5, rules 1'-6', the selection, F_is and the twin test, and 6b.6's
calibration, as `d5_select.py` applies them. This file mirrors the plan and records what the plan
leaves to the implementation ("Readings"). Where the plan text and this file differ, the plan's
text wins and the difference is a defect of this file. D4's two pre-launch amendments (rule 3' (a)
reads the law average; the emulated MOVER difference carries the df cap) are carried over
unchanged ("Pre-launch amendments of D4" below).

## What changed from D4

Only these, as [../d4/review-rule6.md](../d4/review-rule6.md) Q3 item 7 lists them:

1. **The ATT and ATC label count and df cap** (plan 6b.2, and 6b.3 "The ATT and ATC label count").
   The library fits the ATT with one ε on one contrast column H, 1/p on the treated rows and
   −g/((1 − g)p) on the control rows, times w. The fluctuation's leverage is spread over both arms,
   so its count is that of H pooled over them. With h = w on the treated rows and h = w g/(1 − g)
   on the control rows at the ATT bounds:

   vs_attpool = (Σ_t w² + S_c)² / (Σ_t w⁴ + Q_c), S_c = Σ_c h², Q_c = Σ_c h⁴,

   which is (n_t + S_c)²/(n_t + Q_c) unweighted. The ATC is the mirror: the flat w on the control
   rows plus the treated block at w(1 − g)/g. **c_lab** for the ATT and the ATC is this pooled
   count, and the df cap reads it (max(c_lab − 1, 1)), as before. **c_fac** stays on the
   reweighted block alone, vs_att (vs_cl of that block on a clustered fit), the count on which D4's
   rules 1' and 2' passed. The ATE, EY1, EY0 and the contrasts are unchanged.
2. **Routing reads both counts** (plan 6b.5 Routing, rev 5.3). A reading is routed only when the
   first percentile of t_c_fac and that of t_c_lab are both at least 400; the bar is D4's. D4
   routed on t_c_fac alone, which is the control-only count for the ATT, so the ATT readings whose
   label and df cap the pooled count changes most would have been routed and never read by rules
   1' and 2'. On the smoke stream's routing draws (300 a cell) the change gates the ATT of S0.01_2,
   S0.02_2 and S0.02_3 (p1 t_c_fac / t_c_lab 1101 / 50.2, 870 / 120.3, 517 / 278.4) and leaves
   S0.03_3's routed (474 / 450): 17 of 173 readings routed, against 20 under D4's routing. The
   gated readings join the cross-fitted ATT group's c_lab bands. Like D4's routing, it is computed
   from draws alone, before any fit. It reads the minimum of the two first percentiles, not the
   first percentile of the per-fit minimum; on the smoke routing draws the two readings route the
   same set. `test_routing_reads_label_and_factor`,
   `test_selection_routing_check_reads_label` and `test_routing_on_draws_gates_rare_treatment_att`
   check it; routing on t_c_fac alone (D4's rule) fails all three.
3. **Clustered ATT: the label reads the row pooled count.** The review's item 1 says "c_lab on
   clustered fits to its cluster-sum analogue". D5 does not do that: on every estimand the label
   and the df cap read the row count under the `lead` rule (plan 6b.3, "Label on the row count";
   "Reference df ... stays on the row count"), and D4's clustered ATT c_lab was the row vs_att. The
   cluster leverage bias of the cluster-summed variance is −1/vs_cl, and it belongs to the factor,
   which keeps vs_cl of the control block. The cluster-sum pooled count vscl_attpool is stored and
   report-only. Its consequence: on ct_equal100 its median is 19.8 (precheck below), so a label on
   it would withhold support from about half of a well-supported clustered control at F = 20
   (share 0.4965), which the twin test, not the label, is declared to read (6b.3). This is a
   deviation from the review's wording, flagged for the pre-run design review.
4. **New stored fields**: `vs_attpool` and `vscl_attpool` (the pooled row and cluster-sum counts of
   the ATT or ATC weight), and `t_vs_attpool`, `t_vscl_attpool` on the true bounded g.
5. **Witness and mutation tests** (`test_d5_select.py`): `test_att_label_pooled_witness` (n_t = 100
   flat treated rows, control h = 4.0 on 5 rows and 0.2 on 95: vs_att 5.5 < F = 20 ≤ 24.5 pooled,
   so the label is withheld, and the control-block reading labels it);
   `test_att_label_dominant_row_still_fires` (n_t = 3, one control row at 9.0 and 97 at 0.05: the
   pooled count stays under F, so the label fires); `test_one_rep_att_label_and_cap_on_pooled_count`
   (one replicate's c_lab and cap read vs_attpool, c_fac reads vs_att);
   `test_att_pooled_weighted_clustered_and_other_estimands`. Setting the label back to the control
   block (`c_lab = c_row` in `d5laws.label_factor`) fails three of them, the witness included.
6. **The seed streams**: `x151-f5-d5` for the run, `x151-f5-d5-smoke` for the smoke,
   `x151-f5-d5-select` for the selection's resamples, and `x151-f5-d5-oc` for the precheck below.
   Their crc32 entropies differ from every D3 and D4 stream (`x151-f5-d5` is 4049971665).

## Outcome-blind precheck (before any draw of `x151-f5-d5`)

`precheck.py`, output in `precheck-output.txt`. It reads propensity draws and g fits only: no
outcome, no interval, no coverage. It was not used to choose b, F or the count.

- **Plumbing.** On D4's committed units of iid_equal100, iid_equal100_noid and ct_equal100,
  regenerating each fit's g from its seed reproduces D4's stored vs_att on 2000 of 2000 ATT fits a
  cell (maximum relative difference 0). D4's coverage has been seen; this step checks code only.
- **Counts on the stream `x151-f5-d5-oc`** (2000 fits a cell, n_t = 1000), ATT median (1st
  percentile):

| cell | control-only vs_att | pooled vs_attpool | cluster-sum pooled vscl_attpool |
| --- | --- | --- | --- |
| ct_equal100 | 175.3 (23.9) | 375.7 (26.0) | 19.8 (1.4) |
| iid_equal100 | 113.5 (12.1) | 257.0 (21.9) | 74.3 (18.2) |
| iid_equal100_noid | 112.8 (12.4) | 256.3 (24.8) | - |

- **Rule 3' (a), law-average share of the ATT** with c_lab ≥ F on that stream: D4's count 0.9965,
  0.9929, 0.9869, 0.9735 at F = 10, 15, 20, 25; D5's 0.9988, 0.9978, 0.9961, 0.9914. The other
  estimands do not change; the ATE reads 0.9898 at F = 25, so F = 25 still fails 3' (a) on the ATE
  under either count.
- **Operating characteristic, D4's bands** (2000 simulated runs, seed 20261212). Rules 1', 2' and
  3' (b) come from `probes/r52_oc.py`'s plug-in on D3's viewed coverage, whose ATT bands, routing
  and df cap read the control-only count; rule 3' (a) from the stream's per-cell shares. This
  table does not model D5's count beyond rule 3' (a) (design review F-2); the band below does.

| truths | count | P(rule 6') | P(F = 15 selected) | most likely selections |
| --- | --- | --- | --- | --- |
| plug-in | D4 | 0.003 | 0.982 | b=1,F=15 0.525; b=2,F=15 0.353 |
| plug-in | D5 (3' (a) only) | 0.000 | 0.015 | b=0,F=20 0.957; b=1,F=15 0.015; b=0,F=25 0.015 |
| D3 − 0.005 | D4 | 0.026 | 0.822 | b=3,F=15 0.534; b=2,F=15 0.287 |
| D3 − 0.005 | D5 (3' (a) only) | 0.000 | 0.035 | b=1,F=20 0.839; b=2,F=20 0.067 |

  The OC predicted F = 15 under D4's count in 0.98 of runs while D4 returned rule 6' there, with
  rule 1' failing at F = 15 (L0.01_noid EY1 and ATE near the floor): this OC is optimistic for
  rule 1', and D5's count does not touch that failure.
- **The band: the OC under D5's count** (design review F-2; `precheck.py oc`, the "Band" block of
  `precheck-output.txt`, 2000 simulated runs, seed [20261212, 5]). Outcome-blind beyond D3's
  already viewed coverage: the OC stream's propensity fits of the 25 cross-fitted D3 ATT cells
  (2000 a cell, no outcome) supply three things. (i) D5's routing on that stream's draws, which
  gates the ATT of S0.01_2, S0.02_2 and S0.02_3 (p1 t_c_fac / t_c_lab 1105 / 51, 864 / 117,
  518 / 277), as on the smoke. (ii) Each cell's median pooled/control-only ratio (0.13-4.65; under
  1 only in S0.01_2, 0.13, and S0.02_2, 0.30), which imputes the pooled count of D3's ATT fits for
  their df cap, their support and their c_lab band; D3's units store vs_att only. D3's atoms keep
  their viewed plug-in coverage (or D3 − 0.005), recomputed at the imputed df cap. (iii) The fits
  newly supported under the pooled count (vs_att < F ≤ vs_attpool), 1323, 1550, 1454 and 1709 at
  F = 10, 15, 20 and 25 when scaled to D3's fits a cell (mostly mix6_noid, S0.04_4, S0.02_4 and
  S0.01_4), which enter the ATT group's bands as atoms of their own. No outcome of theirs has been
  drawn on any stream, so their coverage p_new is an assumption, swept from nominal (0.95) down to
  0.84, where rule 6' becomes certain. A selection at b = 4 counts as rule 6' here.

| p_new of the newly supported fits | P(rule 6'), plug-in | most likely, plug-in | P(rule 6'), D3 − 0.005 | most likely, D3 − 0.005 |
| --- | --- | --- | --- | --- |
| no such fits | 0.000 | b=0,F=20 0.497; b=1,F=15 0.202 | 0.050 | b=3,F=15 0.235; b=2,F=20 0.223 |
| 0.95 | 0.000 | b=0,F=20 0.879 | 0.004 | b=2,F=20 0.357; b=1,F=20 0.264 |
| 0.935 | 0.004 | b=0,F=20 0.596; b=1,F=20 0.161 | 0.114 | b=2,F=20 0.317; b=3,F=20 0.171 |
| 0.92 | 0.172 | b=0,F=20 0.195; b=0,F=25 0.163 | 0.466 | rule 6' 0.325; b = 4 0.141 |
| 0.90 | 0.541 | rule 6' 0.520; b=1,F=25 0.141 | 0.777 | rule 6' 0.646; b = 4 0.132 |
| 0.87 | 0.858 | rule 6' 0.810 | 0.967 | rule 6' 0.920 |
| 0.84 | 0.998 | rule 6' 0.997 | 1.000 | rule 6' 1.000 |

  **The forecast is conditional.** It assumes D3's coverage carries over to D5's fits at the
  imputed count, the cell-median ratio for D3's pooled count, and a single coverage p_new for the
  newly supported fits. Under those assumptions P(rule 6') is near 0 if those fits cover at 0.935
  or more, about 0.17-0.47 at 0.92, and above 0.5 at 0.90 or less. The newly supported fits are the
  ones with the largest multiplier on vs_att (1 + (2 + b)/vs_att with vs_att under F), so their
  corrected coverage may sit near nominal; it is not known, and the precheck does not claim it.
  When they fail F = 20, the run's way out is F = 25, where rule 3' (a) passes in only 0.41 of runs
  (the ATE's law-average share is 0.9898 on the OC stream, against 0.99), so most of those runs end
  at rule 6'. The run itself measures this: rules 1' and 2' read the newly supported fits in the
  ATT group's c_lab bands, and nothing is changed if they fail.
- **What the precheck does not decide.** It picks neither b nor F, changes no threshold, and was
  not used to choose the count or the routing; the routing change (item 2) follows from the review
  of which readings rules 1' and 2' read, before these numbers.
- **The pooled count is not always at least the control-only count.** Unweighted it is at least
  vs_att exactly when n_t + 2 S_c ≥ vs_att. On the precheck stream (n_t = 1000) it never falls
  below. On the smoke stream it falls below where treatment is rare and the control weights are
  small and even: S0.01_2 and S0.02_2 read ATT medians 599 and 585 control-only against 65 and
  147 pooled (6 fits a cell, `smoke.md`), near n_t. There the label and df cap become stricter: the
  ATT is a mean over n_t treated rows, whose leverage the control block ignored. Those fits stay
  above every F of the grid, but they move from [4F, ∞) toward [2F, 4F) and their df cap falls. In
  the other ATT cells the pooled count is 1.1-4.2 times the control-only one, so their df cap
  rises. The review's statement that the ATT intervals "stay exactly as validated in D4" therefore
  holds for the factor and not for the df cap. Routing reads the label count too (item 2), so these
  readings are gated where their label count is under 400 and rules 1' and 2' read them in the
  cross-fitted ATT group's c_lab bands; on the smoke routing draws that is S0.01_2, S0.02_2 and
  S0.02_3. A rare-treatment ATT reading whose p1 label count is at least 400 stays routed and is
  read by rule 5 only, as every routed reading is; its df cap is then at least t(399).

## Question

Which (b, F) in {0, 1, 2, 3, 4} × {10, 15, 20, 25}, taken b first and then F, is the first to
pass rules 1', 2' and 3' (a) and (b) on the three cross-fitted groups of fresh `C=1` library
fits, with the correction 1 + (2 + b)/c_fac and the df cap c_lab - 1? At that (b, F): which
in-sample floor F_is, which cells and bands are filed under rule 4', does the twin test trigger,
and does the default SuperLearner calibration cell raise b? If no candidate passes, the first that
does not fail is unresolved, the selection is b = 4, or a rule 6' condition holds, nothing ships
and the plan returns to review. No cell is rerun and no rule is reread to change that outcome.

## What is fixed before the run

- **Seed stream** `x151-f5-d5`. Replicate `rep` of cell `c` uses `SeedSequence(crc32("x151-f5-d5"),
  spawn_key=(crc32(c), rep))` (`d3.rep_seeds` with this prefix). Its two `spawn(2)` children seed
  the data draw and the learners' `random_state`. No D3 or D4 replicate is reused: the entropy
  differs from D3's `crc32("x151-f5-d3")` and D4's `crc32("x151-f5-d4")`. The smoke used
  `x151-f5-d5-smoke` and the selection's bootstrap
  resamples use `x151-f5-d5-select`. The run guard refuses a smoke on the run's stream and the
  run's seed name off a smoke.
- **Laws** (`d5laws.py`, which reuses `d3laws.draw` and `d3laws.law_truths`): D3's, n = 2000.
  D5 adds no law family.
- **Learners**: `LogisticRegression(C=1)` for g and Q (D2's) in phase A, with D3's fit settings
  (`d3.fit`). The SuperLearner cells use the library's default `TMLE()`. The library's default
  bounds apply throughout.
- **Cells** (`d5cells.py`; `python d5cells.py` prints them and writes `cells.json`):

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
- **Truths** (`truths.json`, `python d5.py truths`): D3's quadrature truths per law. The weights
  are independent of (W, Y^a), so the weighted truths equal the unweighted ones, and the mix truths
  do not depend on lo, so the calibration cell's truths are fixed now.
- **Checkpoints, keyed on commit**: each unit (replicates [a, b) of a cell) is written atomically
  to `DIR/<plans commit[:10]>_<cleverly commit[:10]>/<cell>/<a>-<b>.csv.gz`. A restart at the same
  commits skips every unit whose file exists. Phase B's key is on `RUN_B`.
- **Run guard** (`d5.py run` without `--smoke`): refuses unless the plans files the run reads (this
  folder, `d3/`, D2's `d2.py`, `cells.py`, `family.py`, `truths.json`, S1's `_law.py`) are a clean
  checkout with no untracked files, cleverly-tmle is at `a8e33bfe` with `src` clean, and no
  `--reps`, `--cells`, `--unit` or seed name is passed. Phase A refuses until `routing.json`
  exists under the key; phase B refuses until `calibration.json` is committed. Every unit row
  records the plans and cleverly commits and the seed name; each shard writes its provenance JSON
  beside the units.
- **Load check** (`d5_select.py` without `--smoke`): it reads the phase's pin from
  [runner-brief.md](runner-brief.md) and refuses if the pin is unset, any declared unit is missing,
  any other unit file exists, a (cell, rep, estimand) row repeats, or any row's provenance differs
  from (pin, `a8e33bfe…`, `x151-f5-d5`).

## Stored per fit

Per replicate and estimand the unit file stores (`d5.py`, `d5laws.py`):

- psi, the truth, the shipped SE, lo and hi, the interval scale, the reference df and the
  effective df, the library's label and grid row, the error text and the CPU time;
- c_lab and c_fac (6b.3), and per arm vs and vs_cl (`vs_a{j}`, `vscl_a{j}`, and `_att` for the ATT
  weight), and for the ATT and ATC the pooled counts `vs_attpool` and `vscl_attpool`, the Kish count, the bound share, the share of unbounded h² mass the bound removes, the
  σ-weighted count and the derived weighted count `wd` (6b.7 item 3);
- per contrast the share-weighted count and the pooled-H count, and the variance share;
- the estimand-level summaries `c_kish`, `c_sigw`, `c_wd`, `c_bs` (max over arms), `c_um` (max);
- the true-g counts under the fit's bounds (`t_vs_*`, `t_vscl_*`, `t_vs_attpool`, `t_c_lab`,
  `t_c_fac`);
- `const_cl`, whether the treatment is constant within every cluster of two or more rows
  (clustered fits; the twin test's discriminator);
- for each b in 0..4, the corrected interval `lo_b{b}`, `hi_b{b}` (reading R1), the df cap `cap`,
  the df it used `df_c` (infinity for z) and its scale; and the literal 6b.7 variant `xlo_b{b}`,
  `xhi_b{b}`, report-only.

F enters only through c_lab, so every F of the grid is read from these columns without a refit.
The library's own label is stored and not read by any rule (the label of 6b.7 has not landed).

## The rules (plan 6b.5, as `d5_select.py` applies them)

**Counts.** On a weight vector h over an arm's rows (h = w/g on the treated rows for EY1, w/(1 - g)
on the control rows for EY0, w g/(1 - g) on the control rows at the ATT bounds for the ATT):
vs = (Σh²)²/Σh⁴, and vs_cl the same with the denominator summed over clusters. c_lab is vs, the
minimum over the arms an estimand involves, except for the ATT and the ATC, whose c_lab is the
pooled row count vs_attpool ("What changed from D4", item 1); c_fac is vs_cl for a clustered fit and
vs otherwise (vs_att, or vs_cl of the control block, for the ATT).
The multiplier on the variance is 1 + (2 + b)/max(c_fac, 1.01); the df cap is max(c_lab - 1, 1).
A fit is supported at F when it is unerrored and c_lab ≥ F. Coverage at b: the truth inside
[lo_b, hi_b]; a missing interval is not covered.

**Routing.** A cross-fitted reading is routed when the first percentiles of its t_c_fac and its
t_c_lab (the declared factor and label counts on the true bounded g) are both at least 400:
min(p1 t_c_fac, p1 t_c_lab) ≥ 400. They differ only for the ATT and the ATC ("What changed from
D4", item 2). `d5.py routing` computes them from the draws alone (no fit, no outcome) on the
`x151-f5-d5` seeds before phase A and writes `routing.json`. The clustered controls are always
gated; the in-sample and report-only cells are never routed. `d5_select.py` recomputes both
percentiles from the units and refuses on any difference.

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
  (`RESIDUAL` in `d5_select.py`) are printed per cell-estimand.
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

**Calibration (6b.6).** After a regular selection, `d5_select.py calibration` picks the lo whose
SuperLearner treated-arm vs median (`vs_a1`) is nearest 1.5 F_sel among the six pre-pilot rungs: D3's
lo 0.03, 0.04, 0.05 and 0.07 (medians 39.2, 50.4, 63.7, 93.2, from
`d3/result/units/63c4ee0f3c_a8e33bfe54`) and D5's lo 0.015 and 0.02 (phase SL). It writes `calibration.json`.
`d5_select.py calibrate` reads phase B: on the ATE and EY1, over supported fits at the selected b,
b is raised one step if the CP99 upper end of coverage is under 0.95 or r̂ + 2.576 ŝ is under 0.94,
and the `C=1` rules are re-read at b + 1. A CP99 lower end above 0.95 is reported as over-coverage.

## Controls, and what each can show failing

| control | what it shows failing |
| --- | --- |
| rule 3' (a): iid_equal100 (with iid_equal100_noid), ct_equal100 | F too high for well-supported fits: a law-average share under 0.99 with c_lab ≥ F |
| rule 3' (b): iid_equal100_noid | the correction is not inert on a well-supported unclustered fit (b too large for the width cap) |
| rule 3' (c): the clustered controls | the width cost of reading the factor on vs_cl (reported) |
| twin test, with its witness (test 17 on `twin_fixture.json`) | the clustered stratum with c_fac < F covering below its unclustered twins at matched c_lab: the cluster-level count does not carry the correction there |
| routing check in `d5_select.py` | routing.json computed on other draws or another law than the units |
| W_cf (report-only) against W | the weighted residual under cross-fitting |
| W_w1 against W | the effect of the sampling weights at the same propensity law, in sample |
| IS_L0.02_noid, IS_L0.05_noid against L0.02_noid, L0.05_noid | in-sample overfitting at the same law |
| IS_S0.03_3, IS_iid_equal100_noid | an unresolved in-sample top band [16F, ∞) |
| the ATT controls | an ATT group too thin to resolve, or the ATT count misplacing the floor |
| witness and dominant-row fixtures in `test_d5_select.py` | the ATT label reading the control block alone (the witness), or the pooled count never firing (the dominant row) |
| the literal variant `xlo_b`, `xhi_b` (report-only) | what 6b.7 item 1 as written would do at this library commit (reading R1) |
| SL_S0.01_4 (report-only) | whether the steep-tail shortfall is made by the `C=1` learner |
| SLcal_noid (phase B) | an allowance b too small under the default learner |
| deliberate mutations in `test_d5_select.py` | the twin statistic's sign, weighting and pooled SE; `const_cl`'s singleton and two-row handling and the c_fac discriminator; the rule 2' merge; Holm's order |

## Readings (where the plan leaves a choice)

- **R1. The correction is emulated, not shipped.** 6b.5 says the library change of 6b.7 lands
  first and the runner evaluates each b through `interval_reference(estimate, std_error=se_b)` with
  the estimate's capped `reference_df`. At `a8e33bfe` the change has not landed, and 6b.7's claim
  that `interval_reference` "needs no change" does not hold: setting `reference_df` on an
  unclustered estimate turns a range-logit or MOVER interval into an identity-scale t interval.
  `d5.emulate` therefore forms the corrected interval through `interval_reference` on a copy of the
  estimate, with the variance times the multiplier and the shipped scale kept. Clustered:
  `reference_df` = min(reference_df, cap). Unclustered: `curve_t_reference` on and
  `small_sample_df` = cap, so the interval is a t at max(cap, 5) on the shipped scale (the library
  floors the curve t at 5; for a supported fit cap ≥ F - 1 ≥ 9, so the floor never binds). A MOVER
  difference scales each component's variance by the difference's multiplier, gives each the
  difference's cap, and forms the correlated MOVER limits over the components' own t-referenced
  range-logit limits (`d5._mover_t`, with the library's `implied_correlation` and `mover_ci`). At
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
  `SeedSequence(crc32("x151-f5-d5-select"), spawn_key=crc32 of the band's parts)`; the same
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

## Pre-launch amendments of D4 (carried over)

Made at D4's pre-run design review, before any draw from the `x151-f5-d4` stream
([plan-review-1.md](../plan-review-1.md), "Design review of d4"). Both are in D5's code from the start.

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
2. **The emulated MOVER difference carries the df cap** (reading R1). Before, `d5.emulate` passed
   the t-referenced components to `interval_reference`, whose MOVER reads normal component limits:
   every unclustered contrast stored its z interval with df_c = cap, so rule 1' would have read a
   t ratio against a z interval. `test_emulate_keeps_shape_and_caps_df` checks that the emulated
   interval reproduces the shipped one at a large cap and widens at cap 9, with the library's own
   MOVER as the mutation that does not.

## Smoke (smoke.md)

On the smoke stream with D5's files committed at `bc6120b4` (key `bc6120b44b_a8e33bfe54-smoke`):
routing on 300 draws a cell, phase A on all 60 cells at 6 replicates (360 fits, 0 errored),
`d5_select.py select --smoke` end to end, phase SL at 1 replicate of `SLpre_L0.02_noid`,
`calibration --smoke --assume 0 20`, and the 27 tests of `test_d5_select.py`. Every ATT row
stores `vs_attpool` and reads it as c_lab. After the routing change (item 2) routing, phase A and
the selection were re-run at `0e7b3a60` (key `0e7b3a6017_a8e33bfe54-smoke`): 17 of 173 readings
routed, 360 fits, 0 errored, the routing check agreeing, and the 30 tests passing. D4's smoke at 300 replicates (`../d4/smoke.md`) measured
the rates; D5 changes no fit.

## Cost

D5 runs D4's cells, replicates and fits, and adds three counts per ATT row (no fit). The cost is
D4's, measured at `a8e33bfe` on 4 cores (`../d4/smoke.md`): `C=1` 0.22 s a replicate
cross-fitted (0.14-0.29 by cell) and 0.14 s in sample; the default SuperLearner 158 s a replicate
(156-163 by cell) (`d5cells.COST`). Phase SL is rerun on the fresh stream, as the review prefers,
so that every input to the selection comes from one unseen stream (reusing D4's SL would save 27.2
CPU-hours).

| phase | units | fits | CPU-hours | shards |
| --- | --- | --- | --- | --- |
| routing | | 120,000 draws (no fit) | under 0.1 | on each phase A shard |
| A, `C=1` | 480 | 120,000 | 6.8 | 2 × 240 units (3.4 each) |
| SL (residual and pre-pilot) | 62 | 620 | 27.2 | 21, 21, 20 units (9.2, 9.2, 8.8) |
| B (calibration) | 60 | 600 | 26.3 | 3 × 20 units (8.8 each) |
| total | | | 60.3 | 8 shards |

## After the run

1. The row thread checks that every shard reports finished and that the units are on the branch.
   The commits between `RUN` and `RUN_B` change nothing under `d5/` except `calibration.json` and
   the markdown files: `git diff --stat RUN RUN_B -- rows/X151/fixes/F5/d5 ':!*.md'`.
2. `python d5_select.py select > result/select-output.txt`. The `SELECTED:` and `RULE 6':` lines
   are final.
3. On a regular selection: `python d5_select.py calibration` writes `calibration.json`. Commit it,
   set `RUN_B` in runner-brief.md to that commit, run phase B, then `python d5_select.py calibrate >
   result/calibrate-output.txt`.
4. File the rule 4' and rule 5 findings, write `result/result.md`, and take (b, F, F_is) to 6b.7's
   library constants and the registered study.
