# X151-F1 D1 declaration: selecting the clustered variance, count and condition on library fits

Development study D1 of [the fix plan](../plan.md), rev 4.1, section 4 (step 2 of section 11).
Owner: X151. Status: declared, smoked, remediated after [design review 1](design-review-1.md), not
run. Plans run commit: the commit that holds plan rev 4.1's family and rule (to be recorded here
and in the brief; `13c4b3ea` held rev 3.2's 111 candidates) (holds `d1.py`,
`cells.py` and `cells.json`, `family.py` with the candidate list, `d1_select.py` with the rule,
`truths.json`), committed before the first D1 replicate. Library: cleverly-tmle `7fec4e78`
(main), with no library change. Runner brief: [brief.md](brief.md). Smoke record:
[smoke.md](smoke.md).

The rule is the plan's: section 4, rules 1 to 4, as `d1_select.py` applies them. This file does
not restate it; it records what the plan leaves to the implementation, and how each open point
was read ("Readings of the rule" and "Readings of the design", below). Where the plan text and
this file differ, the plan's text wins and the difference is a defect of this file.

## Question

Which member of the declared family of plan section 3 (5 variances x 2 conditions x 11 counts =
110 candidates, and rev 4's 54 reference-df candidates, plus today's V0 with the raw `J` as
control) passes rules 1 and 2 and ranks first
by rules 3 and 4 on library fits? If none passes, nothing is implemented and the D1 table returns
to plan review (plan section 4).

## What is fixed before the run

- **Cells** (57): `cells.py` (`python cells.py` prints them and writes `cells.json`): law, design,
  kind (stacked TMLE, cross-fitted LTMLE, JK1), estimands, R, whether the size is random, whether
  the cell is a rule 1 cell, and the floor of each estimand. R: 4,000 on the plan's 22
  calibration cells, 12,000 on `re+` fewlarge, 2,000 on the other 34: 168,000 fits.
- **Candidates** (165): `family.CANDIDATES`, `("V0", "raw")` first, then V1, V2, V3, V3a, V3t,
  each without and with the condition (suffix `c`), each with the 11 counts K0 (CSS, IK), Krho
  (CSS, IK), KA (CSS, IK), KP, Karm, Kcarry, Kclus, Ktest; then (plan rev 4) V3tc, V3ac and V3c
  with the six design-only counts (K0 CSS and IK, Karm, Kcarry, Kclus, Ktest), each with the
  reference-df modes `@rT`, `@r` and `@rL` (`family.reference`): the t reference takes
  `min(K - 2, Krho_ik - 1)` always (`r`) or when the ANOVA F test of the curve's cluster means
  rejects at 0.001 (`rT`), and `rL` also lowers the label count to `Krho_ik` then. The unit files
  store the pretest's p-value (`fp`).
- **Seeds**: replicate `rep` of cell `c` draws from `numpy.random.default_rng(SeedSequence([crc32(c),
  rep]))`; an LTMLE replicate passes `int(SeedSequence([crc32(c), rep]).generate_state(1))` to
  `make_longitudinal` and the law's child streams. Learners take `random_state=rep` (S1); the
  LTMLE subject keeps the floor study's `random_state=0`.
- **Truths**: `truths.json` (`python d1.py truths`): per law, 2,000,000 rows at seed 20261207 with
  every cluster-level effect drawn per row (the sizes are not informative, so the per-row law is
  the design's). `iid` 0.14461 and `re` 0.13257 reproduce S1's 0.14463 and 0.13260. The ATT
  equals the ATE exactly where the propensity reads only cluster membership (`ctk`, `mix6`, att
  concentration). LTMLE truths are `make_longitudinal`'s quadrature truths, exact for every latent
  (`clustered_longitudinal_laws`).
- **The rule**: `d1_select.py`, with the readings below.
- **Run guard** (`d1.py run` without `--smoke`): refuses unless the plans tree is a git checkout
  at a recorded commit, with no change to `d1.py`, `cells.py`, `cells.json`, `family.py`,
  `d1_select.py`, `truths.json`, `../screen/cand3.py` or S1's `_law.py` (every plans file the run
  imports or reads), and cleverly-tmle is `7fec4e78` with `src` and `tests/studies` clean. Every
  unit file records the provenance.
