# X379: independent review of plan rev 1

2026-12-31. **Verdict: amend, then implement.** Plan at plans `3da56876`. Code read and run at cleverly-tmle main `810f4aeb`. The one merge since the plan's `65054849` touches no file on its path.

**0 blockers, 1 major, 3 minors.** The separation rule, the centred solve and the change of coordinates in the interval are right. One check refuses finite fits for the sake of a column that nothing in the estimate reads (M1). Scripts: [independent-plan-review/](independent-plan-review/README.md).

## Answers to the three questions

**1. May a fit that succeeds today change through a recovered candidate or draw? Yes.** A candidate or draw dropped by rounding depends on the processor, and the bootstrap interval is documented as conditional on the draws that ran. A draw recovered at its own maximum removes that condition. Say so in the docs, as §7 plans.

**2. Recover the numerically singular fits? Yes.** The rank of the raw columns is a property of the coordinates. With more than d distinct logits and no separation the maximum exists and is unique, and the centred solve finds it. The intervals hold there too (table below).

**3. Share code with X388? No.** Agreed, for the plan's reason.

## Claims checked

| claim | verdict |
| --- | --- |
| separation exists exactly when L ≤ d | right. Derived apart, and equal to a linear program in 6,000 of 6,000 samples with degrees 1 to 5, ties and fractional labels |
| what succeeds today stays as it is, although the new check comes before a raw success is accepted | right. A separated sample has no stationary point. None of 5,867 raw successes in 20,000 small samples, half with weights down to 1e-16, is refused |
| the curve of ψ does not depend on the coordinates of γ | right: a block diagonal change of θ cancels in the ψ rows |
| "recovers all" false refusals | only on the plan's panel (M1) |
| the routes | complete as far as I searched. `_design_width.py:985` reads only the degree |
| existing tests | 127 pass with the prototype installed (parametric learners, the cross-fitted and repeated stacks, cross-fit support) |
| three studies stand, no rerun | agreed. Every committed replicate succeeded, and a raw success is returned unchanged |

## Major

**M1. The conversion check still refuses about one ordinary cross-fitted fit in six.** §2 step 3 raises message 5 when the raw coefficients cannot reproduce the logits to 1e-8. But prediction, targeting and the stack all use (m, s, b). Only the published `coef_` uses the raw form. The plan saw this once (`binary.py`, seed 0, in sample). With 5 folds one bad fold is enough to lose the whole fit. Binary outcome, n = 4,000, one covariate with a weak effect, `coverx.py`:

| centre, slope | samples | fit today | recovered by the plan | still refused | coverage of the refused, once fitted |
| --- | ---: | ---: | ---: | ---: | ---: |
| −4, .1 | 800 | 31 | 652 | **117 (15%)** | .966 |
| −4, 0 | 400 | 8 | 317 | **75 (19%)** | .973 |
| −3, .05 | 400 | 6 | 305 | **89 (22%)** | .966 |

In 60 samples of the first law, the refused folds had a spread of 7e-5 to 6e-3 and a raw gap up to 5e-3. The rounding of the predictions moves their centred logits by at most 3e-11, so these fits are well determined.

The check does one useful thing by accident: it refuses a constant prediction with rounding noise. That needs its own test.

*Smallest repair, tried (`repair.diff`).* Replace the raw gap in step 3 by the effect of input rounding on the fitted logit,
eps · max(|v| + 1 + eᵛ) · max|dη/du| / s ≤ 1e-8, over the positive-weight rows, where eps·(|v| + 1 + eᵛ) bounds the rounding of logit(q). Result:

- every fit in the table above gets an estimate and an interval;
- constant plus rounding noise is still refused at centres −.85, 4, 9 and 13, and so is a spread of 1e-9.

The table was run with |v| alone in the bound. With the full bound, 200 samples of the first law again gave no refusal.

Keep `coef_` and the raw `mechanism` record as the converted values, and say in the docstring that a recovered fit predicts from its centred record and that `coef_` can be less accurate. Still refuse nonfinite converted values. Message 5 becomes a statement that the predictions differ by little more than rounding. T1's corrupt-conversion case becomes constant plus rounding noise, and T5's "one failed conversion" becomes a recovered fit.

## Minors

- **m1. No number shows that a recovered interval covers.** The change gives intervals with a supported label where there was none, and §5 measures none of them. I did, with the plan's own checks, 1,000 samples each in sample and 400 with folds:

  | law | recovered | coverage | mean SE / SD |
  | --- | ---: | ---: | ---: |
  | scaled outcome, −7, .1, n 400 | 999 | .967 | 1.10 |
  | the same, 5 folds | 400 | .980 | 1.28 |
  | scaled outcome, −4, .1, n 400 | 623 | .963 | 1.09 |
  | binary, −4, .1, n 4,000 | 681 | .972 | 1.11 |
  | binary, −4, no covariate effect, 3 covariates, n 4,000 | 240 | .971 | 1.19 |
  | binary, −2, no covariate effect, 3 covariates, n 1,000 | 60 | .983 | 1.64 |
  | binary, −4, .1, 2 covariates, n 1,000 | 116 | .974 | 2.86 |

  The lowest is .931 of 305 (−3, .05, 5 folds), 1.5 simulation errors below .95. So no study is needed. Cite these in §5. The last rows are wide because a few standard errors are very large (up to .24 against an SD of .009). Fits that succeed today have the same tail (up to .23), so it is not of this row.
- **m2. The false refusal is not rare.** §1 calls the prevalence unknown. With default cross-fitting, a rare binary outcome and one weak covariate, main refuses 96% of the fits in the first law above, and 12% at centre −2 with n = 1,000 and three covariates. Put that in §1. It is still a loud refusal and no wrong number, so S3 can stay.
- **m3. The reason that the studies stand.** Lead §5 with the argument in the table of claims, which covers every replicate. Three replicates a cell support it but cannot carry it alone.

## Before the build

Amend M1 and take the minors with it. The reviewer reads only that amendment. Nothing here needs an answer from Eric: no interval or label is taken from anyone.
