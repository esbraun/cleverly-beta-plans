# X122 part (e): accuracy review 2 of `docs/examples/learner-choice.ipynb`

Reviewed the page at HEAD (6cda990a; the reader's view re-rendered and identical to
`/tmp/claude-0/x122e/review/learner-choice.reader.md`, main path 1,994 of 2,000 words) against
the stored outputs, `src/cleverly`, `docs/technical-reference/`, the probe summary
(`reviews/notebook-review/probes/learner-choice/summary.log`), the callback, and the
point-treatment example's stored sensitivity output. No refit was needed.

## Key verdict: key approved, ledger changes

The answer key (Q1 to Q7) now follows the fixed page: Q7 uses the mean absolute shift (0.0025)
and the "interval loses its guarantee" condition, which match screening-reading and
point-treatment-tmle.md#covariate-screening; Q2 carries the 0.398 baseline the association cell
prints. The ledger is rejected for two reasons: the sensitivity row cites the point-treatment
example as evidence for a claim that example contradicts (M1 below), and the claims new in this
round have no rows (m2 below).

## Counts

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 2 |
| minor | 2 |
| nit | 1 |

## Round-1 findings

| id | status | evidence |
| --- | --- | --- |
| B1 | fixed | refutation-reading: "no study uses these blended models"; table row 3: "other data and simpler models, so this page's blended fit gets no verdict". Ledger cites `_POINT_CELLS` |
| M1 | fixed | the 30 to 120 s sentence is gone; the link now explains only the counts |
| M2 | fixed | screening-reading: "0.0025 on average, in either direction"; summary.log prints `mean absolute 0.0025`; callback quotes it in `_QUOTED` and `UNPRINTED_DECIMALS`; dropdown gives 0.0003 and 0.0025 |
| M3 | fixed | screening-reading and interpret: the interval "loses its guarantee" / "has no guarantee", because it would need the outcome model more accurate than a flexible model can promise; matches the $o_P(n^{-1/2})$ sentence of covariate screening |
| m1 | fixed | weights-reading limits the oracle claim to the outcome model and says the log-loss version is not verified, as nuisance-learners.md#what-the-oracle-result-covers states |
| m2 | fixed | discrete-reading: "all three risks are close, so the best one changes from fold to fold" (0.6756 to 0.6855) |
| m3 | fixed | At a glance no longer says "smaller"; heading is "An ensemble you choose"; declared-fit-heading attributes 180 to 120 to three inner folds instead of five (callback: 10 x 3 x 4) |
| m4 | partly fixed | the three wrong evidence cells are corrected and the listed missing rows added, except assessment "nearly the same range"; new claims lack rows (m2 below) |

## Verified, no finding

- screening-heading, "A column that predicts only the offer would make the weights more extreme
  without removing bias": matches covariate screening ("exposure-only covariates inflate the
  variance without reducing bias", Brookhart et al. 2006; Shortreed and Ertefaie 2017).
- screening-reading, "the estimate is right only if the outcome model is, and the interval loses
  its guarantee": matches covariate screening (consistent when the outcome regression is
  consistent, biased otherwise; interval needs an error rate a data-adaptive regression does not
  give). "Screening also did not narrow the interval here": both standard errors print 0.0103.
- sensitivity-heading, robustness-value definition (share of the score's remaining variation and
  of the variation in patients' weights, equal on both sides, that pulls the estimate to zero):
  agrees with the point-treatment page's `cf_y` / `cf_d` definitions and its Details (`cf_d` as
  the share of the weights' second moment the confounder adds). Accurate at this level.
- assessment-reading, "patients at the cap (the limit the fit puts on extreme probabilities)" and
  the warning signs (patients at the cap; effective sample sizes far below group sizes; here 92%
  and 95%): match the output (cap share 0.0000, ESS 439/475, 501/525) and the point-treatment
  and cross-fitting assessment readings.
- plan-fits and declared-fit comments: `q_bounds` "The outcome's known range" matches the
  `Targeting` docstring ("the known support of a continuous outcome"); `clip=(0.0, 1.0)` "the
  outcome's known range, as in q_bounds below" matches `SuperLearner.clip` (bounds applied to
  predictions); callback asserts the outcome clip is (0, 1) and the treatment clip is None.
- interpret, "where patients not offered averaged 0.398": the association cell prints it, and the
  wording describes the observed group, not a counterfactual mean (the generator's population
  `ey0` is 0.404, point-treatment data cell), so it does not mislead.
