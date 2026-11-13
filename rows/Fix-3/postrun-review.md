# Fix-3 post-run review: `small-sample-wald`

**Verdict.** No estimator defect and no design defect was found, so no re-run is warranted. Three
of the five gated reds refute the declared rule (the bounded difference, the skewed continuous
targets). The binary-coefficient reds come from the logit MSM's known finite-sample SE shortfall
in a small stratum. Only bounded means are supported. PR 2 should flip bounded means only.
Differences and continuous targets need a rev 5 plan and a fresh declaration on new held-out
laws, or a new future item.

Inputs: declaration `34ed366` (2026-11-13 00:38 UTC); artifacts `550f4ae` (03:48 UTC), which
changes only `tests/canonical/small_sample_wald/` (13 files, `git diff --stat 34ed366 550f4ae`).
`run.log` records commit `34ed366`, a clean tree, exit 0 and 4 cores. The declared reading is in
`regenerate.py` at `34ed366`. So the declaration and the reading come before the run.

Probes are exploratory and are not declared runs. Each draw uses seed `2**40 + offset + r`, which
is above every 32-bit `stream_seed` of the declared run, so the draws are disjoint from it. Scripts
are in `rows/Fix-3/exploratory/postrun/`. Raw CSVs are in the session scratch
`/tmp/claude-0/-home-user/2bf8a9fd-18b9-5a4b-b74a-ac8292602c8e/scratchpad/fix3-postrun/`. Every
command runs from the cleverly-tmle root with `.venv/bin/python` and `OMP_NUM_THREADS=1
OPENBLAS_NUM_THREADS=1`. `$P` is the postrun folder and `$S` is the scratch folder. The run's own
per-replicate numbers (mean and RMS SE ratios, `corr(se, err)`, miss sides) come from a one-off
read of `property-replicates.parquet`; its code is the loop described under "Run re-reads" at the
end.

## Red gated cells and fired falsifiers

| cell / falsifier | run reading | class | route |
| --- | --- | --- | --- |
| `ho_logit_msm_w` | 0.8835, SE ratio 0.889 [0.851, 0.930] | finite-sample SE leg (O(1/n)), no defect | `X8-logit-small-stratum` (declared SE-leg route) |
| `ho_logit_msm_a` + binary-coefficient falsifier (fired) | 0.935, lower bound 0.9195; capped t 0.9425 | same SE leg; the falsifier's comparison is confounded by it | `X8-logit-small-stratum`; do not adopt the t |
| `ho_sparse_treat_ate` + composition falsifier (fired) | 0.9285; logit-t 0.9455 | genuine refutation: a mechanism-1 coupling through one arm | no flip for differences; new owner; fresh declaration |
| `ho_hurdle_ey1` + df falsifier (fired) | 0.9304; Kish 0.9459 | genuine refutation: skewness, plus learner leverage | no flip for continuous targets; new owner |
| `lognormal06_ey1` | 0.9335 (designed risk 0.057) | genuine refutation: skewness (diagnosis law) | same owner as H2 |

The plan's designed chance of at least one red gated row was 0.094. Five reds and three fired
falsifiers are far outside it. Fresh draws reproduce every red (below), so these are not bad
luck.

### `ho_logit_msm_w`, `ho_logit_msm_a` (and `ho_logit_msm_intercept`)

**Competing explanations.** (1) A defect in `fit_msm`'s curve: for example, the working-model
projection's influence function is wrong at a 36-point law with a small W coefficient.
(2) A finite-sample, second-order shortfall: about 300 rows in stratum 2 and about 61 treated.
(3) A reference problem (t against normal).

**Run re-read.** The oracle-SD coverage is 0.9495, 0.949 and 0.950, so the bias is small
(0.11 SD on `a`). The mean SE ratio is 0.889, 0.941 and 0.898, and the RMS SE ratio is 0.907,
0.946 and 0.911. The noise ratio is about 1 (0.75 to 1.15). This is an SE shortfall, not
variance noise.

**Probe 1, exact efficiency SDs** (`h3_se.py`, `python $P/h3_se.py x eff`). These are the
contamination influence function on H3's 36 cells. EIF means are 0 to 1e-15. Efficiency SD:
intercept 14.384, `a` 14.953, `W` 10.101 (efficiency SE at n = 2,000: 0.322, 0.334, 0.226).

