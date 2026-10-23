# Accuracy re-check, round 2

**Overall verdict: APPROVE WITH CHANGES.** I found no blocking errors. One relocated caveat is close to blocking (finding 1), and four wordings need tightening.

## Checks run on 046eebfc
- The slow refit `test_tutorial_refits_at_documented_size[docs/examples/sequential-pricing.ipynb]` passed in 160 s. It includes `_check_own_plan_comment`, which runs the commented month-1 band and rule for all three months and matches the page's `price_up` estimate and interval to 1e-9. The comment's logic agrees with `planned_prices`: `<` at the knee, and `Piece` closed on the left.
- The fast tests for this notebook passed (`-k sequential_pricing`, 10 tests).
- Use `.venv/bin/python`; the system python has no pytest.

## (1) Round-1 findings
All 14 fixes and the optional one are present and correct. #1 is fixed: the label reads engine, nodes, splitting, outcome scale and ratio route (`_support_rows.py`, `_continuous_dose_rows`). The fixes for #3, #6, #7, #10, #11, #12, #13 and #14 read as specified. #5 now sits in a code comment.

The fix for #2 is only partly kept. See finding 1.

## (2) Findings

**1. Minor, close to blocking. Cells assessment-reading and its Details.** "`passed` for `score_equations` means the correction step converged at each month". The round-1 blocking fix also said "which does not show that the estimate is unbiased". Persona-1 moved that clause into the Details as a defensive caveat. A data scientist will read `passed` as reassurance, so this is a main-path reading hidden in a dropdown.
- Fix: in the main text write "…converged at each month, a check on the arithmetic, not on bias". Then remove the Details sentence.

**2. Minor. Cell plan.** "would send a whole range of prices to one value, which the method cannot weight: it needs each piece of a rule to be one-to-one (Assumption 4…)". This is too strong as a statement about `cleverly`. `Piece(to_atom=…)` does weight a piece that sends an interval to one dose, provided that dose is a declared atom with a recorded point mass. Without one, the fit refuses (`interventions/policy.py`, `Piece` docstring).
- The real obstacle here: the engine never prices exactly at the ceiling, so no subscriber's observed price looks like the plan's. Assumption 4 is a condition of the paper's theory.
- Fix: "…to one value, the ceiling, where the engine never sets a price, so no subscriber's observed price resembles the plan's and the weights are undefined. The theory asks each piece of a rule to be one-to-one (Assumption 4…)."

**3. Minor. Cell revenue-reading.** "Over repeated draws, the wrong outcome model leaves a bias of about a sixth of the estimate's spread." The sixth is right: 0.0099/0.0557 and 0.0094/0.0537 are both about 0.18. But the sentence blames all of the bias on the outcome model, and the page's own Details say otherwise. In the 60-draw probe the linear model carries most of the rise's bias and about half of the cut's. The quadratic model's bias, 0.0028, cannot be told from zero.
- Fix: "Over repeated draws, this fit is biased by about a sixth of the estimate's spread, and the linear outcome model causes most of the rise's share of it." The heading's "to show what a wrong outcome model costs" is acceptable.

**4. Minor. Cell protocol-reading.** "The fit runs without one, but then a result cannot say what it estimates." This overstates. Without a protocol, the summary still prints the estimand and the identification. What it loses is the written population, time zero and plans, and it prints `causal study protocol: absent` (`protocol.py`, `protocol_summary_lines`).
- Fix: "The fit runs without one, but then the result records no written population, start time, or plans (it prints `causal study protocol: absent`)."

**5. Minor. Cell other-estimators.** "because no regular estimator of its mean exists: none has the usual normal-approximation interval." The gloss is false. Kernel-smoothed estimators of a fixed-dose mean do have normal-approximation intervals, only at a slower rate. The library's message says the parameter "is not pathwise differentiable" (`study.py:3322`; `longitudinal/regimen.py:1692`).
- Fix: "…because its mean cannot be estimated at the usual rate: no estimator's interval narrows with the square root of the sample size, as this page's intervals do."

**6. Minor. Cell identify-reading.** "`required nuisances` names the helper models it fits: the outcome models and the price model." On `ratio="classifier"` there is no model of the price itself. The second nuisance is the classifier that gives the density ratio, and the slot also covers censoring, which these data lack.
- Fix: "…the outcome models and the model behind the density ratio (here a classifier)."

**7. Minor, ledger and style only.**
- Persona-1 dropped two claims that the key ledger still lists as kept: "Report the LTMLE estimate" (failure-mode-reading) and "two minutes" (refute-heading). Update both ledger rows.
- The `g_bounds` explanation appears twice, in the ltmle-reading Details and the assessment-reading Details. Keep one, and point the other to it.

## Targeted items that are accurate
- **Cross-fitting comment** ("with flexible learners such as boosting, use CrossFitting(n_folds=5)"). `CrossFitting` takes `n_folds`. Row `G39.ltmle.tau3_cross_fitted` covers a cross-fitted classifier-ratio LTMLE at three nodes, and its study uses five folds (mtp-pricing table, lines 187–192).
- **"`g_bounds` limits nothing here", and the Details on what `g_bounds` bounds.** Both are correct. On the classifier route `g_bounds` reaches no factor of the node, and the data have no censoring (`longitudinal-tmle.md` lines 552 and 661).
- **"The study behind `supported` measures revenue only for the rise's mean, with a correct outcome model."** This matches `revenue_learned_classifier_tau3__correctly_specified`, the only cell of `G39.ltmle.tau3_revenue`.
- **Assessment heading's advice** ("a small share means the answer rests on a few subscribers"). Sound.
- **"about 10.5 points"**: 0.1050 as percentage points, and the test checks it.
- **Numbers rewritten this round** are all consistent with the outputs: 6,630 to 1,977, a fifth, the interval width tripling (×3.05), 15.5%, 19.7%, and "about a fifth" understated (-0.0796 against -0.1003).
- The `q_bounds` refusal and the note that the fit never clips revenue are confirmed by the code and the test.

## (3) Ledger and dropdowns
For the changed cells the ledger holds, apart from the two drifted rows in finding 7. The only main-path explanation in a dropdown is the score-equation caveat (finding 1). The other Details blocks hold repeated-draw evidence, the second interpretation, the technical interval condition, and placebo mechanics, all of which belong there.

## Response (round 3 draft)

All seven findings applied as worded, with one change to finding 2: "the weights are undefined" became "the method has nothing to learn from", because persona 2 found weights undefined at that point of the page. Finding 6 reads "the model behind the weights explained below (here a classifier)" for the same reason. Ledger rows for "report the LTMLE estimate" and "two minutes" are corrected, and the `g_bounds` explanation now sits only in the ltmle-reading Details.
