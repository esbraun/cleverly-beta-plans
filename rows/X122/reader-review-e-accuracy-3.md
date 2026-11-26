# X122 part (e): accuracy review 3 of `docs/examples/learner-choice.ipynb`

Reviewed `git diff 6cda990a..HEAD` (36b09b97, bb979849). The re-rendered reader's view is
identical to `/tmp/claude-0/x122e/review/learner-choice.reader.md`, and the main path is 1,996 of
2,000 words. Apart from the removed R² line, the re-execution changed no stored output.

## Key verdict: key approved; ledger approved once the two stale rows below are corrected

The answer key needs no change: no answer relies on the R² print or on the trimmed sentences.
Q7's validity clause is still supported by screening-reading. The round-2 record is accurate.

## Counts

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 0 |
| nit | 1 |

## Round-2 findings

| id | status | evidence |
| --- | --- | --- |
| M1 | fixed | sensitivity-reading: "a confounder as strong as `discharge_risk` or `medication_burden` would not erase it". The point-treatment output gives ranges of 0.1191 to 0.2140 and 0.1433 to 0.1899, with one-sided lower limits of 0.1098 and 0.1341, all above 0 |
| M2 | fixed | plan: "larger for patients whose actual option, offer or no offer, was unlikely". This matches the clever covariate 1(A=a)/g(a given W) and the other example pages |
| m1 | fixed | default-fit-reading now quotes the stored weight (0.0930, read as 0.09) and gives advice instead of an unsupported "still works" |
| m2 | fixed, except the nit below | the new rows are present: plan, screening-heading, default-fit, q_bounds/clip, "nearly the same range" |
| n1 | fixed | the q_bounds comment says to drop the line for a yes-or-no outcome, which matches the `Targeting` docstring (a binary outcome is refused) |

## Verified, no finding

- plan-fits-reading (trimmed): 3 candidates x (5 + 1) per fit, 2 models x 5 folds, gives 180. "A
  5-fold search inside every lasso" matches the `own CV folds 5` column. The link still explains
  the counts.
- identify-reading: dropping "No choice of model repairs the other three" leaves the four
  conditions and the overlap check intact, and interpret still says "what no model choice can
  check". No condition is lost.
- interpret: the 0.398 baseline is labelled "for scale" and describes the observed group. The
  screening sentence ("a dropped confounder leaves the interval without a guarantee") agrees with
  the covariate-screening section. screening-reading keeps the condition that the estimate is
  right only if the outcome model is.
- weights-heading, "a risk panel and a weight panel for each model": `plotting.learners`
  (`plotting/_diagnostics.py`) draws "one row of panels per model" with each candidate's
  cross-validated risk and its weight. The stored figure has 4 axes, which is 2 models x 2 panels.
- data cell comment, "measured before the offer, and causes of both the offer and the score": this
  is the common-cause rule that the identify output's no-hidden-confounding condition states. It
  matches data-reading.
- R² removed from the assessment cell: neither the reading nor the callback uses it, and no
  remaining sentence cites 0.66.

## Findings

### n1 (nit): two ledger rows are stale

- `assessment-reading | ... R² 0.66`: the print is gone, so drop "R² 0.66".
- `plan-fits-reading | 10 fits, 180 candidate fits, 60 forests, lasso 5-fold search`: the prose
  no longer states 10 fits or 60 forests (the output still prints them). Change the row to "180
  candidate fits (3 x 6 per fit), 5-fold lasso search". Also give identify-reading's dropped
  sentence a fate: "dropped, redundant with interpret".
