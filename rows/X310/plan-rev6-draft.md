# X310 plan rev 6: working draft

Draft, 2026-12-22. Not reviewed. `plan.md` rev 5 stays in force until the full pilot is read and
this draft is folded into it. Only the sections that change are here.

## Evidence so far

- **Pilot (declared seeds, partial):** `blip:ad` and `ipsi:ad` complete at 300 draws, `sdr:ad` at
  248. `ltmle:ad`, `tmle:ad` and every correctly specified (`cs`) cell are still running.
- **`cs` preview:** 300 draws a cell on the smoke seed streams, run in the row thread. It is not
  the pilot; the pilot's own `cs` cells replace it.
- Scripts: `pilot/x310_read.py`, `pilot/x310_excess.py`, `pilot/x310_split_noise.py`. Intervals are
  99% draw-level bootstraps. The pilot is descriptive, so nothing below is a verdict.

## Finding 1: r does not measure what the SE misses (changes section 2 and G-r)

Rev 5 says the split variance adds to the estimator's variance and is invisible to the SE, so a
Wald interval covers about 2 Phi(1.96 / sqrt(1 + r)) - 1. The data contradict this:

| cell, estimand | r_2 - r_10 | error variance, k2 / k10 | mean SE^2, k2 / k10 | excess |
| --- | --- | --- | --- | --- |
| tmle:cs ATE (preview) | 0.067 | 1.077 | 1.050 | +0.026 |
| blip:ad A1 intercept | 0.174 | 1.161 | 1.173 | -0.019 |
| ipsi:ad contrast | 0.096 | 1.137 | 1.037 | +0.097 |
| sdr:ad always | 0.217 | 1.292 | 1.133 | +0.141 |
| sdr:ad contrast | 0.242 | 1.199 | 1.190 | +0.007 |

`excess` is (Var(err_k2) / E SE_k2^2) / (Var(err_k10) / E SE_k10^2) - 1.

Reason: given the training fold, a fold's estimate is a mean of independent terms, and the
influence-curve SE estimates its variance at the *fitted* nuisances. Worse nuisances raise that
variance and the SE together. Part of the split noise is therefore already in the SE; only the
fold-to-fold movement of the remainder's conditional mean, and dependence between folds, is not.
r counts both parts. G-r at 0.04 would call a K defect on `blip:ad`, where no loss of calibration
is visible.

**Change.** r, rr and their gates become reported readings. The primary K gate is **G-v**, per
estimand: the 99% upper bound of `excess` is at most 0.04, the family read as the maximum over
estimands. The budget is rev 5's own (a variance ratio of 1.04, a Wald coverage loss of about
0.005), applied to the quantity that sets coverage. G-v also replaces G1-relative, whose
[0.93, 1.07] band on the SE ratio allows a variance ratio of 1.14.

This is not a looser test. On present estimates `sdr:ad` and the IPSI contrast would be at risk of
failing it, and X165's spline case (error SD 0.650 against 0.367 at the same SE) fails it by far.
Rev 5's controls carry over: injected noise of variance delta x SE^2 raises `excess` by about
delta. The fold-ordering check is restated on `excess`. The choice was made after seeing pilot
data, so the design review must judge it, and the gated run uses new seeds.

## Finding 2: the rate criterion cannot be met (question 1 of the smoke)

B <= 0.2 SE at 250 training rows fails in every adaptive arm read, by a wide margin, although every
RMSE falls fast enough (all k2 / k10 ratios are at least 1.20, floor 1.16):

| arm | B / SE at 250 rows | B / SE at 450 rows | largest observed k2 - k10 shift / SE |
| --- | --- | --- | --- |
| ipsi:ad | 0.78 to 3.34 | 0.42 to 1.82 | 0.061 |
| sdr:ad | 1.02 to 1.53 | 0.55 to 0.80 | 0.078 |
| blip:ad (`learned_bound`) | 157 to 210 | 97 to 142 | 0.026 |
| tmle:ad (smoke, 2 draws) | 2.9 | 2.1 | not read |

B is a Cauchy-Schwarz bound: it multiplies two error norms and ignores that the errors are nearly
uncorrelated. It is an upper limit on the remainder, not an estimate of it. The criterion also reads
the arm at 250 rows, where a K defect would show, so a true defect would disqualify the arm that
found it.

**Change.** Measure the remainder. The laws' exact nuisances are known, so each fit gives
R2_hat, the held-out mean of the product itself (for `TMLE`, the mean of
(g_hat - g)(Q_hat - Q) / g_hat per arm; the sequential and IPSI forms sum it over nodes). An
adaptive arm decides when, at **450 rows (k10)**, |mean R2_hat| <= 0.2 SE with a 99% interval
inside the limit, and every RMSE ratio is at least 1.16. The 250-row value is reported, never used
to excuse an arm. B is reported.

