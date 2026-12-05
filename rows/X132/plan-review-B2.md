# X132 Part B plan review B2 (plan-B.md rev B2)

Reviewed 2026-12-04 against cleverly-tmle `db62f9e780` (main), review B1, Part A plan rev 13.3
and the X130 study code. Probes are in `rows/X132/review-B2/`, run with the repo venv:

- `probe_tail.py`: the two cumulative references at the family tail, 20,000 data sets.
- `probe_lb3.py`: the same on an LB3-type law, 12,000 data sets.
- `lb3_weights.py`: which constant reaches LB3's weight target.
- `lb4_construct.py`: LB4 as the plan describes it.
- `lb4_lagged.py`: an LB4 that separates.

Tail files (`tail_*.npy`, `lb3_*.npy`) hold the per-data-set p-values.

## Verdict: amend then implement

Most of review B1 is fixed correctly:

- R-B4 now matches `assemble_mechanism` (`collaborative.py:2406-2475`). `treatment[0][label]` and
  `censoring[k][label]` hold that arm's candidate on every row, and `retention` is per step
  (`1 - hazard`, `:901`).
- The exact moments in section 4 reproduce from `witness_cumulative.py`.
- The over-time normal fallback maps onto Part A's `null_form`. That function already takes a
  per-row, per-arm weight `omega_i(a)` and the unclipped law (`_balance_bands.py:691-760`).
  Censoring and eliminated-cause rows fit the same form, with the label law `(c, 1 - c)` and the
  table `bound(prefix) floor(own(y))`. That matches `balance_time.py:984` and `:1012-1014`.
- Streams, averages, R-B6 to R-B12 and the score identity are sound.

Four problems remain. Each would stop P0-B or ship an unvalidated path:

1. 5.2's tolerance cannot be passed at 10,000 data sets at the family's tail, even by an exact
   reference.
2. The chosen cumulative reference is conservative by about half on a steep-propensity law.
   LB3, as defined, pushes the pilot into that regime, and it cannot reach its own target.
3. LB4, as described, has almost no power. The 5.3 control built on it then has no expected
   verdict.
4. 2.7's work count makes the normal fallback the default over-time reference. That is the
   regime where Part A measured the normal reference failing.

## Status of review B1's findings

| B1 | status in B2 |
| --- | --- |
| M1 SurvivalCTMLE | resolved (checked against `collaborative.py:2406-2475`) |
| M2 over-time bands | partly. The fallback, empty draws, streams and averages are resolved. Point 1 (fallback is the common path) is not: the per-exposure count saves nothing (B2-M4). The empty-group threshold is too low (B2-m2) |
| M3 controls | resolved for 4.4, 4.5, 4.6(a)/(b)/(d) and 4.10, except the bounded-prefix mutation (B2-m4) |
| M4 pilot | the tail level is resolved. The tolerance is infeasible (B2-M1). The redraw choice rests on a table that already shows the conservatism (B2-M2). The budget is not given (B2-m5). The isolating law LB4 is added but does not isolate (B2-M3). The controls' expected verdicts are given, but two need "statistic only" (B2-m3) |
| M5 shipped rules | adopted, but the listed cells and mechanism are inaccurate (B2-m1) |
| m1-m12, nits | resolved, except the nit on the competing step's order, which is reworded wrong (B2-n1) |

## Major findings

### M1. 5.2's tolerance fails an exact reference at the family tail (5.2, 5.2 (a))

**Problem.** The pilot's rule passes a reference at `alpha' = 0.05/m` when the 99% upper
Clopper-Pearson bound is at most `1.5 alpha'` and the lower bound is at least `0.4 alpha'`, on
10,000 data sets. At the tail this plan targets (`m` = 15 to 30), the expected count is 17 to 33.
At that count the bounds are too wide for the window.

**Evidence.** These are exact binomial pass probabilities, with the plan's one-sided 99% bounds
and R = 10,000, for a reference whose true rate equals `alpha'`:

