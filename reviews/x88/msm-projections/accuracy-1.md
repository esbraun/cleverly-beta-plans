# Accuracy review: msm-projections.ipynb rewrite (df777fb)

## Verdict: APPROVE WITH CHANGES

Nothing blocks. Every printed number I checked matches its stored output. I verified the new benchmark numbers by rerunning the notebook through the sensitivity cell in the venv (same outputs). Three major findings remain. The most important one: the new "as strong as discharge risk or age could erase the trend" claim is true only under worst-case alignment, and that condition now appears only in a Details dropdown. The original page stated it on the main path.

## Key and Q7: approve with changes

- **Q7 is too easy.** The question gives away half its answer ("why should you *not* report it as the gain…"). At a glance also says almost word for word "do not read 0.27 as the gain from one extra contact… the second contact adds far more than each later one". A skimmer can answer from the first screen. Suggested rewording: *"A board member drafts 'each extra contact raises the score by 0.27.' Is that right? What would you write instead, and which output on the page backs it up?"* That makes the reader find the miss contrast (-0.2084, interval -0.2566 to -0.1602) and the three averages.
- **The Q7 answer is correct and supported** by data-reading, failure-reading and the title cell. Three changes:
  - Say that 0.60 and 0.21 are true values known only because the data are simulated. With real data, the evidence is the miss contrast.
  - Accept "it depends on the contact coding and the equal weights" as an optional point.
  - Drop failure-heading from the cited cells, since it carries none of the answer.
- **Q4 and Q6:** change "could erase the trend" to "could erase the trend if its effects lined up in the worst way" (see finding 1).
- **Ledger rows that do not match the rewrite:**
  - The estimate-arms-reading row says the fingerprint is "kept: 'The last line shows the ID'". No such sentence exists; the ID is mentioned only in protocol-heading ("each result carries its ID").
  - The trend-reading row says the configuration lines are "replaced by 'The lines above the table record how the fit ran'". That sentence is also absent. The fate is really "dropped".
  - The interpret rows drop "what the diagnostics flagged" (the overlap warning) and "positivity beyond the fitted model, the handling of death, the specification of Q and g" without giving a reason (see finding 4).
  - The sensitivity-reading rho row says "rho in Details". That is the move finding 1 objects to.
- The probe directory the page cites is at `/home/user/cleverly-tmle/reviews/notebook-review/probes/msm-projections-final/`, not in cleverly-beta-plans.

## Findings

**1. Major. Cells: sensitivity-reading, title (At a glance), interpret.**
- Quotes:
  - "Discharge risk and age each reach 0.57 on the weight side, and a missing confounder as strong as either would leave a range of slopes that reaches below zero."
  - "a missing factor as strong as the recorded discharge risk or age could erase the trend" (At a glance; also in interpret).
- Problem: `omitted_confounding(benchmark=record)` uses `rho = 1`, the worst-case alignment. A benchmark sets cf_y and cf_d but not rho (`src/cleverly/sensitivity/omitted_variable.py:2386,2418-2420`: "A benchmark does not set it. Pass `rho=benchmark.rho`…"). The claim is true only in that worst case, and the page says so only inside the sensitivity Details dropdown ("The bounds assume the worst alignment… (`rho = 1`)"). The original page put it on the main path: "a robustness value of 0.394 assumes worst-case alignment". The worst case is far from what the benchmarks themselves imply:
  - `BenchmarkResult.rho` is −0.336 for discharge_risk and −0.442 for age.
  - At those alignments the slope range stays above zero: [0.063, 0.474] for risk and [0.109, 0.428] for age. The one-sided limits are [0.042, 0.499] and [0.091, 0.449].
  - Actually refitting without discharge_risk gives a slope of 0.148 (`psi_short`), not ≤ 0.
  - The `BenchmarkResult` docstring (line ~2693) says "a value well below 1 says the worst-case rho = 1 is pessimistic for confounders like these".
- Evidence: rerun of the notebook cells through `sensitivity`, printing `record.rho`, `record.psi_short`, and `omitted_confounding(benchmark=record, rho=record.rho)`.
- Fix:
  - In sensitivity-reading, say "if its effects on schedule and score lined up in the most harmful way, a confounder as strong as either would leave a range that reaches below zero". Optionally add one sentence: dropping discharge risk from the actual fit moves the slope only to 0.15.
  - In At a glance and interpret, write "could, in the worst case, erase the trend".
  - Consider a nonzero witness in `_check_sensitivity`: at `rho=record.rho`, `bound.lower > 0`. This pins the claim as a rho=1 claim.

