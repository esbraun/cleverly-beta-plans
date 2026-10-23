# Accuracy review, round 2: msm-projections.ipynb (d745600)

## Verdict: APPROVE WITH CHANGES

Nothing blocks. I checked every number in the prose against its stored output, and they all match. The sensitivity claims match `src/cleverly/sensitivity/omitted_variable.py`. One major finding remains: the new closing sentence of sensitivity-reading ("safe only if no missing factor rivals discharge risk or age") reads as a sufficient condition, and as a sufficient condition it is false in the worst case. The other findings are minor. The main path is at exactly 2,000 of 2,000 words, so each fix below needs a matching cut.

The three readings you asked me to check closely are correct.
- **Robustness-value reading (sensitivity-heading).** The page now gives the correct one-sided reading. The bound multiplier |ρ|·√(cf_y·cf_d/(1−cf_d)) grows in both strengths, so a confounder below the RV on both sides cannot reach zero, whatever ρ is. "One strong on a single side still can" is also true. Age shows it (cf_y 0.347, below the RV, and cf_d 0.571), and its worst-case range is [−0.092, 0.629]. In the other direction, cf_y = 1 needs only cf_d ≈ 0.20 to erase the point estimate.
- **Aligned-ρ range.** This is a legitimate reading.
  - The docstring of `omitted_variable_bounds` says "A benchmark does not set it. Pass `rho=benchmark.rho` to use the benchmark's alignment" (omitted_variable.py:2418-2420).
  - `BenchmarkResult` says ρ is "the implied degree of adversity -- a value well below 1 says the worst-case rho = 1 is pessimistic for confounders like these" (:2693-2694).
  - `benchmark()` computes ρ = sign(Δ)·|Δψ|/√(Δσ²·Δν²) from the actual refit (:3108-3117).
  - The stored outputs [0.063, 0.474] and [0.109, 0.428] match |ρ| × the worst-case half-width. For example, 0.442 × 0.3605 = 0.159, and 0.2688 − 0.159 = 0.109.
- **"Slope refitted without discharge risk is 0.148".** This is right. `psi_short = short_result[estimand].psi`, where `short_result = estimator.refit(short_data, …)` with the covariate dropped. It refits the whole model, nuisances included (:3092-3126).

## Key and Q7: approve with small amendments

- **Q7 is approved.** The reworded question makes the reader look past At a glance, and the answer is correct. Three amendments:
  - Add **failure-mode** (output) and **estimate-arms** (output) to the cited cells. The answer's backing output, the miss contrast (−0.2084, interval −0.2566 to −0.1602), is printed in failure-mode, and the three averages are printed in estimate-arms.
  - Accept a second route to the evidence. A reader can compute the per-contact gains from the estimated averages (0.644 for low to medium, (1.464 − 0.640)/4 ≈ 0.206 for medium to high), and that is valid on real data. Grade the miss contrast as the formal check.
  - Keep "depends on the coding and the equal weights" as optional credit. Both of those sections are now under Go deeper.
- **Q6.** "The refit checks give no pass or fail and cannot detect a missing confounder" now comes only from refute-heading and refute-reading, which moved under Go deeper. Mark it optional, so that a reader of the main path is not penalized for missing it.
- **Q2 and Q4** are correct. "Slightly under 95%" is supported: the Wilson interval in sweep.log is 0.9327 to 0.9474.
- **Stale ledger rows:**
  - The estimate-arms-heading "in sample because…" row quotes "simple regressions rarely overfit". No such text exists in the notebook (grep for "overfit" or "rarely" finds nothing). See finding 4.
  - The protocol-reading "hypothetical strategy" row says the page keeps "treat a death like a patient lost to follow-up" and that the condition for death was dropped. Both are now wrong. The page says "With deaths, the recorded characteristics would also have to explain who dies", which links `index.md#the-shared-study-design`. The positivity half of that condition is left to the linked page.
  - The refute-heading and refute-reading rows do not record that those cells moved under Go deeper. The msm-step-coding row does record its move.
  - The new sensitivity-reading row calls tipping at cf_y = 1 "the one-sided case". That is cf_y at its maximum, not the one-sided reading. Rename it, for example "the score-side-maximal case".

## Round 1 status

