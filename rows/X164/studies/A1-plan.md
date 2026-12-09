# X164 alarm A1: in-sample SDR and LTMLE under-cover at horizon 5 of a five-node repeated outcome

Rev 4, 2026-12-09 (first review: `A1-design-review.md`; repeat review: `A1-design-review-2.md`, both folded in; both dense controls piloted). Status: **for confirmation review**. Eric chose this declared study on 2026-12-09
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
the same law with the treatment intercept moved so the regimen is common and no clip binds, in
two copies so each regimen arm of the reduction is checked without sparsity:
`dense="always"` (intercept 1.8, regimen `always`) and `dense="never"` (intercept -2.6, regimen
`never`) in `_law5.draw(...)`. Their horizon-5 influence-curve Kish medians at n = 2,000 are 342
(`always`) and 766 (`never`), against 15 to 18 on `_law5`. A static regime never draws from the
treatment model, so each dense law's truth for its regimen is `_law5.truth()`'s by construction
(the outcome law does not change); the first review checked `always` by exact quadrature (within
1e-4).

### Pilot (200 draws per n, seeds 291,000-291,199, n = 2,000 and 32,000)

Horizon 5, in-sample coverage (SE ratio):

| n | SDR always / never / contrast | LTMLE always / never / contrast |
| --- | --- | --- |
| 2,000 | 0.965 (1.04) / 0.815 (0.68) / 0.840 (0.73) | 0.960 (1.04) / 0.820 (0.70) / 0.860 (0.76) |
| 32,000 | 0.930 (0.95) / 0.920 (0.89) / 0.915 (0.90) | 0.930 (0.96) / 0.920 (0.89) / 0.915 (0.90) |

Cross-fitted coverage at n = 2,000 is 0.900 to 0.975 (never 0.900 to 0.905, SE ratio 0.85); at
n = 32,000 it matches in-sample (0.92 to 0.93). The warning names `never @ t=5` in 90% of n = 2,000
fits and the contrast in 11%; nothing is warned at n = 32,000 (median `variance_rel_sd` 0.06).
Monte Carlo SE per cell is about 0.019 and the cells share draws, so the n = 32,000 row is one
correlated reading 1.5 MCSE under 0.95: it is the reason the declared R is large, not a result.
The pilot's largest excess kurtosis of psi at n = 32,000 is 0.16.

Dense control pilots (n = 2,000, the same 200 seeds): `always` covers 0.930 at horizon 5 in all
four estimator x arm cells, SE ratio 0.99 to 1.00 (99% bootstrap interval about [0.88, 1.15]),
horizons 1 to 4 0.94 to 0.955 with SE ratios 0.96 to 1.01; `never` covers 0.975 at horizon 5, SE
ratio 1.04 to 1.05, horizons 1 to 4 0.95 to 0.965 with SE ratios 0.99 to 1.09. Nothing warned on
either. 200 draws cannot separate 0.93 from 0.95 (MCSE 0.018), so the reader's G3 reads fail on
the pilot, as it should at that R; the SE ratios near 1 are the pilot's informative numbers. The
pilot read routes "inconclusive: rung missing or short" (its seeds are outside the declared
streams and n = 8,000 is not piloted), as it must; on the pilot the self-test passes all 41
controls and routing cases.

## Question

Is the horizon-5 shortfall real at 3,000 draws, does it vanish as n grows (finite-sample
sparsity) or persist (a defect), does cross-fitting remove it at n = 2,000, and does the fit's
own warning flag the estimates that under-cover, the contrast included?

## Design (for review)

- **Law.** `_law5` (five nodes, binary `L`, `A`, retention `C`, non-absorbing binary `Y`,
  continuous `W`), `T = 5`, with censoring. Truths: g-formula Monte Carlo, 4M draws, common random
  numbers across regimes (`_law5.truth()`); the design test checks a second seed agrees within
  0.001 at horizon 5 (MC sd about 0.00025, against a level SE of about 0.02 at n = 32,000 and
  0.01 at 128,000: 2.5% of the SE at the largest rung, negligible for coverage).
- **Estimators.** `SDR` and `LTMLE`, regimens `always`/`never`, reference `never` (each dense
  law: its own regimen only, since almost nobody follows the other there),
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
| 2,000, dense law `always` | 6,000 | 240,000-245,999 | G3 (dense control) |
| 2,000, dense law `never` | 6,000 | 250,000-255,999 | G3 (dense control) |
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

**Completeness first.** Every declared rung (the conditional 128,000 one only when present) must
have exactly its R replicates, every seed inside its stream, no duplicated fit, and every horizon-5
cell (both arms, both estimators, each estimand). Any gap is reported per rung (`incomplete`) and
the read routes inconclusive; nothing else is read from an incomplete set.

Horizon 5, arm `insample`. A fit **flags** an estimand when the warning fired on that fit and the
estimand's `variance_rel_sd` exceeds the warning's threshold (0.125); this is what the warning
tells a user about that row, whether or not its text lists the row.