**2. Major. Cell: surface-reading.**
- Quote: "The outcome strength alone moves the slope by -0.0124, or -1.44 standard errors."
- Problem: The main path offers this as an effect of the hidden variable. With treatment strength 0, nothing links the hidden variable to the schedule, so there is no confounding. The movement comes from a chance correlation (0.0372) between the hidden variable and the `high` indicator in this draw. That explanation now sits only in the Details dropdown. The original page gave it on the main path. A reader of the main path will take −1.44 SE as what outcome-side confounding does.
- Evidence: surface output row (0.0, 0.9): induced association 0.0372, the same as the (0, 0) row. Original surface-reading: "that correlation carries the movement."
- Fix: add one main-path clause, for example "…−1.44 standard errors, but only through a chance correlation of the hidden variable with `high` in this sample, since at strength 0 it does not change the schedule."

**3. Major. Cell: interpret.**
- Quote: "the average 30-day score rises by about 0.27 score units per assigned contact across the three schedules"
- Problem: This is the sentence the board will copy, and it reads as a constant per-contact gain. The next sentences ("The slope is not the gain from one more contact") contradict it. At a glance words it correctly ("a straight line through the three schedules' average scores rises by 0.27").
- Fix: "the best straight line through the three schedules' averages rises by about 0.27 score units per assigned contact (95% interval 0.252 to 0.286)."

