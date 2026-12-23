**Verdict: amend, then implement.** The rule for fitted estimates holds up and its pilot numbers reproduce. Two things must change first: the factor has no bound on a contrast whose inputs share rows, and the gate "label warranted" cannot show that the label is warranted.

# X313 plan review 3

Read: plan rev 3 at plans commit `f0e4d0ab` (diff from `17c6db30`), code at cleverly-tmle `fc29f27c`, `deciding_clusters_df` at `b19edeba`.

Counts: 0 blocker, 2 major, 7 minor, 0 nit.

Scripts ran from `/home/user/cleverly-tmle` with `PYTHONPATH=.` and are deleted. Readings on pilot fits are development readings.

## The 10 findings of review 2

| finding | state |
| --- | --- |
| 1, label share | resolved for the share. The new gate beside it is unsound (finding 2) |
| 2, `site24` arm means | resolved. The factor on the residual part gives 1.025 on both arm means |
| 3, several centring masses | the form is defined, but its factor fails on inputs that share rows (finding 1). Two smaller gaps (findings 5 and 6) |
| 4, repeated splits | resolved for the route, the order and the record. The status claim leaves out two rows (finding 7) |
| 5, joint probability | resolved |
| 6, scale | resolved for `T_a` and `E_a`. The same sentence is wrong for `C` (finding 4) |
| 7, 8, 9, 10 | resolved as the table says |

## Verified claims

| claim | verdict |
| --- | --- |
| `pilot/read.py` implements section 2 for `R+min` | yes, on one centring and equal folds. I rebuilt the base form, `E_a`, `B_a`, `V`, `d_1` and `d_2` with dense matrices from the saved pieces. The base variance agrees to 3e-15 |
| Headline readings | reproduced to the printed digit from that rebuild. Coverage: `site24` ATE 0.9748, ATT 0.959, EY1 0.966, EY0 0.969; `siteu` ATT 0.946; `site` ATE 0.9635; `fold15` ATE 0.9496; `weights` EY1 0.9615. SE over SD matches in every cell that I read |
| Table of section 1 | smallest, median and largest reproduce from the three tables: 0.94, 1.01, 1.09 and 0.919, 0.952, 0.975 |
| `V = V_0 + sum (m_a - 1) B_a` on a fitted estimate | right. `B_a` has base expectation `E_a` times the arm's variance, so the arm's expected part is the target where the cap does not bind |
| `E_a` for several masses: normalisation | right. With one input it reduces to `(J - 1)/J tr(H C H')`. An arm with summed slope near 0 gets a large `E_a`, so `m_a` is 1, which agrees with leaving it in the plug-in part |
| Fold scale `n / (V W_v)` in `T_a` | right. The stored curve carries the fold weights (`cluster.py:681`), so `M` needs no scale |
| Interval scale of the pilot | right. A clustered fit reports the identity interval for differences and means, so the pilot's symmetric interval is the shipped one |
| Largest multiplier and smallest df over draws | conservative, and the same rule as the fitted report's |
| Forecast, controls and predictive figures against `sizing.txt` | match. The predictive misses without the expected red sum to 0.2535. The five largest are the ones named |
| "Above 0.99 with the pilot as truth" | right. Only the expected red falls below 0.9999 |
| `site24` ATT below the floor | right: 0.938 on 4,212 fits; 0.915 on 2,304 under 1.3, with SE over SD 0.862 and no bias; 0.966 on [1.3, 2) |
| Costs of 5.1; 11 clustered cells of 51; `DRTMLE_scale` under `not_shipped` | right |
| `ratio()` after 3 splits: experimental today, supported for `rr` | right, on `T05.binary` |
| Seven private fields | right |

## Major

**1. The factor has no bound on a contrast whose inputs share rows.**
Section 2 covers "an ATT with an ATE", and section 4 makes `att - ate` an exact case. The two inputs read the same treated rows under two identities (`flat:1` and `arm:1`), and the same control rows under two more (`_estimand_blocks`, `_arm_leverage.py`). Their residual parts largely cancel in `V_0`. The plan adds `(m_a - 1) B_a` for each piece as if the pieces were independent, so nothing cancels in the added term. Built from the saved pieces with each input's own centring:

