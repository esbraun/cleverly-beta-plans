# Fix-3 plan review 5 (rev 5): PR 2 scope, PR 3 constructions and study 2 `asymmetric-wald`

**Part A, plan: amend then implement.**
**Part B, study 2 design: amend then run.**

Counts (both parts): **0 blocker, 3 major, 4 minor, 1 nit.**
Part A: 1 major, 3 minor, 1 nit. Part B: 2 major, 1 minor.

Reviewed: `rows/Fix-3/plan.md` rev 5 (plans `7495047`); `rows/Fix-3/postrun-review.md`;
`origin/main:rows/Fix-3/sources-2.md`; `rows/Fix-3/exploratory/rev5/*.out`; cleverly-tmle PR 1 branch
`origin/claude/project-thread-ehxpx0` (`5e11aac`).

**No estimator was fitted on D1, D2, C1, C2 or C3.** The only computation on C3 is a quadrature of the
true curve's population moments. Check script: `rows/Fix-3/exploratory/review5/gate_power.py`, run as
`.venv/bin/python gate_power.py`. Its full output:

```text
R=2000: lower leg fails at coverage .930 0.821, .9285 0.880, .935 0.513; upper leg fails at .960 0.0037, .965 0.061, .970 0.379
   tail clause fires at .040 0.020 .045 0.179 .050 0.555 .055 0.871 .058 0.9556
R=4000: lower leg fails at coverage .930 0.583, .9285 0.718, .935 0.145; upper leg fails at .960 0.0000, .965 0.001, .970 0.073
   tail clause fires at .040 0.037 .045 0.420 .050 0.899 .055 0.996 .058 0.9997
C3 ey[1][V=2]: m 300, curve skew -0.085, kurtosis 29.8, mu6/mu2^3 2982, nu_pop 20.8; sd(a_hat) 0.0295, E|a_hat| 0.0235; predicted mean width ratio over capped t 1.049
```

## Part A: plan

### Theory checks that pass

- **Correlated MOVER (9.2).** The display matches the Zou-Donner structure. The variance at the lower
  limit is evaluated at `(l_1, u_0)` with half-widths standing in for `z s_j`, and the sign of the
  covariance term follows from `var(d) = s_1^2 + s_0^2 - 2c`. With symmetric arm intervals it reduces
  exactly to `d ± z se(d)` for every `r` (T29 pins this). The plan marks the correlated form as its own
  derivation, which is correct: sources-2 §8 records that Zou-Donner was not obtained and that Tang's
  formula is for independent arms. No finding.
- **MOVER second-order claim.** The logit endpoint shift `(1-2p) z^2 s^2 / (2p(1-p)) = (z^2/2) gamma_B s`
  is correct: a second-order expansion of `f^-1(f(p) ± z s f'(p))` with `f''/f' = (2p-1)/(p(1-p))`.
  The Edgeworth coefficient `(2z^2+1)/6 = 1.45` against `1.92` is correct, so the logit scale
  over-corrects by about 30%. The plan states plainly that MOVER is not second-order correct and lets
  the tail clause bound the claim. No finding.
- **Skew-widened t: the formula and the hull.**
  - `a = (1/6) sum u^3 / (sum u^2)^{3/2} = gamma / (6 sqrt m)` is DiCiccio-Efron (6.6) (T26's 0.096225
    checks).
  - `q_p = z_p - a(2 z_p^2 + 1)` inverts the one-term Edgeworth expansion of a studentized mean. Both
    endpoints shift by `+a K se`, and the sign is right: for right-skewed terms the studentized
    statistic is left-skewed, so the upper endpoint moves out.
  - The hull contains the capped-t interval on every sample, so its coverage is never below the
    capped t's.
- **Widen-only: principled or fudge?** Principled. It is the hull of two intervals, each with a stated
  rationale. It never loses coverage to the capped t, and noise in `â` costs width only. The cost is
  explicit: on a skewed law the light side over-covers at order `|gamma| m^{-1/2}`, so the interval is
  conservative rather than equal-tailed. The plan says so (8.13; claim row). The rejection of the
  two-sided shift rests on a stated mechanism (`â` correlated with the error on t3, 0.51) and on the
  `0.115 E[delta^2]` loss, which is the correct second derivative. No finding beyond A1.