- **G1, alarm confirmed:** at n = 2,000, at least one of the six estimands (two estimators x
  always, never, contrast) covers <= 0.935.
- **G2, nominal at n = 32,000:** every estimand covers >= 0.935 and every SE ratio's 99%
  bootstrap interval lies in [0.93, 1.07]. Reported per cell: `G2_band` = inside, low (lower end
  under 0.93) or high (upper end over 1.07). A cell **fails** G2 when it covers < 0.935 or its band
  reads low; a *high band* with nominal coverage is noted, not a failure. An interval wholly below
  1 is reported (`G2_any_interval_wholly_below_1`) and is a *defect suspect* by the guide's
  red-cell rule. This is an alarm study, so no calibration row is registered from it; for a defect
  suspect, G3 and the trend reading below are the declared diagnosis.
- **G3, dense controls** (four cells: SDR and LTMLE on each dense law, R = 6,000 each), read
  before G1 and G2:
  - *fail* when any cell covers < 0.935 or its SE-ratio 99% interval lies wholly below 1;
  - *red* when no cell fails but some cell's interval reaches below 0.93 (low band with nominal
    coverage): a finite-sample red, routed to inconclusive for diagnosis, never to a finding;
  - a *high band* is noted, not a failure; otherwise *pass*.
- **Trend:** for each failing G2 cell, deficit = max(1 - SE ratio, |bias| / sd) at each rung,
  and the ratio deficit(n) / deficit(4n), from 8,000 to 32,000, or 32,000 to 128,000 once that
  rung is run. Its 95% interval comes from independent bootstraps of the two rungs (1,000 each,
  the cell's fits resampled). *Plateau*: median ratio <= 1.15 and upper end < 1.5. *Shrinking*:
  median >= 1.5 and lower end > 1.15. Otherwise *unclear*. A cell with no deficit left reads
  *gone*. A relative-variance error from sparsity falls like n^-1/2, a ratio near 2 per 4x; a 1/n
  term gives about 4; the pilot's own pace from 2,000 to 32,000 (never cell, 0.32 to 0.115) is
  1.67 per 4x, which this rule reads *shrinking* or *unclear*, never plateau (error rates below).
  The worst reading over the failing cells (missing > plateau > unclear > shrinking > gone) is
  the trend reading.
- **W, warning:** coverage among unflagged fits for every main-law cell with at least 500
  unflagged fits; a cell whose unflagged coverage is <= 0.935 is an *unwarned short* cell. The flag
  rate on each short n = 2,000 cell is reported.
- **C, cross-fit control (reading):** the minimum cross-fitted coverage at n = 2,000 and 32,000
  on the main law, and on each dense law.
- **Refusals:** above 1% at any rung, the read is inconclusive.
- **Detection controls (`--self-test`, every one must pass):** on a synthetic calibrated baseline
  (every non-optional rung at its declared R and seeds, both arms; normal psi with each cell's
  pilot sd, the n = 8,000 sd the geometric mean of 2,000 and 32,000; SE equal to it, Wald
  intervals, nothing flagged):
  - the baseline is complete, G1 is quiet, G2 and G3 pass, no cell is unwarned short, and the
    routing closes A1 as a chance alarm;
  - shrinking the n = 32,000 intervals and SEs to 0.85 fails G2 and makes all six cells unwarned
    short; the same fits marked flagged clear them from W;
  - shrinking both dense laws' cells to 0.85 reads G3 fail and routes F5 major; inflating them to
    1.06 still passes (high band);
  - shifting the n = 2,000 SDR estimates by one SD (a bias; SE unchanged) fires G1 while G2 and
    G3 pass;
  - on that shifted set, n = 8,000 at 0.8 and 32,000 at 0.9 reads shrinking and routes "F5: slow"
    (the shrunk cells are unflagged); 0.9 at both reads plateau and routes F5 major;
  - each completeness break routes inconclusive: 32,000 missing, 2,000 missing, a dense law
    missing, 2,000 at half R, a duplicated 32,000 chunk, 8,000 seeds outside the stream;
  - the routing function returns the declared outcome for 17 hand-built gate readings, one or
    more per row of the table below.
  A 0.95 shrink at n = 32,000 is reported, not gated (it flips G2 on the pilot).

Error rates at the declared R (`a1_design.py`, `DESIGN TEST PASS` on the pilot): a calibrated
cell reads <= 0.935 with probability 1.7e-4 at R = 3,000 and 1.7e-5 at R = 4,000 (any of six:
1.0e-3 and 1.0e-4); any of the four dense cells reads < 0.935 at R = 6,000 with probability
5e-7. G1 detects a true 0.92 (the pilot's short n = 2,000 cells read 0.82 to 0.92) with probability
0.999, and G2's coverage part fails a true 0.925 with probability 0.993. The SE-ratio rule passes a
G2 cell at a true ratio of 1 with probability 1.000 at R = 4,000 (six cells: 1.000). Away from 1 the
band is a strict test (pilot kurtosis 0.16; kurtosis 1 in brackets):

| true ratio | 0.96 | 0.97 | 1.03 | 1.04 | 1.05 |
| --- | --- | --- | --- | --- | --- |
| G2 pass, R = 4,000 | 0.54 (0.43) | 0.87 (0.68) | 0.74 (0.59) | 0.42 (0.35) | 0.19 (0.10) |

So a high SE of 1.04 usually reads high (noted, not failing), and a low 0.97 fails the band about
one time in seven at R = 4,000. A low-band failure alone (coverage nominal) does not route to a
finding without the trend reading.

G3 at R = 6,000, per dense cell (SE noise 0.05 as on the pilot's dense cells; 300 simulations):

| true ratio | 0.94 | 0.96 | 0.97 | 1.00 | 1.03 | 1.05 |
| --- | --- | --- | --- | --- | --- | --- |
| fail | 1.00 | 0.99 | 0.78 | 0.00 | 0.00 | 0.00 |
| red | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| high (passes) | 0.00 | 0.00 | 0.00 | 0.00 | 0.07 | 0.67 |

The four cells pass together at a true ratio of 1 with probability 1.000 (independent, a lower
bound). At R = 6,000 the interval is narrow enough that "wholly below 1" fires on most true ratios
of 0.97 or less, so red is in practice reachable only through a heavy-tailed cell; a dense SE
shortfall of 3% or more is read as a failure, which is the purpose of the control (on a dense law
the influence-curve variance has no sparsity excuse).

Trend reading error rates (`a1_design.py` section 5; 200 simulations, 250 bootstrap draws per rung
there against the reader's 1,000; scenarios built on the pilot's 32,000 deficits, never 0.115,
contrast 0.104, always 0.045; worst read over the failing cells):

| true deficit path, 8,000 to 32,000 | plateau | unclear | shrinking |
| --- | --- | --- | --- |
| n^-1/2 (x2 per 4x) | 0.000 | 0.295 | 0.705 |
| pilot pace (x1.67 per 4x) | 0.000 | 0.575 | 0.425 |
| 1/n on never and contrast (x4), always x2 | 0.005 | 0.295 | 0.700 |
| n^-1/2, always cell flat at 0.955 | 0.190 | 0.405 | 0.405 |
| flat in every cell (true plateau) | 0.970 | 0.030 | 0.000 |

Gated: a true plateau reads plateau with probability >= 0.90 (0.970), and the n^-1/2 and
pilot-pace paths read plateau (a wrong F5 major) with probability <= 0.05 (both 0.000). Unclear
routes to the declared 128,000 rung, not to a finding. The "always flat" row is a real plateau in
one cell, and reading it as plateau is correct.

## Routing (computed: `route()` in `a1_read.py`, emitted as `routing` in gates.json)

Read in order; the first row that applies decides.

| condition | outcome |
| --- | --- |
| refusals > 1% at a rung | inconclusive |
| a declared rung missing, short, duplicated or outside its seed stream | inconclusive (complete the rung, then read) |
| G3 fail | X164-F5 major: the horizon-5 reduction or its variance is wrong without sparsity |
| G3 red | inconclusive: diagnose the dense control before any finding |
| G3 missing | inconclusive |
| G1 no | close A1 in coverage.md: the alarm was a 200-draw chance reading |
| G2 passes, or coverage passes with no failing cell (high band only) | close A1 as finite-sample sparsity flagged by the warning, **unless** there are unwarned short cells: then finding X164-F5 (an under-covering interval without its warning; severity at the findings review) |
| trend rung missing | inconclusive |
| trend plateau | X164-F5 major: the deficit does not fall with n while the dense controls pass, a defect that scales with weight variance |
| trend unclear, no 128,000 rung yet | run the declared conditional n = 128,000 rung and read again |
| trend unclear after 128,000 | X164-F5, severity at the findings review |
| trend shrinking or gone | close A1 as slow sparsity-driven calibration, **unless** there are unwarned short cells: then X164-F5 (severity at the findings review) |

Every X164-F5 outcome goes through the audit's findings review and the fix path (plan, review,
targeted tests, docs-impact); C and the horizon 1 to 4 readings localise it.

## Cost and placement

Smoke and pilot (this thread, 4 cores): about 3 s per replicate-core at n = 2,000 (four fits), 4 s
at 8,000, 10 s at 32,000; each dense cell about 2 s (one estimand). Total about 3,000 x 3 +
3,000 x 4 + 4,000 x 10 + 2 x 6,000 x 2 = 85,000 core-seconds, 24 core-hours (the dense cells 6.7
of them): two cloud runners on 4 cores, about 3 to 3.5 hours wall each (runner 1: n = 32,000;
runner 2: n = 2,000, 8,000 and both dense laws). The conditional 128,000 rung, if routed, is about 2,000 x 45 s = 25 core-hours, one more
runner. Cloud, Sonnet medium; no R phase.