**Probe 2, defect check at large n** (`h3_se.py`, `python $P/h3_se.py x big`). One `fit_msm` fit
at n = 400,000. The fitted curve's mean per support cell against the exact EIF has correlation
0.99996 / 0.99994 / 0.99996 (intercept / `a` / `W`) and slope 0.992 / 0.983 / 0.992.
`sqrt(n)·SE` is 14.32 / 14.86 / 10.06, within 0.5% to 0.6% of the efficiency SDs. **The curve
is the efficient influence function. No defect.**

**Probe 3, confirmation at n = 2,000 on 3,000 disjoint draws** (`h3_se.py`, then `h3_an.py`:
`python $P/h3_se.py $S/h3_n2000.csv n2000 3000`; `python $P/h3_an.py $S/h3_n2000.csv`). No
failed fits.

| coefficient | coverage [99% CP] | SE ratio [99% boot] | bias/SD | empSD / eff | rmsSE / eff | oracle-SD cov |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| intercept | 0.9087 [0.894, 0.922] | 0.913 [0.883, 0.948] | 0.083 | 1.043 | 0.965 | 0.951 |
| `a` | 0.9323 [0.920, 0.944] | 0.945 [0.916, 0.978] | 0.085 | 1.051 | 0.998 | 0.946 |
| `W` | 0.8720 [0.856, 0.887] | 0.891 [0.859, 0.925] | -0.085 | 1.050 | 0.954 | 0.954 |

The under-coverage is confirmed. The shortfall has two parts. The estimator's sampling SD is 4%
to 5% above the efficiency SD, which is a second-order excess of a logistic fit on about 300
rows. The plug-in SE sits 3% to 5% below efficiency on intercept and `W`, and on target for `a`.

**Probe 4, n = 8,000 on 1,500 draws** (`python $P/h3_se.py $S/h3_n8000.csv n8000 1500`;
`python $P/h3_an.py $S/h3_n8000.csv`).

| coefficient | coverage [99% CP] | SE ratio [99% boot] | empSD / eff | rmsSE / eff |
| --- | --- | --- | ---: | ---: |
| intercept | 0.9400 [0.922, 0.955] | 0.978 [0.935, 1.025] | 1.013 | 0.993 |
| `a` | 0.9553 [0.940, 0.968] | 1.025 [0.979, 1.072] | 0.976 | 1.001 |
| `W` | 0.9387 [0.921, 0.954] | 0.989 [0.944, 1.035] | 0.997 | 0.990 |

Both parts vanish at four times the size. That is O(1/n) behaviour, and it matches the owner
`X8-logit-small-stratum` on L1 (registered SE ratio 0.901 at about 400 stratum rows, calibrated
at four times the size).

