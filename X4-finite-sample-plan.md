# X4-finite-sample plan: the `both_correct__n_2000` cell of `longitudinal-sdr`

Rev 2, 2026-11-11. Planner: Opus (high). Code at cleverly-tmle `3fa0ff10` (origin/main).
Rev 1 was reviewed in `reviews/x4-finite-sample/plan-review.md` (verdict "implement after
fixes": 1 BLOCKER, 1 MAJOR, 6 MINOR). Section 11 maps every finding to its fix. Rev 1 is kept at
`/tmp/claude-0/x4probe/plan-rev1-backup.md` on the planning VM.

Probe scripts and outputs are in `/tmp/claude-0/x4probe/` (planner) and `/tmp/claude-0/x4review/`
(reviewer). They are not committed. Rev 1 used `current.py`, `verify.py`, `search.py`,
`describe.py`, `pilot.py`, `pilot_b.csv` (`both_correct` at 4,800), `pilot_b2.csv` (`P_C` at
4,800) and `pilot_a.csv` (the route (a) law only). Rev 2 added `tails_all.py` (the study-wide
tail sizes, `tails_all.log`), `timing_all.py` (seconds per draw of every fit set,
`timing_all.log`), `weighted_probe.py` with `weighted_2400.csv` and `weighted_2000.csv`, and
`passprob2.py` (every new gated cell's pass probability, `passprob2.log`). No library code
changes.

## 1. Summary

The red cell is a design error of the study, not an estimator defect. On the family law the
cell's n of 2,000 sits below the exact-law tail size of its own quantity ($n_\kappa$ = 2,326), so
under the project's Wald-regime rule (X39, `WALD_REGIME_FACTOR` 2) its Wald coverage is a
reporting reading, not a gated claim.

Rev 2 applies the rule the way X39 applies it, and applies it to the whole study:

1. **The n = 2,000 fit sets stay**, on their committed labels and seeds, with their verdicts
   computed exactly as now. Their bias clause and reported-error screen are gated claims; their
   coverage clause becomes a reporting clause because n < 2 $n_\kappa$.
2. **Two gated coverage cells join**: `both_correct__n_4800` and `P_C__n_4800`, 1,600
   replications each, on the unchanged law.
3. **One gated calibration cell joins** under the same rule study-wide:
   `weighted_calibration/selection_weighted_n2400__correctly_specified`, 5,600 replications, with
   its two derived controls. The weighted cell at n = 2,000 sits at 0.86 of twice its tail size
   ($n_\kappa$ = 1,159). Every other computable Wald cell of the study already meets the rule.
4. **Published end state of `both_correct__n_2000`: it stays red.** The rerun redraws its
   committed seeds, so it reproduces its coverage of 0.911 up to library rounding. It stays in the
   red-cell ledger and on the study page, re-read as `reporting, below the tail size`, under the
   owner `X39-below-tail-size`, generalised from one long-horizon row to every Wald row or cell
   below its tail size. This is exactly how X39 publishes its own below-tail-size row
   (section 5). The `X4-finite-sample` owner retires, because the tail-size diagnosis replaces its
   reading (`finite-sample, shared with LTMLE`). What the fix changes is that the study then
   carries a gated, in-regime coverage claim for the same quantity, and the red row becomes a
   documented reporting reading rather than an unexplained failure. The project owner asked for
   "the red row" to be fixed; he must be told plainly that it will still read red (open
   question 1).

The three new gated cells pass together with probability **0.956** at the declared budgets
(section 4.3). The study goes from 56 to 61 verdicted cells. If every new cell passes it publishes
59/61, with `both_correct__n_2000` (reporting, below the tail size) and the band
(`band-finite-sample`) red.

## 2. The diagnosis, verified

Every number below was recomputed (`current.py`, `verify.py`) and reproduced by the reviewer.

| quantity | value |
| --- | --- |
| always-path cell W=1, A1=1, C1=1, L2=1, A2=1, C2=1 | probability 0.5 x 0.25 x 0.75 x 0.25 x 0.25 x 0.25 = 0.001465, so 2.93 rows at n = 2,000 |
| its inverse weight | 1 / (0.25 x 0.75 x 0.25 x 0.25) = 85.3 |
| its share of the EIF variance | p w^2 Q(1-Q) = 0.001465 x 7,282 x 0.1875 = 2.00 of 7.40, so 27% |
| draws where that cell carries no within-cell variation (empty, one row, or all Y equal) | 528 of 1,000 diagnostic draws (analytic 0.538); SDR coverage 0.835 there, 0.979 in the other 472 |
| the same split, finer (reviewer) | empty 50 draws, coverage 0.860; one row 149, 0.805; two or more rows all Y = 1, 17, 0.647; all Y = 0, 312, 0.856; mixed 472, 0.979 |
| registered cell, coverage by SE quartile | 0.824, 0.856, 0.976, 0.988; corr(estimate, SE) 0.285 |
| same at n = 8,000 | 0.892, 0.988, 0.972, 0.948; coverage 0.950 |
| empirical SD over EIF SD | 0.0687 / 0.0608 = 1.13 at n = 2,000; 0.0309 / 0.0304 = 1.02 at n = 8,000 |
| kappa of the contrast's EIF | 146.36, $n_\kappa$ = 2,326 (arms: never 1,484, always 5,853) |
| $n_\kappa$ of each pattern's exact-law curve | both_correct 2,326; P_A 84; P_B 150; P_C 1,572; P_D 730 |
| $n_\kappa$ of the controls' curves | node-2 both-wrong 190; LTMLE P_D 623 |
| x4 diagnostic | SDR and LTMLE both cover 0.903 on the same 1,000 draws |

**Mechanism (reworded for MINOR 3).** In about half the draws the always-path cell carries no
within-cell variation: it is empty, holds one row, or holds rows whose outcomes are all equal. A
cell with two or more equal outcomes gets a fitted value equal to those outcomes, so its residual
is zero. An empty or one-row cell is absent from the training folds of its held-out row, so
`CellMeans` falls back to the training mean (`tests/discrete_law_longitudinal.py`, `CellMeans.fit`,
`default_`). In every case the cell adds none of its own variance to the plug-in influence-curve
variance, which drops the 27% that cell carries. The estimate and its SE then move together, and
the SE collapses when the error takes the sign of the cell's outcomes (the finer split above). The
n = 2,000 cell is below even $n_\kappa$; the n = 8,000 cell is at 3.4 $n_\kappa$ and covers 0.950.
P_C at n = 2,000 sits at 1.27 $n_\kappa$ of its own curve and 0.86 of the contrast's; it passed at
0.933, but its lowest SE quartile covers 0.840. The diagnostic's overall bias is -0.0024 +/- 0.0022,
so the registered cell's bias interval just excluding 0 (lower end 1.1e-5) reads as chance.

## 3. Routes weighed

| route | what changes | merit | verdict |
| --- | --- | --- | --- |
| (a) new family law, quarter-grid search with the tail criterion | all 11 fit sets, the controls' limits, the design test | in-regime cells at n = 2,000, but the search lands on milder laws: the best laws cut the largest inverse weight from 85 to 42.7 or 14.2 | rejected: it weakens the law (AGENT-BRIEF never-game list; X39 rev 4: "no law is weakened") |
| (b) rev 1: retire the n = 2,000 exact-ratio cells, add n = 4,800 | two cells leave, two enter | in-regime gated cells | rejected by review (BLOCKER 1): a below-tail-size row leaves while its in-regime twin enters, which is "dropping/relabelling cells" on the never-game list, and X39 keeps such rows published |
| **(b') X39 as written: keep the n = 2,000 cells as reporting cells, add in-regime gated cells, study-wide** | three fit sets join (two SDR, one weighted); no cell leaves; no committed cell's verdict rule changes | the X39 precedent exactly (section 5); outcome-blind; every committed reading stays published | **recommended** |
| (c) estimator-side small-sample correction | the SE of `SDR` | no correction fixes this without changing the estimator or its learner (below) | rejected |
| more replications at n = 2,000 | R | the true coverage near 0.91 is the problem, not its resolution | rejected (buys budget) |
| a wider gate, or coverage dropped from the n = 2,000 verdict | margins or the verdict rule | turns a red row green after its verdict | rejected (section 5) |

**Why (c) cannot help (reworded for MINOR 3).** The correct outcome regression in this cell is
the test's saturated `CellMeans`. When the always-path cell carries no within-cell variation,
every plug-in variance reads none of that cell's variance: the empirical IC, the Bernoulli
$\hat Q(1-\hat Q)$, and the substitution or targeted variance estimators of Tran et al. (2023),
which plug in the fitted $w^2 Q(1-Q)$. A nonparametric bootstrap resamples the same cell and also
misses it, and the project licenses no bootstrap for a cross-fitted fit (X20). Shrinking the cell
mean changes the point estimate and is a learner choice, not an `SDR` property. A warning keyed to
an estimated tail size would be blind in exactly these draws, because the empirical IC kurtosis
also misses the cell. A mechanism-only diagnostic (n times the smallest estimated path
probability) would see it, but it is a separate feature that would not close the cell; section 10
lists it as an optional follow-up.

## 4. Feasibility

### 4.1 The rule, study-wide (MAJOR 1)

**Rule.** A cell gates a Wald interval (its coverage, and for a calibration positive its SE-ratio
band) only when its n is at least `WALD_REGIME_FACTOR` (2) times $n_\kappa$. $n_\kappa$ is X39's:
the larger of $n_\kappa$ of the quantity's EIF and $n_\kappa$ of the cell's own exact-law limit
curve, with `C_KAPPA` 0.25 (`tests/long_horizon_sampling_sd.py:kappa`, `n_kappa`;
`tests/long_horizon_design.py:Tail.n_kappa`). For a fit whose nuisances are all correct the own
curve is the EIF, so only the misspecified SDR patterns add a second curve. Below the rule the
cell's Wald clauses report. Where a committed cell sits below the rule, an in-regime gated cell
of the same quantity and law joins at the least multiple of `WALD_GATED_STEP` (400) at or above
2 $n_\kappa$. Bias clauses, the union-model SE screen and controls are not Wald validity claims,
so the rule does not move them.

**Every exact-law Wald-verdicted cell** (`tails_all.py`, reproducing the reviewer's `tails.py`
and `tails2.py`; the null curve is `law.weighted_eif(STATIC, ones, base=NULL_PROBS)`):

| cell | $n_\kappa$ | n | n / (2 $n_\kappa$) | rule |
| --- | ---: | ---: | ---: | --- |
| `interval_calibration` static | 346 | 2,000 | 2.89 | gated |
| dynamic | 144 | 2,000 | 6.94 | gated |
| survival_h2 | 612 | 2,000 | 1.63 | gated |
| competing_h2 | 600 | 2,000 | 1.67 | gated |
| policy_mix | 213 | 2,000 | 4.69 | gated |
| msm_identity (duration) | 379 | 2,000 | 2.64 | gated |
| msm_logit (duration) | 394 | 2,000 | 2.54 | gated |
| `root_n_and_efficiency` static at 1,000 / 2,000 / 8,000 | 346 | 1,000 to 8,000 | 1.45 to 11.6 | gated |
| `type_i_error` sharp null | 385 | 4,000 | 5.19 | gated |
| `power` static | 346 | 4,000 | 5.78 | gated |
| `simultaneous_coverage` band, largest member `ey_regimen[always]` | 649 | 2,000 | 1.54 | gated |
| `sequential_double_robustness` `both_correct` | 2,326 (EIF and own) | 2,000 / 8,000 | 0.43 / 1.72 | **2,000 reports; 4,800 joins** |
| `sequential_double_robustness` `P_C` | 2,326 (EIF), 1,572 (own) | 2,000 / 8,000 | 0.43 / 1.72 | **2,000 reports; 4,800 joins** |
| `weighted_calibration` `selection_weighted` | 1,159 | 2,000 | 0.86 | **2,000 reports; 2,400 joins** |

The weighted curve is `law.weighted_eif(STATIC, OBS_WEIGHTS, base=SELECTED_PROBS)` under
`SELECTED_PROBS`. Its SD is 3.0457, the study's `NOISE_SD["selection_weighted"]`
(= `weighted.EFFICIENCY_SD["static"]`), so it is the curve the cell's spread answers to.

The 8,000 cells of `both_correct` and `P_C` sit at 1.72 times twice $n_\kappa$ and stay gated. The
bias-only patterns (`P_A`, `P_B`, `P_D`, curves 84 to 730) and the two controls (190, 623) gate no
Wald interval.

**Cells the guard cannot compute, and why.** The guard names these with their reasons:

| cell | why no exact $n_\kappa$ |
| --- | --- |
| `interval_calibration/mtp_up__correctly_specified` | continuous-dose law of `longitudinal-mtp`; its bound is a quadrature, and the EIF has no finite support to take a fourth moment over |
| `clustered_calibration/clusters_200__known_ratio`, `clusters_20__known_ratio` | latent-cluster law with misspecified GLM outcome regressions; the unit is the cluster, the limit curve has no exact form, and the study states no bound (`NOISE_SD` is a probe value) |
| `crossfit_overfitting/cross_fitted_sdr` | `make_longitudinal` has continuous covariates and the outcome learner is fully grown trees; no exact curve |

**Why the weighted cell is not exempt.** The rule concerns the Wald interval of a quantity whose
influence curve has heavy tails. Near $n_\kappa$ the relative error of the variance estimate,
$\sqrt{(\kappa - 1)/n}$, reaches `C_KAPPA`, and the factor 2 is the project's fixed margin above
that. Fixed observation weights change the curve (it is the weighted EIF under the selected law),
not the argument. Under selection the kurtosis rises from 22.6 (static, unweighted) to 73.4, which
is exactly the case the rule targets. So option (ii) of the review has no sound theoretical
footing, and rev 2 takes option (i). The 2,000 probe agrees: on 4,000 fresh draws the weighted cell
covers 0.931 (section 4.2), whose 99% interval at R = 4,000 would end near 0.921, at the edge of
the 0.92 band floor.

**Why a step of 400 (MINOR 1).** X39 rounds on a 4,000 step (`tests/long_horizon_design.py:STEP`)
because its sizes run from 4,000 to 128,000. Here that step would give 8,000 for both SDR cells,
collapsing them onto the existing large cell, and 4,000 for the weighted cell, 1.73 times its
2 $n_\kappa$. The step is the coarsest that keeps every gated n within 5% above 2 $n_\kappa$, so
each cell stays as hard as the rule allows: 4,800 is 1.032 times 4,652 and 2,400 is 1.035 times
2,318. A step of 200 gives the same two sizes; a step of 1,000 would give 5,000 and 3,000 (1.075 and
1.29). 400 is also 80 rows per outer fold. It is pinned as `WALD_GATED_STEP`, and the guard asserts
that each gated n is the least multiple of it at or above 2 $n_\kappa$, so the step cannot move per
cell.

| new gated cell | $n_\kappa$ | 2 $n_\kappa$ | n | note |
| --- | ---: | ---: | ---: | --- |
| `sequential_double_robustness/both_correct__n_4800` | 2,326 | 4,652 | 4,800 | always-path cell 7.0 rows; no within-cell variation with probability 0.177 (0.538 at 2,000) |
| `sequential_double_robustness/P_C__n_4800` | 2,326 | 4,652 | 4,800 | same law |
| `weighted_calibration/selection_weighted_n2400__correctly_specified` | 1,159 | 2,318 | 2,400 | with `__shrunken_se_control` and `__noise_control` derived from it |

### 4.2 Pilots on probe streams

The SDR pilot drew `sdr_law.sample(n, 300_000 + r)` with `sdr_family_fit` exactly as the study
fits. The weighted probe drew `weighted.sample(law.PROBS, n, 400_000 + r)` with `weighted_fit`
exactly as the study fits. Raw sampler seeds of 100,000 and above are the study's design-probe
range (`DESIGN_PROBE`); declared streams are `stream_seed` hashes and cannot meet them in
practice.

| cell | draws | coverage | SE ratio | bias / SD | coverage by SE quartile |
| --- | ---: | ---: | ---: | ---: | --- |
| `both_correct`, n = 4,800 | 2,000 | 0.942 | 1.005 | -0.012 | 0.842, 0.978, 0.980, 0.968 |
| `P_C`, n = 4,800 | 2,000 | 0.9475 | 0.986 | 0.011 | 0.888, 0.974, 0.988, 0.940 |
| `selection_weighted`, n = 2,400 | 8,000 | 0.937 | 0.985 | 0.013 | 0.854, 0.965, 0.963, 0.966 |
| `selection_weighted`, n = 2,000 (cross-check, not proposed) | 4,000 | 0.931 | 0.974 | -0.005 | 0.829, 0.954, 0.965, 0.976 |

The weighted root-n spread at 2,400 is 3.179, 1.044 times the bound 3.0457; the cell claims no
efficiency ratio. The committed weighted cell read coverage 0.9378 and SE ratio 0.996 at
n = 2,000 (`DESIGN_PROBE` before it: 0.933 and 0.964 on 1,500 draws).

### 4.3 Pass probabilities and replicates

**The rule (design review, MAJOR 1).** Each new count is the smallest multiple of 400 at which
the three new gated cells pass together with probability at least 0.95, and one step of 400 less
on either count, with the other held, falls short. This is the sizing rule of the sibling design
tests (`test_categorical_incremental_design.py`, `test_longitudinal_repeated_crossfit_design.py`).
`tests/unit/test_longitudinal_sdr_design.py` computes every number in this section from the pilot
counts (`COVERAGE_PILOT`: 1,884 of 2,000, 1,895 of 2,000 and 7,496 of 8,000) and asserts the rule
(`test_the_new_gated_replications_follow_the_sizing_rule`).

**SDR cells.** The coverage clause passes when the 99% Clopper-Pearson lower bound is at least
0.90: at least 925 of 1,000, 1,380 of 1,500, or 1,835 of 2,000 covered. Probabilities average the
binomial pass over a Jeffreys posterior for coverage from the pilot.

| R per SDR cell | `both_correct` 4,800 | `P_C` 4,800 |
| --- | --- | --- |
| 1,200 | 0.9857 | 0.9979 |
| **1,600** | 0.9967 | 0.9997 |
| 2,000 | 0.9989 | 0.9999 |

The bias clause needs $|\bar b| / SD \le 0.25 - 2.576/\sqrt R$ (0.186 at R = 1,600); the pilots
read 0.012 and 0.011, so it passes with probability above 0.9999. The SE screen is (0.1, 10).

**Weighted cell.** The positive passes when the 99% bootstrap interval of its SE ratio lies in
(0.93, 1.07) and the 99% Clopper-Pearson interval of its coverage lies in (0.92, 0.98) (checked:
the committed 3,751 of 4,000 gives 0.9273 to 0.9472, as published). Each derived control passes
when its SE-ratio interval lies wholly below 0.93. The coverage clause binds: at a true coverage of
0.937 the interval's lower end must clear 0.92. The design test averages the coverage clause over
a Jeffreys posterior from the 8,000 probe draws. It reads the SE clause by a normal approximation
(MINOR 6): the estimate's SD is $r / \sqrt{2(R - 1)}$, and the true ratio is itself normal about
the probe's 0.985 with the probe's own sampling SD (0.0078), so the pool's ratio is not taken as
the truth. The controls read the same approximation at 0.70 x 0.985 (shrunken) and
0.985 / sqrt(1 + 1/1.044^2) (noise), and pass with probability 1.000 at every R below.

| R, weighted 2,400 | coverage clause (Jeffreys) | SE clause (normal) | weighted cell | family-wise, with both SDR cells at R = 1,600 |
| --- | ---: | ---: | ---: | ---: |
| 5,200 | 0.950 | 0.993 | 0.944 | 0.940 |
| **5,600** | 0.964 | 0.995 | 0.959 | **0.956** |
| 6,000 | 0.971 | 0.997 | 0.968 | 0.965 |

With the weighted cell at 5,600 and the SDR cells one step down at 1,200, the family-wise pass is
0.944. (The design review's Jeffreys figure of 0.961 at (1,600, 5,600) leaves the SE clause out;
with it the figure is 0.956.)

**Declaration.** R = 1,600 for each new SDR cell and R = 5,600 for the weighted 2,400 cell, by the
rule above. The brief's calibration rule (SE-clause pass probability at least 0.90 under perfect
calibration) holds with 0.99999 at 5,600, also asserted in the design test
(`test_the_weighted_se_clause_passes_under_perfect_calibration`). The larger R is set because the
cell is not perfectly calibrated in coverage (0.937 against nominal 0.95, inside the band) and the
family-wise target is 0.95. R = 4,000, the sibling's count, would fall well short, so it is not
copied. At a true coverage of 0.95 each new coverage clause passes with probability above 0.999,
and at a true coverage below the band's floor a larger R lowers the pass probability, so this
sizing cannot buy a pass. The committed verdicts are inherited (their fit sets redraw the same
seeds), so the family-wise pass probability over the new gated cells is the product: **0.956**.
Rev 2 first declared R = 1,500 and 6,000 (0.967) from a probe grid; the design review found that
off the project's rule, and the counts above replace them before any run.

### 4.4 Route (a) for the record

`search.py` ran the X4 6.8 objective (maximise the smaller control limit at n = 2,000, floor 3)
by hill climbing over all 50 quarter-grid entries, with 8 to 16 restarts per scope. Every law
below keeps all five patterns exact (errors below 5e-15).

| scope of the tail constraint | best min limit | $n_\kappa$ contrast, P_C | largest inverse weight | sparsest regimen cell at n = 2,000 | truth |
| --- | --- | --- | --- | --- | --- |
| none (shipped law) | 4.535 | 2,326, 1,572 | 85.3 | 2.9 rows | -0.0625 |
| contrast and P_C (from the shipped law) | 5.14 | 993, 649 | 42.7 | 5.9 rows | 0.03125 |
| contrast, both arms, all five patterns | 4.89 | 227, 99 | 14.2 | 17.6 rows | 0.0 |

A pilot of the first constrained law at n = 2,000 (1,000 draws, `pilot_a.csv`) read coverage 0.943
for `both_correct` and 0.953 for `P_C`. So (a) is feasible, but only by lightening the law. The
original search script is not in either repository's history.

## 5. How this harness verdicts and publishes a reporting row (BLOCKER 1)

### 5.1 The X39 precedent, read from the code

- **The rule.** `tests/long_horizon_design.py:wald_gated` gates a Wald row only where the gating
  scenario's n is at least `WALD_REGIME_FACTOR * n_kappa`: "Below it the Wald row reports. The
  rule is exact-law and outcome-blind." `GATED_ROWS` and `GATED_CELLS` list the gated members, and
  `tests/unit/test_long_horizon_design.py` fails on a red gated member only. The study publishes
  under `reporting`.
- **A reporting truth row keeps its whole verdict.** The truth harness verdicts every row of
  `performance-tests.csv` on its legs (bias, coverage, SE). The one below-tail-size Wald row that
  missed the floor, `long-horizon-sdr` `sdr_categorical_k5_switch/ey_regimen[switch]` (coverage
  0.9133, n = 72,000 against $n_\kappa$ = 134,244), reads red. It is published in the artifacts,
  it sits in `tests/studies/evidence/red_cells.py:OWNERS["X39-below-tail-size"]`, and
  `REPORTING_TRUTH_ROWS` gives its "fails by" text: "its truth legs; a reporting row, with n below
  the tail size". `test_a_reporting_truth_row_of_the_red_cell_ledger_is_gated_by_no_list` checks
  that no gated list holds it. The roadmap owner row says "Until then the row stays published red
  under `reporting`", and `evidence.md` line 510 counts it in the denominator ("135/136 ... The
  one red row is a reporting row under `X39-below-tail-size`").
- **A reporting property cell declared before its run has no verdict.** The S3 pattern cells at
  4,000 (`tests/studies/long_horizon_properties.py:PATTERN_REPORTING_N`) carry role `diagnostic`,
  publish their statistics with no verdict, and are never red (`red_cells.py` skips the diagnostic
  role; the grid says "reported but not gated").
- **In this module, "reported" coverage means outside the verdict.** `P_A`, `P_B` and `P_D`
  publish coverage that `sequential_double_robustness_verdicts` does not read. A "coverage
  reported" `both_correct__n_2000` built that way would read `passed = bias_equivalent and
  screen`, which is True on the committed rows (`test_the_both_correct_cell_fails_on_coverage_alone`),
  so the cell would turn green.

### 5.2 The treatment rev 2 takes

`both_correct__n_2000` was registered, run and read red. X39's precedent for exactly that
situation (a Wald reading below its tail size, already run, below the floor) is the `switch` row:
it keeps its verdict, reads red, and sits in the ledger as a reporting row with an owner. The
`diagnostic`-role precedent covers only cells declared reporting before their run, and the
"coverage outside the verdict" shape would turn a red row green after its verdict. So rev 2 does
what X39 does:

- **Verdicts unchanged.** `sequential_double_robustness_verdicts` and `_sdr_rule` read the same
  three clauses (bias equivalent, union-model screen, coverage floor) on every exact-ratio cell,
  at 2,000, 4,800 and 8,000. No committed cell's rule changes, so `both_correct__n_2000` stays
  red and `P_C__n_2000` stays green. The weighted 2,000 cell keeps its rule and its pass.
- **"Reporting" is a declared classification, as in X39.** A new properties-module constant
  `BELOW_TAIL_SIZE` names the cells whose Wald clauses report (`both_correct__n_2000`,
  `P_C__n_2000`, `selection_weighted__correctly_specified`), and `WALD_GATED_CELLS` names the
  in-regime Wald cells. The guard (section 8) derives both from the exact law and fails on any
  disagreement. A red on a reporting cell's Wald clause alone reads `reporting, below the tail
  size`; a red on its bias clause or its screen is a gated failure and a defect suspect.
- **The ledger says so.** `red_cells.py:REPORTING_TRUTH_ROWS` becomes `REPORTING_ROWS` (truth or
  property keys), and the property reader uses its text the way the truth reader does. The
  `longitudinal-sdr` entry reads "its coverage floor; a reporting cell, with n below the tail
  size". The long-horizon test keeps its check on the truth keys; a new design-test check asserts
  that each property key is in `BELOW_TAIL_SIZE` and fails on coverage alone.
- **Owner: generalise `X39-below-tail-size`; retire `X4-finite-sample`.** The X39 owner's support
  text already states the general limit ("the Wald interval is not validated below the tail size
  of a quantity", `src/cleverly/_support_rows.py:_LH_SWITCH_LIMIT`). Its reading is the right one
  for this cell, and the `finite-sample, shared with LTMLE` reading does not meet the 2026-10-08
  rule anyway: the coverage interval 0.885 to 0.933 excludes 0.95. One owner per reading keeps
  the ledger honest. The ID stays `X39-below-tail-size` (it names the rule's origin; a rename would
  touch four long-horizon pages for no gain). Its roadmap row becomes a standing record: each held
  row keeps its verdict and stays published red under `reporting`, and the gated claim for its
  quantity is an in-regime row or cell (`both_correct__n_4800` here; for `switch`, a re-declared
  scenario at n of at least 2 $n_\kappa$, still open). Like the X8 owners, it does not gate the
  beta. Keeping `X4-finite-sample` with the new reading is the fallback if the project owner
  prefers not to touch the X39 row (open question 2).

### 5.3 What is published after the fix

| row | verdict | ledger |
| --- | --- | --- |
| `both_correct__n_2000` | red, coverage 0.911 (99% 0.885 to 0.933), bias and screen pass, reproduced from its seeds | `X39-below-tail-size`, "its coverage floor; a reporting cell, with n below the tail size" |
| `P_C__n_2000` | green (0.933), coverage reporting | none |
| `selection_weighted__correctly_specified` (2,000) | green (0.9378, SE ratio 0.996), Wald clauses reporting | none |
| `both_correct__n_4800`, `P_C__n_4800`, `selection_weighted_n2400__*` | new gated cells | none if they pass; section 6.6 if not |
| `six_regimens__simultaneous_band` | red, unchanged | `band-finite-sample`, unchanged |

## 6. Study design for the rerun

### 6.1 Cells

| family | change | verdicted cells |
| --- | --- | --- |
| `sequential_double_robustness` | `both_correct` and `P_C` at (2,000, 4,800, 8,000), R (1,000, 1,600, 1,000); `P_A`, `P_B`, `P_D` at (2,000, 8,000), R 1,000; controls unchanged | 14 (was 12) |
| `weighted_calibration` | labels `selection_weighted` (n = 2,000, R = 4,000) and `selection_weighted_n2400` (n = 2,400, R = 5,600), each with its two derived controls | 6 (was 3) |
| every other family | unchanged | 41 |
| total | | **61** verdicted cells (was 56), plus 3 diagnostic rows |

The family docstring states the three-size layout of the exact-ratio patterns: 2,000 with
reporting coverage (bias and screen gated), 4,800 and 8,000 with the coverage floor gated. The
two-size clause of `P_A`, `P_B`, `P_D` keeps (2,000, 8,000).

### 6.2 Seeds

`_seed(family, label, replicate)` hashes `("property_sample", family, label, replicate)` through
`stream_seed` with the study's `RESAMPLING_SEED`. The new labels (`both_correct__n_4800`,
`P_C__n_4800`, `selection_weighted_n2400`) have never been drawn, so they read fresh streams with
no seed-tag change. The weighted noise control seeds by label
(`stream_seed(STUDY, "efficiency_noise", label)`) and the SE-ratio bootstrap by cell, so both are
fresh too. The committed labels redraw their committed streams. The study seeds stay 20261081 and
2026108101, and `test_no_two_families_share_a_declared_stream` still holds.

### 6.3 Pre-declaration steps

1. **Failure probe, filtered (MINOR 2).** `failure_probe(draws, *, n_jobs=1, start=0)` loops over
   every fit set. Add a keyword `fit_sets: Collection[str] | None = None` (`family/label` keys;
   `None` keeps the whole study) and run it on streams 0 to 1,999 of the three new fit sets only
   (6,000 fits, about 0.12 CPU-h). Record the counts in `FAILURE_PROBE`, and rewrite the
   design-test docstring: the 2026-10 probe covered every fit set declared then; the 2026-11 probe
   covered the three new fit sets. **Record (design review, MINOR 2):** the first 2026-11 probe left
   no log, so it was rerun on 2026-11-11 at `58bba782`:
   `failure_probe(2_000, n_jobs=4, fit_sets=NEW_FIT_SETS)`, 6,000 fits, 130 s wall on 4 cores,
   0 failures in each of the three fit sets. The log and script are `_x4_failure_probe_2026-11.log`
   and `_x4_failure_probe_2026-11.py` beside this plan, and the `FAILURE_PROBE` comment in the
   design test records the command, wall time and counts. The probe reads each fit set's n and
   streams 0 to 1,999, not its replication count, so the later move of R leaves it current.
2. **Probe record.** Add the section 4.2 rows to `DESIGN_PROBE` (a record, not a check), keyed
   `both_correct__n_4800`, `P_C__n_4800` and `selection_weighted_n2400`, and pin the new pass
   probabilities beside `TWO_SIZE_PASS`, checked equal to the values the design test computes.
3. **Declaration commit**, with the study docstring's red-cell route paragraph rewritten
   (section 6.6); push the branch (run guard); then run.

### 6.4 Regeneration scope and compute

The testing strategy allows a targeted rerun only under a fixed design that preserves sample sizes
and cells, and three new fit sets are a design change. The compliant route is a complete Python
regeneration with the committed reference rows:
`python tests/canonical/longitudinal_sdr/regenerate.py --skip-reference`. Its committed fit sets
redraw the same seeds and should reproduce their rows up to library rounding (risk 3).

**Compute** (`timing_all.py`: one core, three timed draws per fit set, times R):

| item | CPU-h |
| --- | ---: |
| committed property fit sets and the band (of which `mtp_up` 3.53, the overfitting pair 0.63) | 5.53 |
| new fit sets: `both_correct__n_4800` 0.034, `P_C__n_4800` 0.035, `selection_weighted_n2400` 0.105 | 0.17 |
| primary scenarios (5 x 1,000 draws, from `timing.csv`) | 0.21 |
| filtered failure probe of the new fit sets | 0.12 |
| **total for the implementer** | **6.0** |
| planning probes already spent (SDR pilots 0.21, weighted probes 0.24, timing and pass simulation 0.03) | 0.48 |

On 4 vCPUs with the harness's memory-capped pools this is about 2 h wall; allow 3 h. Run it once,
last, in the background, saving results in parts. The fast-tier guard adds seconds (exact curves
on finite support), and `test_the_declared_cells_are_the_cells_a_run_publishes` adds three fits.

### 6.5 Comparator and provenance

The family and the weighted cells have no R pairing. `lmtp` 1.5.4 pairs only the five primary
scenarios, and gates G1 and G2 read `discrete_law_longitudinal.py` and `discrete_law_survival.py`
(`tests/canonical/longitudinal_sdr/gates.py`). `--skip-reference` reuses the committed `lmtp`
rows; `extra_artifacts` is empty for this study, so the flag is not refused. No R run, no Docker
phase and no reference or container hash changes, so `tests/canonical/provenance-revisions.md`
needs no row.

### 6.6 Declared red-cell route (in the study docstring before the run; MINOR 6)

- A committed cell whose verdict moves only by library rounding keeps its reading.
- `both_correct__n_2000` red on coverage alone: `reporting, below the tail size`, owner
  `X39-below-tail-size`. Red on bias or screen: defect suspect.
- `P_C__n_2000` or the weighted 2,000 positive turning red on a Wald clause alone: the same
  reporting reading and owner.
- A new gated cell red (`both_correct__n_4800`, `P_C__n_4800`, the weighted 2,400 positive or one
  of its controls): read under the 2026-10-08 rule. It is a finite-sample red only when its
  SE-ratio interval contains 1, its coverage is consistent with 0.95, and the diagnosis finds no
  defect; it then goes to reporting with an owner row declared now (`X4-finite-sample`, reused with
  the reading `finite-sample at twice the tail size`, for any of the three). Any other red is a
  defect suspect, fixed and re-declared. **The rule has already fixed each size, so a red at 4,800
  or 2,400 is never followed by another size move**, and no R, margin, law, learner or seed moves
  after the reading.

**Linear-remainder check.** No interval or estimator changes. `SDR` was screened "not exposed"
(`PLAN-SCREEN-LINEAR-REMAINDER.md`).

## 7. Files the change touches

| file | change |
| --- | --- |
| `tests/studies/canonical_longitudinal_sdr.py` | replace `SDR_SIZES` with per-pattern sizes (`both_correct`, `P_C`: (2,000, 4,800, 8,000); others (2,000, 8,000)) and a named two-size pair; `PROPERTY_CELLS`; `SEPARATE_CALIBRATION["weighted_calibration"]` labels `("selection_weighted", "selection_weighted_n2400")`; the red-cell route paragraph: a dated re-declaration under the 2026-10-07 rule (a Wald reading below its tail size measured the wrong thing for a gated claim), what changed, why, that no committed cell moved, and section 6.6 |
| `tests/studies/longitudinal_sdr_properties.py` | docstring table and rule text (three-size layout, the study-wide rule, the weighted 2,400 label); `WALD_GATED_STEP = 400`, `BELOW_TAIL_SIZE`, `WALD_GATED_CELLS`, `TAIL_SIZE_NOT_COMPUTED` (cell to reason); per-fit-set R (`SDR_GATED_REPLICATES = 1_600`, `WEIGHTED_GATED_REPLICATES = 5_600`); a per-label n for the separate calibration families; `FIT_SETS`; `declared_cells` (per-label n; both weighted labels read the law `weighted`); `TRUTH` and `NOISE_SD` entries for the new label; `_derived_arms` scales the noise by the label's own n, not `CALIBRATION_N`; `sequential_double_robustness_verdicts`, `PROPERTY_GROUPS` and `_sdr_rule` read the per-pattern sizes; `failure_probe` gains `fit_sets` |
| `tests/studies/evidence/descriptions.py` | the SDR `CELLS` loop reads the per-pattern sizes; the 2,000 exact-ratio cells' required text says the coverage clause reports below the tail size; a label entry for `selection_weighted_n2400`. Check every reader that splits a separate-calibration cell on `__`: the new label has no double underscore, by design |
| `tests/unit/test_longitudinal_sdr_design.py` | `FIT_SET_SIZES`; `FAILURE_PROBE` and its scope; `DESIGN_PROBE`; the docstring ("Every number here was fixed before any registered run" gains a dated exception for the 2026-11 re-declaration, MINOR 4); the guard and its witnesses (section 8); the pinned pass probabilities (records) |
| `tests/discrete_law_longitudinal_sdr.py` | docstring only: the tail sizes, and that the exact-ratio cells gate coverage at 2 $n_\kappa$ and report it at 2,000 |
| `tests/diagnostics/x4_both_correct/run.py` | keep (the law is unchanged, so it reproduces); rewrite the docstring as the below-tail-size reading at n = 2,000; add the per-stratum split (empty, one row, two or more all Y = 1, all Y = 0, mixed) as `strata.csv`, re-derived from the seeds with no refit (MINOR 3; a separate table because `reading.csv` is keyed by engine) |
| `tests/unit/test_sdr_shortfall_reading.py` | rename to `test_sdr_below_tail_size_reading.py`; keep `test_the_owned_cells_are_the_red_ones` (owners now `X39-below-tail-size` and `band-finite-sample`), `test_the_both_correct_cell_fails_on_coverage_alone` and the LTMLE-shared test; add a test that rebuilds `strata.csv` |
| `tests/studies/evidence/red_cells.py` | move the `both_correct__n_2000` key from `OWNERS["X4-finite-sample"]` to `OWNERS["X39-below-tail-size"]` and delete the `X4-finite-sample` entry; generalise `REPORTING_TRUTH_ROWS` to `REPORTING_ROWS` and read it for property rows; re-word the comment above the X39 entry |
| `tests/unit/test_long_horizon_design.py` | the reporting-row test reads the truth keys of `REPORTING_ROWS` (filter on `kind`, not assert) |
| `tests/studies/evidence/support_dispositions.py` | remove `X4-finite-sample` from `LIMIT_OWNERS` (line 61), explicitly; re-word the `both_correct__n_2000` `DISPOSITIONS` row (line 713) to `X39-below-tail-size: the Wald interval is not validated below the tail size of a quantity. Coverage of ate_regimen[always vs never] at n = 2,000, below its n_kappa of 2,326, is ...`, with the regenerated endpoints |
| `src/cleverly/_support_rows.py` | re-word the `X4-finite-sample` line of `MEASURED_LIMITS["G23.in_sample"]` (line 2505) to the same text; the band line stays |
| `tests/canonical/longitudinal_sdr/*` | regenerated artifacts and manifest |
| `docs/technical-reference/method-evidence/sequentially-doubly-robust-estimation.md` | regenerate the generated tables (`python -m tests.studies.evidence.document --slug longitudinal-sdr`); rewrite the family paragraph (three sizes, the study-wide tail-size rule, the weighted 2,400 cell), the red-cell section (two red cells: one reporting below the tail size, one band), the "both_correct at n = 2,000" subsection as the below-tail-size reading with the diagnostic's numbers and the stratum split, and the Limits row "two property cells are red" |
| `docs/technical-reference/method-evidence/red-cells.md` | regenerate (`python -m tests.studies.evidence.red_cells`) |
| `docs/technical-reference/evidence.md` (line 509) | "54/56 cells. Two cells are red under `X4-finite-sample` and `band-finite-sample`" becomes "59/61 cells. Two cells are red: `both_correct` at n = 2,000 is a reporting cell below its tail size under `X39-below-tail-size`, and the band is under `band-finite-sample`" (numbers from the run); line 510's X39 sentence stays |
| `docs/technical-reference/method-evidence/validation-grid.md` (line 106) | the count, and the sentences "sequential double robustness in four patterns with two controls" (now: five patterns, the exact-ratio pair gated at twice its tail size, with two controls) and "the `both_correct` cell at n = 2,000 and the band are red as finite-sample limits" (now: the `both_correct` cell at n = 2,000 is a reporting cell below its tail size, and the band is red as a finite-sample limit); `tests/unit/test_method_evidence.py` checks the count (MINOR 4) |
| `docs/roadmap.md` | delete the `X4-finite-sample` paragraph (line 517) and owner row (line 554), unless section 6.6 reuses it; rewrite the `X39-below-tail-size` paragraph (line 520) and owner row (line 555) to hold both rows, with each row's numbers and the standing-record acceptance of section 5.2 |
| `docs/technical-reference/longitudinal-tmle.md` (line 2724) | check that the X39 sentence still reads true (it names the long-horizon row); leave it if so |
| `tests/canonical/clause-bindings.csv` | rerun the `property-differential` job; refresh with `--bindings`/`--write` only if a longitudinal-sdr clause loses its witness or a new cell needs one |
| `tests/prose-report.md` | `python -m tests.prose`, judge each finding, `--update`, record `accepted:` reasons |

Checks: `ruff format` and `ruff check` over the tree, mypy, targeted tests
(`test_longitudinal_sdr_design.py`, `test_sdr_below_tail_size_reading.py`,
`test_red_cell_ledger.py`, `test_long_horizon_design.py -k reporting`,
`test_method_evidence.py -k sdr`, the support-row and disposition tests), the fast suite in the
background, and `nox -s docs`.

### 7.1 Stale `X4-finite-sample` sites at the declaration commit (post-run edits; design review MINOR 1)

The declaration commit moved `both_correct__n_2000` to `X39-below-tail-size` in `red_cells.py`,
deleted the `X4-finite-sample` owner from `CLAIMS` and regenerated `red-cells.md`. These sites
still carry the old owner or reading, nothing ties them to the ledger yet, and the row thread
edits every one after the run (line numbers at `58bba782`):

- `tests/studies/evidence/support_dispositions.py` line 61 (`LIMIT_OWNERS` entry
  `X4-finite-sample`) and line 713 (the `both_correct__n_2000` `DISPOSITIONS` text).
- `src/cleverly/_support_rows.py` line 2505 (the `X4-finite-sample` line of
  `MEASURED_LIMITS["G23.in_sample"]`).
- `docs/roadmap.md` line 519 (the `X4-finite-sample` paragraph) and line 556 (its owner row); the
  `X39-below-tail-size` paragraph (line 522) and owner row (line 557) still name only the
  long-horizon row and must take the SDR row as well.
- `docs/technical-reference/evidence.md` line 509 (the SDR row: counts and the
  `X4-finite-sample` reading).
- `docs/technical-reference/method-evidence/sequentially-doubly-robust-estimation.md` lines 221
  (the red-cell paragraph) and 313 (the Limits row), besides the generated tables.
- `docs/technical-reference/method-evidence/validation-grid.md` line 107 (the count and the
  "finite-sample limits" sentence; section 7's row above).

If a new gated cell is red and the declared route (section 6.6) sends it to `X4-finite-sample`
with the reading `finite-sample at twice the tail size`, the owner must be re-added to `CLAIMS`
in `red_cells.py`, to `LIMIT_OWNERS`, and to the roadmap with the new reading and the new cell's
numbers, not kept from the old text.

## 8. The guard, its witnesses and mutation controls (MINOR 5)

`test_each_wald_cell_gates_only_at_twice_its_tail_size` in the design test iterates over every
verdicted cell that reads a Wald interval (coverage, or a calibration SE-ratio band), taken from
`declared_cells()` so a new cell cannot skip it. For each it computes $n_\kappa$ from a declared
curve map: the EIF on the cell's exact law; for `P_C` also `_exact_fit`'s influence curve; for the
weighted labels the weighted EIF under `SELECTED_PROBS`; for the null cell the EIF under
`NULL_PROBS`; for the band the largest member. It asserts:

1. every cell with n at least 2 $n_\kappa$ is in `WALD_GATED_CELLS`, every cell below it is in
   `BELOW_TAIL_SIZE`, and these two sets plus `TAIL_SIZE_NOT_COMPUTED` partition the Wald cells
   exactly (the four uncomputable cells are named with their reasons);
2. every `BELOW_TAIL_SIZE` cell has a gated twin (same quantity and law) whose n is the least
   multiple of `WALD_GATED_STEP` at or above 2 $n_\kappa$;
3. each property key of `REPORTING_ROWS` for this study is in `BELOW_TAIL_SIZE` and, on the
   committed rows, fails its coverage floor with its bias and screen passing.

The checker is a function of `(cells, BELOW_TAIL_SIZE, WALD_GATED_CELLS)`, so the witnesses call
it on mutated inputs. Each witness must fail under its mutation:

| witness | mutation it catches |
| --- | --- |
| the rule binds on this law: 2,000 < 4,652 for both exact-ratio patterns and 2,000 < 2,318 for the weighted cell, while 2,400 >= 2,318 | a vacuous rule, or a weighted size that does not move |
| dropping the EIF term from the maximum gives 3,200 for `P_C`, not 4,800 | an own-curve-only $n_\kappa$ |
| pinned values: kappa 146.36 and $n_\kappa$ 2,326 (contrast), 1,572 (`P_C` own), kappa 73.39 and $n_\kappa$ 1,159 (weighted), with rtol 1e-9 | a swapped curve, a wrong base law, or a moved `C_KAPPA` |
| moving `both_correct__n_2000` from `BELOW_TAIL_SIZE` to `WALD_GATED_CELLS` (the "gate the n = 2,000 coverage again" mutation) fails check 1 | a below-tail-size cell declared gated |
| removing the weighted 2,400 cell, or declaring it at 2,000, fails check 2 | selective application of the rule |
| a record lists $n_\kappa$ of the bias-only cells and controls (84, 150, 730, 190, 623) and of every gated cell of section 4.1 | (a record, not a check) |

## 9. Order of work

1. Code and design-test changes (section 7, first nine rows); filtered failure probe; probe
   record.
2. Declaration commit; push; `regenerate.py --skip-reference` once, last, in the background.
3. Artifacts commit; generated pages; ledger, support and roadmap re-wording (or the declared
   route of section 6.6 if a new cell is red); prose ledger; checks; independent review of the
   run.

## 10. Risks and open questions

1. **The red row stays red (decision for Eric).** After the fix `both_correct__n_2000` still reads
   red on the study page and in the ledger, re-read as `reporting, below the tail size` under
   `X39-below-tail-size`, beside a gated in-regime cell that is expected to pass. This is the only
   treatment consistent with how X39 publishes its own below-tail-size row. The alternatives turn
   a registered red green after its verdict: retiring the cell (rev 1) is "dropping/relabelling
   cells", and dropping coverage from its verdict makes a test easier to pass; both are on the
   never-game list. If Eric wants no red row at all for this quantity, the only clean route is a
   new law (route (a)), which weakens the law and is also on that list.
2. **Owner (decision for Eric).** Generalise `X39-below-tail-size` to a standing record of every
   Wald row or cell below its tail size (recommended; one owner per reading), or keep
   `X4-finite-sample` with the reading `reporting, below the tail size` and leave the X39 row's
   text untouched.
3. **Regeneration on a newer stack.** A complete Python regeneration is the rule-compliant route
   (about 6.0 CPU-h). A newer stack could move a committed cell near its boundary (`P_C__n_2000`
   lower end 0.910 against 0.90; the weighted 2,000 coverage lower end 0.927 against 0.92). Read
   any change against the stack difference recorded in `generated_with` (the committed run used
   numpy 2.5.4 and scikit-learn 1.9.1). Section 6.6 routes such a move.
4. **Residual shortfall at 2 $n_\kappa$.** Coverage near 0.94 at 4,800 and 2,400 is a real
   finite-sample effect inside the floor and the band; the declared R keep the family-wise false
   red near 4.4%.
5. **The study docstring's "no law or size moves after a verdict."** The declaration cites the
   2026-10-07 red-cell rule and states that no committed cell moved.
6. **Optional follow-up, not in this fix.** A user-facing, outcome-blind sparsity diagnostic for
   longitudinal fits (n times the smallest estimated regimen-path probability, or the largest
   inverse weight over n). File it as a roadmap item only if Eric wants it.
7. **If Eric prefers route (a)**, section 4.4 has the candidate law, its limits and a pilot; the
   rerun becomes all 11 fit sets with a new seed tag, and the weighted cell is handled as here.

## 11. Rev 2 changes

| finding | fix |
| --- | --- |
| BLOCKER 1: rev 1 deleted the below-regime rows, unlike X39 | Sections 1, 3, 5, 6 and 7. The n = 2,000 fit sets stay on their committed labels and seeds, and no committed cell's verdict rule changes. Their coverage is a reporting clause by a declared classification (`BELOW_TAIL_SIZE`), as X39's `GATED_ROWS` classifies its truth rows. `both_correct__n_2000` stays published red and moves to the generalised `X39-below-tail-size` owner, with "a reporting cell, with n below the tail size" in the ledger (`REPORTING_ROWS`); `P_C__n_2000` needs no owner. The 4,800 cells join as the gated coverage cells. No deletion from `red_cells.py` (a move), `support_dispositions.py` or `_support_rows.py` (re-word); the shortfall test keeps its cell tests; the X4 owner retires and the X39 row is re-read rather than deleted; the count is 61 (58 from this finding, 3 more from MAJOR 1). The family docstring states the three-size layout. One refinement of the review's wording: "coverage reported" is implemented as X39 implements it (the clause is still read and published, and classified as reporting), not by removing coverage from the verdict, which would turn the red row green after its verdict (section 5.1, last bullet) |
| MAJOR 1: the rule applied to one family | Section 4.1. The rule is stated study-wide. `tails_all.py` recomputes $n_\kappa$ for every exact-law Wald cell; only `weighted_calibration` (1,159 at n = 2,000) is below 2 $n_\kappa$. Option (i): the 2,000 cell stays as a reporting cell and `selection_weighted_n2400` joins with its two derived controls, probed on 8,000 fresh draws and sized at R = 6,000 (R = 4,000 gives 0.891 family-wise), so the family-wise pass over all three new gated cells is 0.967. Option (ii) is rejected with the reason in 4.1. The guard iterates over every Wald cell and names the four it cannot compute (`mtp_up`, the two clustered labels, the overfitting positive) with reasons |
| MINOR 1: the 400 step | Section 4.1, "Why a step of 400"; pinned as `WALD_GATED_STEP` and asserted per cell |
| MINOR 2: `failure_probe` runs every fit set | Section 6.3: a `fit_sets` filter, and the probe's scope recorded in the design-test docstring |
| MINOR 3: two mechanism sentences | Sections 2 and 3 reworded to "carries no within-cell variation, so no plug-in variance sees it", with the empty and one-row fallback stated; the per-stratum split joins the diagnostic as `strata.csv` with a rebuild test |
| MINOR 4: prose count sites | Section 7 rows for `validation-grid.md` and `evidence.md` rewrite the sentences, not only the counts; the design-test docstring gains a dated exception |
| MINOR 5: guard witnesses on the reporting side | Section 8: check 1 with the "gate the 2,000 coverage again" mutation, check 2 and the weighted witness (2,000 fails, 2,400 passes), and check 3 tying the ledger to the classification |
| MINOR 6: no size move after a red at 4,800 | Section 6.6, stated in the declared route, for the weighted 2,400 cell too |
| (planner) budget and counts | Section 6.4 recomputed from measured timings: complete Python regeneration with `--skip-reference` plus the filtered failure probe, 6.0 CPU-h; planning probes 0.48 CPU-h; cells 56 to 61 |
| Design review (2026-11-11), MAJOR 1 and MINORs 1, 2, 6 | Section 4.3: R moves to 1,600 per new SDR cell and 5,600 for the weighted 2,400 cell, the smallest multiples of 400 with family-wise pass at least 0.95 (0.956; one step less on either count gives 0.944 or 0.940). The design test computes every pass probability from the pilot counts, with the weighted SE clause by a normal approximation that carries the probe's sampling error and its pass under perfect calibration. Sections 1, 6.1, 6.4, 7 and risk 4 follow. Section 6.3 records the rerun failure probe; section 7.1 lists every stale `X4-finite-sample` site for the post-run edits. The runner brief installs with `uv sync --frozen` and checks the stack against the manifest (MAJOR 2) |
