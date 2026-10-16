# Row 25a: survival LTMLE horizon-3 conservativeness (finding)

Owner `survival-ltmle-h3-finite-sample`, cloud session khst95, 2026-10-16. Reporting only.

## Question

The X46 pilots measured a single-draw SE ratio of 1.039 (Monte Carlo SE 0.016) and coverage 0.959
for the horizon-3 risk difference of cross-fitted survival `LTMLE` on law S at n = 8,000
(`_x46/review2/s_h3.log`). TRACKER asked two things: compare the influence-curve variance with
the Monte Carlo SD of the estimator, and decide whether the registered survival rows need a
limitation line.

## Setting

Law S is `LAW_D` of `tests/discrete_law_longitudinal_incremental.py` (three nodes, binary `W`,
`L_t`, `A_t`, `C_t`, absorbing `Y_t`). The fit is the X46 pilot fit (`_x46/rem/pilot.py:ltmle`):
cross-fitted `LTMLE`, static plans always and never, `CellMeans` for every nuisance, five outer
folds, `learner_folds = 2`, `g_bounds = (0.01, 1)`, one draw. The efficient SE is
`common.eif_sd(LAW_D, ARMS, name) / sqrt(n)`, the exact law's Gateaux EIF.

Probe: `reviews/25a/ic_probe.py`. Per sample it records the estimate, the reported SE, and the
oracle SE (the empirical SD of the exact EIF on the same rows, over `sqrt(n)`). Mode `known`
declares the true treatment and retention factors (`treatment_probabilities=`,
`censoring_probabilities=`), so no mechanism is estimated. Both modes use seeds 25,100,000
onward, so the two modes are paired sample for sample. Rows: `reviews/25a/ic_probe_*.csv.gz`.
Logs: `ic_probe.log`, `ic_probe_known.log`, `pair.log`.

## Result: the estimator is efficient; the variance estimate runs high at rate 1/n

Horizon-3 risk difference `ate_regimen[always vs never @ t=3]`, estimated mechanism:

| n | samples | MC SD / efficient SE | mean reported SE / efficient SE | 99th pct reported SE / efficient SE | SE ratio | coverage |
| ---: | ---: | --- | --- | --- | --- | --- |
| 2,000 | 2,000 | 1.142 (0.016) | 1.187 | 1.80 | 1.039 | 0.961 |
| 8,000 | 2,000 | 1.002 (0.016) | 1.035 | 1.25 | 1.034 | 0.957 |
| 32,000 | 2,000 | 0.995 (0.016) | 1.0067 | 1.03 | 1.012 | 0.956 |
| 128,000 | 600 | 0.959 (0.029) | 1.0016 | 1.01 | 1.045 | 0.958 |

Values in brackets are Monte Carlo SEs. The oracle SE averages 0.998 to 1.000 of the efficient SE
in every row, so the sample itself is not unusual.

1. From n = 8,000 the Monte Carlo SD equals the efficient SE within its Monte Carlo error. The
   estimator has no excess variance there. The 8,000 reading reproduces the X46 pilot (0.997 on
   the pilot rows, `pilot3_g01{,b}_S_8000.csv.gz`).
2. The reported SE exceeds the efficient SE by 18.7%, 3.5%, 0.67% and 0.16%. Each fourfold
   increase in n divides the excess by 5.3, 5.2 and 4.2 (log-slope about -1.1 over the last three
   points). That is consistent with an order-1/n bias in a variance estimator, not with a
   first-order defect. Four points, with n = 2,000 pre-asymptotic, do not pin the rate further.
3. The excess sits in the right tail. At n = 8,000 the median ratio is 1.025 and the 99th
   percentile is 1.25. Horizon 2 has a median of 1.004 and a 99th percentile of 1.04.
4. At n = 128,000 the SE ratio of 1.045 is Monte Carlo noise in the SD (0.959 +/- 0.029). The
   reported SE there is 1.0016 of the efficient SE.

## Cause: the estimated mechanism in sparse history cells

Known-mechanism control, the same samples (`pair.log`):

| n | reported SE / efficient SE, estimated mechanism | known mechanism | paired ratio estimated / known |
| ---: | --- | --- | --- |
| 2,000 | 1.187 | 1.024 | 1.160 (0.004) |
| 8,000 | 1.035 | 1.006 | 1.029 (0.001) |