**Class.** A finite-sample SE-leg red with no defect. It does not meet the guide's
finite-sample definition at n = 2,000, because the SE-ratio interval excludes 1 there. The
declared reading routes exactly this case: "if the oracle-SD coverage is consistent with 0.95
and the SE-ratio 99% interval lies entirely below 1, the red is the variance estimate's and goes
to the owner of that SE leg". **Owner: `X8-logit-small-stratum`**, which gains H3's readings as a
second law. Its close condition ("a small-sample interval correction with its own registered
study passes") stands. An SE correction for working-model coefficients is outside Fix-3's scope
(plan 0, B-2).

**The binary-coefficient falsifier.** It fired as declared: `ho_logit_msm_a` failed its lower
leg by 0.0005, and `capped_t_binary_control` passed (0.9425). The comparison cannot separate
"normal against t" from the SE shortfall. At df 46 the t widens by about 2%, which partly offsets
a 5.5% SE shortfall. On `W` the t still fails (0.892), and on L1's `logit_msm_v2_a` it
over-covers (0.966, Kish 0.971). The t does not repair the mechanism.

The declared consequence ("they take the capped t") should therefore not be adopted. Binary
coefficients keep today's normal reference, which is what PR 2 planned anyway (rule (b)). The
plan's claim that "the normal reference holds for binary coefficients within that model family"
cannot be made. The evidence page states H3 as red under the SE-leg owner. Declining a declared
consequence is a decision for Eric (below).

A design weakness, recorded here and not used to relabel the cell: H3 was declared on a stratum
size where the registered `X8-logit-small-stratum` reading already showed an SE ratio of about
0.90. The design review could have seen that the reference falsifier would be confounded. The
cells stay gated and red as recorded.

### `ho_sparse_treat_ate` (composition falsifier fired)

**Competing explanations.** (1) An SE defect in the plain TMLE with heavy weights. (2) Variance
noise at df 24, which the t would fix. (3) The arm-coupling mechanism of plan 2.4, acting through
the treated arm near 1. Plan 2.4 claimed differences are not reached by it.

**Run re-read.** SE ratio 0.985 [0.945, 1.028] contains 1. Oracle-SD coverage 0.956. Bias
0.003 SD. `corr(se, err) = -0.858` (boundary `ate` -0.26, rare `ate` -0.23). Misses: the
interval lies above the truth in 0.0555 of fits and below it in 0.016.

**Probe, 3,000 disjoint draws** (`confirm.py`, then `confirm_an.py`:
`python $P/confirm.py $S/c_ho_sparse_treat.csv ho_sparse_treat 3000`;
`python $P/confirm_an.py $S/c_ho_sparse_treat.csv`). These are the study's own `fit_group` and
`rule_columns`.

| interval | coverage, withheld as misses [99% CP] |
| --- | --- |
| rule (range-logit normal) | 0.9307 [0.918, 0.942] |
| identity normal (today) | 0.9297 [0.917, 0.941] |
| identity moment t | 0.9443 [0.933, 0.955] |
| identity Kish t | 0.9623 [0.953, 0.971] |
| range-logit moment t (`logit_t`) | 0.9473 [0.936, 0.957] |

- SE ratio 0.981 [0.947, 1.016]; RMS ratio 0.992; oracle-SD coverage 0.952; withheld 0.0007;
  median moment df 23.6; median Kish 11.7. `corr(se, err) = -0.863`.
- Rule misses: the interval lies above the truth in 0.0553 of fits and below it in 0.0140.
- Conditioned on the sign of the `ey[1]` error, the interval lies above the truth in 0.102 of
  fits when `ey[1]` is overestimated and in 0.000 when it is underestimated. It lies below the
  truth in 0.000 and 0.031 respectively.
- `corr(se_ate, err_ey1) = -0.901`. The median share of the `ate` variance from the `ey[1]` arm
  is 0.907.
- Logit-t misses, same fits (one-off read of the same CSV): the interval lies above the truth in
  0.040 of fits and below it in 0.012.

**Class.** A genuine refutation of the "normal reference for differences" rule, and of plan
2.4's premise that a difference is not reached by mechanism 1. When one arm sits near its bound
and carries about 90% of the difference's variance, its coupling (an estimate pushed toward 1
comes with a smaller SE) passes into the difference. The `atanh` map does nothing about it,
because the difference is far from ±1. No defect: the SE ratio contains 1, the oracle-SD coverage
is 0.952, and the miss pattern follows the mechanism exactly.

Not finite-sample under the guide either, because the coverage is not consistent with 0.95.
Today's identity interval is just as red (0.930), so not flipping leaves a known red in place.

**The declared consequence.** It names logit-t. Logit-t passes here, but (a) its pass is measured
on the same fits that fired the falsifier, since `control_passed` is a condition of firing, so it
is not out-of-sample evidence; and (b) it is a symmetric widening, and the misses stay one-sided
(0.040 against 0.012). Across the run's other difference cells logit-t stays inside the band:
boundary n1000 0.9435, leverage 0.951 and 0.948, DR-TMLE 0.9405, rare 0.9455 with 1.85% withheld.
That is consistent, but those laws chose the rule. Route: below.

### `ho_hurdle_ey1` (df falsifier fired)