- **Outcome routing, fixed now.** If no candidate passes rules 1 and 2, D1's table goes back to
  plan review with a remediation proposal; nothing is implemented, and no cell is rerun to change
  the outcome (plan section 4).

## Estimators and what is stored

- **Point cells**: `cleverly.estimators.TMLE(outcome_learner=q, treatment_learner=g,
  random_state=rep, estimands=...)`, library defaults otherwise (stacked cross-fitting, floor
  family `tmle_stacked`), `id="cl"`, and `weights="w"` on the weighted cells. `q` and `g` are S1's
  correctly specified logistic learners. On one draw the engine gives S1's `CausalStudy` route's
  ATE and SE to the last digit.
- **LTMLE cells**: `few-cluster-floor-cross-fitted-ltmle`'s subject (`few_cluster_floor_ltmle`:
  parametric quasi-binomial GLMs, the known mechanisms, `n_folds = min(5, J)`, `learner_folds`,
  `g_bounds`, `tol` and `random_state` as there) on the two static regimens `always` and `never`.
- **JK1 cells**: the same point TMLE on `CausalData.from_frame(..., weights="w", id="cl",
  replicates=ReplicateDesign(columns, type="JK1"))`, one column per PSU (PSU = cluster), the PSU's
  rows at 0 and the others at `J/(J-1)`.
- **Per replicate and estimand**, in the unit files (`DIR/<cell>/<a>-<b>.npz`): the estimate,
  the truth, the library's variance, SE, interval, df, label, floor and cluster count; the six
  variances (V0 to V3t), the count columns (8 CSS counts, IK counts of K0, Krho and KA under the
  V1, V2 and V3 weights, the `sum w` mutation count, the raw `J`), `I`, the curve ICC, Ktest's
  test outcome and the largest centring share; per candidate the label (withheld,
  few_cluster_plugin, supported) and the interval half-width. Errors are recorded per replicate,
  with the CPU time. Curves are not stored.

## Readings of the design (where the plan leaves a choice)

1. **`re+`** (smoke, smoke.md section 1): outcome intercept `b0 ~ N(0, 1.8^2)` and a treatment
   slope `b1 = -2 b0 + N(0, 3^2)`. Measured curve ICC on equal100 (100 replicates): ATE 0.262,
   EY1 0.222; on fewlarge 0.250 and 0.214. The slope is correlated with the intercept because an
   independent slope tops out near an ATE ICC of 0.18 (the intercept enters the two arms of the
   ATE curve with opposite signs); "a cluster random treatment slope" does not say independent.
2. **`ct+`**: `ct` with intercept SD 1.5. Curve ICC on equal100: ATE 0.247, EY1 0.243; fewlarge
   0.250 and 0.254; lognormal J = 30 0.182 and 0.197, where the ANOVA estimator reads low at
   30 unequal clusters. The ICC is a property of the law, read on equal100.
3. **`ct`**: `V_g ~ N(0, 1)`, a covariate `v`; `A_g ~ Bernoulli(expit(0.8 V_g))`; outcome logit
   plus `0.5 V_g` and S1's intercept (SD 0.8). Measured ATE curve ICC 0.095 (plan: about 0.1).
   `ctk`: the same outcome law, exactly `k` clusters treated by complete randomisation.
4. **`cv`**: row-level propensity `g_true` with `+ 1.0 V_g` on the logit (clipped to [0.08, 0.92]
   as S1), outcome logit `+ 0.5 V_g`, no random intercept. **`cvp`**: 12 clusters of 15 rows
   (n = 180), propensity logit offset `o_g ~ N(0, 1)` recorded as covariate `v`, outcome `iid`.