| # | status |
| --- | --- |
| 1 (worst-case ρ only in Details) | **Fixed.** sensitivity-reading ("In the worst case, where its two effects line up…"), At a glance and interpret all say "in the worst case". The aligned-ρ sentence and the 0.148 refit were added, and the callback witnesses `0 < aligned.lower` against `worst.lower < 0`. The closing sentence that follows is a new problem (finding 1). |
| 2 (surface chance correlation) | **Fixed** on the main path ("only through its chance correlation with `high` in this sample (0.0372)…"). |
| 3 (interpret per-contact wording) | **Fixed** ("the best straight line through the three schedules' averages rises by about 0.27…"). |
| 4 (interpret omits overlap and model accuracy) | **Fixed for the most part.** Interpret now names the overlap flag and "needs both models to be reasonably accurate". That true chances can be thinner than the fitted ones stays only in assessment-reading, which is acceptable. See finding 5 for the "for `high`" wording. |
| 5 (subset reference) | **Fixed** ("…for such samples" of "these patients"). |
| 6 (placebo has a known slope) | **Fixed** ("Apart from the placebo's zero…"). |
| 7 (PASS line) | **Fixed.** |
| 8 (method-evidence gaps) | **Fixed.** I checked it against both method-evidence pages: T18 uses "exact conditional means and treatment probabilities", and the multi-arm study is a three-arm binary outcome against `tmle3`. |
| 9 (death condition) | **Fixed** (sentence plus link). |
| 10 (probe source) | **Fixed** in assessment-reading: `shortfall.py` with its full path, and shortfall.log reads 0.0112. The sensitivity Details still says "probe `truth.py`" with no path (finding 7). |
| 11 (cf_d "weights", benchmark "measures") | **Fixed** ("correction-step weights", "estimates the same strengths … by dropping it and refitting"). |
| 12 ("higher is better") | **Fixed** (dropped). |
| 13 ("Step 7" in output) | **Fixed** ("standard error of the fitted slope"). |
| 14 (codings from "the same three averages") | **Fixed** ("Fitted to the same data…"). |

## What else I checked

- **Reordering.** No text on the main path depends on content that moved. The main path ends at interpret, and neither interpret nor At a glance cites the refits or the coding. estimate-arms-heading's "which the confounder check reads" points to sensitivity, which is still on the main path. The sensitivity code uses only main-path names. `refute` is imported in the refute cell, which still runs before generated. generated-heading's reference to "Try to break the result" points backward within Go deeper. Moving refute under Go deeper is a judgment call under R2, which lists "the checks" on the main path. No condition is lost, because interpret already says the data cannot check confounding. I accept the move.
- **Dropdowns.** All four hold only formulas, exact conditions, or probe sources. The main path defines `rho` in plain words ("where its two effects line up", "the alignment … (`rho`)"). No main-path explanation is hidden.
- **Generated readings.**
  - The bias is in units of the refit SD.
  - The band minimum of 400 refits is `DEFAULT_BAND_REPLICATES` (_readings.py:38; refute.py:1806).
  - `GaussianAdjustmentOutcome` is f(W) + c(a) + ε with `arm_effects`, and f is a standardized sum with mean zero, so the true slope 0.2657 holds (outcome_processes.py:327-338).
  - The plasmode description is right.
- **Surface readings** are correct apart from finding 6.
- **Other claims I verified:**
  - Data law: discharge risk raises the score (+1·W1), age lowers it (−0.5·W2), support need affects only the score (synthetic.py:1762-1768).
  - The overlap flag counts the share of patients clipped, above 1% (positivity.py:788).
  - The page's fit matches sweep.py: n = 3,000, in sample, linear and logistic models.
  - The fixed-contrast formula (−2, −1, 3)/14 is right.

## Findings

**1. Major. Cell: sensitivity-reading.**
- Quote: "So the trend is safe only if no missing factor rivals discharge risk or age, which only program staff can judge."
- Problem: A reader takes "only if" as "if": a factor that does not rival discharge risk or age is safe. In the worst case that is false. Take cf_y = 0.3 and cf_d = 0.5. That factor is weaker than both benchmarks on both sides (risk is 1.000/0.570, age is 0.347/0.571), yet its bias bound is 0.531 × √(0.3·0.5/0.5) = 0.291, which exceeds the slope of 0.269. What guarantees safety is being below 0.394 on both sides (0.367 for the interval). The sentence also has no "in the worst case", so it clashes with the sentence just before it: a factor that rivals them but is aligned like them leaves the range above zero.
- Evidence: the bias scale S = 0.611/1.151 = 0.531 comes from the stored worst-case range [−0.342, 0.880] at cf_y 1, cf_d 0.57. The RV check works out: 0.531 × 0.394/√0.606 = 0.269. The formula is at omitted_variable.py:2314-2327.
- Fix, roughly word-neutral: "In the worst case only a missing factor weaker than 0.394 on both sides is surely harmless, far weaker than discharge risk or age; only program staff can judge whether one exists." Pay for the extra words by trimming elsewhere on the main path, for example "(0.367 for the lower limit)", which the output prints.

