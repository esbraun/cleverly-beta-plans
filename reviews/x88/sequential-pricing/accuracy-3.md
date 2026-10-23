# Accuracy re-check, round 3 (draft at 88861850)

**Accuracy review, round 3: sequential-pricing.ipynb at 88861850**

**Verdict: APPROVE WITH CHANGES.** One number is mislabelled (finding 1). It is a small fix, but I count it as blocking because the page defines "weight" as the three-month product. Everything else is minor.

**Checks run.** The fast tests for this notebook pass (`-k sequential_pricing`, 3 passed). I read the diff 046eebfc..88861850, the law and plans (`datasets/pricing.py`), the refusal and scaler code, `Targeting`, `SparseInfluenceWarning`, the IPW refusal, and the classifier-ratio path in `longitudinal/sequential.py`. I also recomputed the exact weights on the page's draw (seed 1000) from the law's densities. I did not rerun the slow refit.

**(1) Round-2 findings.** All seven are applied correctly. The two stated deviations ("nothing to learn from" and "the model behind the weights explained below") are accurate.
- #1: "a check on the arithmetic, not on bias" is in the main text and tested, and the Details sentence is gone.
- #3, #4 (`causal study protocol: absent`, `protocol.py:239`) and #5 read as specified.
- #7: the `g_bounds` text now sits only in the ltmle-reading Details. See finding 5 for the ledger.

**(2) Findings**

1. **Blocking (small fix). Cells support-reading and support-heading.** "The share with zero exact weight grows from 6% to 30%."
   - **What's wrong:** `zero_weight_share` counts only month-3 prices below `factor * lowest`. But the page's weight is the product of three monthly ratios (assessment-reading, and the time-3 `max_weight` column), and it is zero when any month's ratio is zero.
   - **Evidence:** on this draw, the share of subscribers whose exact weight is zero is 14.7%, 29.8% and 61.3% for 6%, 12% and 25%. The month-3-only shares are 5.6%, 12.3% and 30.4%.
   - **Fix, either:**
     - (a) Reword to "the share of month-3 prices with an exact ratio of zero grows from 6% to 30%", rename the column (e.g. `zero_ratio_share_month3`), and make the heading say "a subscriber whose month-3 price lies below that value…".
     - (b) Compute the share over all three months (15% to 61%). This explains the effective-n drop better. Note that the semantic test's `zero < held` assertion would then fail for 25%.

2. **Minor. Cell identify (comment).** "The inverse and the slope let the method turn the engine's price density into the plan's."
   - **What's wrong:** this is true of the density route (Eq. 3; `Piece` requires all three, `policy.py:496`). This page uses `ratio="classifier"`, which trains on the mapped prices only (`classifier_ratio(..., assigned=targets)`, `sequential.py:2104`) and never reads the inverse.
   - **Fix:** "`Piece` needs the inverse and slope, which a density-based ratio uses to turn the engine's price density into the plan's. The classifier used here needs only the new price."
   - **Confirmed accurate in the same comment:** months 2–3 with `engaged_2`/`engaged_3`; and the cut keeps prices below (4 + 2e)/0.85 and multiplies those above by 0.85. This matches `knee_down`, the `Piece` order and `_Plan.assign`.

3. **Minor. Cell revenue-heading.** "The correction step rescales it to 0 to 1 with these limits, so the fit needs them… For your own data, use one that can, such as the quadratic model in the Details."
   - **Part (a), the reason is incomplete:** rescaling alone could use the sample's range, as `OutcomeScaler.from_outcome` does when the limits are absent. The refusal's actual reason is that a plan that moves prices sends rows toward prices where few outcomes were recorded, so the limits must be the range revenue can take, not the sample's range (`utils/bounds.py:54–61`). Also, the whole recursion works on the 0–1 scale, not only the correction step (`estimator.py:6450`).
     - **Fix:** "The method works on revenue rescaled to 0 to 1. Because the plans move prices to where few revenues were recorded, it needs the range revenue can take, not the range this sample shows (`Targeting(q_bounds=(0.0, 10.0))`). It never clips an observed revenue."
   - **Part (b), the quadratic model is oversold:** it does not match revenue's shape either. It is degree-2 least squares, while the truth is price × expit(·) (`revenue_learner.py:66–71`). The Details show only that its rise bias cannot be told from zero in 60 draws.
     - **Fix:** "use a more flexible one; in the Details a quadratic model removes most of the rise's bias."