| law | fits | base SE/SD | plan SE/SD | `V / V_0`: median, 95%, largest | coverage |
| --- | --- | --- | --- | --- | --- |
| `site` | 2,000 | 0.73 | 1.35 | 3.0, 7.3, 18.5 | 0.976 |
| `siteu` | 4,000 | 0.76 | 1.41 | 3.1, 8.8, 59.8 | 0.990 |
| `site24` | 7,959 | 0.81 | 1.66 | 4.2, 15.2, 163 | 0.998 |
| `within14` | 4,000 | 1.00 | 1.37 | 1.5, 4.0, 40.4 | 0.983 |

- Today's multiplier is a weighted mean of arm factors, so it cannot pass the arms' largest one. On 150 fresh `site24` fits today's `att - ate` reads 1.09. The plan would make this contrast much wider in the row that removes over-width.
- The working covariance has the same gap. It gives a level 7 to 56 times the base variance here, so neither df describes the contrast.
- `ate[S=0] - ate` has the same structure. For regimes the library already treats this as underived: `regime_counts` gives no correction when two regimes share rows, because there is "no cross-term for its covarying residual parts".
- The tests of section 4 would pass, since they check `V_0` and the dense trace, and no study reads this contrast.

*Remedy.* Bound the reported variance: `V = min(V_0 + sum (m_a - 1) B_a, max_a m_a V_0)`. On the same fits the contrast then reads SE over SD 0.94, 1.01, 1.08 and 1.04 and covers 0.954 to 0.994. On the fitted estimates that I tried (ATE, ATT and EY1 of `site` and `site24`) it moves coverage by at most 0.0002 and SE over SD by at most 0.001. State that the bound is a guard and not a derivation, that the df of such a contrast ignores the shared rows, and that no study covers it. The alternative is to carry the cross-shares of pieces that share rows into `E` and `C`, with a dense test. Leaving out the factor is not enough: the base covers 0.847 on `site`. Either way, test `att - ate` and `ate[S=0] - ate` with a bound on `V / V_0`; the unbounded sum must fail it.

**2. The gate "label warranted" passes for fits that carry no count-floor label, so it does not show that the label is warranted.**
It asks that the interval with no factor and today's reference df has an upper end of at most 0.935 below a count of 2. I read the same rule on fits with a count in [2, 3), which the count floor leaves unlabelled, at the study's size:

| no-factor coverage | ATE | ATT | EY1 | EY0 |
| --- | --- | --- | --- | --- |
| `site`, under 2 / [2, 3) | 0.866 / 0.906 | 0.871 / 0.857 | 0.865 / 0.876 | 0.877 / 0.892 |
| `siteu` | 0.870 / 0.896 | 0.842 / 0.892 | 0.847 / 0.888 | 0.847 / 0.881 |
| `site24` | 0.885 / 0.945 | 0.890 / 0.936 | 0.879 / 0.924 | 0.882 / 0.931 |

- The gate also passes in 9 of the 12 unlabelled bins. On the `site` ATT the unlabelled bin is the worse one. A label at 3, or on every fit, would pass it too.
- It reads an interval that the package does not ship. The shipped one is gated green below the floor ("both sides of the floor") and covers 0.938 to 0.993 there. So the gate shows that a correction is needed, not that the label is.
- No mutation can fail it, and its pass probability is 1.0000 everywhere.
- Point 2 of 5.2 uses it as one of two replacements for the 0.99 bar. Open question 1 tells Eric that "without a correction their intervals cover 0.80 to 0.93", and omits both facts above.

*Remedy.* Drop it as a gate and report the no-factor coverage in both bins. State what the label is: a true description (one cluster holds over half of an arm), which the exact label gate checks fit by fit. The one place where the shipped interval is short is an ATT under a count of 1.3: 0.915 on `site24` and 0.926 on `siteu`. Rewrite question 1 so that Eric sees three facts: the share is stable and comes from the fitted propensity; the label describes the design; the corrected interval covers on both sides of the floor except for that ATT. Then ask if a descriptive label on 3% to 6% of fits is acceptable in place of the 0.99 bar. I would answer yes on those terms.

