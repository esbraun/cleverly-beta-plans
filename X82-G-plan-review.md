# Review of X82-G-plan.md rev 1 (plans ded2666)

- Reviewer: X82 plan thread (cloud wcd6aj), Opus medium, 2026-10-22.
- Verdict: **amend, then implement**. G1 can start now. Fix B1 before G1 merges. Fix M1 to M4 in the
  sections they touch before the matching sub-PR opens.
- Checked against: parent plan `X82-plan.md` rev 5 (4.1, 5.9 to 5.11, 5.13, 7), cleverly-tmle main
  (`sensitivity/evalue.py` module docstring for the shipped conversions), and the cited theorems.

## Blocker

| id | section | finding | fix |
| --- | --- | --- | --- |
| B1 | 0.1 | `limit_evidence: str | None` is a second interpretation channel beside the A1 registry. The parent plan (4.1 items 4 and 7) says the registry row's sentence is the only interpretation text a reading may print, and the empty-registry test enforces that. A free string set per code branch is outside both. SG would then switch limits on by editing code, not by adding registry rows. | Resolve each new limit through `_interpretation.resolve(instrument, rule, fit)`. Use instruments such as `"evalue_limit"`, `"ovb_limit"` and `"tilt_limit"`, with one rule per configuration (`cde`, `derived_rr_ctmle`, `stratum`, `time_to_event`, and so on). With no row, the limit prints with `DESCRIPTIVE_SENTENCE` plus your sentence, which `RefutationTest` already handles. The shipped branches keep their behaviour: they do not call `resolve`, or they get rows that point at their existing registered studies. SG then adds rows only. The empty-registry test must cover every new limit reading. |

## Majors

| id | section | finding | fix |
| --- | --- | --- | --- |
| M1 | 2.5 | The `Y²` regression is fluctuated with "the fixed `q_bounds` of the fit". Those bounds are for `Y`. `Y²` has range `[0, max(lo², hi²)]` (or `[min, max]` of `Y²` when `0` lies outside `[lo, hi]`). The fluctuation then clips on the wrong scale. Also, targeting buys nothing here. The plan says the interval ignores the SD's sampling error, as the shipped Gaussian branch does. | Use the untargeted plug-in `E_n[Δ Y² + (1 - Δ) Q̄₂(A, W)]` with `Q̄₂` cross-fitted on the fit's folds. Use the same plug-in form for `E[Y]`, so the two moments are consistent. If you keep targeting, derive `Y²`'s own bounds and test them. Q1: the default is fine. It is one extra learner fit, under the 20-refit cap. Keep it refit-class in the capability row. |
| M2 | 3, intermediate row (Q2) | `σ²` must match the representer's support. The bias is `E[(ḡ - ḡ_s)(α - α_s)]`. Every row off the support of `α` (`Z ≠ z`, or `Δ = 0`) contributes zero. Cauchy-Schwarz then gives a valid bound with `σ² = E_n[1{Z = z} Δ (Y - Q̄)²]` (mean over `n`). Your response row already uses this masked form (`Δ (Y - Q̄)²`, mean over `n`). An all-rows `σ²` is also valid, but it measures a different `cf_y`. | Q2 answer: use the masked form, consistent with the response row. Define `cf_y` in the report and docs as the share of the masked residual variance that `U` explains (partial R² on the support). Add a nonzero witness: a law whose residual variance differs between `Z = z` and `Z ≠ z` rows. The mutation is an all-rows `σ²`, which gives a different bound against the exact one. |
| M3 | 3, MSM row (Q3) | `M = E_n[Σ_a h(a, V) φ(a, V) φ(a, V)']` is estimated whenever `h` or `φ` reads `V`, even with `h` known, because `V` is sampled. The term is zero only for a marginal MSM (`φ`, `h` functions of `a` alone). The representer should be `M⁻¹ h(A, V) φ(A, V) / g(A | W)`, not `h(A) φ(A)`. | Q3 answer: keep the `M̂` influence term in general. Witness: it is exactly zero on a marginal MSM. Add a Gateaux check on a `V`-dependent design. Correct the representer formula. |
| M4 | 2.1 | For `or`, "(sqrt)" is ambiguous. The shipped OR branch converts `RR ≈ sqrt(OR)` for a common outcome, or `RR ≈ OR` for a rare one (`evalue.py` docstring). The CDE inversion then takes a second square root. A common-outcome CDE `or` therefore inverts `OR^{1/4}`. One square root in total would understate the E-value's requirement. | State the composition explicitly: first the shipped scale conversion, then `sqrt` for the per-arm product. Add the common/rare branch to the inversion test table. Add a mutation that applies one square root only. The same holds for the Gaussian `ate`: `exp(0.905 d)`, then `sqrt`. |

## Minors

| id | section | finding | fix |
| --- | --- | --- | --- |
| m1 | 2.1 | The printed conditions omit that no mediator-outcome confounder may be affected by `A`. This is a CDE identification condition, separate from `U` being baseline. | Add it to the printed conditions. |
| m2 | 2.6 (Q5) | An OR at a horizon has no reviewed conversion here. The risk at a horizon is often not rare, and the caller can build `kind="rr"`. | Q5 answer: refuse, and name `kind="rr"` as the alternative. Also print that `U` must not affect censoring given `(A, W)`. Otherwise the bound misses informative-censoring bias. |
| m3 | 3, repeats row | "Median over draws of `σ²`, `ν²` and the bound" is three different estimators: the median of a bound is not the bound of the medians. "The curve is the mean of the per-draw curves" then centres on a different point. | Pick one: the bound per draw, then the median of the bounds. Use the shipped repeated-cross-fitting median rule for its spread (the median of `SE² + (θ_r - θ_med)²`). Test that one repeat reproduces the shipped value exactly. |
| m4 | 3, DR-TMLE/C-TMLE (Q4) | The keyword is fine. The C-TMLE full-covariate `g` refit is the right representer source: the OVB long model is the full-covariate one, whatever C-TMLE selected. Refusing C-TMLE strategies would drop a computable bound. | Q4 answer: keep `assume_consistent_mechanism=True` and the refit. The report should say the representer comes from a refit `g`, not from the fit's selected `g`. Add a witness: on a fit where greedy selects every covariate, the refit `g` equals the selected one, so the bound equals the TMLE bound. |
| m5 | 4, MSM row | "The fixed projection of the tilted arm means" is only right for a marginal MSM. With `V`, the projection reads the tilted counterfactual regression `Q̄_γ(a, W)` row by row. | Say "of the tilted counterfactual regression"; use the saturated two-arm hand check plus one `V`-dependent check. |
| m6 | 4 | The `logit Q̄* + γ` tilt needs `Q̄` on `[0, 1]`. A continuous outcome uses the fit's scaler. | Say "on the fit's bounded scale (the scaler)". Add a Gaussian witness at `γ = 0`. |
| m7 | 2.3 | The witness table runs per C-TMLE strategy. The `derivative` strategy's retarget may reselect. | State that the witness fails, and the refusal stays, if `retarget(("rr",))` changes the selected path. Pin it with an assertion on the selection record. |

## Answers to section 7

| Q | answer |
| --- | --- |
| 1 | Default, refit-class. Use the untargeted plug-in (M1). |
| 2 | Masked `σ²` on the representer's support, matching the response row. Define `cf_y` on that support (M2). |
| 3 | Needed whenever `h` or `φ` reads `V`. Zero, with a witness, for a marginal MSM (M3). |
| 4 | Keep the keyword and the full-covariate `g` refit for C-TMLE (m4). |
| 5 | Refuse `or`, and name `kind="rr"` (m2). |
