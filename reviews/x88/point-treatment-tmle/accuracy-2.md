# Accuracy review 2: docs/examples/point-treatment-tmle.ipynb (X88 pilot, second draft)

Scope: the author's commit 24701674. Diffed against its merge parent 0262f56e, because the merge of
main brings unrelated files into 65e15571..24701674. The diff covers the notebook,
`tests/unit/tutorial_semantics/point_treatment_tmle.py` and
`tests/unit/test_documentation_runtime.py`. I read the new view at /tmp/claude-0/persona2/page.md
and edited no repository file.

## Verdict: APPROVE WITH CHANGES

Every round-1 finding is resolved, except a small remainder of finding 2. The second draft has
one new medium finding (N1) and three low findings. None of them needs a new fit. The main path
is at exactly 2,000 of 2,000 words, so every fix must be word-neutral or paired with a cut.

## Code and outputs

- **Changed cells.** Only `data` (a print label), `failure-mode` (a comment) and `sensitivity`
  changed in source. The sensitivity change relabels the prints and adds the bisection. Every
  other code cell and stored output is unchanged, apart from the estimate timestamp, and every
  number printed before is printed again.
- **The `failure-mode` comment is accurate.** `cleverly.learners._threads` sets `_LIMIT = 1`, and
  its module docstring says each fit runs single-threaded by default.
- **The bisection is correct.** It starts at `strong.cf_d`, where the limit is 0.1099 > 0, and uses
  the default rho = 1. I reproduced it independently: the limit is −0.0002 at cf_d = 0.24.
  `check_refits` asserts the crossing, the 8–9× ratio, and the sign on either side.
- **The test changes match the new cell order.** `EXPECTED_REFIT_CELLS` now lists `sensitivity`
  before `generated-outcomes`.

## Round-1 findings

| # | status |
| --- | --- |
| 1 plasmode | resolved ("a logistic model of the offer, fitted once to these data"; "true effect we know"; the logit-scale note on `effect=0.4` is correct) |
| 2 sensitivity reading | mostly resolved: the per-side definitions, the benchmark condition in the main sentence, and the 0.24 / more than eight times threshold. Remainders: N2 and N3 |
| 3 method evidence | resolved: my wording, now under Go deeper |
| 4 assessment | resolved: cap, effective sample size, PASS line, warning signs, and pointer to the capping check. See N4 |
| 5 L1 | resolved |
| 6 interval coverage and flexible-model caveat | resolved; the caveat is back on the main path |
| 7 "only when" | resolved |
| 8 subset | resolved |
| 9 covariates list | resolved |
| 10 surface axes | resolved |
| 11 ledger items | resolved: estimands link, `truth.py` cited, overlap in `interpret`, influence curve in Details |
| 12 At a glance section list (note) | still absent. Not an accuracy item; the persona review judges it |

## New findings

### N1. MEDIUM: `sensitivity-reading`, new sentence: "Leaving `discharge_risk` out moves the estimate to 0.2198."

The sentence sits between "shifts the estimate by at most 0.0474, to between 0.1191 and 0.2140"
and the `medication_burden` sentence. Dropping `discharge_risk` moves the estimate by 0.053, to
0.2198, which lies outside the range the reader has just been told is the most a confounder that
strong can do. The page does not explain the apparent contradiction, and a reader can take it as
evidence that the bound fails.

There are two reasons for the gap. First, the score-side gain is 1.336, and the benchmark caps it
at 1 for the bound. With the uncapped gain the bias scale would be 0.0474 × √1.336 ≈ 0.055, which
covers the 0.053 move. Second, dropping a recorded variable is a comparison, not a bound. The
guide's library-words row says exactly this.

**Fix.** Delete the sentence. That also frees 9 words for N2. Or replace it with: "Leaving
`discharge_risk` out moves the estimate to 0.2198. That move is a comparison, not a bound, and it
is larger because `discharge_risk` explains more of the score than a share can express (its gain
of 1.34 is capped at 1)."

### N2. LOW: `sensitivity-heading` / `sensitivity-reading`: rho is undefined on the main path

The heading lost "in the worst case". The robustness value is now "the equal strength on both
sides that would pull the estimate to zero", and the output prints "largest shift at rho = 1",
but rho is defined only in Details. Every main-path number (0.445, 0.0474, 0.24) assumes the
worst alignment. **Fix**, about 8 words: "... pull the estimate to zero, assuming the worst case
(`rho = 1`)."

### N3. LOW: `interpret`: "a missing confounder would have to change the weights far more than any recorded characteristic"

The page benchmarks only two of the four characteristics. The claim happens to be true. I ran
`benchmark()` for all four: the weight-side strengths are `discharge_risk` 0.0282,
`prior_utilization` 0.0766, `medication_burden` 0.0587 and `age` 0.0308. The largest is
0.0766, against the 0.24 needed. But nothing on the page shows it, and `prior_utilization` is the
largest. **Fix:** "far more than either benchmarked characteristic", or benchmark all four in the
`sensitivity` cell, which costs two refits.

### N4. LOW: `protocol-heading`: "it gives the score's range, which the fit uses"

The protocol carries the range only as text ("as a share of the maximum score"). Nothing in
`src/cleverly/protocol.py` passes a range to the fit. The analyst passes it as
`Targeting(q_bounds=(0.0, 1.0))`, and the `navigation_protocol` docstring says that a
cross-fitted fit "declares that support as `q_bounds`". **Fix**, word-neutral: "it records the
score's range, which you pass to the fit".

### Note (not a finding): `assessment-reading`

The reading no longer says what a slope below 1 means ("too-extreme probabilities"). It now says
only that the default booster gives one, and the heading's "1 is ideal" partly covers this.
Optional: "...; the default booster gives a slope well below 1, which means too-extreme
probabilities, at this size."

## Other new prose checked and accurate

- **`estimate-heading`, the correction step "weights each patient by one over their predicted
  probability of the option they got".** This is a fair plain description of the clever covariate
  A/g − (1−A)/(1−g).
- **`data-reading`.** The ey1/ey0/ate values, and the reason ATT > ATE.
- **`identify-reading`, `required nuisances`.** Correct.
- **`assessment-reading`, warning signs and the PASS/VERDICT readings.** Correct.
- **`refutation-reading`.** Correct.
- **Sensitivity definitions.** The Details now conditions `cf_y` on the offer as well, which is
  correct. The weight-side gloss is correct.
- **`interpret`, "It also needs overlap, which the checks support".** Acceptable. "Support in
  part" is more exact, if a word is spare.
- **`generated-outcomes-reading`, "bias ... in units of the spread of the refit estimates".**
  Correct.
- **Method-evidence wording.** Correct.
- **Simulated-confounding reading.** It still directs the reader to the bound, so dropping "not a
  bound on the bias" from the heading loses nothing material.

## Budget

N1's deletion frees 9 words. N2 needs about 8, N3 about 1, and N4 is word-neutral. The page stays
within 2,000 if N1 is deleted rather than explained.
