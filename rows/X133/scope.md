# X133 Falsification test of rate double robustness: scope

Proposed 2026-11-30 by thread "Plan and build nuisance validation tools" from the survey
`guide/learner-assessment/survey.md` (tool T1). Kind: code and statistical, research-heavy. Priority: medium,
gated by a pilot and a derivation. Unclaimed. The split reviews are `guide/learner-assessment/split-review*.md`.

## Frame

Eric's principles (`guide/decisions.md`, 2026-11-29 and 2026-11-30 lines): bring your own
nuisance estimator; own its validation; the library provides the tools. This is the most direct
tool of the third kind: it reads the product-rate condition itself on the user's data, without a
refit. It prints a rejection or a non-rejection, never adequacy.

## Why

Liu, Mukherjee and Robins, "Assumption-lean falsification tests of rate double-robustness of
double-machine-learning estimators" (arXiv 2306.10590v4): a test of
`H0,CS(delta): CSBias <= delta * SE` through the `k`-projected bias. Prop. 3.1 gives the generic
form (3.2); the test whose asymptotic level Thm. 3.2 proves is (3.7), built on the third-order
statistic `IF22->33,k`, with `k log k = o(n)`, conditional on the training sample. The paper uses
one estimation/training split. No other source found by the survey tests the rate condition on the
user's own data.

Further motivation (2026-12-04, thread "Assess paper for nuisance handling"): McGrath and
Mukherjee (arXiv 2212.14857v4, Corollaries 2 and 5) show that prediction-optimal nuisance tuning
leaves the one-step above the minimax rate whenever `max(alpha, beta) < d/2`, even where √n is
achievable, which is the bias this test reads. See `rows/X144/scope.md`.

## What ships, if the gates pass

- For cross-fitted `point` TMLE fits of arm means and the ATE with a binary or categorical arm: the
  test (3.7) on a user-chosen or default basis (B-splines or wavelets of the continuous covariates,
  as the paper's sec. 5) at `k` far below `n`, the early-stopping budget of the paper's sec. 4, and
  a user-declared `delta`.
- Output: "rejected (detected with this basis): the product-rate justification of the interval is
  falsified" or "not rejected: this is not evidence that the interval is valid". The paper's
  abstract says no assumption-lean test can be consistent, and the docs say so.

## Refused or out of scope

TMLE estimators only (`guide/decisions.md`, 2026-11-30): `AdaptiveIPTW` refuses with
`API_REDIRECTION` (split review 3, m1). Covered: `TMLE` and its cross-fitted presets. `CTMLE` and
`DRTMLE` refuse with `IMPLEMENTATION_GAP`, naming the missing derivation (CTMLE's collaborative
propensity selection and DRTMLE's extra targeting are outside gate 2), unless gate 2 extends to them
(split review 4, m2). ATT and ATC are out of scope beside non-linear targets. `MediationTMLE` (X5)
is a sequential product target, out of scope for the same reason. In-sample fits (the test is conditional on out-of-fold nuisances); non-linear or sequential
targets (no read source covers sequential products); weighted fits, until derived. An MTP shift
functional is a later extension (the paper's sec. 1 class (i)).

## Gates, in order

1. **Pilot first** (split review m6): the statistic reads the initial out-of-fold `b_hat` and
   `p_hat`, so its power does not depend on the TMLE derivation. One-step form, `n = 5,000`, the slow
   law below. If power there is negligible, the row ships only with a stated minimum `n`, or is
   parked with the pilot's numbers.
2. **Derivation, reviewed before implementation:** that the TMLE, not only the DML one-step,
   inherits the paper's conditional-bias statement (the targeting step changes the remainder by
   `O_P(n^{-1/2}) ||g_hat - g||`, to be shown); that the `K` per-fold statistics of a cross-fitted
   fit combine, given the paper's single split; and that the two arms' `Bias_k` combine for a
   contrast. **Exit:** if the derivation fails, the row is parked with the reason. A one-step form
   would describe an estimator the fit does not report, so it does not ship (split review 3, m1).

## Validation study

- Level at the null boundary: a law built so that `CSBias = delta * SE` at the declared `delta`,
  because a parametric law sits deep inside the null and never tests the level Thm. 3.2 promises
  (split review M4). At the boundary only the upper tail of (3.7) is reachable, so the correct test
  rejects at about `alpha/2`; the level verdict is a rejection rate at most `alpha`, with `alpha/2`
  expected, and the mutation's cell is a rate near 1/2, distinguishable from `alpha/2` (split
  review 3, m2).
- Power: a law with deliberately slow learners (`k`-NN with a large neighbourhood in moderate
  dimension, so the rate sum falls below 1/2).
- Each at `n = 5,000` and `50,000`.
- The boundary law reaches the test's threshold only when the nuisance errors lie in the span of
  `z_k` and are proportional (the paper's eq. (1.5)); the law is built that way and the plan shows
  it, or the level cell reads near 0 again (split review 2, m1).
- A mutation that fails by construction: drop the `z * se_hat(...)` term of (3.7), so the mutated
  test rejects about half the time at the boundary (split review 2, M1).
- Descriptive cells, not controls: `Sigma_hat` from the estimation fold (an alternative estimator
  the paper points to, Remark 5.1) and the third-order term dropped (its bias is only bounded, Thm.
  3.1, and the paper's sec. 5 found little difference), both read on the boundary law.
- The verdict cells register rows in the implementation validation grid.

## Dependencies

None on X130's code; it joins `learners()` once X130 Part A has shipped. Liu, Mukherjee and Robins
2020 (arXiv 1904.04276) was only skimmed by the survey; the plan reads it first-hand.

## Next step

Eric looks at the proposed split. Then a thread claims the row, runs the pilot, and opens its
`docs/roadmap.md` section in cleverly-tmle with the first PR if the row goes ahead.