**Competing explanations.** (1) A defect in the stratified TMLE curve with `CellMeans`.
(2) Learner leverage: cells of about 6.5 rows shrink the in-sample residuals, an HC0-type bias.
(3) Skewness: Hall's one-sided term, with right skew (a low estimate comes with a low SE), which
no symmetric df corrects. (4) The moment df is too large (the declared falsifier's reading).

**Run re-read.** SE ratio 0.949 [0.909, 0.993]; RMS ratio 0.965; oracle-SD coverage 0.947;
`corr(se, err) = 0.67`; misses 0.0546 against 0.015; noise ratio 1.56.

**Probe 1, 3,000 disjoint draws** (`python $P/confirm.py $S/c_ho_hurdle.csv ho_hurdle 3000`;
`python $P/confirm_an.py $S/c_ho_hurdle.csv`). Two lost fits (empty design cell), counted as
misses.

| estimand | rule (moment t) | identity normal | Kish t | SE ratio [99%] | corr(se, err) | moment-t misses (interval below / above truth) | Kish misses |
| --- | --- | --- | --- | --- | ---: | --- | --- |
| `ey[1][V=2]` | 0.9300 [0.917, 0.942] | 0.9177 | 0.9427 | 0.934 [0.902, 0.964] | 0.650 | 0.057 / 0.012 | 0.048 / 0.009 |
| `ate[V=2]` | 0.9330 [0.920, 0.944] | 0.9247 | 0.9443 | 0.944 [0.911, 0.977] | 0.424 | 0.046 / 0.020 | 0.041 / 0.014 |
| `ey[0][V=2]` | 0.9347 [0.922, 0.946] | 0.9220 | 0.9513 | 0.956 [0.925, 0.990] | 0.699 | 0.052 / 0.012 | 0.038 / 0.010 |

Oracle-SD coverage is 0.949 to 0.955. `ho_hurdle_ate` passed in the run at 0.949, but on fresh
draws it reads 0.933 (lower CP 0.9204, just above the margin). The continuous class's real reading
on H2 is about 0.93 on all three estimands.

**Probe 2, a hand-built curve and leverage** (`h2_leverage.py`, then `h2_leverage_an.py`:
`python $P/h2_leverage.py $S/h2_lev.csv 3000`; `python $P/h2_leverage_an.py $S/h2_lev.csv`). The
draws are the same as probe 1's. The hand-built stratum-2 curve uses cell-mean Q (the fluctuation
is zero on a saturated fit with g constant in each cell) and a logistic g. Its estimate equals the
fit's to within 7e-15, and the median ratio of its SE to the fit's is 0.9997. **The estimator and
its curve are implemented as derived. No defect.**

Dividing each residual by `sqrt(1 - 1/n_cell)` (the HC2 form; a diagnostic, not a proposal) gives:

| estimand | SE ratio, plug-in → leverage-adjusted | moment-t coverage, plug-in → adjusted | adjusted misses (interval below / above truth) |
| --- | --- | --- | --- |
| `ey[1][V=2]` | 0.934 [0.902, 0.967] → 0.966 [0.935, 0.999] | 0.9306 → 0.9370 | 0.053 / 0.010 |
| `ate[V=2]` | 0.944 → 0.972 [0.942, 1.005] | 0.9336 → 0.9410 | 0.043 / 0.016 |
| `ey[0][V=2]` | 0.956 → 0.975 [0.945, 1.010] | 0.9353 → 0.9416 | 0.047 / 0.011 |

Leverage explains about half the SE shortfall but only 0.006 to 0.008 of coverage. What remains
is one-sided: the misses stay at about 0.05 on one side against 0.01 on the other. That is
skewness (explanation 3).

**Class.** A genuine refutation of the moment-t rule for skewed continuous outcomes at df about
25. The df falsifier fired as declared. Kish passes, but it passes by widening both sides. Its
misses stay one-sided (0.048 against 0.009 on `ey[1]`), and it over-covers symmetric laws
(Kish section below). So Kish is not a calibrated df either. The learner's leverage is a real,
second SE-leg effect, which the plan scoped out (HC2/HC3). It is not a design defect: any
saturated or flexible learner in small cells has it.

### `lognormal06_ey1`

Diagnosis law. Designed fail probability 0.057 at the exploratory 0.9435. The run reads 0.9335;
SE ratio 0.941 [0.896, 0.991]; oracle-SD coverage 0.9545; misses 0.055 against 0.0115;
`corr(se, err) = 0.57`; noise ratio 3.3.

**Probe, 3,000 disjoint draws** (`python $P/confirm.py $S/c_lognormal06.csv lognormal06 3000`;
`python $P/confirm_an.py $S/c_lognormal06.csv`):

- rule 0.9343 [0.922, 0.946]; identity normal 0.9230; Kish t 0.9487.
- SE ratio 0.953 [0.919, 0.988]; RMS ratio 0.977; oracle-SD coverage 0.954.
- Moment-t misses: interval below the truth 0.050, above 0.015. Kish: 0.043 and 0.008.

The red is confirmed (about 0.937 pooled with the exploratory 2,000). The exploratory 0.944 was
the lucky draw. **Class:** a genuine refutation from skewness, the same mechanism as H2. It
extends the plan's stated heavy-skew limit (lognormal 1.2) down to moderate skew. No defect: the
fit is the stratified TMLE code path that H2's hand-built check validates, with a linear outcome
learner.

## Diagnostic (reported) reds against the declared reading

All numbers are from `properties.csv` at `550f4ae`.

- **`boundary_mean_n500` (`ey1` 0.8595, `ate` 0.8735).** Withholding. Constant cell 0.0955
  against exact 0.1038. Shown-only 0.9502 and 0.9657. As declared (claim limit, plan 6.1). The
  `ey1` SE ratio is 0.881 [0.838, 0.928] at a median df of 5. Reported.