**2. Minor. Cell: sensitivity-reading.**
- Quote: "At the alignment the recorded characteristics actually show (`rho`), the range stays above zero"
- Problem: Support need is also a recorded characteristic, and its printed "rho=-1.00" is not a measured alignment. It is the `sign(delta)` fallback that applies when the change in the Riesz moment is not positive (omitted_variable.py:3115-3116). The claim also assumes the missing confounder lines up the way discharge risk or age does. That is a benchmarking assumption, not something the data show for the missing confounder.
- Fix: "If a missing confounder lined up as discharge risk and age do (their `rho`), the range would stay above zero…"

**3. Minor. Cell: sensitivity-reading.**
- Quote: "Support need, which does not affect the schedule, reaches 0."
- Problem: Only its weight-side strength is 0. Its score-side strength is 0.063 (output). Read alone, "reaches 0" suggests no strength at all.
- Fix: "reaches 0 on the weight side" (3 words).

**4. Minor. Cell: estimate-arms-heading.**
- Quote: "`CrossFitting(enabled=False)`: fit each model on all rows. With flexible models, use out-of-fold predictions…"
- Problem: The condition that makes in-sample fitting acceptable has gone: simple models like these barely overfit. The ledger says "simple regressions rarely overfit" was kept, but the notebook does not contain it. A reader learns the rule but not the condition the interval relies on.
- Fix: "fit each model on all rows, which is safe for simple regressions like these because they barely overfit." Alternatively, change the ledger fate to "dropped" and give a reason.

**5. Minor. Cell: interpret.**
- Quote: "The fit flagged thin overlap for `high`, but the slope barely moved under other caps."
- Problem: The flag is the overall share of patients clipped (1.2%, above 1%), not a check of `high` alone. `high` has the lowest effective sample size (0.477). assessment-reading keeps the two apart; interpret merges them.
- Fix: "The fit flagged thin overlap (1.2% of patients at the cap, thinnest for `high`)…", or drop "for `high`".

**6. Minor. Cell: surface-heading.**
- Quote: "The treatment strength swaps the schedules `high` and `low` for patients in the upper tail of the hidden variable…, and the outcome strength lowers their scores."
- Problem: "Their" points to the patients in the upper tail. In the code, the outcome strength subtracts strength × latent from every patient's score: "Gaussian outcome subtracts signed strength times the shared latent value" (simulated_confounding.py:845). So it lowers scores where the latent value is above zero and raises them where it is below. The Details states this correctly.
- Fix: "…and the outcome strength subtracts a multiple of the hidden variable from every score."

**7. Minor. Cell: sensitivity-reading Details.**
- Quote: "it is on this simulated law (probe `truth.py`)"
- Problem: The script name has no path, so a reader cannot find it. The value itself is right: truth.log gives E[1/g] = 4.05, 7.27, 7.34.
- Fix: give the path `reviews/notebook-review/probes/msm-projections-final/truth.py`, as assessment-reading does.

**8. Minor. Cell: failure-reading.**
- Quote: "On your own data, this contrast checks whether a line is adequate."
- Problem: A significant miss shows that the line does not fit. A non-significant one does not show that it fits. Also, with three levels and two coefficients this one contrast is the whole test. With more levels, one row of `misfit_weights` tests only part of the fit.
- Fix: "On your own data, an interval for this contrast that excludes zero shows the line does not fit; with more than three levels, test every level."

**9. Minor (not reader-facing). File: tests/unit/tutorial_semantics/msm_projections.py.**
- Problems:
  - Several comments quote prose from round 1 that is no longer on the page, such as "and a missing confounder as strong as either would leave…" and "The largest clever covariate…".
  - Several comments still name steps ("Step 7", "Step 10", "Step 8", "Step 13").
  - `record.rho != pytest.approx(1.0)` would pass at ρ = −1. The real witness is the pair `worst.lower < 0 < aligned.lower`, which holds.
- Fix: refresh the quoted comments, and assert `abs(record.rho) < 0.9`.
