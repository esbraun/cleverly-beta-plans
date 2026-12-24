**Verdict: amend, then implement.** The rule, its scale and its two df hold up. Two statements in the study sections are contradicted by data: the declared label share cannot be met, and the stated cause of the `site24` reds is wrong. The post-fit contrasts need more design.

# X313 plan review 2

Read: plan rev 2 at plans commit `17c6db30`, code at cleverly-tmle `fc29f27c`, `deciding_clusters_df` at `b19edeba`.

Counts: 2 blocker, 3 major, 5 minor, 0 nit.

The commands are inline. Each script was run from `/home/user/cleverly-tmle` with `PYTHONPATH=.` and read the pilot's fits through `pilot/read.py`. The scripts are deleted. Readings on pilot fits are development readings.

## Verified claims

| claim | verdict |
| --- | --- |
| Findings 2 to 4, 6, 7, 9 to 11, 13 and 14 of review 1 | resolved as the table says |
| Finding 1 | resolved in substance. The sentence that defines the scale is wrong as written (finding 6) |
| Finding 5 | partly resolved (finding 4) |
| Finding 8 | resolved for the bound and the readings. The joint probability is overstated (finding 5) |
| Finding 12 | not resolved: the derived share is far from the shipped one (finding 1) |
| Finding 15 | resolved, with one gap in the carry (finding 8) |
| Working covariance `C`; `V_a` from `E[R'R] = V_a (1 - 2A + B)`; `V_P` from `tr(M V_P diag t) = P'MP` | right, rederived |
| PAR slope -1, PAF slope `-1/E[Y]`, log ratio slopes | right (`builtin.py:667`, identity scale for a PAF) |
| `d_1` gives `K - 1` and `2K - 2`; `d_2` gives `2K - 1` | right (`correlation.txt`: 4, 6, 8 against 5, 7, 9; 14 for one arm of 15) |
| Taking the smaller df | supported: `d_1` is short on the `siteu` ATT (0.926) and in the fully shared cases, `d_2` in the two-of-three-arm cases |
| One cluster with half the arm gives `d_2` near 4 | right: 3.98 |
| Both traces cost O(J) | right. The fold parts of `M` have disjoint supports, so `tr(MCMC)` needs a fixed-rank product a fold |
| `V_P` in `d_2` | the pilot used the base variance of `P` without dividing by `tr(M diag t)`. That trace is 1.00 to 1.08 on `siteu`, `weights` and `fold15`. The median df moves by 0.03 at most, and coverage on 1,500 fits a cell not at all |
| Jump bound: t of 4.66 and 4.03, factors 2 and 1.87, ratio 1.20 | right: 1.195 to 1.196 with 50 or 500 small clusters |
| 5.1 forecast and control probabilities against `sizing.txt` | match. The misses over the green gates sum to 0.0029 |
| Every control fails its named gate | yes at the pilot's readings, also with the lost fits counted as misses |
| 11 of 51 cells clustered, 59,200 replicates, about 3 core-hours; 20 refits of the default-learner cells about 3 core-hours | right: 2.95 and 3.2 |
| Changed code citations | right. `support_dispositions.py` is in `tests/studies/evidence/` |
| Repeated splits: 3 splits give 0.0950 against 0.0890 | the defect is reproduced on another draw: 0.05436 against 0.05394 without clusters, 0.05342 against 0.05234 with |
| Other callers of `median_derived` | `structural.py:4542` and `longitudinal/estimator.py:2846`, `:3034`, `:3460`. Their estimates carry no record, so the step does nothing there. The rule fits only `base.py:1200` and `:1382` |

## Blocker

**1. The label-share gate of 5.2 cannot pass, and open question 1 rests on it.**
The plan derives the expected share from `ct_equal100` designs "at the true propensity" and requires the observed share within a factor of 1.5. I drew the 200,000 designs (`logit g = 0.8 V`, 100 equal clusters, `1 - 2A + B < 1/2`).

| | ATE | EY1 | EY0 | ATT |
| --- | --- | --- | --- | --- |
| share at the true propensity | 0.0004 | 0.0002 | 0.0002 | 0.0041 |
| F18 reading | 0.030 | 0.014 | 0.018 | 0.062 |
| cross-fitted logistic propensity, uncalibrated, 4,000 draws | 0.048 | 0.026 | 0.024 | 0.063 |

- The shipped share is 15 to 90 times the declared one. The label is mostly a property of the estimated propensity, not of the design. The pilot shows the same: the ATE share is 0.337 on `site24` and 0.005 on `site24k`.
- So "the share of labelled fits is a property of the design" is false. It is also the reason the plan gives Eric for replacing the 0.99 bar.