- **`drtmle_v2_ey1` 0.9325.** SE ratio 0.949 [0.909, 0.993]; bias 0.086 SD; foldwise 0.931 with
  SE ratio 0.905. This is the stated exception (plan 2.4) and matches the exploratory 0.929.
  Owner `X8-drtmle-small-stratum`.
- **`lognormal_ey1` (s = 1.2) 0.899.** SE ratio 0.869; misses 0.1005 against 0.0005. The declared
  limit (exploratory 0.888).
- **`rare_ate` 0.932.** Withheld 1.85% (exact 1.56%); shown-only 0.9496; SE ratio 0.987 [0.948,
  1.029]. Reported because its withheld share exceeds 0.5%. As declared.
- **`ho_logit_msm_intercept` 0.904.** The same SE leg as H3 (probes above).

Primary: rule `ey[1][V=2]` 0.954 against shipped 0.917; `ate[V=2]` 0.957 against 0.955
(`summary.csv`, `primary-shipped.csv`).

## The composite: do Kish and logit-t consistently beat the rule?

**Continuous targets, Kish against moment** (`properties.csv` candidates; fresh numbers above):

| cell | moment t | Kish t |
| --- | --- | --- |
| `student_ey1` (symmetric, heavy-tailed) | 0.948 | 0.9615 |
| `student_ate` | 0.9515 | 0.9585 |
| `identity_msm_v2_w` | 0.963 | 0.9655 |
| `lognormal06_ey1` (skewed) | 0.9335 (fresh 0.934) | 0.9435 (fresh 0.949) |
| `ho_hurdle_ey1` (skewed) | 0.9304 (fresh 0.930) | 0.946 (fresh 0.943) |
| `ho_hurdle_ate` | 0.949 (fresh 0.933) | 0.9565 (fresh 0.944) |

Kish passes all six gated continuous cells. It does so because it is wider everywhere, not
because it is calibrated. On symmetric laws it reads 0.96 to 0.966. The run's `student_ey1`
0.9615 replicates the exploratory over-coverage (0.9675) within Monte Carlo error. **The earlier
rejection of Kish is not contradicted.**

On skewed laws Kish reaches about 0.945 while the misses stay one-sided. The same mechanism makes
both candidates fail differently: coverage tracks skewness, not the df. The boundary readings the
coordinator raised (`boundary_mean__kish_control` 0.9595, `ho_sparse_treat_ey1__kish_control`
0.9605, `logit_t` 0.970 and 0.972) are identity-scale or logit-scale t's on binary means. They
over-cover too and bear only on the rejected "t on binary targets", which they support.

Fix-2's choice of `max(K, 5)` for bands is a different question (a simultaneous critical value)
and does not carry over to the pointwise df.

**Differences, logit-t against range-logit normal.** Logit-t reads 0.94 to 0.95 across the run's
difference cells and 0.947 on H1's fresh draws. The rule reads 0.93 to 0.946, except the primary
(0.957). Logit-t is consistently closer to 0.95, but it never removes the one-sided misses on H1.

**Forking paths.** H1 to H3 have now been looked at. Any rule chosen because it wins on them is
in-sample, whether or not it was a declared alternative: Kish df, logit-t for differences, or t
for binary coefficients. A falsifier's control can only fire when it passes on the same fits, so
"the control passed" is selection, not confirmation. A revised rule needs:

1. a rev 5 plan that states the rule and its mechanism before any simulation;
2. new held-out laws with exact truths and a design review, declared before any fit on them,
   that reach the mechanism found here (for differences: one arm near a bound carrying most of
   the variance, with an unstratified and a stratified version; for continuous targets:
   right-skewed and left-skewed errors at df 15 to 40, plus a symmetric control);
3. a fresh declaration commit and run, with falsifiers that pit the revised rule against the
   current one and against today's interval.

H1 to H3 and the four diagnosis laws then serve only as diagnosis laws.

## Planning call for PR 2

**Recommendation (A): ship the supported class only.**

