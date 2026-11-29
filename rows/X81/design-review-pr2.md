# X81 PR 2 design review: `adaptive-iptw-regime-missing-crossfit`

Reviewed at `61a2c0d` on `claude/x81-pr2` against plan rev 5.1 section 5.2. I read the study
module, the properties module, the design test (13 tests pass) and the gate's committed
`tests/canonical/adaptive_iptw/` artifacts. Probes: 3 draws of each fit, 20 draws of `ma_regime_cf`,
and 40 paired draws of `rm_cf_perturbed` beside the in-sample `fit_rm` on the same frames and seeds.
Scripts are in the session scratchpad (`x81-pr2-dr1/d1.py`-`d7.py`). Nothing was committed.

## Verdict

**Queue after fixes.** There is no blocker. Every gated cell passes with probability of at least
0.99, and the control fails with probability 1.000. The fixes correct numbers in the declared
design (the predicted cross-fitted displacement, and the population model's untargeted SD ratio
and paired variance). None of them moves R, n, a threshold, a cell or the red reading's structure.

## Gated cells (R = 800 per scene, primary 1,000)

| cell | predicted b | P(pass) declared | P(pass) at the empirical anchor | control power | smallest cell |
| --- | --- | --- | --- | --- | --- |
| `bias/ey_d__regime_missing_crossfit` | 0 | 0.99999 | 0.994 at \|b\| = 0.07 | n/a | W2·A1·Δ0 ≈ 30 per draw; ≈24 in a leave-two-out complement; 12 key rows (I = 1, W2) per test fold |
| `bias/ey_s__regime_missing_crossfit` | 0 | 0.99999 | 0.994 | n/a | same |
| `bias/ate_s_vs_d__regime_missing_crossfit` | 0 | 0.99999 | 0.994 | n/a | same |
| `bias/ey_d__regime_missing_treatment_crossfit` (MA, n = 7,000) | 0 | 0.99999 | 0.994 | n/a | 61 per draw (gate identifiability item) |
| `targeting_necessity/rm_cf_d__targeted` | 1.8e-13 | 0.99999 | 0.994 | n/a | as rm |
| `targeting_necessity/rm_cf_d__untargeted` (control) | 0.899 (declared), ≈1.13 (empirical) | fail 1.000 | fail 1.000 | 1.000 at 800 and at 400 | as rm |
| displacement ≥ 1.0 (`least displacement over labels`) | 1.110 (declared), **≈1.073 cross-fitted** | 0.961 (independence floor) | 0.997 (paired V ≈ 0.0037) | n/a | as rm |
| primary, 3 point keys, R = 1,000 | 0 | 1.000 | 0.999 at \|b\| = 0.07 | n/a | as rm |

The anchor \|b\| = 0.07 is the largest standardized bias of the gate's cross-fitted
saturated siblings (`composite_l1` 0.070 and `missing_treatment_crossfit` -0.072, both at R = 400).
Probability of at least one false red over the five verdict rows and the displacement: 0.003 at
b = 0, 0.033 at \|b\| = 0.07, and 0.22 at \|b\| = 0.10.

## Checks

1. **Law.** All three regime estimands are well defined. I recomputed three truths by hand:
   l1 ψ_d = .5·.4 + .3·.5 + .2·.2 = 0.390; ψ_s = .24 + .132 + .056 = 0.428 (so the contrast is
   0.038); MA ψ_d = .5·¼ + ¼·¼ + ¼·½ = 0.3125. All match `gate.truths`. Positivity holds: the
   smallest key mechanism is 0.15 on l1 (W0: 0.6·0.25) and 0.125 on MA (W2: ½·½·½). The cells
   are adequate. The thinnest response cell (W2, A1) has about 120 training rows, so the chance
   that it lacks a class is about 0.8^120 ≈ 3e-12 per complement. MA inherits the gate's n = 7,000
   identifiability argument.
2. **Control.** The perturbation raises the fitted probability of the rule arm, so the
   Horvitz-Thompson mean falls. Empirically, cross-fitted mean(U − T) = -0.0206 ± 0.0002 over 40
   paired draws. The untargeted standardized bias is about 1.13, so the power is 1.000.
3. **Ladder and size.** Degree 2 on three mechanism clusters per key spans the cluster means.
   The cross-fitted targeted SD (0.0219) equals the in-sample SD on the same draws (0.0219), so
   there is no SD inflation.
4. **Pass probabilities.** See the table. R = 400 fails the family (0.923). R = 800 is correct.
5. **Something to measure.** Nothing is vacuous. The response mechanism π depends on A in l1,
   and π_A depends on A in MA at W = 1, so dropping either factor would move the limit. The
   contrast is nonzero (0.038 with SD about 0.0054). The mutations that are blind to the truth
   (fold leakage, a pooled design) are invisible to saturated learners, but plan 4.2 M1-M5 and
   the fold-independence unit tests cover them.
6. **Comparator.** None (accepted).
7. **Declaration.** `RED_READING` and the `reporting` policy are declared before the run, in both
   the module and `CONFIGURATION`.

## Findings

