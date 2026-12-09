# X164 alarm A1: in-sample SDR and LTMLE under-cover at horizon 5 of a five-node repeated outcome

Rev 3, 2026-12-09 (design review folded in: `A1-design-review.md`; dense control piloted). Status: **for repeat design review**. Eric chose this declared study on 2026-12-09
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

| regimen | share following through t (t = 1..5) | `1/E_reg[W]` at t = 5 | largest cumulative weight in a 2M-draw sample at t = 5 |
| --- | --- | --- | --- |
| always | 0.475, 0.272, 0.157, 0.092, 0.054 | 0.038 | 264 |
| never | 0.465, 0.216, 0.101, 0.048, 0.023 | 0.014 | 1,044 |

At n = 2,000 about 46 units follow `never` through t = 5; at n = 8,000 about 185; at n = 32,000
about 740. The weight-based Kish count at n = 32,000 is about 430, but that is not the count the
warning reads: the fit's own influence-curve Kish at horizon 5 is about 15 (`never`) and 18
(`always`) at n = 2,000, and 257 and 156 at n = 32,000 (the review's probes). The leading explanation is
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
The learner is scikit-learn's `LogisticRegression()` default (L2, C = 1), so the fit is penalised
maximum likelihood and correct only asymptotically; at these n the penalty is negligible against
the likelihood but this is a statement, not an exact property. With correct treatment and
censoring models fitted that way, the influence-curve
variance is asymptotically valid or conservative, so working-model misspecification cannot explain
a shortfall that persists at large n. (Checked directly: a no-clip copy of the law at n = 32,000,
200 pilot seeds, gave the same fits to every printed digit.)

**Exemption from the correctly specified arm** (guide/studies.md, "Nuisances in estimator
studies"). With continuous `W` and binary history no main-terms logistic model specifies the
iterated outcome regressions, so no arm here is correctly specified throughout. No cell gates or
labels a learner. The cell that isolates the estimator from sparsity is the **dense control**:
the same law with treatment intercept 1.8 and no clip (`_law5.draw(..., dense=True)`), regimen
`always` only. Its horizon-5 influence-curve Kish is about 383 at n = 2,000, against 15 to 18 on
`_law5`, and its static-regime truths are `_law5.truth()`'s (the outcome law does not change).
The review checked the truths by exact quadrature: they agree within 1e-4.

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
The pilot's largest excess kurtosis of psi at n = 32,000 is 0.16.

Dense control pilot (n = 2,000, the same 200 seeds, `always` only): horizon-5 coverage 0.930 in
all four estimator x arm cells, SE ratio 0.99 to 1.00 (99% bootstrap interval about [0.88, 1.15]);
horizons 1 to 4 cover 0.94 to 0.955 with SE ratios 0.96 to 1.01; nothing warned. 200 draws cannot
separate 0.93 from 0.95 (MCSE 0.018), so the reader's G3 reads fail on the pilot, as it should at
that R; the SE ratio near 1 is the pilot's informative number. On the pilot the self-test passes
every control and routing case.

## Question

Is the horizon-5 shortfall real at 3,000 draws, does it vanish as n grows (finite-sample
sparsity) or persist (a defect), does cross-fitting remove it at n = 2,000, and does the fit's
own warning flag the estimates that under-cover, the contrast included?

## Design (for review)

- **Law.** `_law5` (five nodes, binary `L`, `A`, retention `C`, non-absorbing binary `Y`,
  continuous `W`), `T = 5`, with censoring. Truths: g-formula Monte Carlo, 4M draws, common random
  numbers across regimes (`_law5.truth()`); the design test checks a second seed agrees within
  0.001 at horizon 5 (MC sd about 0.00025, against a level SE of about 0.02 at n = 32,000).
- **Estimators.** `SDR` and `LTMLE`, regimens `always`/`never`, reference `never` (dense law:
  `always` only, since nobody follows `never` there),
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
| 2,000, dense law | 3,000 | 240,000-242,999 | G3 (dense control) |
| 128,000 (conditional) | 2,000 | 230,000-231,999 | trend, only when the reader routes to it |

The 128,000 rung runs only if the first read returns "run the conditional n = 128,000 rung"; it is
declared now, with its seeds, so running it is not a data-dependent design change.

- **Recorded per fit and estimand** (all horizons; horizon 5 gates, 1 to 4 are readings): psi,
  SE, interval, whether `SparseInfluenceWarning` fired on the fit (`sparse_fired`), whether its
  text named the estimand (a reading only: the text names five rows then "and N more"), and the influence measures
  `variance_rel_sd`, `edgeworth_loss` and `kish` from `cleverly.inference.sparse.influence_report`.
- **Refusals.** Any `CleverlyError` (`DataError`, `LongitudinalError`) is a failed replicate, counted and left out of every denominator;
  above 1% at an n, that n's gates read inconclusive.

## Gates (read by `a1_read.py`)

Horizon 5, arm `insample`. A fit **flags** an estimand when the warning fired on that fit and the
estimand's `variance_rel_sd` exceeds the warning's threshold (0.125); this is what the warning
tells a user about that row, whether or not its text lists the row.

- **G1, alarm confirmed:** at n = 2,000, at least one of the six estimands (two estimators x
  always, never, contrast) covers <= 0.935.
- **G2, nominal at n = 32,000:** every estimand covers >= 0.935 and every SE ratio's 99%
  bootstrap interval lies in [0.93, 1.07]. Reported per cell: `G2_band` = inside, low (lower end
  under 0.93) or high (upper end over 1.07). A cell **fails** G2 when it covers < 0.935 or its band
  reads low; a high band with nominal coverage is the guide's *conservative reading*, noted, not a
  failure. An interval wholly below 1 is reported (`G2_any_interval_wholly_below_1`) and is a
  *defect suspect* by the guide's red-cell rule.
- **G3, dense control nominal:** the two dense cells (SDR, LTMLE, `always`) cover >= 0.935 and
  their SE-ratio intervals lie in [0.93, 1.07].
- **Trend:** for each failing G2 cell, deficit = max(1 - SE ratio, |bias| / sd) at each rung, and
  the ratio deficit(n) / deficit(4n), from 8,000 to 32,000, or 32,000 to 128,000 once that rung is
  run. A ratio >= 1.5 reads *shrinking* (sparsity: a relative-variance error falls like
  n^-1/2, a ratio near 2), <= 1.15 reads *plateau*, otherwise *unclear*; a cell with no deficit
  left reads *gone*. The worst reading over the failing cells is the trend reading.
- **W, warning:** coverage among unflagged fits for every main-law cell with at least 500
  unflagged fits; a cell whose unflagged coverage is <= 0.935 is an *unwarned short* cell. The flag
  rate on each short n = 2,000 cell is reported.
- **C, cross-fit control (reading):** the minimum cross-fitted coverage at n = 2,000 and 32,000.
- **Refusals:** above 1% at any rung, the read is inconclusive.
- **Detection controls (`--self-test`, every one must pass):** on a synthetic calibrated baseline
  (normal psi with each cell's pilot sd, SE equal to it, Wald intervals, nothing flagged, at the
  declared R) G1 is quiet and G2 and G3 pass; shrinking the n = 32,000 intervals and SEs to 0.85
  fails G2; the same shrink on the dense cells fails G3; shifting the n = 2,000 SDR truths by one SD
  fires G1; and the routing function returns the declared outcome for each row of the table below.
  A 0.95 shrink at n = 32,000 is reported (it flips G2 on the pilot).

Error rates at the declared R (`a1_design.py`, `DESIGN TEST PASS` on the pilot): a calibrated
cell reads <= 0.935 with probability 1.7e-4 at R = 3,000 and 1.7e-5 at R = 4,000 (any of six:
1.0e-3 and 1.0e-4; either dense cell: 3.4e-4); G1 detects a true 0.90 with probability 1.000 and
G2's coverage part fails a true 0.925 with probability 0.993. The SE-ratio rule passes a cell at a
true ratio of 1 with probability 1.000 at R = 4,000 (six cells: 1.000) and 0.978 at R = 3,000 (two
dense cells: 0.956). Away from 1 the band is a strict test (pilot kurtosis 0.16; kurtosis 1 in
brackets):

| true ratio | 0.96 | 0.97 | 1.03 | 1.04 | 1.05 |
| --- | --- | --- | --- | --- | --- |
| G2 pass, R = 4,000 | 0.54 (0.43) | 0.87 (0.68) | 0.74 (0.59) | 0.42 (0.35) | 0.19 (0.10) |
| G3 pass, R = 3,000 | 0.46 (0.33) | 0.74 (0.56) | 0.60 (0.45) | 0.36 (0.21) | 0.12 (0.07) |

So a conservative SE of 1.04 usually reads high (noted, not failing), and an optimistic 0.97
fails the band about one time in seven at R = 4,000. A low-band failure alone (coverage nominal)
does not route to a finding without the trend reading.

## Routing (computed: `route()` in `a1_read.py`, emitted as `routing` in gates.json)

Read in order; the first row that applies decides.

| condition | outcome |
| --- | --- |
| refusals > 1% at a rung | inconclusive |
| G1 no | close A1 in coverage.md: the alarm was a 200-draw chance reading |
| G2 passes, or coverage passes with no failing cell (high band only) | close A1 as finite-sample sparsity flagged by the warning, **unless** there are unwarned short cells: then finding X164-F5 (an under-covering interval without its warning; severity at the findings review) |
| G3 fails | X164-F5 major: the horizon-5 reduction or its variance is wrong without sparsity |
| G3 missing | inconclusive |
| trend rung missing | inconclusive |
| trend plateau | X164-F5 major: the deficit does not fall with n while the dense control passes, a defect that scales with weight variance |
| trend unclear, no 128,000 rung yet | run the declared conditional n = 128,000 rung and read again |
| trend unclear after 128,000 | X164-F5, severity at the findings review |
| trend shrinking or gone | close A1 as slow sparsity-driven calibration, **unless** there are unwarned short cells: then X164-F5 (severity at the findings review) |

Every X164-F5 outcome goes through the audit's findings review and the fix path (plan, review,
targeted tests, docs-impact); C and the horizon 1 to 4 readings localise it.

## Cost and placement

Smoke and pilot (this thread, 4 cores): about 3 s per replicate-core at n = 2,000 (four fits), 4 s
at 8,000, 10 s at 32,000; the dense cell about 2 s (two estimands). Total about 3,000 x 3 +
3,000 x 4 + 4,000 x 10 + 3,000 x 2 = 67,000 core-seconds, 19 core-hours: two cloud runners on 4
cores, about 3 hours wall each (runner 1: n = 32,000; runner 2: n = 2,000, 8,000 and the dense
cell). The conditional 128,000 rung, if routed, is about 2,000 x 45 s = 25 core-hours, one more
runner. Cloud, Sonnet medium; no R phase.
