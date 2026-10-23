# Accuracy review 1 (Opus medium, full repository, verbatim)

## Accuracy review: docs/examples/collaborative-tmle.ipynb (e0fa46d)

I checked every reading against the stored outputs, the callback (`tests/unit/tutorial_semantics/collaborative_tmle.py`), the probe logs and the technical reference. The probe logs are in this repo under `/home/user/cleverly-tmle/reviews/notebook-review/probes/`, and ROOT is the repo root. To test the sensitivity numbers I reran the page's cells through `sensitivity` with `.venv/bin/python`, using the script `/tmp/claude-0/-home-user/902ffd1e-054c-5e74-863d-f24465a61ba2/scratchpad/probe.py`. I edited no repository files.

### Must-fix

1. **sensitivity-reading**: "a confounder would need both strengths that large to erase the effect."
   - **Problem:** This is false, and the page contradicts it a few lines later. The robustness value (RV) only shows that both strengths *below* 0.122 cannot erase the effect. One strong side can make up for a weak one. The staffing benchmark (cf_y 0.0041, cf_d 0.93) gives a largest shift of 0.3006, which is more than the 0.163 estimate. A confounder with cf_y 0.9 and cf_d 0.05 also erases it: bias 0.273, lower limit −0.174 (my rerun). The evalue-reading states the correct one-offsets-the-other logic for the E-value.
   - **Suggested:** "A confounder with both strengths below 0.122 cannot erase the effect (below 0.080, it cannot pull the lower limit to zero). One with a weaker link on one side can, if its link on the other side is stronger."

2. **sensitivity-reading**: "Staffing accounts for 0.93 of the variation in the weights, and a confounder tied to the offer that tightly would need a success-side strength of only 0.0005…"
   - **Problem:** 0.93 is not a share. `benchmark()` reports the gain `(nu2_long − nu2_short)/nu2_short` (`src/cleverly/sensitivity/omitted_variable.py:3106`, docstring 2706–2715). My rerun gives nu2_long 8.042 and nu2_short 4.158. So staffing contributes **0.48** of the weights' second moment, consistent with the Details' 4.12 against 10.14. The page defines cf_d as a share (sensitivity-heading), and the bound reads cf_d as a share (factor cf_d/(1−cf_d)). Feeding the gain in as a share is the Remark 8 proxy convention, and the Details mention it only in passing.
   - **Why it matters:** The tipping value depends on that convention. At the literal share 0.48 the tipping cf_y is **0.0074**, not 0.0005. A confounder as strong as staffing (cf_y 0.0041 at share 0.48) then keeps the lower limit at **+0.028** instead of −0.203.
   - **Suggested:** "On the benchmark's scale, staffing's weight-side strength is 0.93: adding it raises the size of the weights by 93% over a fit without it (it supplies about half of their mean square). Under the bound's worst-case reading, a confounder that strong on the weight side would need a success-side strength of only 0.0005 to pull the lower limit to zero." Also state in plain words, on the main path or in the Details, that the benchmark uses the gain as a stand-in for the share, and that this is pessimistic when the gain is large.

3. **title (At a glance)**: "…a missing confounder a little stronger than the strongest recorded one could pull the interval to zero."
   - **Problem 1:** "Strongest recorded one" is wrong as written. A confounder as strong as staffing, which is recorded and treated as a possible confounder in the plan cell, already pulls the bound's lower limit to −0.2033 (sensitivity output). The reading means readiness.
   - **Problem 2:** "A little stronger" is only on the weight side, 1.3×, with the success side held at readiness's value.
   - **Problem 3:** The bound is computed for standard TMLE's interval, not the collaborative one the sentence follows.
   - **Suggested:** "…which the data cannot check. A sensitivity bound on the standard estimate shows that a missing confounder a little stronger than readiness in its link to the offer could pull the lower end of the interval to zero."
   - interpret ("a hidden factor a little stronger than readiness could overturn the result") needs the same "on the standard estimate's bound" qualifier. The ledger row "interpret: RV refers to TMLE" was lost there.

4. **method-evidence**: "No study checks collaborative TMLE with flexible learners, which is why `cleverly` reports no interval for them."
   - **Problem:** Wrong reason. Missing theory withholds the interval, not a missing study. Roadmap F19 (`docs/roadmap.md:2296`) says "a flexible outcome learner … missing argument: asymptotic", and `collaborative-tmle.md:986` points the refusal to F19. CLAUDE.md says a missing comparator or study never blocks; missing theory does.
   - **Suggested:** "With flexible learners no theory yet gives this interval its right width, so `cleverly` reports an estimate alone."

### Should-fix

5. **collaborative-reading**: "…so a large gap warns of a wrong one; in a simulation we ran with data like these, the gap stayed below 0.038 on 95% of draws." (point d)
   - 0.0381 is the 95th percentile when both models are correct (`summary.log`, sweep.py `tmle`/`oat` fits). The ledger's "no threshold for other laws" was softened to "with data like these".
   - The converse is not true, and the page invites it (assessment-reading: "on your own data watch the gap"). The same probe's misspecified main-terms outcome model still gives bias +0.0009 for both fits. A wrong outcome model need not open a gap.
   - **Suggested:** "…in a simulation we ran with data like these and the right models, the gap stayed below 0.038 on 95% of draws. That cut-off holds only for this design, and a small gap does not show that the outcome model is right."

