# X164 alarm A1: in-sample SDR and LTMLE under-cover at horizon 5 of a five-node repeated outcome

Rev 2, 2026-12-09 (pilot folded in). Status: **for design review**. Eric chose this declared study on 2026-12-09
(decision card in thread "Deliver audit row X164"). It is an alarm study for the audit, not a grid
row: no support key moves on its result alone, and its controls read from the same fits.

Files: driver `a1_driver.py`, gate reader `a1_read.py`, design test `a1_design.py`, law
`../probes/_law5.py`. Pinned cleverly-tmle: main at the brief's commit (the path read here,
`SDR`/`LTMLE` with `n_folds` 1 and 5 and a Wald `range_logit` interval, is untouched by #1093,
which changes only the bootstrap fast path).

## The alarm

`p02` and `p07` (law `_law5`, n = 2,000, 200 fits each, seeds 1000-1199; in-sample,
`n_folds=1`; logistic outcome, treatment and censoring learners, linear pseudo-outcome learner):

- horizons 1 to 4 cover and calibrate;
- horizon 5: SDR coverage 0.850 to 0.885 and SE ratio 0.77 to 0.89 over the three estimands
  (`ey_regimen[always @ t=5]`, `ey_regimen[never @ t=5]`, the contrast); LTMLE on the same draws
  0.860 to 0.885 and 0.79 to 0.91;
- `SparseInfluenceWarning` fires on the horizon-5 levels in 89% to 100% of fits but on the
  contrast in 12%;
- cross-fitted (`n_folds=5`) fits on the same law cover 0.92 to 0.965.

No support row covers five nodes, so these fits read `experimental`. 200 fits is below the
3,000-draw rule (guide/studies.md, Sizing), so the alarm is not yet narrated.

## What is already known

The law is sparse by construction. Exact population quantities (2M draws, this thread):

| regimen | share following through t (t = 1..5) | `1/E_reg[W]` at t = 5 | max cumulative weight at t = 5 |
| --- | --- | --- | --- |
| always | 0.475, 0.272, 0.157, 0.092, 0.054 | 0.038 | 2,512 |
| never | 0.465, 0.216, 0.101, 0.048, 0.023 | 0.014 | 5,297 |

At n = 2,000 about 46 units follow `never` through t = 5 (effective count about 27); at
n = 8,000 about 185 (108); at n = 32,000 about 740 (430). The leading explanation is
finite-sample sparsity: the in-sample variance estimate reads the influence curve from the
same few followers the targeting step fitted, so it is optimistic, and cross-fitting removes that
own-observation term. The competing explanation is a defect in the horizon-5 recursion of the
`Repeated` reduction (the outcome at horizon 5 is the end-of-study fit of the panel, with
earlier Y as covariates), which does not shrink with n. LTMLE matching SDR on the same draws
makes an SDR-specific defect unlikely; it does not rule out one in the shared reduction.

### Working models

The treatment model `expit(-0.2 + 0.5 L_t + 0.4 A_{t-1} - 0.3 W)` is clipped to [0.1, 0.9], but
the clip binds with probability 0 below and 3e-7 above (10M draws: it needs |W| > 5), so a
logistic treatment learner on the fit's history is correctly specified, and so is the logistic
retention model. Only the iterated outcome regressions (horizons before the last) are misspecified.
With correct treatment and censoring models fitted by maximum likelihood, the influence-curve
variance is asymptotically valid or conservative, so working-model misspecification cannot explain
a shortfall that persists at large n. (Checked directly: a no-clip copy of the law at n = 32,000,
200 pilot seeds, gave the same fits to every printed digit.)

### Pilot (200 draws per n, seeds 291,000-291,199, n = 2,000 and 32,000)

Horizon 5, in-sample coverage (SE ratio):

| n | SDR always / never / contrast | LTMLE always / never / contrast |
| --- | --- | --- |
| 2,000 | 0.965 (1.04) / 0.815 (0.68) / 0.840 (0.73) | 0.960 (1.04) / 0.820 (0.70) / 0.860 (0.76) |
| 32,000 | 0.930 (0.95) / 0.920 (0.89) / 0.915 (0.90) | 0.930 (0.96) / 0.920 (0.89) / 0.915 (0.90) |

Cross-fitted coverage at n = 2,000 is 0.905 to 0.975 (never 0.90 to 0.905, SE ratio 0.85); at
n = 32,000 it matches in-sample (0.92 to 0.93). The warning names `never @ t=5` in 90% of n = 2,000
fits and the contrast in 11%; nothing is warned at n = 32,000 (median `variance_rel_sd` 0.06).
Monte Carlo SE per cell is about 0.019 and the cells share draws, so the n = 32,000 row is one
correlated reading 1.5 MCSE under 0.95: it is the reason the declared R is large, not a result.
The pilot's largest excess kurtosis of psi at n = 32,000 is 0.16. On this pilot the reader's
gates read G1 yes, G2 no, and both detection controls flip.

## Question

Is the horizon-5 shortfall real at 3,000 draws, does it vanish as n grows (finite-sample
sparsity) or persist (a defect), does cross-fitting remove it at n = 2,000, and does the fit's
own warning flag the estimates that under-cover, the contrast included?