5. **`mix6`**: equal100, `iid` outcome, propensity 0.9 in 6 random clusters and 0.02 elsewhere,
   the indicator as covariate `v`. **Att concentration**: giant0.3, `iid` outcome, propensity 0.8
   in the giant and 0.1 elsewhere, the indicator as covariate `v`. In every law with a
   cluster-level covariate the adjustment set includes `v`, so the propensity learner is
   correctly specified (S1's "correctly specified learners").
6. **Weighted cells**: one cluster weighted 10 among 100 equal ones (`iid` and `re`), and weights
   `1/N_j` on lognormal sigma 1.5, J = 50 (`iid`). The plan does not name the weighted `re`
   design; it is the weighted-10 design, the B2 witness of plan section 8.
7. **equal201** is 201 clusters of 10 rows (n = 2,010). S1's equal201 split 2,000 rows into 191
   clusters of 10 and 10 of 9, which are not equal masses, so rule 1's identity could not hold
   there (smoke: 4e-5).
8. **Sizes not at n = 2,000**: floor9 and floor10 (10 rows a cluster, plan), slack10 (n = 1,150,
   plan), `cvp` (n = 180, plan), uniform 2 to 18 at J = 10 (n about 100: the screen's and
   `few-cluster-point-estimands`' size law, not renormalised; the plan's "renormalised to n" is
   read as applying to the geometric, lognormal and Poisson laws). JK1 giant: one PSU of 1,000 and
   40 of 25 (plan).
9. **ATT** is fitted in the same TMLE fit as the ATE and the arm means. A fit that includes `att`
   reads `experimental` for every estimand, because no registered row covers clustered ATT; the
   estimates, curves and variances are those of the ATE-only fit (checked on one draw). The
   library's label is recorded; every candidate's label is the cluster rule's (next item).
10. **Labels** are the cluster rule only, read per estimand on the library's own
    `estimand_floor` (ATE 9, arm means and ATT 15, LTMLE contrast 4 and regimen means 9; the
    smoke found the library's floor equal to `cells.FLOORS` in every replicate): withheld when
    `floor(K + 0.5) < 3` (or the variance is undefined), `supported` when `floor(K + 0.5)` reaches
    the floor (and `I <= 1.07` for a `c` candidate), `few_cluster_plugin` otherwise. Today's
    control is the raw-`J` cluster rule: it reads the raw positive-mass `J` the same way (on JK1
    cells too, where the library's own label comes from the replicate design and is not today's
    control) and equals the library's label in every
    smoke replicate the library labels `supported`; the support-row component of the library's
    label (registered coverage) is outside the rule and not modelled.
11. **JK1 cells**: the interval is the library's replicate interval (survey variance and df, plan
    section 6); a candidate only labels it, `supported` when `floor(K + 0.5) >= 10` (the default
    point floor), and with the condition for a `c` candidate; it never withholds. The counts,
    `I` and the variances are computed on the PSU groups as on clusters.
12. **LTMLE**: `iid` is the end-of-study law with no cluster component (delta 0); `re` the floor
    study's scaled latent; `re+` adds no latent but a logit-scale cluster random intercept and
    treatment slope to the outcome logit, `b0 + b1 A1` with `b0 ~ N(0, 5^2)` and
    `b1 = -3 b0 + N(0, 6^2)` (`cells.LTMLE_RE_PLUS`), with truths by quadrature
    (`d1.ltmle_offset_truths`, smoke.md section 7). Measured curve ICC (300 replicates): contrast
    0.220 at `ltmle5` and 0.263 on equal100; `ey[always]` 0.169 and 0.210; `ey[never]` 0.088 and
    0.109. The regimen means flatten near 0.2 because the offset reaches only the followed,
    uncensored rows at the outcome node; at `ltmle5` they are never supported (floor 9, `J = 5`),
    and the contrast, which the cell calibrates, is in the band. The arms are the follow indicators
    of the regimens the estimate reads (both for the contrast) at nodes 1 and 2 (`A1 = r`; `A1 =
    r`, `C1 = 1` and `A2 = r`); Karm and Kcarry take the minimum over them, Ktest rejects when any
    indicator's test rejects; V3a falls back to V3; the centring mass is the subject weight.
13. **V3a on a TMLE curve** (convention (v)): the plug-in part of an ATE or arm-mean curve is
    `(w / mean w) (Q*_1 - Q*_0 - psi)` (or `Q*_a - psi`) from the targeted fit
    (`result.fluctuations["mean"].targeted.arms`), the residual part the rest; each arm's residual
    part is re-centred on its arm-mass share and divided by `1 - s_ag`, the plug-in part by
    `1 - s_g`. The smoke checks that each part sums to zero, which holds only with the right
    scale and the targeted fit. For the ATT the treated rows (residual and plug-in) take the
    treated share, which is the ATT's centring share, and the control rows the control share.
14. **Ktest with fewer than two clusters of two or more rows** (giant designs) applies the arm
    count (plan section 3, as declared). One cluster carrying a whole arm makes V3a undefined and
    the arm count withholds (plan section 3).
15. **Positive-mass `J`**: every cluster of every design carries positive weight, so `J` is the
    number of clusters; the library's `floor_count` is recorded beside it.

## Readings of the rule (`d1_select.py` docstring)

1. **Rule 1 cells and estimands**: equal100 `iid`, `re` and `cv`; equal201; floor9; floor10; each
   estimand (ATE, EY1, EY0). Label agreement compares the three-level label with today's control
   in each (cell, estimand), and the minimum over them must be at least 0.99. The identity is
   relative, `|V - library variance| <= 1e-12 x library variance`, in every replicate: for V1, V2
   and V3; for V3t where Ktest does not reject; V3a is exempt. A candidate fails rule 1 when its
   own variance fails the identity.
2. **Rule 2(a)**: (cell, estimand) pairs with declared R >= 4,000 that the candidate supports in at
   least 95% of replicates, read over all replicates (a withheld replicate counts as not
   covering; the SE ratio reads the replicates with an interval). The bootstrap is the 99%
   percentile interval of 2,000 multinomial resamples, seeded by `crc32("<cell>|<estimand>")`.
   "Either reading, the anti-conservative side on the full band, and the coverage floor" is read
   as: lower SE-ratio end at least 0.93, exact 99% coverage lower end at least 0.92, and one of
   G1's readings: calibrated (upper end at most 1.07), conservative (lower end in (1, 1.07]), or
   finite-sample red as studies.md defines it (the interval contains 1 and the coverage upper
   end is at least 0.95). Skip (plan rev 4.1, R4-1): a pair is skipped for a candidate when the
   candidate's label equals today's control's and its half-width equals the control's to 1e-12
   relative (both withheld counts as equal) in every replicate. A skipped pair's G1 reading is
   today's: it is computed and printed in the D1 table as "2a skipped (= today's)", a red one
   gets an owner row under finding X151-F3 (the small-n cross-fit SE inflation), and it neither
   fails the candidate nor scores under rule 3. The skip is per candidate; it never covers a pair
   where the candidate's label or interval differs from today's.