1. **PR 2 flips bounded binary means** to the range-logit normal interval, with the out-of-range
   and constant-cell statuses for means. Evidence:
   - `boundary_mean` 0.951 with paired gain (b = 110, c = 55, lower bound 0.565);
     `boundary_mean_n8000` 0.952; `rare_ey0` 0.9525; primary 0.954;
   - held-out `ho_sparse_treat_ey1` 0.9595 (fresh 0.963 [0.953, 0.971], mildly over, inside the
     band);
   - neither means falsifier fired, and `logit_t` over-covers means (0.972, fails the upper leg),
     which supports the no-t rule;
   - the witness: 0 of 191 constant-cell fits covered.

   Whether the inherited constant-cell withholding also ships for differences, whose interval
   stays identity normal, is a question for the plan review. The witness measured means only.
2. **Differences: no flip** (plan 7 item 6). They keep today's identity normal interval, which is
   as red on H1 (0.930). The H1 reading goes to a new owner, "bounded difference with one arm near
   its bound", whose mechanism is stated above.
3. **Continuous targets: no flip.** They keep today's normal reference. `lognormal06_ey1` and
   `ho_hurdle_ey1` go to a new owner, "skewed continuous outcome in a small stratum", which
   absorbs the lognormal 1.2 limit.
4. **Binary coefficients:** unchanged, as already planned. The capped-t consequence is not
   adopted. H3 goes to `X8-logit-small-stratum` (SE leg).
5. **Registration:** this study registers as run, under `reporting`, with its red rows and owners.
   No defect was found, so no re-run.
6. **Next step for the refuted classes.** Differences continue inside Fix-3 as a rev 5 plan and a
   PR 3 under a fresh declaration (item 2 of the forking-paths list). Its candidates are logit-t
   (the pre-declared fallback) and an arm-wise range-logit combination of the two arm intervals
   (MOVER-type), which targets the coupling directly. The second needs a first-hand source read
   (Newcombe; Zou and Donner) and a derivation for correlated TMLE arms. Skewed continuous outcomes
   go to a new future item. A skew-aware interval (Hall's transformation, a studentized bootstrap)
   needs sources not yet read (Hall 1992 is listed as unread in plan 0), so it is new theory, not a
   natural extension.

**Alternatives.**

- **(B) Interim moment-t for continuous targets.** It never narrows an interval and raised
  coverage on every continuous cell (+0.005 to +0.019). But it breaks plan 7 item 6 and the
  declared df-falsifier consequence, and its claim would have to say it does not calibrate skewed
  outcomes. Not recommended.
- **(C) Adopt logit-t for differences now, as the declared consequence names.** Its only held-out
  pass is the triggering fits (in-sample), and it leaves the misses one-sided. Not recommended
  without item 2's fresh laws.
- **(D) Close Fix-3 at PR 2 and route differences to a new future item too.** Smaller, but it
  leaves a measured red on today's difference interval without a fix in the row that owns small-
  sample Wald intervals. Acceptable if Eric prefers to keep Fix-3 small.

**For Eric.**

1. PR 2 ships a subset of E1, which approved range-logit for means and differences: means only.
   This changes what ships.
2. Continue in Fix-3 (rev 5 plus PR 3 for differences; recommended) or close at PR 2 and route to
   future items (D).
3. Decline the binary-coefficient falsifier's declared consequence (the capped t) and keep the
   normal reference, on the evidence above.

**Re-declaration.** The current study needs none. No defect was found, and its reading stands as
recorded. A fresh declaration (a new study on new held-out laws) is needed for any revised rule
for differences or continuous targets.

Rev 5 of the plan changes:

- PR 2's scope (means only; plan 1.1 item 4, 3.1, 6.1 text);
- the audit (5.6): only bounded means are recomputed, and the continuous-target refits and their
  `B` bound drop out;
- the owners (5.5): two new owners, and H3 added to `X8-logit-small-stratum`;
- 2.4's withdrawn premise on differences;
- the evidence page: classes claimed, classes measured as limits.

## Run re-reads

The run's per-replicate numbers quoted above (mean and RMS SE ratios, `corr(se, err)`, skewness,
miss sides, noise ratio) were computed once from `tests/canonical/small_sample_wald/property-replicates.parquet`.
The code groups rows by `cell` (positive and diagnostic rows, not controls) and keeps finite
estimates. Then: `err = estimate - truth`; SE ratio `mean(std_error) / sd(err)`; RMS ratio
`sqrt(mean(std_error^2)) / sd(err)`; misses `rule_upper < truth` and `rule_lower > truth`; noise
ratio `var(se^2) / mean(se^2)^2 / mean(2/nu)`. H3's empSD/eff and rmsSE/eff on the run's own fits
were 1.059 and 0.960 (`W`), 1.060 and 1.003 (`a`), 1.066 and 0.970 (intercept). The fresh probes
reproduce them.
