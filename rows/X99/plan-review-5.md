# X99 plan review 5 (rev 5)

**Verdict: amend then implement.**

Read: plan rev 5 and `rows/X99/design_numbers.py` at plans `7e78a365`, review 4
(`rows/X99/plan-review-4.md`) with its remediation table, and
`git diff fb39d19f 7e78a365 -- rows/X99/plan.md rows/X99/design_numbers.py`. Code at cleverly-tmle
`0950da67`. This is a narrow repeat review: only the rev 5 fixes and what they touched.

Counts: **0 blockers, 1 major, 3 minors, 1 nit.**

Every number rev 5 quotes reproduces from `design_numbers.py` (command 1). The per-row confirmation
is sound. The divisor of 91 is right: 42 rows with two legs each plus 7 joint rows gives 91 legs, and
the family false-confirmation rate at $r = 1$ is 0.0092. The Wald rows now match the shipped
`_judged_row`, `JointLaw` and truth-binding code. The N-sl bound is now in the right norm.

The major is step 4's stop. It reads "the one-sided 99% lower bound of $\hat c$, from the same
bootstrap". That bootstrap yields one variance per row. It gives no sampling law for $\hat c$, so the
lower bound is undefined. The script computes the bound from the true simulated SD at an assumed
inter-row correlation, which the study cannot know. The stop probabilities still sit far below 0.01,
but they carry false precision (minor 2). The pooled $\hat c$ can also hide a few high-dispersion
rows (minor 3).

## Review 4 findings: fix verdicts

| finding | fix verdict | note |
| --- | --- | --- |
| 1 (major) | partly: the lower bound is undefined (new 1); the quoted rates are imprecise (new 2); pooling hides row spread (new 3) | Now in place: one pooled $\hat c$, $B = 2,000$, rows resampled together, raise at 0.5807, stop at 0.6387 (the roots 0.58066 and 0.63873, review 4 command 3), extended pilots unconditional and priced (5.6: 12,000 × 2 s + 2,000 × 90 s = 56.7 CPU-h), and a design-test false-stop requirement. The quoted figures match the script (command 1): raise 0.083/0.383/0.415 and stop 3.8e-20/7.5e-5/3.7e-4 at $c = 0.572$; raise 0.000/0.032/0.093 and stop at most 2.5e-6 at $c = 0.50$ |
| 2 (minor) | correct; the interval type needs fixing (new 4); exit wording (nit 5) | 91 is right. $7$ cells with $df = (5,5,7,8,7,5,5)$ give 42 SE-ratio rows, so $2 \times 42 + 7 = 91$. Review 4's 49 was wrong: at $0.01/49$ per leg, 91 legs give $0.0186$ (command 2). At $r = 1$ the family confirms falsely with probability 0.0092 (SE leg $1.10 \times 10^{-4}$, coverage leg $9.5 \times 10^{-5}$ with exact CP; command 2). The rates at $r$ = 0.97/0.96/0.95 reproduce: SE-ratio row 0.0256/0.0923/0.2474; joint row 0.138-0.315, 0.456-0.762 and 0.812-0.973 (df 5, 8). The joint-row law $P(\chi^2_{df} \le r^2 \chi^2_{df,0.95})$ is right for an SE scaled by $r$. The exits match X5 5.1 (code fix with re-piloting, design change under a fresh declaration, never an owner row). Dividing by 91 legs is stricter than X5, which divides by rows (3.56 SD = $z_{1-0.01/54}$ for 27 rows), and the stricter divisor is the right one for a family-wise 0.01 |
| 3 (minor) | correct; a nit on the $M^{-1}$ step (nit 5) | The stage-B initial fits use rows with $\bar C_s = 1$ and weights $w^{\mathrm{obs}}$ only, with no $1/\hat\pi$ (plan 2.5, "Initial fits"). So the training density relative to $P_X$ is $\pi/P(C_1 = 1)$, and $\tilde S = S\,P(C_1=1)/\pi$ is the right factor. The oracle-inequality step holds at the $n \to \infty$ limit, and the excess risk under the training measure is $\|R - R_0\|^2_{\mathrm{tr}}$ because $R_0$ is the conditional mean there, by MAR. The bound $\mathrm{Var}(\Gamma^\top\psi) \le \bar\Gamma^\top|V|\bar\Gamma$ and the Minkowski step to $[\mathrm{SD}/(\mathrm{SD}+\bar\sigma), \mathrm{SD}/(\mathrm{SD}-\bar\sigma)]$ are right |
| 4 (minor) | correct | `_judged_row` (`simultaneous.py:257-279`) calls `_checked`, which asserts `covered == (statistic <= critical)` outside a $10^{-9}$ tie band. `_row` then writes property `FAMILY` = `simultaneous_coverage`, truth 0.0, estimate = statistic and std_error = critical (`:230-255`). The truth gate computes `cell.dgp.truth()[cell.estimand]` (`test_method_evidence.py:3040`), so `WaldLaw.truth() = {"wald": 0.0}` with estimand `wald` binds. `simultaneous_coverage_verdicts` (`property_verdicts.py:872-935`) reads any role other than diagnostic, scale, reference or control against `margins.calibration_coverage`, so `positive` is read by the band rule. No finding |
| 5 (nit) | correct | Step 1 0.994-1.000 and step 2 0.714-0.908 (seed 99), M15 $A_1$ $+0.0145$ (0.014474), and `se_row_pass` times the shipped coverage half all match command 1 |