## Minor

**3. `d_1` is the df of the base variance, not of the reported one.**
Sections 1 and 2 call it the match "for the variance that is reported". That was true while one factor multiplied the whole variance. Now the arms carry different factors, and the formula `tr(MC)^2 / tr(MCMC)` ignores them. With `C_a` for arm a's term of `C` (`V_a` included) and `C_P` for the plug-in term with `m_P = 1`, the df of the reported form is

    (sum_a m_a tr(M C_a))^2 / (sum_a m_a^2 tr(M C_a M C_a) + sum_{a != b} tr(M C_a M C_b)).

It is lower: at the median 8.9 against 11.6 on the `site` ATT, and 0.55 of the plan's in the lowest 5% of fits. The cost is almost nothing, because `d_1` binds in about 1% of the `site*` fits. Coverage moves by at most 0.0005 overall and 0.0009 in a bin. On normal totals with arms of 10 and 60 equal clusters, where `d_1` does bind, coverage moves from 0.947 to 0.948. *Remedy.* Use the reported form. It is the stated theory and costs the same. Point the dense-trace test at it, with "base form" as a mutation. If the base form is kept, correct the sentences.

**4. `C` on a fold-evaluated fit is wrong as written when folds differ in mass.**
Scaling "that fold's rows of `q_a` and `l_a`" by `c_v` scales the diagonal once. The covariance of `c_v R_g` needs `D (diag(q) - q l' - l q' + l l') D` with `D = diag(c_v)`, so the diagonal takes the square. `V_a` has the same slip: its divisor must be `sum_g c_g^2 (q_g (1 - 2 l_g) + l_g^2)`. On 2,000 random designs of 15 clusters of 10 to 50 in five folds, the df is 6% too high at the median and 29% at the 99th percentile, and `d_1` binds on 99% of `fold15` fits. The pilot and `fold15` have equal folds, so neither sees it, and a dense test that copies the plan's `C` would not either. *Remedy.* Write `C` with `D`, and take the test's `C` from simulated or row-level residual totals with unequal folds.

**5. A contrast with an input that carries no record is not specified.**
`ey1 - ey_obs` is a hand-built attributable risk. `ey_obs` has no correction, so `_contrast_arms` returns no arms. On a `within14` fit the contrast took a factor of 1.179 with 0 arms. With no arms there is nothing to recompute, `level` is `nan`, and `factor()` returns "today's form". So today's factor, and its hold at a df of 1, would stay on this clustered path. *Remedy.* On a clustered fit treat such an input as having no arm: its curve belongs to the plug-in part, as section 2's "what is left" implies. Say what a clustered record does when a piece cannot be read. Test that `ey1 - ey_obs` and the PAR agree with their dense builds.

**6. The base form for several inputs uses one `k`, and today's does not.**
The plan writes `V_0 = k |sum g_i H_i S_i|^2` with `k = (J - 1)/J / n^2`, "as today". `cluster_terms` scales each input by its own `(J_i - 1)/J_i`, over the clusters that it reads. With a stratum fixed by cluster (8 and 16 of 24), `ate[S=0] - ate[S=1]` stores 0.0023770. The per-input form gives the same number, and the common `k` gives 0.0025251, 6% more. *Remedy.* Put `sqrt((J_i - 1)/J_i)` into `H_i`, in `E_a` and `B_a` too. The planned test sees this only if its strata split by cluster, so say so.