| m | alpha' | pass, two-sided rule | pass, upper bound only |
| --- | --- | --- | --- |
| 4 (Part A's P0-d) | 0.0125 | 0.997 | 0.997 |
| 10 | 0.005 | 0.78 | 0.79 |
| 15 | 0.0033 | 0.50 | 0.52 |
| 20 | 0.0025 | 0.30 | 0.39 |
| 30 | 0.0017 | 0.00 (no count satisfies both bounds) | 0.22 |

- Part A's form works because Part A measured at 0.0125.
- Moving the same form to `0.05/m` without raising R makes P0-B stop on a correct reference most
  of the time.
- Stopping is the plan's remedy ("a plan revision, not a run").
- The rule is also applied per member, per reference and per law: "each per-node member", the
  cumulative member, and the bands on LB0, LB3, LB5 and LB6. The chance that some exact member
  fails compounds.
- For bands, `m` is about 200 (2.7), so `alpha'` is about 2.5e-4. That gives an expected count
  of 2.5 in 10,000 data sets, and no count passes.

**Fix.** Separate what is gated from what is recorded.

- Gate the family-wise rate under the shipped rule at 0.05 ("any finding"), as Part A's S2 and
  B2 do. Its count is large.
- Gate the cumulative member's rate at one resolvable level:
  - 0.0125, as Part A's P0-d, at R = 10,000 (pass probability 0.997); or
  - `0.05/m` with R raised: an exact reference passes with probability 0.98 at R = 40,000 for
    `m = 20`, and 0.98 at R = 60,000 for `m = 30`.
- Record the per-node members' and the bands' per-row rates without a gate.
- State how many gated rates the stop rule reads, and the family-wise chance that a correct
  reference passes all of them.

### M2. The independent-increment redraw is conservative by about half on a steep-propensity law, and LB3 as defined pushes the pilot there (2.3, 5.1 LB3, 5.2 (a))

**Problem.** 2.3 picks the redraw because the chi-square over-rejects at the tail and the redraw
"stayed at or below it". The plan's own table shows 0.0010 at 0.0025, which is 0.4 of nominal and
sits on its own floor of `0.4 alpha'`. I measured it on more data sets.

**Evidence.**

`probe_tail.py`, B1's heavier law: `beta_1 = 2.5`, `beta_0 = -0.3`, 99th percentile 22, 20,000
data sets, 799 draws. Rate / nominal, with 99% intervals:

| alpha | chi-square | redraw |
| --- | --- | --- |
| 0.05 | 0.84 (0.77-0.91) | 0.78 (0.71-0.86) |
| 0.0125 | 0.91 (0.76-1.07) | 0.58 (0.46-0.72) |
| 0.005 | 1.33 (1.05-1.66) | **0.41 (0.26-0.61)** |
| 0.0025 | 1.76 (1.32-2.30) | **0.50 (0.28-0.82)** |

`probe_lb3.py`, heavy weights from a low intercept: `beta_0 = -1.5`, `beta_1 = 1.2`, 99th
percentile about 80, 12,000 data sets:

| alpha | chi-square | redraw |
| --- | --- | --- |
| 0.05 | 1.02 | 0.94 |
| 0.0125 | 1.28 | 0.98 |
| 0.005 | 1.45 | 1.02 |
| 0.0025 | 1.67 (1.12-2.37) | 0.87 (0.49-1.41) |

What the two runs show:

- The redraw's conservatism follows steep propensities (scores near 0 and 1), not the size of
  the weights. On the low-intercept law it is near nominal at every level.
- On the steep law it fails 5.2's floor. It also costs detection, which 5.3's LB1 and LB4 cells
  then pay.
- The chi-square fallback is liberal at the tail, at 1.67 to 1.76 times nominal on both laws.

LB3 is "LB0 with `beta_1` raised so that the 99th percentile ... exceeds 50". Raising `beta_1`
cannot reach 50. `lb3_weights.py`, at `beta_0 = -0.3`, gives these 99th percentiles:

| `beta_1` | 99th percentile |
| --- | --- |
| 0.6 | 16 |
| 1.2 | 21 |
| 1.8 | 22 |
| 2.5 | 23 |
| 3.5 | 20 |
| 5.0 | 15 |

Lowering `beta_0` does reach the target: `beta_0 = -1.0, -1.5, -2.0` give 48, 83 and 172.

An implementer who follows the plan's text raises `beta_1` into exactly the steep regime where
the redraw is conservative, misses the target, and stops P0-B.

**Fix.**

- Define LB3 by `beta_0`, named as the P0-B constant. That is the heavy-weight law, where the
  redraw is near nominal.
- Add the steep law (`beta_1 = 2.5`) as a recorded, ungated size row.
- Decide now what ships if the redraw is conservative on a law, instead of "a plan revision".
  One way is to apply the floor only at LB0 and LB3, ship the redraw with its measured rate on
  the steep law printed, and size the LB1 and LB4 detection cells at the redraw's measured power.
- Replace 2.3's "stayed at or below it" with the measured ratios.
- The docs line "a redraw of each step's label from its fitted law, holding the earlier weight
  fixed" should say it is conservative where scores approach 0 or 1.

### M3. LB4 as described cannot separate, so the cumulative member's "what it adds" stays untested, and the unit-weights control has no derived verdict (5.1 LB4, 5.3)

**Problem.** LB4's node score is "the follower mean of the propensity within coarse cells of
`L_t`, ... chosen so that the coarsening error correlates with the earlier weight". With LB0's
dynamics, `L_2 = 0.5 L_1 + 0.7 A_1 + e`. The error `g_2(L_2) - s_2(cell)` then correlates with
`M_1 = 1/g_1(L_1)` only weakly, through `L_2`.

**Evidence.** `lb4_construct.py` computes population moments on 2-4 million rows, with ten groups
of `Omega`, the null-form `V`, `n = 2000`, and chi-square power at `0.05/20`. The node-2 member's
means are exactly 0 by construction in every case.

| `beta_1` | cells | noncentrality, shipped | power | noncentrality, unit weights |
| --- | --- | --- | --- | --- |
| 1.2 | 1 (a constant score) | 8.3 | 0.12 | 3.1 |
| 1.2 | 2 | 1.2 | 0.007 | 0.2 |
| 1.2 | 3 | 0.5 | 0.004 | 0.1 |
| 2.0 | 1 | 10.3 | 0.18 | 6.3 |
| 2.0 | 2 | 1.5 | 0.009 | 0.7 |
| 3.0 | 1 | 11.5 | 0.23 | 8.5 |
| 3.0 | 2 | 1.9 | 0.010 | 1.1 |

- At any real coarsening (2 or more cells), the cumulative member reads at size.
- At a constant score (which X130's slope cannot even test), its power is at most 0.23.
- No P0-B constant is named for LB4 (5.1 allows only named constants), so P0-B cannot tune it.

The 4.6(a) witness works for a different reason. Node 2's propensity depends on a variable that
node 1's weight also depends on (the shared `L`), and the node-2 score omits it. Its continuous
analogue separates. `lb4_lagged.py` makes node 2's propensity also read the lagged `L_1`
(coefficient `c`), with score `E[g_2 | L_2, A_1 = 1]`. The per-node moments are then 0 in every
group of the score:

| c | noncentrality, shipped | power | noncentrality, unit weights | power |
| --- | --- | --- | --- | --- |
| -1 | 14.1 | 0.33 | 3.7 | 0.03 |
| -2 | 54.4 | 0.998 | 16.9 | 0.45 |

**The unit-weights control** (5.3: "its moment differs from the shipped form's there: the
shipped form rejects at a higher rate") does not follow from the moments.

- On 4.6(a)'s own law, the moments differ (+0.1452 against +0.1016), but the noncentralities are
  identical.
- The weight `M_{k-1}` is constant within each `Omega` group there, so it scales `m` and
  `sqrt(V)` alike. Per unit: 0.0481 and 0.1123 in both forms.
- The ordering holds on the lagged LB4 (54 against 17), but on a law-specific basis.

**Fix.**

- Redefine LB4 as the lagged construction. Node 2's true propensity reads `L_1`, or a shared
  baseline covariate. The learner is flexible in `L_2` and interacted with `A_1`, so it is
  calibrated on followers, and it omits `L_1`. Name `c` as a P0-B constant, with a target power.
- Note that X130's history test will flag this law. LB4 claims only that the per-node members
  read at size.
- Have P0-B (b) check the per-node members' size on the learned (not exact) projection.
- State the unit-weights cell's expected verdict from the noncentralities P0-B measures, not from
  "the moment differs". Or demote the cell to a descriptive comparison: unit weights are a valid
  test at the truth, so the cell is not a mutation that must fail.

### M4. 2.7's per-exposure work count saves nothing, so the over-time bands default to `normal_large` at ordinary `n`, where Part A measured that reference failing (2.7, 5.3)

**Problem.** 2.7 replaces Part A's `6 B n m` with `sum_e 6 B n_e m_e`. Since `n_e <= n` and
`sum_e m_e = m`, this is at most `6 B n m`. The change only drops attrited rows.

On the plan's own example, the call is above `_WORK_CAP = 6e10` (`_balance_bands.py:64`):

- Rows: 69 confounding rows (1, 2 and 4 strata times 7, 9 and 11 covariates) and 138 censoring
  rows (2, 4 and 8 strata), so `m = 207`.
- Draws: `B = 800 m = 165,600`.
- At `n = 2000`: `6 B sum_e n_e m_e` is about `4e11`, and the cap allows `B` of about 24,000,
  which is below `200 m = 41,400`. So `default_draws` returns `None`
  (`_balance_bands.py:307-330`), and the reference is `normal_large`.
- At `n = 1000` the count is still about `2e11`.

Part A accepted `normal_large` only because it runs at `n >= 5e7/m^2` (plan.md, the "fallback"
paragraph; B2N at `n = 1e5`). At `n = 2000`, Part A measured the null-form normal's family rate
at 0.054 to 0.061 over four rows at 0.0125, with skewness 0.45 to 0.72 (plan.md, "Why not a normal
reference"). Over time it would run at `n = 1000` to 4000 and `alpha/(2m)` of about 1.2e-4.

So the "exact" redraw of 2.7 would rarely run, and the 5.3 fallback cell is conditional
("if P0-B finds it common"). B1-M2 point 1 is unresolved.

**Evidence.** The cost really is per stratum. Each row reads only its own stratum's rows
(`_cells`, `balance_time.py:607-667`: `inside = read & (strata == stratum)`). So one draw at
exposure `e` costs `6 n_e p_e` per contrast, with `p_e` the covariate count, not `6 n_e m_e`.

On the same example:

- `sum_e n_e p_e` is `2000 * (27 + 27) = 108,000`, so `6 B * 108,000` is about `1.07e11`.
- The cap then allows `B` of about 92,600, which is at least `200 m = 41,400`. So redraws run.
- At `n = 1000` the full `B` fits within the cap.

**Fix.**

- Define the work count per stratum: `sum_e 6 B K_e n_e p_e`, with `K_e` the contrasts.
- Recompute the example in 2.7.
- Make the fallback band cell unconditional at the declared `n`, because clustered over-time
  fits take the normal reference at every `n` (as Part A's B2C).
- State the `normal_large` rate the docs will quote at the `n` where it can still run.

## Minor findings

- **m1. 1.1 item 4's regeneration list is inaccurate (M5).**
  - **The cells are misnamed.** The X130 Part C cells that read the critical value are the
    `__slope` cells (`longitudinal_slope`: P-ok-SDR, P-ok-SL, P-overfit (gated), P-ok-SDR-SL,
    P-overfit-last, and the K3 control; `longitudinal_history`: `P-ok__slope`, `P-gSL__slope`,
    `P-gdrop__slope`). The `c1_*_slope_*` summary rates also read it. There are no `__rule`
    cells, and the `oracle__family` cells are the history family, which does not move.
  - **The blip cells do not exist.** `learner-assessment-families` has laws S, CS and L1 and no
    blip pipeline. Blip's calibration family is pinned only by unit tests
    (`tests/unit/test_learner_assessment_families.py:1083`, `:1095`), which this PR rewrites.
  - **The regeneration mechanism does not exist.** `--reuse-subject` is not an option of
    `tests/canonical/learner_assessment_longitudinal/regenerate.py`. `property-replicates.parquet`
    stores only `rejected`, not the slopes, so the slope and history keys must be refit. That
    includes P-ok-SDR's 4,000 SDR fits, and every `learners(checks=("calibration",))` call now
    runs member redraws. Give the cost, or store the slopes and SEs so that a later family change
    recomputes flags without refits.
  - **The harness should not reimplement the count.** Have `_slope_reading` read the family size
    from the check (expose it in `values`) instead of reimplementing the label-free count.
  - **Gate risk is low.** The measured rates are 0.000-0.005 or 1.000, and K3 (0.535) must
    already fail separation.
  - **Part A left the same staleness.** `_learner_assessment_families_cells.py:94` computes the
    critical value from slopes alone, but on law L1 (a point fit) the library has used
    `slopes + members` since Part A (`_learner_assessment.py:941-944`). The L1 `__slope` cells
    (diagnostic) are stale. `_learner_assessment_cells.py:94` has the same line. Fold these into
    the brief or open a separate item.
- **m2. The small-strata threshold is below what a finding needs (2.7).** At 5 expected rows a
  group, a draw leaves fewer than two rows with probability about `e^-5 (1 + 5)`, which is 0.04.
  Those draws count in both tails, so such a row's p-value is never below about 0.04, while the
  finding threshold is `0.05/m`, about 2.5e-4. The row cannot be a finding, but it enlarges
  everyone's family.
  - Set the threshold from `m`, so that `P(group < 2)` is below `alpha/(4m)`. That is about 12
    to 15 expected rows at `m = 200`.
  - State that the family is the set of score-eligible rows, and that a row whose observed group
    is too small counts in the family with no finding. Part A counts "rows with a finite SMD"
    (`_balance_bands.py:19`), which depends on the labels over time.
- **m3. The swapped-arm and post-label controls in 5.3 need "observed statistic only".**
  - If the swapped arm `1/(1-s)` is applied in both the statistic and the redraw, the draws
    reproduce its bias and it is invisible. Part A rev 13.3 restated M1 as a seam control for
    exactly this reason.
  - If the post-label groups are recomputed from each draw's labels, the redraw reproduces that
    bias too.
  - Say that both mutate the observed statistic, with the reference unchanged, and call them
    seam controls.
- **m4. 4.6(d)'s bounded-prefix mutation cannot differ on the witness law.** The smallest
  cumulative score there is `0.3 * 0.62 = 0.186`, above the 0.01 lower bound. The mutation's
  exact moments equal the shipped ones, which breaks section 4's rule that every control asserts
  a different exact value. Use a bound that binds (for example a lower bound of 0.25, which
  moves the `L = 0` path) and list its exact moments.
- **m5. No P0-B budget (B1-M4.1 asked for one).** 5.2 (a) alone is 10,000 data sets on each of 4
  laws, with engine fits and `B = 400 m` redraws over about 10^4 pairs. Under M1's fix, R rises
  to 40,000 or more for the cumulative gate. Give CPU hours and placement, as Part A's briefs do.
- **m6. Test 4.10's "equal the exact conditional law's"** cannot hold at a finite `B`. Either
  compare within a stated Monte Carlo tolerance at a large `B`, or assert through a seam that
  enumerates the `2^rows` draws.

## Nits

- **n1 (2.3).** "The treatment step, then the censoring step, then the competing step (the order
  of `_cumulative_with_unbounded`, `sequential.py:526-534`)": that function multiplies only
  `treatment` and `censoring`. On eliminating data, `censoring` already holds the product with the
  competing factor (`sequential.py:412-414`). Say that the member splits the stored composite into
  two steps.
- **n2 (4.6 (b)).** `E[Delta_k Delta_l]` is 0 under any stratifier. What the post-label stratifier
  breaks is the indicator-weighted term `E[Delta_k 1_k Delta_l 1_l]`. Assert that one.
- **n3 (2.5).** `fit_fold_mechanisms` refits each outer fold's mechanism on its training rows
  (`sdr.py:453-470`), so it agrees with `result.mechanism` on held-out rows only for a
  deterministic learner and untuned plans. Test 4.11 should cover a seeded randomized learner,
  and the plan should say now which array the member reads when the two differ. A test cannot
  choose that at run time.

## Code anchors checked

`_balance_bands.py:64, 74, 307-330, 426-429, 691-760`; `balance_time.py:607-667, 893-905,
966-1040`; `_weight_calibration.py:120, 125-127, 674, 773, 867-884`; `_weight_refusals.py:90-104`;
`nuisance.py:849-860`; `_learner_assessment.py:900-1010`; `collaborative.py:882-902, 2406-2475`;
`sequential.py:395-430, 484-535, 1538-1548, 1600-1636`; `regimen.py:1136-1146`;
`sdr.py:44-53, 453-560`; `ipsi.py:572-578`; `tests/studies/_learner_assessment_longitudinal_cells.py:96-114, 221-233`;
`tests/studies/learner_assessment_longitudinal_properties.py:100-120, 424-510`;
`tests/canonical/learner_assessment_longitudinal/properties.csv`.
