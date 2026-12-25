# X332: read of plan rev 5's fixes

**Verdict: amend then implement.** All 16 findings of the [check](independent-plan-review-check.md) are answered in the plan, and the method stands. What is left is text: places where the new sentences and the old ones disagree. None needs a new run.

- Read: [plan.md](plan.md) rev 5 (`2a098185`) against rev 4 (`e36fa74f`), with `evidence/summarize.py` and `summary.csv`. Code: cleverly-tmle `102bf605`. No test suite and no study was run. The choice in section 2b was not judged, only its facts.
- New findings: 0 blocker, 1 major, 6 minor, 4 nit.
- Agrees: the numbers of findings 1, 2, 3, 5, 9, 12, 13, 14 and 16. The old columns of `summary.csv` did not move, and `se_ratio_study` is the harness's form (`performance.py`). The line numbers of 3.6 and 3.9 are right.

## Findings
1. **Major (study only). Section 5: the table and the new bullets disagree.** R1's gate is "the same", and the row above it is now M8, "reported", so R1 reads as not gated. The new contrast rule covers M7 and R1, but both read "value" only. "Every gated cell reads it for the value" leaves open whether the SE ratio of the contrasts gates P1 and B1 to B4. "Any SE ratio" in the red-cell table takes in reported cells, and BIC (S1) reads .69 for the contrast with none (`e3`, `se_ratio_study`). An SE ratio off the band in M1 has two outcomes.
   - Row M7, "reads": "value; none and all reported, by the rule below". Row R1, "reads": the same words. Row R1, "gate": "lower end at or above .92, SE ratio for the value". Move M8 below R1.
   - Bullet "SE ratio", third sentence: "Every gated cell reads it for the value. P1 and B1 to B4 read it for the contrasts with none and all too. `contrast()` has a coverage gate only."
   - Red-cell table: "any SE ratio" becomes "any gated SE ratio" (three rows), and the row of L1 to R1 begins "L1, L2, E1, M1 to M7, R1, coverage of the value, or a contrast under the rule above".
2. **Minor. Section 2a.2, joint covariance: the weight would enter twice.** The row has C_kl = V^-2 sum T^k_vu T^l_uv. Sections 2 and 3.3 now store T with its fold weight inside.
   - "the matrix C_kl = sum_{u != v} T^k_vu T^l_uv of the stored T, which hold their fold weights (so V^-2 is already in it for the fold average)".
3. **Minor. Section 2: "With known g" is left over, and the identity needs the mechanism refitted.** The error is centred at P, so the argument for the kept Q_v holds for any g. With an estimated g, E[F_v^u F_u] = 0 only if F_v^u takes g from the pair fit too.
   - "With known g, a change from Q_uv to Q_v" becomes "With g held fixed, known or not, a change from Q_uv to Q_v".
   - First bullet of the identity: "Here F_v^u takes every fitted part, the rule, the outcome model and an estimated mechanism, from the fit without u and v."
4. **Minor. Section 2b, first two bullets: two facts are too kind.** The partly exceptional law has a correct model with a treatment-by-covariate term and covers .920 / .933 / .913 (2a.3), not .93 to .94. And the user guide does ask for such terms (`learned-rules.md:41-42`), for the rule's sake.
   - First bullet: add "One case is lower: with no effect for 60% of units and one hinge term it covers .91 to .93."
   - Second bullet: "That model is correct there, and it is the commonest outcome model. The user guide asks for treatment-by-covariate terms because the rule needs them. It does not say that the interval fails without them."
5. **Minor. Section 8, step 2, contradicts option (c).** It says that only 2b and the registry edits wait for the owner. Under (c) sections 2 to 5 are planned and challenged again.
   - "The owner's answer on section 2b. Under (a) or (b) only that section and the registry edits wait for it. Under (c) the term, its tests and the study wait for a new plan and challenge; the pair fits, storage and readers do not change."
6. **Minor. Section 3.7: the joint coverage is the better case only.** .91 to .92 is for a rule with 4 cells. The check has .86 (two values) and .83 (five) for a rule with one coefficient.
   - "about .91 to .92 jointly for two and five independent values with no effect and a rule with 4 cells, and .86 and .83 for a rule with one coefficient (simulation, 10 folds)".
7. **Minor. Section 2a.2, "for any reason and at any stage", contradicts 3.1**, where any error but two propagates.
   - "if one pair of one split cannot be fitted (an arm or outcome class is missing, or a `DataError` or `CapabilityError` is raised at any stage), no estimate of that result, ...".
8. **Nit. Section 0: "the clip adds .01 to .04 of the variance" holds for logistic models only.** In `summary.csv` it adds .10 to .16 for boosting, forest and lasso, and less than .01 for BIC.
   - "the clip adds .01 to .04 of the variance for the logistic models with interactions, and .10 to .16 for boosting, forest and lasso (`added_clipped`)".
9. **Nit. Section 9, question 1**: "Without it `supported` intervals miss" fits neither the new recommendation nor finding 10.
   - "Yes. Without it the interval covers .84 to .89 with no effect, and with it .93 to .94 (.88 to .89 for a main-terms model). `DRTMLE` sets the precedent. `False` is there for a costly learner".
10. **Nit. Section 5, S4 to S8**: n, covariates and folds are incomplete, and `partially_exceptional` is not in `_learned_rule_law.py`.
    - S4 to S7: "main-terms model, constant .05 and .1, 2,000, 2, 10 and 5 folds". S8: "`partially_exceptional`, 2,000, 2, 10, correct model". Laws: "of `_learned_rule_law.py` and `_learned_rule_optimal_law.py`, and X331's constant laws".
11. **Nit. Section 3.7 cites the wrong lines for the three paths.** `multiplier.py:1414-1434` is `_critical_std_error`, which all three call. The paths branch in `simultaneous_bands` and `median_bands`.
    - "(one draw and replicates in `simultaneous_bands`, `multiplier.py:1048-1062`; repeats in `median_bands`, `:1779-1816`)".