**7. The status claim for `ratio()` leaves out two rows.**
Section 1 says that the evidence is cell `T05.binary` and that a fit outside it "stays experimental". `POINT_RATIOS` has two more cells with several splits: `AI.known_arms.targeted.repeated` and `AI.known_arms.one_step.repeated` (5 splits, study `adaptive-iptw-repeats`). I fitted the targeted form at 5 splits: `rr` is supported with a factor of 1.003, and `ratio()` is experimental with no correction. Once the correction is applied, it can become supported too. Its rows hold scored `rr` and `or` cells (`test_point_ratio_evidence.py`), so the change is justified but undeclared. *Remedy.* Name the three rows, and test both forms in both directions. Correct the `AdaptiveIPTW` docstring, which says that `contrast()` and `ratio()` are refused after repeats.

**8. The label gate does not say where it reads the label.**
"The shipped label equals ... in every fit" fails if the status is read. On `site24`, `within14` and `insample14` the arm means and the ATT take `few_cluster_estimand_plugin`, which outranks the sparse-arm status. *Remedy.* Read the sparse-arm text in the support reason, or the stored `concentrated` and row count, and report the outranked fits, as `outranked_below_floor` does in `sparse-arm-support`.

**9. The diagnosis of the expected red says too much, and its bin is not reported.**
"No rule that reads only the fitted residuals can price a reference arm of one cluster" is contradicted by the plan's own `cap.txt`: a cap of 5 covers 0.958 below the floor on that ATT. The real reason to reject it is the width gate (SE over SD 1.13). Also, the diagnosis rests on counts under 1.3, but the study does not report that bin. *Remedy.* Correct the sentence. Report counts in [1, 1.3) and [1.3, 2) for every `site*` estimand. Accept a red under this diagnosis only if the shortfall sits in the first bin and [1.3, 2) reaches 0.935. The docs should state the ATT's shortfall there, `siteu` included.

## Checks with no finding

- **Expected red against "Sizing".** The gate stays, the diagnosis and an owner are named, the design review approves them, and the figure is given with and without the red. F44 part d is a fitting owner for a clustered ATT.
- **Sizing-pilot rule.** Not gamed: laws, gates and rule are fixed, own seeds, only sizes change. My estimate for the closest gate, the `site24` ATE width, is a miss of about 0.02 at 20,000 pilot fits, so a sum of 0.10 is within reach. "Diagnosis and owner, or back to planning" is what "Sizing" asks for.
- **Other gates and controls.** None is circular. Each control reads the gate that it must fail, and `sizing.txt` agrees. Lost fits are handled consistently.
- **Few equal clusters in one arm.** With 3 or 4 treated clusters of 23 or 24, the cluster reference already counts the smaller arm and the fit is labelled. On 1,200 in-sample fits of each, the ATE and EY1 cover 0.988 or more under the plan.
- **Section 5.2.** The share test, the carry of 39 cells and the rerun of `DRTMLE_scale` are sound. The plan says that the share test cannot show that the label is right.
- **Sections 6 and 7.** Complete, except that the operations table needs the contrasts of findings 1 and 5, and the docs need the ATT sentence of finding 9.
- **Open questions 2 and 3.** I agree with both recommendations.
- **Buildable in a fresh context.** Yes, once findings 1, 3, 4 and 5 are written in. Each now leaves a choice or a wrong formula to the implementer.

## Remediation (plan rev 4)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted, the bound. `pilot/contrast.py` rereads all four laws with it. It is stated as a guard, without a study | 2, 4, 6, 7 |
| 2 | adopted. The gate is gone and the coverage with no factor is reported. The label is called descriptive, and an exact flag gate and the share gate replace the 0.99 bar. Question 1 is rewritten | 5.1, 5.2, 9 |
| 3 | adopted. `d_1` is the df of the reported form, in the plan and in `read.py`. Every table was regenerated | 2, 4, pilot |
| 4 | adopted. `C` is written with the fold scale on both sides, `V_a` too | 2, 4 |
| 5 | adopted. An input with no record is plug-in. A piece that cannot be read gives no factor, the smallest df and an experimental label | 2, 3, 4, 6 |
| 6 | adopted. `(J_i - 1)/J_i` sits in `H_i` | 2, 4 |
| 7 | adopted. Three rows are named | 1, 4, 7 |
| 8 | adopted. The gate reads the stored flags | 5.1 |
| 9 | adopted | 5.1, 7 |