- This needs per-row nuisance products, which the pilot records do not hold. It takes a short
  supplement on the pilot's own draws (k10 s0 and k2 s0, five adaptive cells) after the shards
  finish. **Whether any arm meets the new limit is not yet known.**
- For `BlipProjection` the product form through both stages still has to be written out.

## Finding 3: withheld SEs (question 2 of the smoke)

The finite law loses its interval far more often than the smoke suggested (`cs` preview, first
estimand):

| cell | k10 | k5 | k2 | k2_r11 |
| --- | --- | --- | --- | --- |
| ltmle:cs | 111 / 600 | 173 / 600 | 730 / 1500 | 18 / 20 |
| sdr:cs | 105 / 600 | 149 / 600 | 767 / 1500 | 20 / 20 |
| ipsi:cs | 10 / 600 | 26 / 600 | 136 / 1500 | 9 / 20 |

LTMLE and SDR withhold mostly for truncation over 5% of rows, IPSI for an estimate outside its
range. Coverage among the fits that do report is conditional on an event that depends on K, so on
this law it cannot be compared across K. The arm also cannot support the "2 folds, 11 repeats"
alternative, which almost never reports an interval here.

**Change.**
1. *Law.* `LTMLE`, `SDR` and `IPSI` get a better-supported finite law for the deciding `cs` arm:
   the same nodes and the same saturated `CellMeans`, with the regimen and retention probabilities
   and the smallest cell masses raised. It is chosen by simulation on the withheld share alone,
   blind to coverage, `excess` and shift. Target: at most 1% withheld at every K.
2. *Rule.* A cell decides only if at most 1% of its fits withhold the SE at each K compared. Above
   that it is undetermined, never a pass. Withheld fits are never dropped silently: the share per K
   is a reported result.
3. *Stress cell.* The present law stays, reported only. Its withheld shares are themselves a
   finding about two-fold fits at n = 500 and go in the rows' limits.

## Finding 4: relative against absolute calibration (open)

The k10 interval is itself conservative on some cells (`ltmle:cs` SE ratio 0.82 against 0.97 at k2).
G-v would then fail while the k2 interval is close to nominal. Rev 5's G1-relative had the same
property. Recommendation: keep G-v relative, and add an outcome, *K sensitivity without
under-coverage* (G-v fails, G1 passes on k2), which narrows the row to the measured K and does not
refuse. The design review decides.

Also to diagnose under the *n defect* branch: `blip:cs` coverage is 0.907 [0.865, 0.942] for the A1
intercept at k10 with an SE ratio of 1.01, so its miss is not a K effect.

## Sizing (first look)

R at which one estimand passes G-v with probability 0.95, from the bootstrap SE of `excess`. The
family maximum and the other gates will raise it.

| cell (worst estimand) | SE of `excess` at 300 draws | R, true excess 0 | R, true excess 0.02 |
| --- | --- | --- | --- |
| tmle:cs (preview) | 0.016 | 730 | 2,900 |
| ipsi:ad | 0.025 | 1,900 | 7,500 |
| blip:ad | 0.035 | 3,600 | 14,400 |
| sdr:ad (248 draws) | 0.046 | 5,300 | 21,100 |
| blip:cs (preview) | 0.052 | 7,900 | 31,600 |

The adaptive cells cost 160 to 230 CPU-seconds a draw at nine fits, so R = 5,000 for `sdr:ad` alone
is about 240 CPU-hours. Before fixing R, compare allocations (one or two splits of k10, fewer of k2)
for the variance of `excess` per CPU-hour. A fold-count margin of 0.04 may not be affordable at a
true excess of 0.02; that trade-off goes to the design review with the full pilot's numbers.

## Still to do before rev 6 is final

1. Read the full pilot (all ten cells) and replace every preview number.
2. Run the R2_hat supplement; settle which adaptive arms decide.
3. Choose the better-supported finite law, blind as above.
4. Final sizing with the whole family, the blow-up clause (no blow-up so far: 0 of 600 k10 fits,
   95% upper bound 0.0064) and the controls.
5. Enumerate each existing row's fitted fold count, and the fold-resolution sites. Constructors that
   take `n_folds` at `fbfcb136`, beyond the five in the study: `SurvivalDRTMLE` (`drift.py:1683`),
   `SurvivalCTMLE` (`collaborative.py:1944`, default 1), `survival/engine.py:794`,
   `survival/longitudinal.py:773`, `mediation.py:909`, `dose_response.py:1443` (default 5),
   `atmle.py:3425` (default 5), `structural.py:1476`, `longitudinal/estimator.py:12853` (default 1)
   and `methods.py:730`.
6. Fold into `plan.md` as rev 6, delete this file, and send it to the Opus design review.