3. **Rule 2(b)**: every other (cell, estimand) with at least 100 supported replicates, read over
   the supported ones. Fixed sizes: `sqrt(mean se^2) / sd(psi)`; random sizes: `1 / sd(z)`, `z`
   the normal quantile of the studentised error under the replicate's own `t(df)` (the normal at
   `floor(K + 0.5) >= 40`). It fails when the coverage's exact 99% upper end is below 0.935 or the
   SE ratio's 99% bootstrap upper end is below 0.93.
4. **Rule 3**: an R >= 4,000 pair scores when it passes 2(a) and is not skipped; an R < 4,000 pair
   scores when it is
   supported in at least 95%, passes 2(b) and its point SE ratio (over the supported replicates)
   lies in [0.96, 1.09]. JK1 and `cvp` pairs count like the others.
5. **Rule 4**: the tied set is every candidate passing rules 1 and 2 whose score is at least the
   best minus 2. The width is the median, over the (cell, estimand) pairs every tied candidate
   supports in at least 95%, of the median supported interval width over the cell's Monte Carlo
   SD of the estimate (all replicates). Widths within 2% of the narrowest tied candidate's
   (`width <= 1.02 x min`) count as tied, and the declared theory order below decides among
   them; a candidate wider than that ranks after them by width (plan rev 3.2). Then the
   reference-df mode (`@rT`, `@r`, `@rL`, then none; plan rev 4); then design-only
   counts (K0, KA, Kcarry, Kclus, Ktest, Karm, one tier), Krho, KP; IK before CSS; V3t, V3a, V3,
   V2, V1; without the condition before with. The plan orders nothing inside the design-only
   tier, so a tie left after every key is broken by the declared list order, and the output says
   so.