## Commands

Scratch: `/tmp/claude-0/x99review5`. `design_numbers.py` there is the plans file at `7e78a365`.

1. `cd /tmp/claude-0/x99review5 && time /home/user/cleverly-tmle/.venv/bin/python design_numbers.py`
   (15.9 s). The new lines, verbatim; every other line matches review 4 command 1 exactly:

   ```text
     step 4 at c=0.5, rho=0.0: row c-hat mean 0.497 SD 0.063; P(raise) 0.000, P(stop) 6.74e-64
     step 4 at c=0.5, rho=0.5: row c-hat mean 0.497 SD 0.063; P(raise) 0.032, P(stop) 2.44e-08
     step 4 at c=0.5, rho=1.0: row c-hat mean 0.497 SD 0.063; P(raise) 0.093, P(stop) 2.50e-06
     step 4 at c=0.572, rho=0.0: row c-hat mean 0.566 SD 0.070; P(raise) 0.083, P(stop) 3.82e-20
     step 4 at c=0.572, rho=0.5: row c-hat mean 0.566 SD 0.070; P(raise) 0.383, P(stop) 7.50e-05
     step 4 at c=0.572, rho=1.0: row c-hat mean 0.566 SD 0.070; P(raise) 0.415, P(stop) 3.70e-04
     step 3 per-row confirmation at uniform r=1.0: SE-ratio row 0.0002 (SE leg 0.0001, coverage leg 0.0001); joint row df5 0.0001 df8 0.0001
     step 3 per-row confirmation at uniform r=0.97: SE-ratio row 0.0256 (SE leg 0.0181, coverage leg 0.0076); joint row df5 0.1380 df8 0.3154
     step 3 per-row confirmation at uniform r=0.96: SE-ratio row 0.0923 (SE leg 0.0665, coverage leg 0.0277); joint row df5 0.4562 df8 0.7624
     step 3 per-row confirmation at uniform r=0.95: SE-ratio row 0.2474 (SE leg 0.1811, coverage leg 0.0810); joint row df5 0.8117 df8 0.9732
   ```