- **PR 2 scope and 8.11.** Endorsed. Withholding a difference whose arm is constant follows CLAUDE.md
  ("refuse ... explain what is missing"): its SE omits a variance component that no PR 3 interval can
  restore, and the identity interval covers only 0.82 to 0.86 at those fits (`withheld_diffs.out`:
  164/191, 14/17, 31/37). The cost (0.953 → 0.872 at n = 500) is stated for Eric. PR 1's
  `effective_df` already returns `None` unless the family is `"gaussian"`, and `ci` does not read it
  (branch `influence.py:1012-1024`, `:1049-1068`), so nothing ships a t before PR 3. No finding.

### A1. MAJOR: the claim of a second-order heavy side contradicts the plan's own uncorrected bias term

Evidence. Section 9.3 says the Edgeworth polynomial "applies when the remainder is `O_p(1/m)`", and the
second-order argument concludes that "each one-sided miss is at most `alpha/2 + O(1/m)`". The same
section says the remainder's mean "shifts `T` by `O(m^{-1/2})`: that is DiCiccio and Efron's bias term
`z_0`, which this construction does not correct". These cannot both hold.

A remainder that is `O_p(1/m)` on the scale of `psi` is `O_p(m^{-1/2})` on the studentized scale,
because `se ~ m^{-1/2}`. That is the same order as the acceleration term `a K`. TMLE's second-order
remainder, a product of nuisance errors, has a nonzero mean of order `1/n` even with correctly
specified parametric nuisances. So with `z_0` uncorrected, the heavy-side miss is
`alpha/2 + O(m^{-1/2})` in general, not `alpha/2 + O(1/m)`.

The diagnosis readings agree. After the correction the heavy tails are still 0.035 to 0.039 against a
nominal 0.025 at `m` of 120 to 200 (9.3 table: H2 0.039 and 0.035, lognormal 0.6 0.038). That excess is
first order in size. A smaller point: `â - a = O_p(1/m)` needs a finite sixth moment of the curve terms,
because the variance of the sample skewness involves `mu_6`. The plan does not state this. On C3 the
curve's `mu6/mu2^3` is 2,982 (`gate_power.py`).

Remediation. Restate 9.3, the claim row and 9.10:
- The construction removes the curve-skewness term of the studentized statistic's expansion. It does
  not remove the remainder's bias term `z_0`, which is of the same order.
- The heavy-side error is therefore `O(m^{-1/2})` in general. It becomes `O(1/m)` only when the
  remainder's mean is `o(n^{-1})`, or when `z_0` is corrected.
- The stated conditions include a finite sixth moment.

The per-tail claim then rests on the tail clause alone, which is what 9.6 already does.

### A2. MINOR: "`r` is near 0 in practice" is a property of the diagnosis laws, not of TMLE arms

Evidence. 9.2: arm curves "share only their `Q`-terms, so `r` is near 0 in practice". The covariance is
`Cov(Q_1(W), Q_0(W))`, the residual terms being disjoint in `A`. That covariance is large whenever `W`
is strongly prognostic relative to the weighted residual variance. The diagnosis laws have weak `W`
effects, hence the median 0.003 to 0.009.

Remediation. Say "near 0 on the diagnosis laws, where `W` is weakly prognostic". The term is kept and
T29 tests it, so nothing else changes.

### A3. MINOR: a stale PR 2 code row, and line numbers that predate PR 1

Evidence.
- The 3.1 table row for `influence.py` (plan line 603) still reads "`effective_df` otherwise (PR 2)".
  The rev 5 preamble (lines 588-596) moves that reading to PR 3.
- Sections 1 to 8 cite `1136744`, but PR 2 builds on the PR 1 branch, where `influence.py` moved:
  `_wald_interval` is at `:1049` (was `:814`), `_plugin_wald_test` at `:1104` (was `:869`), and
  `parameter_bounds` at `:159` (was `:151`). I checked with
  `git show origin/claude/project-thread-ehxpx0:src/cleverly/inference/influence.py | grep -n`.
  `tmle.py:6033`, `tmle.py:2336` and `multiplier.py:756, 789` are unchanged.

Remediation. Correct the row, and cite the branch lines for every PR 2 site in the PR 2 brief.