## Design (for review)

- **Law.** `_law5` (five nodes, binary `L`, `A`, retention `C`, non-absorbing binary `Y`,
  continuous `W`), `T = 5`, with censoring. Truths: g-formula Monte Carlo, 4M draws, common random
  numbers across regimes (`_law5.truth()`); the design test checks a second seed agrees within
  0.001 at horizon 5 (MC sd about 0.00025, against a level SE of about 0.02 at n = 32,000).
- **Estimators.** `SDR` and `LTMLE`, regimens `always`/`never`, reference `never`,
  `simultaneous=False`, learners as in the alarm, `random_state` = the replicate's seed.
  Each replicate fits all four (estimator x arm) on one draw, so every contrast is paired.
- **Arms.** `insample` (`n_folds=1`, the alarm) and `crossfit` (`n_folds=5`, the control).
- **Interval.** The reported `ci` (`range_logit` scale here); coverage reads `lo <= truth <= hi`.
- **Cells and seeds.** One stream per n, disjoint from each other and from every probe seed
  (probes used 1000-1199 and 99,000-99,999; smoke 290,000-290,003; pilot 291,000-291,199):

| n | R | seeds | role |
| --- | --- | --- | --- |
| 2,000 | 3,000 | 200,000-202,999 | G1, C, W |
| 8,000 | 3,000 | 210,000-212,999 | trend reading |
| 32,000 | 4,000 | 220,000-223,999 | G2 |

- **Recorded per fit and estimand** (all horizons; horizon 5 gates, 1 to 4 are readings): psi,
  SE, interval, whether `SparseInfluenceWarning` named it, and the influence measures
  `variance_rel_sd`, `edgeworth_loss` and `kish` from `cleverly.inference.sparse.influence_report`.
- **Refusals.** A `DataError` is a failed replicate, counted and left out of every denominator;
  above 1% at an n, that n's gates read inconclusive.

## Gates (read by `a1_read.py`)

Horizon 5, arm `insample`, the six estimands (two estimators x always, never, contrast):

- **G1, alarm confirmed:** at n = 2,000, at least one estimand covers <= 0.935.
- **G2, nominal at n = 32,000:** every estimand covers >= 0.935, and every SE ratio's 99%
  bootstrap interval lies in [0.93, 1.07]. `G2_coverage_part` reports the coverage half alone.
- **C, cross-fit control (reading):** the minimum cross-fitted coverage at n = 2,000.
- **W, warning (reading):** for each estimand that G1 reads short, the share of fits whose
  warning names it, and coverage among warned and unwarned fits.
- **Detection controls (`--self-test`, must both flip):** shrinking every n = 32,000 in-sample
  interval and SE to 0.85 of its width fails G2; shifting the n = 2,000 SDR horizon-5 truths by
  one mean SE fires G1.

Error rates at the declared R (`a1_design.py`): at true coverage 0.95, a cell reads <= 0.935 with
probability below 1e-3 (R = 3,000 and 4,000); G1 detects a true 0.90 with probability above
0.99; the SE-ratio rule passes a perfectly calibrated cell at R = 4,000 with family-wise
probability >= 0.95 over six cells (the design test computes it, with the pilot's kurtosis: per-cell pass probability 1.000 at R = 4,000, family 1.000; `DESIGN TEST PASS` on the pilot). G2's coverage part fails a true 0.925 with probability 0.993.

## Routing

| G1 | G2 | reading | outcome |
| --- | --- | --- | --- |
| no | any | the alarm was a 200-draw chance reading | close A1 in coverage.md; no finding |
| yes | yes | finite-sample sparsity; in-sample variance optimistic at small effective counts | A1 closes as expected behaviour of an `experimental` fit **if** W shows the warning names each short estimand in most fits; if a short estimand (the contrast, from the pilot) is warned in under half of its fits, file finding X164-F5 (an under-covering interval without its warning; severity by the findings-review rule) with a fix plan for the warning's reading of a contrast |
| yes | coverage passes, SE band fails | slow calibration | finding-review call with the trend reading (n = 8,000) |
| yes | coverage fails | the shortfall persists at an effective count of about 430 | finding X164-F5, major: the shortfall survives correct treatment and censoring models at an effective count of about 430, so it is a defect candidate in the shared horizon-5 reduction or its variance; localise with C, the n = 8,000 trend and the horizon 1 to 4 readings before planning a fix |

## Cost and placement

Smoke and pilot (this thread, 4 cores): about 3 s per replicate-core at n = 2,000 (four fits), 4 s at
8,000, 10 s at 32,000 (pilot: 100 replicates at 32,000 in about 4 minutes on 4 jobs). Total about 3,000 x 3 + 3,000 x 4 + 4,000 x 10 = 61,000 core-seconds,
17 core-hours: one cloud runner on 4 cores, about 5 hours wall, or two runners (n = 32,000 alone;
n = 2,000 and 8,000 together) at about 3 hours each. Cloud, Sonnet medium; no R phase.
