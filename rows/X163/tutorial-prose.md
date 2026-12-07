# Prose audit: weekly-outcomes.ipynb and sequential-offers.ipynb (commit 7fec4e78)

Scope: every Markdown claim checked against the stored outputs. Library-behaviour claims were
checked by re-running the notebook code with extra probes (`.venv/bin/python`). Simulation
claims in the Details blocks were checked against the committed logs in
`reviews/notebook-review/probes/{weekly-outcomes,sequential-offers}/`.

## Verdict

No wrong number and no wrong statistical statement was found in either notebook. Every number
quoted from an output matches the output at the stated rounding. Every simulation figure quoted
in a Details block matches its committed log, and every library-behaviour claim tested holds. The
findings below are nits: wording that is imprecise, over-stated, or inconsistent with another
cell.

Numeric claims checked: weekly-outcomes about 130; sequential-offers about 135. Library and
statistical claims checked: weekly-outcomes 12, sequential-offers 14.

## Findings

| # | notebook | cell | quoted sentence | what contradicts it | severity |
|---|---|---|---|---|---|
| 1 | weekly-outcomes | 9 | "for a code every week it has the wrong sign by week 3" | Cell 8: the crude `always` contrast is already negative in week 2 (-0.041 against a true 0.122) and -0.084 in week 3. "By week 3" suggests the sign first flips in week 3. Suggest "from week 2 on". | nit |
| 2 | weekly-outcomes | 31 vs 43 | cell 31: "70% subsamples spread about as predicted" | Cell 43 (and cell 42's output, rho = 0.7964) says "The 70% refits spread a little less than predicted (`rho` 0.80, ideal 1)". The two cells say different things. | nit |
| 3 | weekly-outcomes | 35 | "`never`'s week-3 share is 0.036 too high, and in this sample that one error makes up nearly all of win-back's week-3 miss (-0.045)" | Cell 34: never +0.036, win_back -0.009, so `never` accounts for 0.036/0.045 = 80% of the error, and win-back's own share contributes the other 20%. "Most of" would be accurate. The claim about `always` (-0.034, own error +0.001) holds. | nit |
| 4 | weekly-outcomes | 46 | "Dropping tenure moves the effects up by at most 0.83, and even the largest move leaves every estimate positive." | This is vacuous: an upward move cannot make a positive estimate negative. The informative case is the downward engagement move, which also leaves every estimate positive (the smallest is win-back week 3: 0.0458 - 0.69 x 0.0174 = 0.034). | nit |
| 5 | sequential-offers | 36 | "no weight was cut by the fit's limit on weights" | This is true for the three plans in the figure (cell 35: share_truncated 0). But the free-shipping plan did have one weight cut at 100 (cell 18 note [4], 0.2% of followers; cell 24 share at the cap 0.002), and cell 25 says so. Read alone, the sentence sounds fit-wide. Suggest "no weight of these three plans". | nit |
| 6 | sequential-offers | 19 (Details) | "The consent model, a logistic regression on the record, matches how the simulation draws consent loss. With a wrong outcome model and a correctly specified parametric consent model, the usual interval from the fit is conservative" | The cited result needs a maximum-likelihood parametric model; weekly-outcomes cell 18 states the same condition as "fitted by maximum likelihood". This page's consent model is scikit-learn's L2-penalized `LogisticRegression` (default C=1), not a maximum-likelihood fit, and cell 33 says so ("scikit-learn's penalized logistic regression"). At n = 20,000 the penalty is negligible, and the page's 100-draw simulation shows SE ratios of about 1, so the practical conclusion stands. The theory sentence, though, is applied to a model that does not strictly meet its condition. | nit |
| 7 | sequential-offers | 25 | "a never-engaged customer with low tenure and so a small chance of staying tracked" | Not verified, because it needs per-unit weights that no public output shows. It agrees with the Details arithmetic: three p_shipping = 0.25 nodes require a never-engaged customer, and 0.01 / 0.015625 = 0.64. Treat it as unverified, not wrong. | unverified |
| 8 | weekly-outcomes | 18 | "intervals (dark) and simultaneous bands (light) widen toward week 3 ...; at week 3 the interval is a bar and the band a pair of brackets" | The widening is confirmed from the CIs (always: 0.034, 0.058, 0.091 wide; win_back: 0.025, 0.044, 0.068). The figure's marker styles were not inspected. | unverified (figure) |

## Library and statistical claims confirmed by re-execution

weekly-outcomes
- Cell 35, "Each effect on the main path is exactly the gap between a policy's curve and `never`'s": exact to full float precision on all six rows (difference 0.0).
- Cell 18, simultaneous bands: win-back week-3 band [0.0004, 0.0910] holds the truth 0.0907, and the bands are marked experimental (note [2]). Note [1] wording on log-odds intervals matches.
- Cell 27 Details: `RiskRatioTilt(1.5)` fitted with LTMLE gives rows labelled `experimental` (re-run).
- Cell 43: the generated-outcome tests are refused for a binomial outcome (X82). The pre-treatment negative control is refused because "a pre-treatment control is one value per unit, and a repeated outcome reads one value per node".
- Cell 46 Details: `simulated_confounding` is refused for a repeated outcome (F13), and for the IPSI fit for a different reason (no contract for how the latent enters the tilt, F13). `omitted_variable_bounds`, `robustness_value`, `evalue` and `missingness_tilt` are all refused (F16): "all four" holds.
- Cells 32 and 47, evidence sizes: LTMLE study at 3,000 rows (known mechanisms, R `ltmle`) plus 8,000-row fitted-mechanism cells. SDR five-fold cells at 8,000 and in-sample cell-mean cells at 32,000, because the in-sample SE ran low at 8,000 (sdr page line 318). IPSI at 8,000 with correct mechanisms. All match.
- Simulation logs: LTMLE 373-389/400 and bias within 0.0006; SDR 374-388; IPSI 384-389; separate fits below the truth 400/400 by 0.071 and 0.098; contrast 378 vs 367; means 376-388, `never` week 3 381, bias within 0.0005. All match `sweep.log` and `means_sweep.log`.

sequential-offers
- Cell 44, "matches LTMLE with the useless outcome model on every row ... no coincidence ... exactly this weighted average ... differ only in the last digits because ... GLM": confirmed. IPW with the same scikit-learn consent model equals blind LTMLE to about 1e-16 on all four rows, and blind LTMLE with a GLM consent model equals the GLM IPW to about 1e-16. The only difference is the consent learner.
- Cell 41, "G-computation with the useless model equals the simple comparison on every row": equal to about 1e-15 on all four rows.
- Cells 39 and 42, point estimate only for g-computation and IPW with non-GLM learners: confirmed. `.ci` raises a CapabilityError that names both estimators.
- Cell 16, "logged probabilities are all at least 0.25": confirmed (minimums: p_none 0.30, p_discount 0.25, p_shipping 0.25). Cell 25 Details and cell 38: 0.25^3 = 0.015625 matches the refused-floor output 0.01562.
- Cell 7, `full_price` is missing for exactly the 2,686 who withdrew: confirmed (missing if and only if the customer withdrew).
- Cell 28 Details: the pre-treatment negative control on `tenure` is refused because it equals an adjustment column ("false alarm by construction"). `future_treatment` is refused for a non-binary node. `dummy_outcome` and `plasmode` are refused for a binomial outcome. The plasmode code also refuses declared known mechanisms and non-binary nodes (`_longitudinal_plasmode_target`). All match.
- Cell 31 Details: `baseline=[]` is refused (X63). `simulated_confounding` is refused first for censoring on an end-of-study fit (F13), and the E-value is refused (F16). All match.
- Simulation logs: coverage 95/95/92/94 and SE ratios 0.98/0.97/1.05/1.03; biases 0.0059/0.0065/0.0056; bias_check win-back -0.0016 (MC SE 0.0010), all |z| < 2 (discount z = -1.97, just inside); crude win-back below the truth 96/100 by 0.0314; shipping crude -0.0061 (0.0029); paired SE below unpaired 100/100; excluded zero 8 and 26; blind LTMLE -0.0060 with 93/100; IPW 95/95/94/95; LTMLE SE smaller 97/98/99/100. All match `summary.log` and `bias_check_summary.log`.

## Side observation (library, outside prose scope)

On the sequential-offers fit, `refute(..., tests=("negative_control_outcome",),
negative_control_outcome=<per-customer tenure array>)` with no `negative_control_kind` is not
refused. It returns `refuted_mean` -3.4e-15, `refuted_sd` NaN and `z` = -8.03 (p about 1e-15). The
pre-treatment form refuses this same control as "a false alarm by construction", but the default
form reports a huge z computed from floating-point noise. Worth a separate look.