### A4. MINOR: 8.12 routes a red with SE ratio 0.889 to an owner without citing the guide's condition

Evidence. `guide/studies.md`, "Red cells": a red row is finite-sample only when the 99% interval of its
SE ratio contains 1. "Any other red row is a defect suspect." `ho_logit_msm_w` has an SE ratio of 0.889
at R = 2,000, and 8.12 routes it to `X8-logit-small-stratum`. The post-run diagnosis (the shortfall
vanishes at four times the size) is the evidence that clears the defect suspicion, but 8.12 does not say
that this is the basis on which the guide's default reading is overridden.

Remediation. In 8.12, state that the red is a defect suspect by the guide's literal rule, and cite the
decay diagnosis as the finding of no defect. Eric's decision then covers both the routing and the
declined consequence.

### A5. NIT: p-value inversion and monotonicity for MOVER

9.9 asserts that "both constructions' endpoints are monotone in `alpha`". For MOVER, the partial
derivative of the square root in `h_1` is `(h_1 - r h_0) / sqrt(...)`, which is negative when
`r h_0 > h_1`. Joint growth of the two half-widths keeps the endpoint monotone in practice, but the
claim needs a line of argument. Alternatively, T31 can include an `r = 0.8` fixture with unequal arms.

## Part B: study 2 design

### Independence of D1 to C3

**No estimator has been fitted on them.** `rev5_design.py` uses quadrature and finite sums, and every
other rev 5 script names diagnosis laws only. C1 (gamma, arm-dependent scale), C2 (left skew, bounded
continuous) and C3 (Laplace) differ in error family or direction from every diagnosis law. See B3 for
D1 and D2.

### Can each falsifier and the tail clause fire?

- **MOVER and Skew** (lower leg or tail clause). A construction that failed as rev 4's did (one-sided
  misses of 0.051 to 0.058) fires the tail clause with probability 0.90 to 0.9997 at R = 4,000. The
  lower leg fires with probability 0.58 to 0.72 at coverage 0.93 to 0.9285. Both falsifiers can fire.
- **MOVER against today's interval.** Can fire. It needs MOVER to be worse than the identity interval
  on the same fits.
- **Means.** Can fire, on either leg or the tail clause.
- **Harm.** It cannot fire at any plausible harm (B1).
- **Mutation witnesses.** Powers 0.99973 and 1.0 (`rev5_sizing.out`). No finding.

### B1. MAJOR: the harm falsifier cannot fire; the harm it targets is width, which no clause gates

Evidence. Harm fires when `c3_ey1` or `c3_ate` fails its upper leg. The hull contains the capped t on
every sample, so harm can show in coverage only as over-coverage. The upper leg fails with probability
0.073 at a true coverage of 0.970, and 0.001 at 0.965 (`gate_power.py`, R = 4,000). On the symmetric
diagnosis law t3, the skew-widened interval read 0.955 at 4% to 6% extra width (9.3).

The real cost on a symmetric law is width. C3's curve is heavy-tailed through the weights (kurtosis
29.8). The variance of `â` then predicts a mean width ratio over the capped t of about 1.05
(`gate_power.py`, a normal approximation to the sampling variance of the skewness). The plan reports
width and calls a value above 1.10 "a stated limit", which gates nothing. As declared, the symmetric
control has nothing to measure.

Remediation. Before the declaration, compute the predicted width ratio on C3 exactly from the law's
moments, as `rev5_design.py` computes the other quantities. Replace the coverage-based harm clause with
a width clause. For example, the 99% bootstrap upper bound of the mean width ratio over the capped t is
at most a declared threshold, chosen from 8.13's accepted cost, and an exceedance falsifies the claim
of no harm on symmetric laws. Keep the upper leg as a reported reading.

### B2. MAJOR: the family's pass probability of 1.0000 is expected; what R = 4,000 does to the gate is not stated

Answer to the question. A well-sized gate should pass at perfect calibration with probability near 1,
so 1.0000 is not by itself a problem. Whether the gate is meaningful depends on its power against the
failures it targets, and here the tail clause carries it:

- **Tail clause.** It fires with probability 0.899 at a true one-sided miss of 0.050 and 0.9997 at
  study 1's refuted 0.058, against 0.037 at 0.040 (`gate_power.py`). It is correctly sized to tell the
  refuted mechanism from the corrected one. It does not certify "1.5 times nominal": with the 99% CP
  lower-bound form, a cell passes with up to 182 of 4,000 one-sided misses, 0.0455
  (`rev5_sizing.out`), and the clause's 50% firing point is about 0.045.
- **Coverage legs.** R = 4,000 weakens them against the refuted coverage level. Under an equivalence
  band, more replications make "inside the band" easier to establish. The lower leg fails with
  probability 0.821 and 0.880 at coverage 0.930 and 0.9285 at R = 2,000, but only 0.583 and 0.718 at
  R = 4,000.
- **The guide's R rule.** `guide/studies.md` (Sizing: "the smallest multiple of 400 with a family-wise
  pass probability of at least 0.95") gives R = 2,000 (0.9721). R = 4,000 is defensible only for the
  tail clause's power (0.555 → 0.899 at 0.050; 0.9556 → 0.9997 at 0.058). The plan states neither the
  departure from the rule nor the trade.

Remediation.
- State the departure from the guide's R rule, with the tail-clause power as its reason, and the cost to
  the coverage legs.
- In 9.3, 9.7 and the claims, describe the tail clause as what it tests: no one-sided miss rate shown
  above 0.0375, which at R = 4,000 passes observed rates up to 0.0455. Avoid wording a reader will take
  as "at most 1.5 times nominal".
- Give the 1.5 multiplier a reason independent of the diagnosis readings, which already sit at 1.4 to
  1.6 times nominal (0.035 to 0.039). For example: halfway between nominal and the refuted 2.2 times.
- No margin moves. The registry band stays as it is.

### B3. MINOR: D1 and D2 are new laws in the mechanism classes the candidates were read on

Evidence. D1 (a binary arm near 0 inside a stratum, stratified TMLE, correct logistic models) is the
mechanism of the `rare` diagnosis law, and `candidates.out` reads MOVER on `rare_ate` (0.9503). D2 (a
sparse arm near 1, no strata) mirrors H1, on which MOVER was read (0.9567). The plan compares D1 only
with H1 ("differs from H1 by the arm's direction"). Nothing has been fitted on either law, so they are
valid held-out draws. They test new parameter values in known mechanism classes, not new mechanisms.

Remediation. Say so in 9.5 and on the evidence page, and compare D1 with `rare` as well as H1.

### No finding

- **Truths and design quantities:** exact (quadrature or finite sums), and the withheld shares come from
  the exact constant-cell formula.
- **Seeds:** a new `StudyRecord` stream, disjoint from study 1 and from the exploratory streams
  `2**40 + ...` and `2**41 + ...`.
- **Budget:** declared 12 CPU-hours. Study 1, which included 4,000 stratified DR-TMLE fits, took
  11,135 wall seconds on 4 jobs, about 12.4 CPU-hours (`run.log` at `5e11aac`). Study 2 has no DR-TMLE.
  At 0.14 to 0.27 s per owner fit and under 0.1 s per small fit, 56,000 fits cost about 1.5 to 2
  CPU-hours. The declared 12 holds.
- **Paired gains:** sized; `c = 0` by nesting is correct for the hull against the capped t.

## Rev 6 confirmation

Read at `ebda1d6`: the plan's Rev 6 table (plan.md:50-56), 9.7's gated-cell rule and falsifiers
(plan.md:1514-1566), the sizing table (plan.md:1596-1604), `exploratory/rev5/rev6_sizing.out` and
`exploratory/rev5/width_predict.out`. No estimator was run on any held-out law. Nothing new was run
here: every number below is quoted from those two outputs.

**Verdicts.**

- **Part A: implement.**
- **Part B: run.** One nit (R6-1) can be folded in during implementation.

| finding | rev 6 | status |
| --- | --- | --- |
| A1 MAJOR, heavy-side claim against the uncorrected `z_0` | claim reworded to what the tail clause tests: "no one-sided miss rate shown above 0.040 at 99% (passing observed rates up to 0.0483)". No per-tail rate is derived, with `z_0` named and the sixth moment stated (plan.md:120-121) | resolved |
| A2 minor, `r` near 0 | adopted per the table | resolved |
| A3 minor, stale 3.1 row and line numbers | adopted per the table | resolved |
| A4 minor, 8.12 against the defect-suspect rule | 8.12 now goes to Eric as a decision, which is the right owner | resolved (pending Eric) |
| A5 nit, MOVER monotonicity | adopted | resolved |
| B1 MAJOR, harm falsifier cannot fire | replaced by the C3 width clause (below) | resolved |
| B2 MAJOR, R rule, coverage-leg power, tail threshold | split reading (below); tail threshold 0.040; the trade is stated per failure pattern | resolved |
| B3 minor, shared mechanism classes | adopted per the table | resolved |