**F1 (should-fix; changes the declared prediction, not the gate).** The cross-fitted displacement
is about 1.073, not 1.110. The module docstring and the design test argue that "the untargeted
displacement is the exact-law displacement of the in-sample `rm` spec". That holds only to first
order. On 40 paired draws on the same frames and seeds, cross-fitted mean(U − T) is -0.02059 and
in-sample mean(U − T) is -0.02174, each ± 0.0002. The gap is the Jensen term of the held-out 1/ĝ.
Scaled by the committed in-sample reading (1.132), the cross-fitted displacement is about 1.073,
so the margin over the 1.0 floor is 0.07 SD, not 0.11. Its pass probability is still 0.997
(0.986 at D = 1.06). The risk is in the red reading: "a red displacement is a defect suspect and
never a finite-sample red" is then about 1% likely to fire with no defect behind it.
Smallest fix: record the expected cross-fitted displacement (about 1.07) and its pass probability
in the docstring and the plan. Either keep the strict reading knowingly, or add one clause: a
displacement red whose 99% interval contains the predicted cross-fitted displacement is
diagnosed first. R and the floor do not change.

**F2 (should-fix; corrects declared numbers, verdict unchanged).** The population model's
untargeted SD ratio (1.235) and paired variance (0.473) disagree with the data. The committed
in-sample `rm_d` rows (R = 800) give a ratio of 0.943 and a paired variance of 0.0042
(correlation 0.9995). My cross-fitted probe gives 0.947 and 0.0037. So the declared control b of
0.899 is an underestimate (empirically about 1.13), and the "exact" displacement probability of
0.9986 rests on the wrong V. Both errors are conservative. However, `test_the_population_reproduces_the_plan_reading`
asserts 1.235 and 0.899 as if they were the truth. Smallest fix: state in the plan and the test
that `untargeted_sd` treats ĝ as fixed, so it is an upper bound, and cite the empirical
0.94 / 0.004. Alternatively, drop the "exact" claim.

**F3 (nit).** The control verdict (`bias_discriminated`) is two-sided, and the design test takes
`abs(b)`. A sign error in the perturbation would still give a failing control. Smallest fix:
assert in the design test that the predicted untargeted error is negative, or say in
`RED_READING` that a control failing upward is a defect suspect.

**F4 (nit).** "Each size is the gate study's sibling scene, so the readings are comparable" holds
only for the necessity row. The gate's in-sample `ey_d__insample_regime_missing` row reads the
perturbed fit (its standardized bias, -0.039, equals that of `rm_d__targeted`). This study's bias
rows read the saturated fit (i). Smallest fix: reword the sentence.

**F5 (nit).** Plan 5.2 still declares a budget of 1.1 CPU-h, from timings of 0.68 s and 1.57 s
per fit. The module declares 0.8 CPU-h from timings of 0.44, 0.51 and 0.89 s. My probe
reproduces those timings (0.43-0.61, 0.49-0.54 and 0.89-1.01 s), so the work is about 0.53 CPU-h.
Smallest fix: update the plan to 0.8 CPU-h.


## Remediation (2026-11-29)

| finding | outcome | commit | reason |
| --- | --- | --- | --- |
| F1 | fixed; strict reading kept | daef9e12e (plan 5.2 edited, uncommitted) | `MEASURED_DISPLACEMENT = 1.073` recorded with its pass probability (0.997; 0.988 at 1.06) in the module docstring, the design test and plan 5.2. The diagnose-first clause was rejected on merit: near the floor the estimate's SD at the measured paired variance is 0.025, so the 99% interval of any red ends below 1.065 and cannot contain 1.07; the clause could never fire, and a red is evidence at the 1% level against the prediction (P(red, no defect) = 0.003). `test_a_red_displacement_excludes_the_measured_prediction` pins the argument. Floor, R, n unchanged |
| F2 | fixed | daef9e12e | the model's 1.235 and 0.473 are labelled the model's first-order and known-weights values (upper bounds); `MEASURED_SD_RATIO = 0.947` and `MEASURED_PAIRED_VARIANCE = 0.0037` cited, with the in-sample 0.943 / 0.0042; a new test asserts the model values bound the measured ones and the control b 0.899 is below the measured 1.13; `exact_variance` renamed `model_variance` |
| F3 | fixed | daef9e12e | `test_the_untargeted_error_has_the_perturbation_s_sign` asserts the predicted untargeted error is negative |
| F4 | fixed | daef9e12e (plan 5.2 edited) | the comparability sentence now holds for the necessity row only and says the bias rows read fit (i) while the gate's `ey_d__insample_regime_missing` reads the perturbed fit |
| F5 | fixed | plan 5.2 (uncommitted) | budget paragraph now gives the 0.44 / 0.51 / 0.89 s timings, 0.53 CPU-h of work and 0.8 CPU-h |

Note: the sizing rule still reads the first-order displacement 1.110 with the independence
variance. Re-based on the measured 1.073 with that variance it would give 0.88 < 0.95 at R = 800,
but the measured paired variance gives 0.997; R was not moved (the task forbids it), and the
design test asserts the measured pass probability against the strict target.