**4. Minor. Cell: interpret.**
- Quote: "The answer assumes, beyond what the data can check, that the recorded characteristics capture every common cause…, that a schedule means the same contacts for everyone, and that patients do not affect each other's scores."
- Problem: The conclusion leaves out three things:
  - The overlap flag on this fit (1.2% at the cap; the high group's effective sample size is 0.477).
  - That the true chances can be thinner than the fitted ones.
  - That the interval needs both helper models to be reasonably accurate.
  The page's own advice ("If your fit flags overlap, report the capping curve with the estimate", assessment-reading) does not reach the board message. The original interpret listed "what the diagnostics flagged" and "positivity beyond the fitted model… specification of Q and g". The ledger gives no reason for dropping them.
- Fix: one sentence, for example "This fit also flagged thin overlap for `high`, so report the capping curve (the slope stays between 0.265 and 0.270), and the interval assumes both helper models are close to right."

**5. Minor. Cell: refute-heading.**
- Quote: "`subset` refits on random 70% samples, so the slopes should spread as the standard error predicts for that size"
- Problem: The reference 0.005627 is SE × √(0.3/0.7) = 0.0086 × 0.655. That is the scatter of 70% subsamples drawn *from the same data* around the full estimate. A reader who computes "the standard error for n = 2,100" would expect about 0.0103.
- Fix: "should spread by the amount the standard error predicts for 70% subsamples of these same patients (0.0056)."

**6. Minor. Cell: generated-heading.**
- Quote: "The checks of 'Try to break the result' have no known true slope."
- Problem: This is false for the placebo. The placebo reference is exactly 0, and the refute Details dropdown says so (`_msm_reference` returns `exact=True`, `src/cleverly/validation/refute.py:1537-1567`). The original page had the same slip.
- Fix: "Apart from the placebo's zero, the checks of 'Try to break the result' have no known true slope."

**7. Minor. Cell: assessment-reading.**
- Quote: "The `PASS` line only confirms that the correction step ran."
- Problem: It confirms more than that: the step solved its estimated efficient score equation (output: "the targeting step solved the estimated efficient score equation"). The point to keep is that it says nothing about overlap or confounding.
- Fix: "The `PASS` line confirms only that the correction step solved its equation, not that overlap or the assumptions hold."

**8. Minor. Cell: method-evidence.**
- Quote: "No study checks a trend across three treatment levels with fitted models, or the simultaneous bands"
- Problem: The phrase fuses two gaps, so a reader can infer that a two-level trend with fitted models is covered. It is not: in the T18 study `cleverly` used exact nuisances ("nuisance fits: exact conditional means and treatment probabilities", `docs/technical-reference/method-evidence/point-treatment-msm-projection.md`). That study also has a bounded outcome and a working model with a baseline term and nonuniform weights, so "checks a trend line… with a two-level treatment" is loose.
- Fix: "No study checks a trend over more than two treatment levels, a trend fitted with estimated models, or the simultaneous bands." Optionally describe T18 as "a working model in a two-level treatment and a baseline characteristic".

**9. Minor. Cell: protocol-reading.**
- Quote: "a real analysis would then treat a death like a patient lost to follow-up."
- Problem: The condition this needs (the recorded history must explain who dies, i.e. exchangeability and positivity for death) was dropped. The ledger cites `docs/examples/index.md` "The shared study design" (line 43) as the source, but the page does not link it.
- Fix: add "which needs the recorded characteristics to explain who dies, just as they must explain who gets each schedule", or link `index.md#the-shared-study-design`.

**10. Minor. Cells: assessment-reading, sensitivity Details.**
- Quote: "a simulation for this page (`truth.py`) finds about 1 patient in 100…"
- Problems:
  - The 1-in-100 union figure (0.0112) is printed by `shortfall.py`/`shortfall.log`. `truth.log` prints only the per-arm shares (0.0055, 0.0057). The callback itself sources it from shortfall.log (`tests/unit/tutorial_semantics/msm_projections.py:41`).
  - A bare `truth.py` with no path or link cannot be found by a reader.
- Fix: cite `shortfall.py` for the share and give the probe directory path. `truth.py` is correct for E[1/g] being finite (`truth.log`: 4.05, 7.27, 7.34).

**11. Minor. Cell: sensitivity-heading.**
- Quote: "the share of the variation in the patients' weights that only it adds (`cf_d`, the weight side)… `benchmark` measures each recorded characteristic the same way."
- The cf_d description is acceptable. For this slope the representer is (centred contact)/(14·g), so its mean is 0 and its second moment is its variance; "variation in the weights" is accurate.
- Problems:
  - "Weights" is reused later in "The weights are part of the question" for the schedule weights h(a), which are a different object.
  - The benchmark computes the proxy gain (ν²_long/ν²_short − 1, clipped), not literally the share (Remark 8; `omitted_variable.py:3170-3171`).
- Fix: "the patients' correction-step weights", and "`benchmark` estimates the same two strengths for each recorded characteristic by dropping it and refitting."

**12. Minor. Cell: data-reading.**
- Quote: "higher is better"
- Problem: This is not in the original, and nothing in `make_multi_arm` supports it. It is defensible only through the program's scoring (`navigation.py`: share of the maximum, death scored worst), while this page's protocol says the score has no worst value. It also makes "a higher risk raises the score" read oddly.
- Fix: keep it as "in the program's scoring, higher is better", or drop it.

**13. Minor. Cell: share-weight (code output).**
- Quote: "standard error of the Step 7 slope: 0.0086"
- Problem: A stale step number in printed output. The page no longer has steps, and the mechanical check reads prose only.
- Fix: print "standard error of the fitted slope".

**14. Minor. Cell: msm-step-coding-reading.**
- Quote: "The same three averages give a slope of 0.2688 per contact and 0.7341 per step"
- Problem: Each coding is its own TMLE fit with its own correction step. The failure Details dropdown makes this same point about −0.2084 versus −0.2092. Only the *true* slopes come from the same three averages.
- Fix: "Fitted to the same data, the two codings give…"

**Dropdowns:** the failure, placebo and sensitivity dropdowns otherwise hold real detail. The exception is the rho = 1 sentence (finding 1). The surface dropdown is fine except for the chance-correlation explanation (finding 2). Main-path words are 1,995 of 2,000, so fixes 1 to 4 need matching cuts, for example the intercept sentence in trend-reading or the per-step clause.

## Claims checked and correct
- **Overlap flag:** "cleverly flags any share above 1%" is right; the `strain` tier triggers on fraction > 0.01 (`src/cleverly/sensitivity/positivity.py:788`).
- **Cross-fitting:** "needs a known score range" is right; a cross-fitted continuous outcome without `q_bounds` is refused (`src/cleverly/estimators/tmle.py:2497-2510`).
- **Plasmode:** the description is right: unpenalized multinomial `LogisticRegression` fitted once, then clipped (`src/cleverly/validation/_point_generated.py:770-800`).
- **Placebo:** the exactness conditions are right. The page's "weights each schedule without regard to the characteristics" is narrower than the code's product weight but sufficient here.
- **`experimental` label:** the reading matches the output ("No registered study covers… Nearest row: T18").
- **Simulated coverage:** 0.9405 is 3762/4000 in sweep.log.
- **Bias units:** the bias is in units of the refit SD (`_readings.py:395`).
- **Noise check:** the shift is in standard errors (`_readings.py:235`).
- **Benchmark cf_y cap:** gain_y = 1.27 > 1, so cf_y is capped at 1.
- **Tipping point:** at cf_d = 0.18 the lower limit is −0.004.
- **Misfit pattern:** the 4 : −5 : 1 shape means "a miss at one means a miss at all three" holds.
- **Elsewhere:** all other figures in At a glance and the conclusion match the outputs.