With the declared factors the excess falls from 3.5% to 0.6% at n = 8,000. So about four fifths
((3.53 - 0.64) / 3.53 = 0.82) comes from estimating the treatment and retention mechanism. The always plan at horizon 3 passes
through history cells with small mass. In the sparsest one (`W = 1`, `L_2 = 0`, `L_3 = 0`, always
plan so far) about 20 of 8,000 rows reach the node-3 decision, about 16 after the outer split, and
8.4 are treated (`g_3 = 0.436`). A saturated out-of-fold cell mean there is noisy.

The control attributes the excess to the estimated mechanism as a whole. The step inside it is a
hypothesis that no run here isolates: the influence curve divides by the cumulative product of
the cell means, and by Jensen's inequality `E[1/g_n^2] > 1/g^2`, so the plug-in variance runs high
by an amount of order `1/(n p_cell)`. The point estimate is first-order free of that noise, which
fits item 1. The source of the remaining 0.6% with known factors is not tested. The risk of the
always plan (1.045 reported over efficient) carries more excess than the never plan (1.018), and
its cells are sparser.

The sign is conservative: intervals are slightly wide, and coverage stays 0.956 to 0.961. At
n = 2,000 the estimator's own SD is also 14% above the bound (sparse cells and the 0.01 g bound),
and the SE tracks it, so the SE ratio stays near 1.04 there too.

## Review

Opus medium review, 2026-10-16: verdict revise, with 2 majors (the reason for no limitation line
misstated the property studies' mechanism; the evidence rule was applied inconsistently) and 4
minors (rate wording, the four-fifths share, the cell denominator, hypotheses labelled as
findings). All six are fixed in this revision. It confirmed the probe's cell mapping, the
known-factor arrays, the pairing and every table value.

## Decision

- **Not a defect.** The estimator is efficient, the variance estimator is consistent, and its
  finite-sample bias vanishes at rate 1/n with the expected sign. No code change.
- **No limitation line on the registered survival rows.** The registered survival-curve studies
  (`cross-fitted-survival-curve-longitudinal-tmle`, `ordinary-survival-curve-longitudinal-tmle`)
  have two horizons. Their comparator rows supply the mechanism from the law. Their property cells
  estimate it with `CellMeans` (`tests/studies/ltmle_survival_properties.py:275`,
  `ltmle_survival_crossfit_properties.py:348`), but at horizon 2 or less. In this probe horizon 2
  at n = 8,000 has a mean reported-over-efficient SE of 1.004 and a 99th percentile of 1.04. Their
  committed SE ratios pass (0.985 to 1.006 on the cross-fitted primary rows). A line there would
  describe a setting their evidence does not reach.
- **Other registered horizon-3 cells.** `longitudinal-incremental-interventions-dropout`
  (`survival_folds_5`) uses law D at horizon 3 with an estimated saturated mechanism and five
  folds. It fits `IPSI`, whose tilt weights are bounded, at n = 80,000, and its survival accuracy cells
  read SE ratios 0.97 to 1.00. Its `competing_contrast_x2_h3__correctly_specified` cell is red
  with SE ratio 1.0124 to 1.0830, on law Dc. That red cell already has an owner
  (`X19-competing-calibration`). It is conservative at horizon 3 like this reading, but it is a
  different estimator and law, and this finding does not establish a shared cause. The X19
  owner can run `ic_probe.py`'s known-mechanism pairing on that cell. The horizon-3 cells of
  `repeated-outcome-longitudinal-tmle` are not survival estimands and pass (SE ratio 0.993).
- **Where the reading is reported.** X46's evidence page already reports the horizon-3 single-draw
  and median readings from its committed study rows (X46-plan.md section 6). A public claim needs
  a committed artifact (CLAUDE.md, evidence rule), and these probe rows live in this plans repo.
  So the page reports the reading and its sign, and it states the cause only if X46 commits the
  evidence for it. The cheap route is a declared known-mechanism twin of the S horizon-3 rows
  (each fit costs about 0.4 CPU-s at n = 8,000). That choice belongs to the X46 thread. Nothing
  lands in cleverly-tmle from this row.
- **Contrast with X39.** X39 found the IC SE running 3 to 6% short with sparse followers at K = 5
  (anti-conservative). That reading has the opposite sign and a different construction, and this
  finding does not explain it. If X39's SE fix changes the longitudinal variance path, re-run
  `ic_probe.py 8000 2000` on the fixed code to confirm this reading still holds.