2. `cd /tmp/claude-0/x99review5 && time /home/user/cleverly-tmle/.venv/bin/python -W ignore chk5.py`
   (8.8 s; the module's own prints are filtered). It imports the script and checks four things:
   (a) the family pass when $\hat c$ averages to the raise root but the rows differ; (b) the
   sampling law of one row's $\hat c$ at $B = \infty$, as the delta-method mean of $\psi_i^2$ over
   40,000 simulated extended pilots with the script's normal estimates and log-normal SE;
   (c) the bootstrap size a percentile interval needs at the step-3 level; (d) the family
   false-confirmation rate at $r = 1$.

   ```text
   hetero c: 5 rows at 0.75, 37 at 0.5578: mean 0.5807; family R=4000 0.9175; R=4400 0.9639; uniform-c family R=4000 0.9500
   hetero c: 5 rows at 0.8, 37 at 0.5511: mean 0.5807; family R=4000 0.8915; R=4400 0.9480; uniform-c family R=4000 0.9500
   hetero c: 8 rows at 0.7, 34 at 0.5526: mean 0.5807; family R=4000 0.9252; R=4400 0.9687; uniform-c family R=4000 0.9500
   hetero c: 3 rows at 0.9, 39 at 0.5561: mean 0.5807; family R=4000 0.8676; R=4400 0.9304; uniform-c family R=4000 0.9500
   c=0.5: row c-hat (B=inf) mean 0.4990 SD 0.0316 skew 0.28; rho=1 stop threshold 0.7121: empirical P 0.00e+00 (n=40000), normal 7.18e-12; P(c-hat>0.5807) 0.009
   c=0.572: row c-hat (B=inf) mean 0.5741 SD 0.0351 skew 0.28; rho=1 stop threshold 0.7203: empirical P 2.00e-04 (n=40000), normal 1.54e-05; P(c-hat>0.5807) 0.411
   step 3 per-leg two-sided tail 5.49e-05; z 3.868; B for 10 resamples beyond each end 182000
   family false-confirm at r=1: 0.0092 (SE leg 1.10e-04, cov leg 9.53e-05)
   divisor 49 would give per-leg 0.00020408163265306123 x 91 legs 0.018571428571428572
   ```

3. Code reads: `sed -n 55,120p` and `sed -n 210,295p tests/studies/evidence/simultaneous.py`
   (`JointLaw`, `_checked`, `_row`, `_judged_row`); `sed -n 2970,3045p
   tests/unit/test_method_evidence.py` (truth binding); `sed -n 865,940p
   tests/studies/evidence/property_verdicts.py` (`simultaneous_coverage_verdicts`). Plans reads:
   `guide/studies.md` "Sizing" (lines 141-163) and `rows/X5/plan.md` 5.1 (lines 900-965), at
   `7e78a365`.

## New findings

### 1 (major). Step 4's stop bound is not defined by "the same bootstrap", and the script's bound uses a quantity the study cannot know

**Evidence.** Step 4 defines $\hat c$ as $R_x$ times each row's bootstrap variance ($B = 2,000$),
averaged over the 42 rows. The stop fires when "the one-sided 99% lower bound of $\hat c$, from the
same bootstrap, exceeds 0.6387". The $B$ resamples give one variance per row and hence one
$\hat c$. They give no distribution of $\hat c$, so a lower bound needs a second level: a nested
bootstrap, a jackknife, or a delta-method SE. The plan names none.
`design_numbers.dispersion_step` computes the bound as $\hat c - z_{0.99}\,s_p$. Here $s_p$ is the
SD of the pooled $\hat c$ across simulated studies, scaled by an assumed inter-row correlation
$\rho$ (`sp=sd*np.sqrt((1+(rows-1)*rho)/rows)`). The study has one realisation and does not know
$\rho$, so it cannot compute that bound. The rule is declared fixed before any pilot is read, which
is what review 3 major 2 and review 4 major 1 required. The stop is its only remaining free choice.
The stop is conservative and cannot pass a gate wrongly, but it can be implemented in several
non-equivalent ways after the pilot is seen.

**Remediation.** Define the bound so the study computes it from its own draws. For example, take
each row's delta-method influence for $\hat r = \overline{SE}/s$ on replicate $i$,
$\psi_{i} = (SE_i - \overline{SE})/s - \hat r\,((\theta_i - \bar\theta)^2 - s^2)/(2s^2)$. Let
$q_i$ be the mean of $\psi_i^2$ over the 42 rows. Then $\hat c = \bar q$, with
$\mathrm{SE}(\hat c) = \mathrm{sd}(q)/\sqrt{R_x}$, and the lower bound is
$\hat c - z_{0.99}\,\mathrm{SE}(\hat c)$. Averaging over rows within a replicate takes care of the
inter-row correlation, so $\rho$ is not needed. Alternatively keep the bootstrap $\hat c$ and state
a second-level method, such as a replicate jackknife with a stated number of blocks. Put the chosen
estimator in `design_numbers.dispersion_step` and in the design test, and simulate the rule as the
study runs it.

### 2 (minor). The stop probabilities have false precision; the conclusion that they are far below 0.01 holds

**Evidence.** The quoted row SD of $\hat c$, 0.063-0.070, comes from the script's $B = 200$. That
$B$ adds a relative SD of $\sqrt{2/199} \approx 0.10$, about 0.057 at $c \approx 0.57$. At
$B = \infty$ the row SD is 0.032-0.035 (command 2), and at the plan's $B = 2,000$ it is about 0.039.
The normal approximation also understates the tail. At $c = 0.572$ the row $\hat c$ has skewness
0.28, from the log-normal SE. Its empirical tail beyond the $\rho = 1$ stop threshold is
$2 \times 10^{-4}$ (8 of 40,000), against a normal $1.5 \times 10^{-5}$. That is 13 times larger,
and 8 events is a rough count. The two errors roughly cancel in the quoted $4 \times 10^{-4}$, but
$4 \times 10^{-20}$, $8 \times 10^{-5}$ and $3 \times 10^{-6}$ are artefacts. The plan says the
design test simulates the false-stop rate and requires it to be at most 0.01, but names no model,
$\rho$ or replication count.

**Remediation.** Quote the stop rate as "below $10^{-3}$ at $c = 0.572$ in the worst case
$\rho = 1$". State the row SD at the plan's $B$. Have the design test simulate the rule of finding 1
end to end: log-normal SE at $c = 0.572$, all 42 rows perfectly correlated (the worst case for a
pooled mean), and at least 1,000 replications. With 1,000 replications and zero stops, the 99%
upper bound is 0.0046. Require the Clopper-Pearson upper bound to be at most 0.01.

### 3 (minor). A pooled $\hat c$ hides a few high-dispersion rows from the guide's product rule; R = 4,400 is already paid for

**Evidence.** The guide sizes at target with the "family product at least 0.95", which is a product
over rows. X5 5.1 evaluates each row at $\max(0.572, \hat c_i)$ ("Rows are never pooled"). Rev 5
compares the mean of $\hat c$ with a root computed at a uniform $c$. If five rows sit at $c = 0.75$
and the rest average down to 0.5807, $\hat c$ stays at the raise root and R stays 4,000. The family
product is then 0.9175, not 0.95; with three rows at 0.90 it is 0.868 (command 2). Learned nuisances
in the N-sl cell plausibly give its 5 rows the most dispersed SEs. Review 4 found a per-row reading
of the stop too noisy, and it is, but the raise costs nothing. Section 5.6 already prices every
calibration cell at R_max = 4,400 (the "N-sl 4,400 × 90 s" row and the placement text). At 4,400,
the same heterogeneous families pass with 0.964 and 0.930.

**Remediation.** Fix the calibration cells at R = 4,400 and drop the raise branch; the family is
then 0.985 at $c = 0.572$. Keep step 4 as the stop only. Alternatively, raise when either the
pooled $\hat c$ exceeds 0.5807 or $\prod_i \mathrm{row\_pass}(4000, \max(0.572, \hat c_i)) < 0.95$.
Either way, report the per-row $\hat c_i$ beside the pooled value.

### 4 (minor). Step 3's "bootstrap interval of the SE ratio" cannot be a percentile interval at its level

**Evidence.** Each leg runs at $1 - 0.01/91$, a two-sided tail of $5.5 \times 10^{-5}$ ($z = 3.868$).
A percentile bootstrap interval at that level needs about 182,000 resamples to put ten beyond each
end (command 2). With the $B = 2,000$ of step 4, the interval would sit at the extreme order
statistics, near the $5 \times 10^{-4}$ quantile (about 3.3 SD rather than 3.87). That is
anti-conservative: it gives more false stops than the declared 0.01. The design rates in
`confirmation_rates` assume a normal interval, $\hat r \pm z\,\mathrm{sd}$.

**Remediation.** State that the SE leg is the normal interval $\hat r \pm 3.868\,\mathrm{SE}$. Here
SE is the bootstrap SD ($B = 2,000$, the same resamples as step 4) or the delta-method SE of
finding 1. This is the interval the script models, and the form X5 5.1 uses ("beyond 3.56
bootstrap SD").

### 5 (nit). Wording

- Step 5 says "R is never raised past R_max for a stop". Review 4 asked for, and the rev 5
  remediation table records, "never a raised R". As written, the sentence reads as if raising R to
  R_max were an exit from a step-3 stop. Write "a stop is never answered by raising R".
- N-sl says "$\bar\sigma = \sqrt{\bar\Gamma^\top|\mathrm{Var}\,\psi_\pi|\bar\Gamma}$ after
  $M^{-1}$". Write the coefficient-level bound $|M^{-1}|\,\bar\Gamma$, with entrywise absolute
  values, so the signs of $M^{-1}$ cannot cancel. Also say that the spline member's limit
  $R_\infty$ is its weighted least-squares projection under the training measure. The quoted
  $1.3 \times 10^{-4}$ (`sine_miss`) is under $U(-1,1)$ and unweighted.

## Scratch

`/tmp/claude-0/x99review5`: `design_numbers.py` (plans `7e78a365`) and `chk5.py` (commands 1-2).

## Remediation (plan rev 6)

All 5 findings adopted; none rejected.

| finding | outcome | sections changed | note |
| --- | --- | --- | --- |
| 1 | adopted | 5.4 step 4, `design_numbers.stop_rule`, `dispersion_step` | the delta-method estimator: $\hat c = \bar q$, $q_i$ the mean of $\psi_i^2$ over the 42 rows, $\mathrm{SE} = \mathrm{sd}(q)/\sqrt{R_x}$; stop when $\hat c - 2.326\,\mathrm{SE} > 0.6387$; no $\rho$ assumed. The rule is simulated end to end as the study runs it |
| 2 | adopted | 5.4 step 4 | 1,000 simulated pilots per case (c = 0.572 correlated and independent, 0.50 correlated, 5 rows at 0.75): 0 stops in each, so each rate is below 0.005 (99% upper bound 0.0046); the design test requires that bound to be at most 0.01 at c = 0.572, rows perfectly correlated |
| 3 | adopted (remediation's first option) | 5.4, 5.6 | every calibration cell fixed at R = 4,400 (family 0.985; 0.960 with five rows at c = 0.75); raise branch removed; per-row $\hat c_i$ reported |
| 4 | adopted | 5.4 step 3 | SE leg is $\hat r \pm 3.868\,\mathrm{SE}$ with the delta-method SE |
| 5 | adopted | 5.4 step 5, 5.3 (N-sl) | "a stop is never answered by raising R"; $|M^{-1}|\bar\Gamma$ entrywise; $R_\infty$ is the weighted least-squares projection under the training measure, and `sine_miss` is labelled as unweighted |
