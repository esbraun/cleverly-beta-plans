# X310 plan rev 6: working draft

Draft, 2026-12-22. Not reviewed. `plan.md` rev 5 stays in force until the full pilot is read and
this draft is folded into it. Only the sections that change are here.

## Evidence so far

- **Pilot (declared seeds, complete):** ten cells at 300 draws, 3,000 of 3,000 records. Three fits
  refused: two `blip:ad` k2 fits (a class with one member) and one `blip:cs` k2 fit (separation in
  the node-3 censoring model).
- Numbers: `pilot/results/` (`<cell>.json`, `excess.txt`, `split-noise.txt`), made by
  `pilot/x310_read.py`, `x310_excess.py` and `x310_split_noise.py`. Intervals are 99% draw-level
  bootstraps. The pilot is descriptive, so nothing below is a verdict.

## Finding 1: r does not measure what the SE misses (changes section 2 and G-r)

Rev 5 says the split variance adds to the estimator's variance and is invisible to the SE, so a
Wald interval covers about 2 Phi(1.96 / sqrt(1 + r)) - 1. The data contradict this:

| cell, estimand | r_2 - r_10 | error variance, k2 / k10 | mean SE^2, k2 / k10 | excess (UB99) |
| --- | --- | --- | --- | --- |
| tmle:cs ATE | 0.064 | 1.061 | 1.049 | +0.011 (0.053) |
| tmle:ad ATE | 0.114 | 1.131 | 1.075 | +0.052 (0.141) |
| ltmle:ad always | 0.164 | 1.223 | 1.132 | +0.080 (0.168) |
| ltmle:ad contrast | 0.168 | 1.204 | 1.157 | +0.041 (0.129) |
| sdr:ad always | 0.210 | 1.293 | 1.128 | +0.146 (0.255) |
| sdr:ad contrast | 0.248 | 1.224 | 1.191 | +0.028 (0.123) |
| ipsi:ad double | 0.029 | 1.042 | 1.016 | +0.026 (0.060) |
| ipsi:ad contrast | 0.096 | 1.137 | 1.037 | +0.097 (0.158) |
| blip:ad, five coefficients | 0.088 to 0.174 | 1.036 to 1.161 | 1.124 to 1.173 | -0.077 to +0.001 (0.076) |
| blip:cs, five coefficients | 0.214 to 0.269 | 1.092 to 1.249 | 1.213 to 1.236 | -0.105 to +0.011 (0.138) |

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

This is not a looser test. On the pilot the 99% interval of `excess` excludes zero for
`sdr:ad` always and the IPSI contrast, so both would probably fail it, and X165's spline case (error SD 0.650 against 0.367 at the same SE) fails it by far.
Rev 5's controls carry over: injected noise of variance delta x SE^2 raises `excess` by about
delta. The fold-ordering check is restated on `excess`. The choice was made after seeing pilot
data, so the design review must judge it, and the gated run uses new seeds.

## Finding 2: the rate criterion cannot be met (question 1 of the smoke)

B <= 0.2 SE at 250 training rows fails in every adaptive arm, by a wide margin. Every RMSE falls fast enough (k2 / k10 ratios
at least 1.20, floor 1.16) except in `tmle:ad`, whose smallest ratio is 1.14:

| arm | B / SE at 250 rows | B / SE at 450 rows | largest observed k2 - k10 shift / SE [99%] |
| --- | --- | --- | --- |
| tmle:ad | 2.74 | 1.87 | -0.095 [-0.135, -0.058] |
| ltmle:ad | 0.95 to 1.47 | 0.50 to 0.75 | -0.061 [-0.099, -0.026] |
| sdr:ad | 1.02 to 1.54 | 0.54 to 0.80 | -0.067 [-0.108, -0.023] |
| ipsi:ad | 0.78 to 3.34 | 0.42 to 1.82 | +0.061 [+0.037, +0.087] |
| blip:ad (`learned_bound`) | 157 to 210 | 97 to 142 | -0.026 [-0.066, +0.013] |

The shifts are real in the first four arms, and `tmle:ad` is at risk of failing G-shift's
[-0.1, 0.1].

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

The finite law loses its interval far more often than the smoke suggested (first estimand):

| cell | k10 | k5 | k2 | k2_r11 |
| --- | --- | --- | --- | --- |
| ltmle:cs | 74 / 600 | 119 / 600 | 660 / 1500 | 17 / 20 |
| sdr:cs | 140 / 600 | 190 / 600 | 821 / 1500 | 20 / 20 |
| ipsi:cs | 5 / 600 | 16 / 600 | 139 / 1500 | 11 / 20 |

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

The k10 interval is itself conservative on some cells (`ltmle:cs` SE ratio 0.84 against 0.95 at k2).
G-v would then fail while the k2 interval is close to nominal. Rev 5's G1-relative had the same
property. Recommendation: keep G-v relative, and add an outcome, *K sensitivity without
under-coverage* (G-v fails, G1 passes on k2), which narrows the row to the measured K and does not
refuse. The design review decides.

Also to diagnose under the *n defect* branch: `blip:cs` coverage of the A1 intercept is 0.883
[0.838, 0.927] at k10, 0.902 at k5 and 0.901 [0.864, 0.933] at k2, with an SE ratio of 1.08 at k10.
It misses at every K, so it is not a K effect.

## Sizing (first look)

R at which one estimand passes G-v with probability 0.95, from the bootstrap SE of `excess`. The
family maximum and the other gates will raise it.

| cell (worst estimand) | SE of `excess` at 300 draws | R, true excess 0 | R, true excess 0.02 |
| --- | --- | --- | --- |
| tmle:cs | 0.017 | 850 | 3,400 |
| ipsi:ad | 0.025 | 1,900 | 7,700 |
| blip:ad | 0.035 | 3,500 | 14,100 |
| tmle:ad | 0.035 | 3,500 | 14,200 |
| ltmle:ad | 0.036 | 3,800 | 15,000 |
| sdr:ad | 0.044 | 5,600 | 22,400 |
| blip:cs | 0.048 | 6,800 | 27,100 |

The finite-law `cs` cells are left out: their `excess` is conditional on the fits that report an SE,
and that law stops deciding (finding 3).

The adaptive cells cost 160 to 230 CPU-seconds a draw at nine fits, so R = 5,000 for `sdr:ad` alone
is about 240 CPU-hours. Before fixing R, compare allocations (one or two splits of k10, fewer of k2)
for the variance of `excess` per CPU-hour. A fold-count margin of 0.04 may not be affordable at a
true excess of 0.02; that trade-off goes to the design review.

## Still to do before rev 6 is final

1. Done: full pilot read.
2. Run the R2_hat supplement; settle which adaptive arms decide.
3. Choose the better-supported finite law, blind as above.
4. Final sizing with the whole family, the blow-up clause (one k10 fit in 6,000, `blip:cs` A1 intercept; none on the k2 s0 fits) and the controls.
5. Enumerate each existing row's fitted fold count, and the fold-resolution sites. Constructors that
   take `n_folds` at `fbfcb136`, beyond the five in the study: `SurvivalDRTMLE` (`drift.py:1683`),
   `SurvivalCTMLE` (`collaborative.py:1944`, default 1), `survival/engine.py:794`,
   `survival/longitudinal.py:773`, `mediation.py:909`, `dose_response.py:1443` (default 5),
   `atmle.py:3425` (default 5), `structural.py:1476`, `longitudinal/estimator.py:12853` (default 1)
   and `methods.py:730`.
6. Fold into `plan.md` as rev 6, delete this file, and send it to the Opus design review.