6. **title**: "collaborative TMLE is right only if its outcome model is right, while standard TMLE needs only one of its two models to be."
   - "Only if" is slightly too strong. C-psi0 (`collaborative-tmle.md:814`, 818–827) also covers ψ0 when the per-arm mechanism equals g0. This is minor, since it fails here.
   - "Needs only one" is true of the estimate, not the interval.
   - **Suggested:** "collaborative TMLE needs its outcome model to be right, while standard TMLE's estimate stays on target if either of its two models is right."

7. **sensitivity-reading**: "So the margin is thin, and thinner for the collaborative estimate, which is closer to zero…"
   - This is true for the point estimate. The collaborative lower limit (0.0929) is about the same as standard's (0.0950).
   - **Suggested:** "…and no wider for the collaborative estimate, which sits closer to zero (0.148 against 0.163)."

8. **sensitivity-reading Details**: "the bound reads slightly narrow, and a weaker confounder than it shows could reach zero."
   - This is a condition on the main-path "only 1.3 times" reading, so a half-sentence belongs on the main path.
   - Note that it pulls the opposite way from item 2's gain convention. Say both, or neither, on the main path.

9. **where-next**: "that route costs precision, and on these data it also covered the truth less often than promised."
   - "That route" is standard TMLE *with flexible models*. The probe ran standard TMLE with the logistic models (sweep.py), and no evidence covers flexible models.
   - **Suggested:** "…and on these data standard TMLE with the logistic models also covered the truth less often than promised."

### Nits

10. **sensitivity-heading**: "the share of the variation in the patients' weights". It is the mean square (second moment), not the variance. "the share of the weights' overall size (their mean square)" is accurate.
11. **method-evidence**: "because with extreme weights its standard error understates its spread." The probe shows SE/SD 0.93 and does not isolate the cause. Prefer "its standard error averaged 0.93 of its spread, a known effect of extreme weights."
12. **collaborative-heading**: "predicts the offer from the predicted chance of success, separately for each option". Each arm's model uses the predicted success *under that option*. Saying so avoids a misreading.

### Checked and correct

- **(b)** "valid in large samples when the outcome model is right" (C-psi0, `collaborative-tmle.md:814`). "Allows for the uncertainty in the predictions" (stacked curve).
- **(a)** "0.058, only 1.3 times readiness's 0.045": 0.0576/0.0451 = 1.28, and the callback asserts it. RV 0.122: the bias at 0.122/0.122 is 0.1634, about ψ 0.1629. "Need moves nothing" (cf_d 0). cf_y definition. rho = 1 worst case.
- **(f)** The shipped-curve control (`outcome-adaptive-per-arm-c-tmle-parametric.md`, row `…shipped_curve__shrunken_se_control`): coverage 0.894–0.906, SE ratio 0.836–0.860, reads red as declared.
- **(e)** Probe table figures and 1,963 match `summary.log`. ±0.0016 holds; the bias of 0.00055 is inside each fit's 2×MC SE. G-computation efficiency matches `collaborative-tmle.md:838–841`. Greedy and selector strategies report no interval.
- **Other readings:** refutation readings (callback-asserted), the placebo Details (`collaborative-tmle-refuters/probe.log` 1.012/1.010), the generated-outcome bias unit, E-value, and stress readings. Truncation 0.01765 = 5/(√n log n). Same models as the study (`ParametricOutcome()` defaults to `arm_interactions`; `oat_design` defaults to `per_arm`).
- **Dropdowns:** apart from item 8, the four dropdowns hold only equations, the derivation, the probe check, and term definitions. No main-path explanation was moved into one to meet the word budget.

### Claim ledger

No claim is lost without a reason, except two:
- "interpret: RV refers to TMLE" (item 3).
- "no threshold for other laws" (item 5).

The F19 "flexible learner" row was simplified into a false reason (item 4). The bias-amplification drop (an instrument kept under an unmeasured confounder) is acceptable as reasoned. Item 2 also reaches the ledger row "sensitivity-reading … kept and extended": the extension's staffing reading needs the gain caveat.

### Key and Q7 verdict: **amend**

- **Q7:** approve. It is specific to this page (instrument-like staffing and when to choose C-TMLE), needs page numbers, and is not easy. The answer is correct: 0.0680 + 0.0687 ≈ 14%, largest weights 29.8 and 3.5, ESS 0.45, SE ratio 0.815. One amendment: "adjusting is valid either way" should read "valid either way if no unrecorded factor drove both".
- **Q4:** change "The bound shows a confounder a little stronger than readiness could erase the result" to "The bound, computed for the standard estimate, shows a confounder a little stronger than readiness in its link to the offer could pull the lower limit to zero; that is not the same as erasing the estimate." Do not let item 1's "needs both strengths" wording into any graded answer.
- **Q6:** optionally add "a small gap between the two estimates does not show the outcome model is right" once item 5 lands.
- Q1, Q2, Q3 and Q5 are correct as written.