*Remedy.* Derive the share through the shipped propensity route: the study's learners, grouped folds, bounds and calibration, with the count of `arm_counts`, on separate seeds and with no outcome or coverage read. Set the band from that estimate's Monte Carlo error and the run's. A share read from the shipped route tests stability and the dropped-label mutation. It does not show that the label is right, so state that and lean on the coverage gates on each side of the floor. Rewrite question 1 before it goes to Eric: about 3% of ATE fits and 6% of ATT fits are labelled because the fitted propensity puts half an arm on one cluster.

**2. The diagnosis of the two expected `site24` reds is contradicted by the pilot. The cause is this rule's factor.**
The plan says that estimating the propensity "lowers the SD of the estimate and not its influence-curve SE", that "the cause is not this rule", and gives the reds to F28. From the saved fits:

| arm mean | SD | base SE | SE with the factor | base SE/SD | plan SE/SD | mean factor |
| --- | --- | --- | --- | --- | --- | --- |
| EY1, estimated (`site24`) | 0.0500 | 0.0463 | 0.0538 | 0.926 | 1.075 | 1.36 |
| EY1, true (`site24k`) | 0.0480 | 0.0462 | 0.0490 | 0.964 | 1.022 | 1.12 |
| EY0, estimated | 0.0502 | 0.0462 | 0.0536 | 0.919 | 1.068 | 1.36 |
| EY0, true | 0.0479 | 0.0464 | 0.0490 | 0.969 | 1.023 | 1.12 |

- With the estimated propensity the SD is higher, not lower, and the base SE does not move. Only the factor rises.
- `E_a` is derived for the arm's residual part, but the factor multiplies the whole variance. The plug-in part is about 38% of an arm mean's variance on `site24` and 2% of the ATE's. With the factor on the residual share alone, the same fits read 1.022 and 1.015, and both would pass.
- The control cell has a departure that the plan omits: the `site24k` ATT reads 1.122, and covers 0.923 for counts in [2, 3).

`guide/studies.md` "Sizing" allows an expected red only with an approved diagnosis and owner. This one would record a wrong cause.

*Remedy.* Correct the diagnosis and name this rule as the owner (the rewritten F45, not F28), in 5.1, section 7 and the red reading. Then choose and state one:
(a) Keep the factor on the whole variance, and document that it over-prices an arm mean's plug-in part.
(b) Apply it to the residual share. The arm means of `site` and `siteu` then read 0.966 to 0.976, inside the width band, and no red is expected. Coverage, df and the other studies' forecasts must be read again before the declaration.
I recommend reading (b) on the saved fits first: it follows the derivation and removes both reds. Report the `site24k` ATT beside the diagnosis.

## Major

**3. A post-fit contrast of inputs with different centring masses has no single `M`, `E` or `P`.**
`smooth_contrast` centres each input at its own mass and combines the per-cluster terms (`_input_terms`, `results.py`). `centring` is then `None`. This happens for two strata and for an ATT with an ATE. On a fit with strata, `ate[S=0] - ate[S=1]` stores a base variance of 0.011243, and the form with one centring gives 0.011053. Section 2 says that the derived estimate "takes `P` as its own curve less those totals, and computes its own `E`, `m` and df", and `ClusterForm` takes one centring mass.

*Remedy.* Store each arm's centring shares with its totals, or define the form on stacked totals: `V = |sum_k g_k H_k S_k|^2`, with each arm and each input's plug-in part under its own `H_k`. Define `E_a` at the arm's own centring. Add these two contrasts to the dense-trace test, with "one centring for all" as the mutation.

**4. The fix for repeated splits omits regimes, and it changes a support status.**
- `_unreported_ratio`, whose body becomes the helper, calls `arm_counts` only. A deterministic regime fit takes its records from `regime_counts` (`tmle.py`, `_leveraged`). On 3 splits the fitted `ate_regime` has a corrected SE of 0.05352, and `contrast` of the two regime means has 0.05244 with no record. One split gives 0.05426 for both. With the planned helper the regime contrast stays uncorrected, against scope item 5.
- `ratio()` after repeats is experimental today, because `_same_log_interval` (`base.py:172`) compares a corrected native ratio with an uncorrected one. On an unclustered 3-split fit `rr` is supported and `ratio()` experimental; on 1 split both are supported. Once the two agree, `ratio()` can become supported. Section 1 says that every status and label is unchanged.
- `median_derived` returns only the median, so the helper cannot see a draw's gradient or curve.

*Remedy.* Route the helper as `_leveraged` does: arms, regimes, and no correction for composed or continuous fits. Keep the order of the case-control map. Have each draw return its raw estimate and its record, take the median of the raw estimates, then apply the combined record once and before `_point_ratio`. Test a regime contrast, a composed fit and a case-control fit. Declare the status change, name the study row that licenses it, and test it in both directions.

**5. "Those pass together with probability above 0.99" treats the pilot's readings as the truth.**
I repeated the low-coverage calculation with the pilot's own binomial error added:

