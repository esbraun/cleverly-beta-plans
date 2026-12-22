# Batch F implementation review 3: the fixes in `a1da179f`

**Verdict: merge after fixes.** Both findings are in one paragraph of the technical reference and
share one rewrite. No code or test is wrong.

Counts: 0 blocker, 1 major, 1 minor, 0 nit.

Read: `git diff 623d122d..a1da179f` in cleverly-tmle and the code it touches. Paths are from the
repository root.

## Verified, no finding

- **M1 of review 2.** The user guide's changed sentences (`docs/user-guide/refutation.md:288-293`)
  are true and read clearly. In every exact fit below, the estimate is within 5e-4 of the control's
  SD of 0, binary controls included.
- **m1 of review 2.** The warning prints `pair(s)`, so one and several pairs differ only in numbers.
  No other text, test, notebook or artifact quotes the old message. `engine.py:175` and
  `result.py:277` still choose "pair" or "pairs", but in two other messages.
- **n1 of review 2.** Both test matches now hold "when the model fits it exactly" (read, not mutated).
- **In-sample continuous controls with no bounds.** Point, panel and repeated fits all withhold the
  `z`, as the technical reference says.
- **Gates.** 26 tests pass in the two changed test modules, and 7,707 in the docs map, link and prose
  modules. Ruff check and format are clean. The fast suite and the docs build were not run.

## Findings

### M1. Major (X191). "Prints a `z` near 0" is false

`docs/technical-reference/validation-methods.md:5240-5241`: "an exact fit prints a `z` near 0 that
says nothing about bias". The estimate is near 0, but the `z` is not. The residual and the standard
error are both small, so their ratio has ordinary size. A reader told to expect a `z` near 0 would
take 2.7 as bias.

Input: the point law of `tests/unit/test_negative_control_degenerate.py` at n = 600, 150 seeds,
cross-fitted, with a regression learner that fits each control exactly.

| control | SD of z | largest abs(z) | share above 1.96 | largest abs(estimate) over the control's SD |
| --- | --- | --- | --- | --- |
| `W1**2` | 0.98 | 2.74 | 5.3% | 2.0e-4 |
| `W1 * W2 > 0` (binary) | 0.77 | 2.36 | 0.7% | 2.6e-4 |
| `clip(W1, -1, 1)` | 0.49 | 1.33 | 0% | 9.1e-5 |
| `max(W1, 0)` | 0.42 | 1.14 | 0% | 4.0e-4 |

The phrase came from the fix that review 2 suggested, which had only three values to go on.

Smallest fix: see the text under m1.

### m1. Minor (X191). Outcome bounds are the wrong condition: the logistic fluctuation is the cause

`docs/technical-reference/validation-methods.md:5237-5241` and `:5248-5249` say that an exact fit
with no outcome bounds gives rounding error and a withheld `z`, and that every cross-fitted fit of a
continuous control leaves a residual. Both fail. The logistic fluctuation moves predictions at the
ends of the range slightly inside it, and that leaves the residual.

| fit | bounds | result |
| --- | --- | --- |
| point, in sample, binary control `W1 * W2 > 0`, classifier that fits it exactly | none | z = -0.78, printed |
| panel, in sample, binary control `W > 0` | none | z = 0.71, printed |
| repeated outcome, in sample, `W > 0` at every node | none | z = -0.70, printed |
| repeated outcome, 2 folds, `W` at every node | yes | z = -1.21, printed |
| point, cross-fitted, `fluctuation="linear"`, control `W1**2` | yes | estimate 8e-17, withheld |

A binary control never takes bounds (the same page, "A binary control takes no bounds"), so the
page now says that its `z` is withheld.

Smallest fix, for M1 and m1. Replace the sentences from "When a control fit with no outcome bounds"
to "says nothing about bias" with:

> When the control fit also reproduces the control exactly, the test cannot detect bias. A fit that
> misses part of the function can give an estimate away from 0. What an exact fit prints depends on
> the fluctuation:
>
> - With a linear fluctuation, or for a continuous control with no outcome bounds, the estimate and
>   its standard error are both rounding error, and the `z` is withheld.
> - With a logistic fluctuation, for a binary control or a continuous one with outcome bounds, a
>   small residual remains. The estimate is close to 0, but its standard error is as small, so the
>   test prints a `z` of ordinary size, which can pass 1.96 and says nothing about bias.

At `:5247-5249`, write: "This covers a control that the fit reproduces to rounding error, such as a
nonlinear function that a flexible learner fits exactly, or a baseline column copied to every node
of a repeated outcome. It does not cover the small residual of a logistic fluctuation."

## Remediation

| finding | answer |
| --- | --- |
| M1, m1 | Fixed with the proposed text: the fluctuation decides what an exact fit prints, and a logistic one leaves a `z` of ordinary size. |