6. **Errors**: a replicate whose fit raised is recorded, counted and left out of every
   denominator, for every candidate alike. `d1_select.py` refuses a cell without its declared R
   unit files (all replicates, errored or not, are written). A cell with more than 0.5% errored
   replicates is printed under "DIAGNOSE BEFORE SELECTION", and the ranking stays provisional
   until the row thread has diagnosed it; the diagnosis never reruns a cell.
7. **Boundary estimates**: where the estimate lies on the parameter's boundary (a yes/no mean at
   0 or 1) the library withholds SE, CI and df. That replicate is not an error: it is recorded
   with the library label `boundary`, kept in every denominator, and every candidate is read from
   its curve as usual. `d1_select.py` prints the boundary count per (cell, estimand). The smoke
   saw it only in `ltmle_re+_ltmle5` (2.0% of 200 replicates).
8. **Reported, not selected (plan rev 4.1, R4-3 to R4-5).** For the leader `family.VARIANT_OF`
   (V3tc/Ktest_css@rT) and for the winner when its mode is `rT`: per (cell, estimand), the
   pretest's rejection share (stored `fp` below 0.001) and the coverage of the `rT` candidate and
   of its mode-free counterpart among the replicates where the pretest rejects and where it does
   not; and the variant `family.variant_label` (the `rT` interval, labelled `few_cluster_plugin`
   where the pretest rejects and `floor(Krho_ik + 0.5) < 3`) beside `rT` on every pair where it
   relabels a replicate: supported shares, coverage over all and over the supported replicates,
   median supported widths, and the relabelled replicates' coverage and width. The variant
   competes in no rule. Every D1 table states that its 2a coverage counts a withheld replicate as
   not covering (so `rL`'s includes its withheld draws) and its 2b coverage reads the supported
   replicates.

## Smoke (smoke.md)

- **ICC**: `re+` and `ct+` as items 1 and 2 above.
- **Equal-mass identity on library curves**: V0 to V3 (and V3t where Ktest does not reject) equal
  the library's variance to at most 6.2e-16 relative in every replicate of every equal-mass cell
  (`iid`, `re`, `cv` equal100; equal201; floor9; floor10; `cvp`; `ct` equal100 and equal40 and
  every `ctk` cell for the ATE and arm means), far inside 1e-12.
- **Floors**: the library's `estimand_floor` equals `cells.FLOORS` in every replicate.
- **Today's control**: reads `supported` wherever the library does.
- **Errors**: none in 1,140 + 2,000 smoke replicates, and none in the remediation smokes (200
  `ltmle_re+_ltmle5` replicates and 4 replicates of each of the 57 cells on `13c4b3ea`).
- **LTMLE `re+`**: smoke.md section 7 (ICC, truths, boundary estimates, cost).
- **Fewlarge `re+` pilot**: smoke.md section 6 (below, "Open points").
- **Design values**: K0 4.00 and I 1.224 at giant0.5, 10.91 at fewlarge, 36.36 at tenlarge, 8.67 at
  slack10, 4.55 and I 1.016 at `ltmle5`, 3.92 on the weighted-10 design, Ktest 4.00 on `ctk` 4 of
  40 and 10.88 on `mix6`: the plan's values.
- **Throughput** (CPU per replicate, fit and readouts): point 0.142 s, LTMLE 0.101 s (0.72 of a
  point replicate), JK1 0.160 s (1.13). The plan's assumed three times for LTMLE and JK1 is
  replaced by these. Wall with 4 jobs: 1,140 replicates in 44 s, 0.155 core-seconds a replicate.

## Cost, restated

148,000 point replicates x 0.141 s = 5.8 core-hours, 16,000 LTMLE x 0.101 s = 0.45, 4,000 JK1 x
0.160 s = 0.18: 6.4 CPU core-hours, about 7.1 core-hours of wall on a 4-core runner (the smoke's
wall over CPU, 1.11). The plan's 13 core-hours assumed S1's 0.22 s a fit (with the `CausalStudy`
route and an ATE-only fit) and three times that for LTMLE and JK1. Output: about 85 to 140 MB of
unit files.

## Placement (studies.md "Where a study runs")

Cloud, two runner threads (`--shard 1/2` and `--shard 2/2`, 84,000 replicates each, cost-balanced
by `d1.py plan`): about 3.6 core-hours each, under an hour of work on 4 cores plus about an hour
to set up and push, so about 2 hours to pushed results. One runner would take about 1.8 hours of
work plus setup; four would save under half an hour for two more setups. No local item is
needed (no R phase).

## After the run

The row thread restores both shards' unit files into one directory and runs
`python d1_select.py <dir> --json d1-select.json`, which prints the provenance (it must read the
run commit and cleverly `7fec4e78`), the ranked table, the winner or "none passes"
and the D1 table. The shards push to two results branches, which are also their checkpoint
branches: `claude/x151-f1-d1-results-shard1` and `claude/x151-f1-d1-results-shard2`. If no
candidate passes, the routing above applies: the table goes to plan review with a remediation
proposal, nothing is implemented, and no cell is rerun. The result, its table and section 8's
derived R go into plan rev 5 (plan section 4). A red reading goes to diagnosis, never to a rerun;
no threshold, cell or seed moves after the run.

## Open points for the row thread

- **The fewlarge `re+` edge (pilot, smoke.md section 6).** A disjoint-seed pilot (2,000
  replicates, seeds disjoint from D1's through `--seed-prefix`) puts every candidate without a
  reference-df mode that supports the ATE there (the design-only counts) at a coverage of 0.914 to
  0.919, with 99% upper ends at 0.929 and 0.934; rule 2(a) needs an observed 0.9264 at
  R = 12,000 (pass probability 0.000 at 0.914, 0.001 at 0.919). The SE is not short (ratio 1.057);
  the df is. Plan rev 4 adds the reference-df modes before any D1 replicate (plan sections 2 (E6)
  and 3): under `rT` the oracle covers 0.963 there and a second library pilot (`pilot2:` seeds)
  0.963 (99% interval 0.950 to 0.973), at the same labels. The expected outcome is in plan section
  4; no rule, cell, floor or threshold changed.
- **The floor cells' SE ratio.** The second library pilot reads the ATE's SE ratio at 1.115 at
  floor9 and 1.101 at floor10, where every candidate's interval equals today's. Settled in plan
  rev 4.1 (rev 4 review, R4-1) by the skip of reading 2, declared before the run; the inflation is
  finding X151-F3. The remaining "none passes" risk, on the library's SE ratios at `iid` giant0.3
  (1.074) and fewlarge (1.070), is in plan section 4.
- **Rev 4 review** ([plan-review-2.md](../plan-review-2.md), "Rev 4 review") is folded in as plan
  rev 4.1, with its remediation table.
- **Design review 1** is on record ([design-review-1.md](design-review-1.md), with its
  remediation table).