| gate | pilot reading (fits) | must read | pass probability |
| --- | --- | --- | --- |
| `site24` ATT, count under 2 | 0.9460 (1,400) | 0.9403 | 0.81 |
| `siteu` ATT, count under 2 | 0.9470 (1,320) | 0.9405 | 0.84 |
| `insample14` ATE | 0.9445 (4,000) | 0.9395 | 0.90 |
| `within14` EY1 | 0.9457 (4,000) | 0.9395 | 0.94 |

The product over all the low-coverage gates is about 0.53 (it treats the gates as independent). Two of these gates carry the claim that dropping the hold at 1 is safe. The next pilot of 8,000 fits puts only about 2,700 in each bin, and the plan has no rule for a projection under 0.90.

*Remedy.* Give the plug-in figure as such. Size the next pilot so that these bins have a predictive pass probability of at least 0.95 (more fits on `site24` and `siteu`), and size R from it. State what happens if the joint figure stays under 0.90: a diagnosed owner declared before the run, or the row returns to planning.

## Minor

**6. The scale sentence is wrong as written.** "One over the mean weight of the rows the estimate averages over ... the treated rows of an ATT" is 1 at unit weights, not `1/P(A = 1)`. The factor is `n` over the total weight of those rows. In a fold-evaluated fit it is `n_v / W_v`, one value a fold, so it is not one product. Where it varies by fold (a stratum, or equal cluster masses with unequal rows), `C` built from unscaled `q_a` and `l_a` does not match an `M` on the curve's scale. *Remedy.* State the factor as a total, put the fold's scale into `M` or `C` once, and add a fold-evaluated stratum to the scale and dense-trace tests.

**7. The continuity test can fail on a correct build.** The t point alone moves 2.3% for a df step of 0.01 at df 1, 2.1% at 1.05 and 1.5% at 1.2. *Remedy.* Limit the family to counts of 1.3 or more, or bound the change against the analytic slope.

**8. One carried cell will not reproduce.** `DRTMLE_scale` is among the 40. `provenance.json` lists it under `not_shipped`: it ran where `DRTMLE` read the calibrated propensity, and the shipped one does not. Its 20 refits will differ, so "this row does not change them by a bit" is true of this row and the equality still fails. A library version can also break 1e-9. *Remedy.* Rerun that cell (800 fits at 4.2 s, about one core-hour) or carry it as `not_shipped`. Run the carry proof in the units' recorded library versions. Record what `method-benchmarking.md` "Targeted regeneration record" lists.

**9. The code table sends "the other callers of `median_derived`" through the correction.** Section 1 leaves `LTMLE` and the structural models unchanged. *Remedy.* Name `base.py:1200` and `:1382` only, and test that the longitudinal and structural callers do not change.

**10. The denominator of the "both sides" gates is not defined for a lost fit.** A fit with no estimate has no count, so it belongs to no bin, while "every requested fit counts". *Remedy.* Say that lost fits enter the overall coverage gate only, and report the lost share beside the bins.

## Checks with no finding

- **Largest factor and smallest df over draws.** Conservative, and the same as the fitted report's rule. On 3 splits both the ATE and the contrast use the identity interval, so the equality test can pass once the record is applied.
- **`site24` arithmetic.** The declared probabilities (under 0.02 each, under 0.001 jointly) match `sizing.txt`. Only the diagnosis and owner fail the Sizing rule.
- **Partial rerun.** Allowed by "Targeted regeneration record", with finding 8.
- **Section 6.** Complete, except that contrasts and ratios after repeats have no row; add one with finding 4.
- **Section 7.** Complete, except that F28 must not receive the two width reds (finding 2).

## Remediation (plan rev 3)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted. The share comes from the shipped propensity route, and the plan says it tests stability only. A new gate, "label warranted", asks that the uncorrected interval of labelled fits falls short. Question 1 is rewritten | 5.1, 5.2, 9 |
| 2 | adopted, remedy (b). The factor multiplies the residual part only, and every reading was redone. The arm means of `site24` read 1.02 to 1.03 and are gated green. The rule of revision 2 becomes a control. With 12,000 fits the ATT of `site24` below the floor reads 0.938, so that gate is declared as an expected red, with a new diagnosis (one cluster holds the reference arm) and owner F44 part d | 1, 2, 5.1, 7 |
| 3 | adopted. The form is defined on pieces, each with its own centring | 2, 3, 4 |
| 4 | adopted. Same route as `_leveraged`; each draw returns its raw estimate and record; the status change of `ratio()` is declared | 1, 2, 3, 4, 6 |
| 5 | adopted. Both figures are given. More pilot fits, larger cells, a sizing pilot of 20,000 fits a cell, and a rule for a shortfall | 5.1 |
| 6 | adopted | 2, 4 |
| 7 | adopted | 4 |
| 8 | adopted. `DRTMLE_scale` reruns; the carry runs in the recorded versions | 5.2 |
| 9 | adopted | 3, 4 |
| 10 | adopted | 5.1 |
