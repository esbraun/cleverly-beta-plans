# X176 sources: E-value examples, the SMD conversion and the confidence-limit rule

Read 2026-12-07 by the local research thread.

## What was read, and what was not

**Not read:** VanderWeele and Ding (2017), "Sensitivity analysis in observational research:
introducing the E-value", Annals of Internal Medicine 167(4):268-274, doi 10.7326/M16-2607,
and its supplement. The publisher refuses automated access, the Harvard DASH copy returned
HTTP 429 on every try, and there is no PMC copy. Nothing below quotes the article. Its tables,
its printed rounding and its appendix are unverified.

**Read first-hand**, all by the same authors or their group:

- R package EValue, CRAN **version 4.1.4**: the reference manual, and the source tarball (R code,
  tests, and the vignette "E-values for unmeasured confounding", which has a section headed with
  the 2017 article's title and reproduces its examples).
- Mathur, Ding, Riddell and VanderWeele (2018), "Website and R package for computing E-values",
  PMC6066405.
- VanderWeele and Mathur (2020), reporting guidance in Int J Epidemiology, PMC7746396.
- Ding and VanderWeele (2016), "Sensitivity analysis without assumptions", PMC4820664.

## 1. The worked examples

From the vignette's section for the 2017 article. The printed output is the one shipped in
`inst/doc/unmeasured-confounding.html`.

| example | call | point E-value | limit E-value |
| --- | --- | --- | --- |
| Formula only against breastfeeding, infant death from respiratory infection (Victora et al. 1987): RR 3.9, 95% CI 1.8 to 8.7 | `evalues.OR(est=3.9, lo=1.8, hi=8.7, rare=TRUE)` | 7.263034 | lower limit 1.8: 3.0 (upper: NA) |
| Breastfeeding and childhood leukaemia (AHRQ report, Ip et al. 2007): RR 0.80, 95% CI 0.71 to 0.91 | `evalues.RR(est=0.80, lo=0.71, hi=0.91)` | 1.809017 | upper limit 0.91: 1.428571 (lower: NA) |

The manual's example for `evalues.RR` also calls the second one the "leukemia example in
VanderWeele and Ding (2017)". The first is also pinned in the package tests (3.9, 1.8, 8.7 and
its reciprocal).

The smoking example (RR 10.73, CI 8.02 to 14.36) belongs to the **2016** paper's illustration,
not to this section. Do not cite it as the 2017 example.

## 2. The standardized mean difference conversion

**Formula** (source, `R/effect_measures.R`, `toRR.MD`): `RR = exp(0.91 * d)`.

**Interval** (source, `R/EValue.R`, `evalues.MD`), with `se` the standard error of `d`:

```
lo = exp(0.91 * d - 1.78 * se)
hi = exp(0.91 * d + 1.78 * se)
```

1.78 is hard-coded, so the interval is a 95% one only. [derivation] 1.78 is 0.91 x 1.96.

The manual's text does not print `exp(0.91 d)`. It says the conversion follows Chinn (2000) and
VanderWeele (2017, "On a square-root transformation of the odds ratio for a common outcome",
Epidemiology 28(6):e58): the mean difference is turned into the odds ratio from dichotomizing the
outcome, and that odds ratio into a risk ratio.

### Which SD

- `evalues.MD`: `est` is "a standardized difference (i.e., Cohen's d)". The manual does **not**
  say whether the SD is pooled within groups.
- `evalues.OLS`: `sd` is "The standard deviation of the outcome (or residual standard
  deviation); see Details". The Details say, verbatim: "A true standardized mean difference for
  linear regression would use sd = SD(Y | X, C), where Y is the outcome, X is the exposure of
  interest, and C are any adjusted covariates. [...] A conservative approximation would instead
  use sd = SD(Y). Regardless, the reported E-value for the confidence interval treats sd as
  known, not estimated."
- So for a linear model the authors' target is the **residual SD** given exposure and covariates.
  The marginal outcome SD is offered as conservative. The examples show both
  (`sd(lead$age)`, then `summary(ols)$sigma`).
- [derivation] For a binary exposure and no covariates, SD(Y | X) is the pooled within-group SD,
  so the two readings of Cohen's d agree with the OLS rule there. That is not a statement the
  package makes. In the population SD(Y) is at least SD(Y | X, C), so it gives a smaller |d| and a
  smaller E-value, which is why it is called conservative.
- The code computes `d = est * delta / sd` and `se_d = se * delta / sd` (`toMD.OLS`,
  `evalues.OLS`), with a negative `delta` made positive.

## 3. The confidence-limit rule

`evalues.RR` (source, `R/EValue.R`), with `true` the value to move to (1 for the null):

- The E-value of a value x is computed after inverting x and `true` when x <= 1:
  `(x + sqrt(x * (x - true))) / true` when `true <= x`, else `r + sqrt(r * (r - 1))` with
  `r = true / x` (`threshold`).
- Only the limit **closer to the null** is reported: the lower one when `est > true`, the upper
  one when `est < true`. The other is `NA`.
- If the interval crosses `true` (`lo < true` for `est > true`, or `hi > true` for
  `est < true`), that limit's E-value is **1**.
- If `est == true`, the lower entry is 1 and the upper `NA`.
- The point estimate must lie inside the interval, or the function stops.

Companion papers, same rule in words: Mathur et al. (2018) ask for the E-value of the point
estimate and of the limit closer to the null; VanderWeele and Mathur (2020) say standard practice
should report E-values for the interval as well as the estimate.

## 4. Other conversions in the same code, for reference

- Odds ratio: `OR` if the outcome is rare, else `sqrt(OR)` (`toRR.OR`).
- Hazard ratio: `HR` if rare, else `(1 - 0.5^sqrt(HR)) / (1 - 0.5^sqrt(1/HR))` (`toRR.HR`).

## What would close the gap

The article PDF and its supplement, dropped into `cleverly-references\X176\` on eudaimonia.
They would confirm the paper's own table of conversions and which SD its text names for `d`.