4. **Minor. Cell ltmle-reading.** "You can skip the lines on regimens, arms, 'd', 'q', and `[experimental]` bands."
   - **What's wrong:** every listed line exists in the output, but the main text no longer says anything about the `g_bounds` line. That line tells the reader to "inspect truncation diagnostics", and its explanation now lives only in the Details. A reader will likely act on it, so this is main-path guidance hidden in a dropdown.
   - **Fix:** add "and the `g_bounds` line, which bounds nothing here (Details)".

5. **Minor. Ledger drift (key.md).**
   - Rows 72 and 105 still place `g_bounds` (and row 105 `ratio_trim`) in the assessment-reading Details. `g_bounds` is now in the ltmle-reading Details, and `ratio_trim` stays in assessment-reading.
   - Row 103 says the three estimates and truths are "kept". The prose now says "Each estimate stays near its truth"; the numbers appear only in the output, and the test checks within 0.01.
   - Row Q3 lists `plan` as a location of the engagement-feedback explanation, which was removed from that cell. It survives in association-reading, which is fine.
   - Row 100: once finding 1 is fixed, note whether the zero share is month-3 or cumulative.

6. **Minor. Cell assessment-reading Details.** "`Targeting(ratio_trim=q)` trims the per-month ratios at one pooled quantile."
   - **Confirmed:** the keyword location is right (`methods.py:566,625`), and "refit with another classifier and compare" is sound advice.
   - **What's missing:** the caveat a reader would need. A fit whose trim moves a ratio reports its point estimate (status `trimmed_ratio_plugin`) with no interval, and it matches no support row (`_support_rows.py:2057`).
   - **Fix:** add "a fit whose trim moves a ratio reports no interval".

7. **Minor, optional. Cell setup-heading.** "a rerun with the same `cleverly` version prints the same numbers."
   - **What's wrong:** the ltmle comment itself says the largest weights "barely change between computers".
   - **Fix:** "…prints the same numbers, up to tiny differences across computers."

8. **Minor, optional. Cell plan.** "no subscriber's recorded price resembles the plan's."
   - **What's wrong:** recorded prices near the ceiling do resemble it. What is missing is any subscriber whose price is exactly the ceiling, because the engine's price is continuous.
   - **Fix:** "…so no recorded price equals the capped price and the method has nothing to learn from."

**Targeted items that are accurate**
- **Support-heading's "largest weights":** among the top 1% of exact month-3 weights, 100% of subscribers have a month-3 price in the held/raised overlap region. This holds for the 12% and 25% rises and the 15% cut.
- **The other support items:** "As before, `supported` describes the kind of fit" (both cells say the label ignores the plan) and "about 5 … about 31" (4.646, 31.240; tested) are correct.
- **The `SparseInfluenceWarning` gloss** matches the docstring ("A few rows carry the influence curve, so the Wald interval may under-cover").
- **The IPW row** matches `IPW_MTP_REFUSAL` (`estimator.py:391`).
- **The fixed-price sentence** matches round-2's fix, and the test still checks the refusal.
- **Method-evidence's piece-indicator sentence:** the study's classifier does use `piece_indicators` (`mtp_pricing_common.py:669–692`), and the sentence is framed as untested advice.
- **Interpret's shortened list** matches the identify-reading assumptions. Positivity is checked separately, and the "Set up the analysis" heading exists.
- **The other new lines are correct:** the `regimen` gloss in data-reading; identify-reading's "the model behind the weights… (here a classifier)"; the cut's "opposite direction"; the roadmap link (the bound is still listed under X82).

**(3) Ledger and dropdowns.** The ledger holds for the changed cells, apart from the drift in finding 5. The only main-path guidance in a dropdown is the `g_bounds` line (finding 4). The other Details blocks hold repeated-draw numbers, technical conditions, the second interpretation and the `ratio_trim` note, which belong there.

## Response (final draft)

All eight findings applied. (1) Option (a): the column is `zero_ratio_share_3` and both cells say month 3; the cumulative shares are recorded in the ledger. (2) The identify comment now says the classifier needs only the new price. (3) The q_bounds reason and the quadratic wording are as suggested. (4) ltmle-reading names the `g_bounds` line. (5) Ledger rows corrected. (6)–(8) applied.