**Newly introduced items.**

- **C3 width clause (threshold 1.08).** I trust the prediction for this use. On both diagnostic
  laws the quadrature predictor errs high:
  - H2: 1.084 and 1.051 predicted against 1.071 and 1.039 read.
  - Lognormal 0.6: 1.367 and 1.292 predicted against 1.064 and 1.042 read (`width_predict.out`).

  The lognormal failure comes from the predictor's inputs. Population moments 1 to 6 feed both
  `sd(a_hat)` and the normal approximation to `a_hat`, and with a huge sixth moment (`nu_pop` 5.7)
  both are poor. C3 is a Laplace law with every moment finite, `nu_pop` 20.8 and 28.4, and
  `sd(a_hat)` only 0.0295 and 0.0233 at m = 300. It is therefore in H2's regime, not lognormal's.
  An error in the high direction makes the C3 predictions (1.049 and 1.039) conservative upper
  estimates.

  The clause itself does not depend on the prediction. With the mean width ratio's SE about 0.0006
  over 4,000 fits, it fires with probability 0 at the prediction and 0.5 at a true ratio of about
  1.0785 (`rev6_sizing.out`). It is decided by the true mean ratio against 8.13's accepted cost
  plus two points, as intended.

  The plan already states that the predictor errs high and is not used on lognormal
  (plan.md:1562-1565). No finding.

- **Split reading.** Principled, and pre-declared without choosing after the fact. Replicates
  within a cell are iid draws from per-replicate seeds. The subset is "the first 2,000 by
  replicate index, fixed before the run" (plan.md:1516), so it cannot depend on the results.
  Coverage is read on the guide's R, which keeps the guide's calibration and its power against a
  two-sided shortfall (0.8208 for the symmetric pattern). The extra 2,000 serve only the one-sided
  clauses, which need them (refuted pattern: tail fires 0.9689 at R = 4,000 against 0.8452 at
  2,000). The guide's rule against buying replications targets added replications that rescue a
  marginal coverage verdict, and the coverage verdict here never sees them.

  The trade is disclosed: the coverage legs alone catch the half-repaired pattern with
  probability at most 0.3084, and that pattern is left to the tail clause. No finding.

- **Tail threshold 0.040.** Fixed before any corrected construction is read, halfway between 0.025
  and the refuted 0.055. At R = 4,000 the largest passing count is 193 (0.0483). The clause fires
  0.0042 at 0.040, 0.1517 at 0.045, 0.6783 at 0.050 and 0.9688 at 0.055 (`rev6_sizing.out`). The
  claim's wording matches what is tested. No finding.

- **Family pass and red chance.** At perfect calibration the family pass probability is at least
  0.9720 against the guide's 0.95, with each cell's lower bound between 0.99524 and 0.99822. The
  designed chance of no red row is at least 0.9032, so the red chance is at most 0.097. It is
  stated and attributed to `ho_hurdle_ey1`, whose predicted pass probability is 0.92322 because
  its predicted heavy tail sits just under 0.040.

  This satisfies the guide's requirement to state the designed chance of a red row. A red on that
  cell would be read under the stated red-cell rule, not relabelled. Witness powers are 0.99621
  and 1.0. No finding.

**R6-1 nit.** The width clause's "99% bootstrap upper bound" does not name its details:

- the resampling unit (the 4,000 fits of the cell, with the paired widths resampled together);
- B;
- the seed;
- the interval type (percentile).

Fix them in 9.7 or in the study's analysis script before the run, so the bound is reproducible.
This does not change the verdict, because at an SE of about 0.0006 any reasonable choice gives the
same decision away from about 1.078.

Thread decisions 8.11 and 8.13 are noted as settled. 8.12 is with Eric. None of them blocks
implementation or the run.