- interpret, "the interval has no guarantee" for a screened fit: as M3.
- weights-reading oracle sentence: as m1. "about as well as" fairly covers the grid approximation
  the reference notes.
- declared-fit-reading (190 of 200, conditions link), discrete-reading, refutation numbers,
  method-evidence rows: unchanged facts, re-checked against outputs and summary.log.
- Dropdown: the one Details block holds only probe numbers (drop counts, mean and absolute
  difference, spread, SE ratio, bias, coverage). The main path keeps the 0.0025 conclusion and the
  validity condition; no main-path explanation sits in it.

## Findings

### M1 (major): the point-treatment benchmark does not find every recorded characteristic weaker

- Cell: sensitivity-reading.
- Text: "The point-treatment example, on the same simulated program, finds every recorded
  characteristic far weaker than that."
- Wrong: "that" is the robustness value, which the sentence before defines as a strength on both
  sides. The point-treatment example's stored `sensitivity` output prints `discharge_risk score
  side cf_y 1.0000` (clipped from a gain of 1.336), far stronger than 0.451 on the score side, and
  `prior_utilization` at 0.2973. Only the weight-side strengths (0.028 to 0.077) are all far
  weaker. What that example does show is that each recorded characteristic sits far to the left
  of the curve where the estimate reaches zero, and that a confounder as strong as
  `discharge_risk` leaves the range at 0.1191 to 0.2140. Read as written, a reader concludes that
  no recorded characteristic comes near the robustness value on either side. The ledger row
  "point-treatment example finds recorded characteristics far weaker" repeats it.
- Fix: "In the [point-treatment example](point-treatment-tmle.ipynb), on the same simulated
  program, a confounder as strong as any recorded characteristic would not erase the effect: the
  strongest, `discharge_risk`, explains all the score's remaining variation but adds little to
  the weights." Update the ledger row.

### M2 (major): the correction-step weights are described for offered patients only

- Cell: plan.
- Text: "nudges the outcome model's predictions, with weights from the treatment model that are
  larger for patients whose offer was unlikely".
- Wrong: the weight is one over the predicted probability of the option the patient got
  (clever covariate $1(A=a)/g(a\mid W)$). For a patient not offered it is $1/(1-g)$, which is
  large when the offer was likely. The sentence is false for the 525 patients not offered, and it
  contradicts assessment-heading on the same page ("A probability near 0 or 1 gives a patient a
  huge weight"). The point-treatment, cross-fitting and collaborative pages all say "one over
  their predicted probability of the option they got".
- Fix: "... with weights from the treatment model that are larger for patients whose actual
  option, offer or no offer, was unlikely, ...". Add a ledger row.

### m1 (minor): "so the default still works" has no evidence on the page

- Cell: default-fit-reading.
- Text: "Scoring candidates on held-out rows caught it, so the default still works".
- Wrong: the page never fits the default ensemble end to end (only one whole-sample Super Learner
  per model), the probe repeats only the declared, discrete and screened fits (summary.log has no
  default row), and the one study of the default library (few-cluster-adaptive-learners) is on
  other, clustered data. The output shows only that the booster got a small weight (0.0930), not
  that the default fit's estimate or interval is right here.
- Fix: "Scoring candidates on held-out rows caught it and gave it a small weight (0.09);
  declaring your own library costs fewer fits ...". Or run the default fit in the probe and quote
  its coverage.

### m2 (minor): ledger rows missing for this round's claims

- Missing: plan correction-step sentence (M2); screening-heading "column that predicts only the
  offer ..." (evidence: covariate screening, Brookhart et al. 2006); default-fit-reading "caught
  it, so the default still works" (m1); the `q_bounds` and `clip` comments (`Targeting`
  docstring, `SuperLearner.clip`, callback); assessment "nearly the same range" (offered
  0.149 to 0.754, others 0.199 to 0.742, round 1). The "text" row still lists "180 default
  candidate fits", which At a glance no longer states.
- Fix: add the rows; drop 180 from the text row.

### n1 (nit): the `q_bounds` comment does not fit a binary outcome

- Cell: plan-fits ("The outcome's known range. Change it to your outcome's bounds.").
- The `Targeting` docstring refuses `q_bounds` on a binary outcome. A reader with a yes-or-no
  outcome who follows the comment gets a refusal. Fix: "... Change it to your outcome's bounds,
  or drop it for a yes-or-no outcome."
