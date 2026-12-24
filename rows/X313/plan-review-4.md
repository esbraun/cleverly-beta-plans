**Verdict: ready to implement.** No blocker and no major. The new formulas are right where the study reads them. Eight minor findings correct formulas or sentences outside those cells. Write them into the plan before the code that they touch, and finding 8 before Eric reads question 1.

# X313 plan review 4

Read: plan rev 4 at plans commit `298d7e8c` (diff from `f0e4d0ab`), review 3 with its remediation table, code at cleverly-tmle `fc29f27c`.

Counts: 0 blocker, 0 major, 8 minor, 1 nit.

Scripts ran from `/home/user/cleverly-tmle` with `PYTHONPATH=.` and are deleted. Readings on pilot fits are development readings.

## The 9 findings of review 3

| finding | state |
| --- | --- |
| 1, no bound on inputs that share rows | resolved. The sentence on fitted estimates and one test do not fit the bound (finding 1) |
| 2, gate "label warranted" | resolved. The gate, its uses in 5.2 and the old question are gone |
| 3, df of the reported form | resolved, in the plan and in `read.py` |
| 4, fold scale in `C` | resolved for the arms. The plug-in block has the same slip (finding 3) |
| 5, input with no record | resolved. One kind of input is left open (finding 6) |
| 6, one `k` for several inputs | resolved |
| 7, status of `ratio()` | resolved. The three rows exist as named, and the docstring is in the docs list |
| 8, where the label gate reads | half resolved. It now reads flags, which a dropped label does not change (finding 7) |
| 9, diagnosis of the expected red | resolved. The claim is right, the bins are reported and the acceptance rule is stated |

## Verified claims

| claim | verdict |
| --- | --- |
| `d_1` of the reported form | right. The reported variance is the quadratic form with `m_a` on arm a's own block and 1 on every cross block, so its two moments give the plan's formula. On 14 unequal clusters with two arms, 600,000 normal draws give a df of 6.74, the formula 6.76 and the base form 7.69 |
| Exact values `K - 1` and `2K - 2` | still right with the factors in: the two arms have equal `m` and disjoint blocks |
| `C_a`, `V_a` and the `E_a` of a fold-evaluated fit | mutually consistent: `T_a` carries `c` once, so each has it squared |
| `H_i` with its own `(J_i - 1)/J_i` | right. On two strata that split 24 clusters 8 and 16 it gives the variance of `cluster_terms` to 1e-15, and the common factor is 7.8% off |
| One input reduces to today's base variance and to the plan's `V` | right, to 2e-15 on the laws that I tried. The df does not reduce (finding 2) |
| `read.py` against section 2 | right on one centring and equal folds. The regenerated rows of `fold15` and of the `siteu` ATT and EY1 match the committed table |
| `att_floor.txt`, `contrast.txt` | reproduced byte for byte |
| Table of section 1 | 220 cell-estimates, all six smallest, median and largest pairs and "19 below 0.935" reproduce. The widths reproduce on `site` to 0.01 |
| Predictive misses | sum to 0.2415. The six largest are the ones named |
| "Every other gate above 0.9999"; 0.43 for the expected red; every pass probability of the control table | match `sizing.txt` |
| 0.932 and 0.915 for the exact df on the `siteu` ATT | match `sizing.txt` |

## Minor

**1. The bound acts often on fitted estimates, and one test contradicts it.**
Section 2 says that on a fitted estimate the bound "moves almost nothing", and `results.md` that no fitted estimate moved by more than 0.001 in coverage or 0.003 in SE over SD. That holds on the fresh laws. The bound binds wherever the arm's residual part varies more than the whole curve (`B_a > V_0` for one arm). A PAR is also such a case by structure, because the outcome mean's curve holds the same residuals. Same df on both sides:

| cell | estimate | fits where it binds | smallest `V` over the sum | SE over SD, sum then bounded | coverage |
| --- | --- | --- | --- | --- | --- |
| `unequal_arms`, 6 clusters | ATT | 0.33 | 0.21 | 1.067, 1.057 | 0.967, 0.959 |
| the same | PAR | 0.34 | 0.12 | 0.993, 0.981 | 0.963, 0.957 |
| `unequal_share`, 10 clusters, stacked | EY1 | 0.74 | 0.60 | 1.009, 0.995 | 0.940, 0.938 |
| the same | PAR | 0.65 | 0.45 | 1.037, 1.018 | 0.962, 0.960 |
| `within14` | ATE | 0.39 | 0.61 | 0.994, 0.992 | 0.950, 0.949 |

- Nothing here is a reason to change the rule. The averages barely move, and one rule keeps `ey1 - ey0` equal to the ATE.
- Section 4 asks that an arm mean "equals `V_0 + sum_a (m_a - 1) B_a` from a dense build". The rule gives the bound instead in 28% of the `within14` EY1 fits. There `V = m_a V_0`, which is also what the mutation "factor on the whole variance" gives, so that mutation would survive.

*Remedy.* Say that the bound binds in 1% to 75% of the fits at few clusters and moves coverage by at most 0.008 and SE over SD by at most 0.02. Correct `results.md`. Make the test compare with the bounded form, on one design where the bound does not bind and one where it does, and run the mutation on the first.

**2. The pieces form does not give the fitted df when there is one input.**
The plan says that "a fitted estimate is the case of one input". Two terms do not reduce.

- *Plug-in block.* One centring uses `C_P = V_P diag(t)`, a covariance of the totals before centring. Several centrings use a diagonal covariance of `Z_P`, after centring. For one input `d_1` differs: the median ratio is 1.03 on the `within14` EY1, 1.04 on `insample14` and the largest 1.13. The final df moves by over 1% in at most 1.8% of the fits, and coverage did not move. But the test "equals a dense trace to 1e-10" can pass for only one of them.
- *Slopes in `d_2`.* On pieces `T_a` is at gradient 1, so `V_a` has no slope, and "`d_2` reads the summed shares as before" then drops it. Differences do not see this. On a log risk ratio with arm means 0.05 and 0.3 and 6 and 60 equal clusters, `d_2` is 5.1 with the slopes and 11.3 without them.

*Remedy.* Write `d_2 = deciding_clusters_df(sum_a (sum_i g_ia)^2 V_a D_c^2 q_a + V_P t)`. Write `W_P = V_P H_P diag(t) H_P'`, with `H_P` the `H` at the centring share `p = sum_i |g_i| s_i / sum_i |g_i|`, `t` in proportion to `p^2`, and `V_P` set by `tr(W_P) = |Z_P|^2`. With one input this is the fitted form by identity. Test the log ratio too.

**3. The plug-in block needs the fold scale too.**
`P` is what is left of the stored curve, and that curve carries the fold weights. So on folds of unequal mass its covariance is `V_P D_c diag(t) D_c`. The plan writes `V_P diag(t)`. On 2,000 designs of 15 clusters of 10 to 50 in five folds, with only a plug-in part, the plan's `d_1` over the right one is 0.95 at the median, 1.10 at the 99th percentile, and from 0.57 to 1.19 overall. The test of section 4 takes `C` from residual totals only, so it would not see this. `fold15` has equal folds and is not affected. *Remedy.* Put `D_c` on both sides of `diag(t)` and `D_c^2 t` in `d_2`. Simulate plug-in totals in the dense test as well.

**4. The coverage quoted for `att - ate` was not read at the plan's df.**
`contrast.py` uses the smaller of the two inputs' df. The plan gives such a contrast its own `d_1` and `d_2`. On the first 4,000 fits of each law, with section 2's formulas:

| law | median df, pilot and plan | coverage, pilot | coverage, plan |
| --- | --- | --- | --- |
| `site` | 4.7, 7.6 | 0.961 | 0.952 |
| `siteu` | 4.1, 6.2 | 0.979 | 0.973 |
| `site24` | 4.9, 6.5 | 0.994 | 0.993 |
| `within14` | 9.5, 9.9 | 0.962 | 0.961 |

The rule holds, so only the text is wrong. *Remedy.* Read the contrast at its own df in `contrast.py`, and quote 0.952 to 0.993.

**5. The stored arrays cannot be lined up across inputs.**
Section 3 stores the arrays "over the clusters the estimate reads". For two strata that split the clusters, the inputs then hold vectors of 8 and 16 entries with no cluster identity, while section 2 needs `H_i` "on those clusters, 0 elsewhere". `ClusterTerms` places its vectors over all J clusters for this reason. *Remedy.* Store the arrays over all J clusters of the fit, with zeros, and carry the read mask. The mask cannot be derived from the centring: a control cluster of an ATT has share 0 and is read.

**6. Two regimes that share rows are not specified.**
Section 4 asks that "the contrast of two regime means equals the fitted `ate_regime` in the same cases". When some rows follow both regimes, the fitted contrast takes no correction (`regime_counts`), and the one built after the fit takes one. On a `within14` data set the fitted SE is 0.0447 with no factor, and the contrast's is 0.0487 with a factor of 1.19. The plan keeps both routes, so the test fails there. It also does not say if such a fitted `ate_regime`, as an input, is one "with no record" or one that "should have a record". *Remedy.* Limit the test to regimes that share no row. Say that the fitted contrast stays uncorrected and that the built one takes the bound. Define the two input cases: no stored record means no arm, and a stored record without cluster arrays means that the pieces cannot be read.

**7. The label gate does not read the label.**
`concentrated` is computed from the leverage of the record. The label is put on in a later step (`with_arm_leverage`). A change that drops the label leaves the flag right, so the gate of 5.1 passes, and its control "the count-floor flag dropped" tests something that is not the label. Question 1 says that the label is "gated fit by fit". The share gate and the unit test of section 4 do read the label, so a drop would still be found. *Remedy.* Gate the label as well: the sparse-arm status, or, where another status outranks it, the count-floor note in the support reason. I found the note there in all three labelled `site24` ATT fits that I tried, all with status `few_cluster_estimand_plugin`. Let the control drop the note.

**8. Question 1 gives the label share of one law as that of "a law with treatment assigned by cluster".**
3% to 6% is `ct_equal100`, 100 equal clusters with a weak assignment, for the ATE and the ATT (its arm means read 1% to 2%). On the plan's own laws with treatment by cluster, the count floor labels 26% to 36% of ATE fits, 26% to 35% of ATT fits and 14% to 20% of arm means (`sizing.txt`, the share under 2). The three facts are right, and my answer is still yes: the bar at stake is read on `ct_equal100` only. But Eric should see how often the label appears elsewhere. *Remedy.* Name the law in the question, and add these shares as a fourth fact.

## Nit

**9. Some figures were not refreshed.** The forecast table should read: `within14` 0.946 to 0.953 and ATT 0.958, `fold15` 0.949 to 0.952, `weights` ATT 0.965, `site24` SE over SD 1.02 to 1.05. Counts in [1.3, 2) cover 0.967 in `att_floor.txt`, not 0.966. The `site` ATE width over [2, 2.3) is 1.71, not 1.70. `cap.txt` was not regenerated, and its values move by at most 0.004. "[1.3, 2) covers at least 0.935" should say if it is the reading or the lower end; the lower end fits the other gates.

## Checks with no finding

- **Remaining gates of 5.1.** Sound and enough. Coverage on both sides of the floor, width and "no jump" judge the interval that ships. Each statistical control reads the gate that it must fail, and `sizing.txt` agrees. The removed gate leaves no hole: the coverage with no factor is reported in both bins.
- **Expected red.** The acceptance rule is now testable, and "otherwise the row stops" closes it. No size, law or gate depends on the reading.
- **Section 5.2.** The share gate and the exact gate do different work, and the plan says that neither shows that a label is needed. On `ct_equal100` the pilot's corrected interval covers 0.993 or more in both bins around the floor.
- **The bound.** It keeps `V` between `V_0` and `2 V_0`, is continuous, and applies alike to fitted and built estimates. Section 2 states that it is a guard and that the df ignores the shared rows.
- **An input with no record.** Right for `ey1 - ey_obs`: the treated residuals sit in both curves, `B_a` counts them once, and the bound holds the rest.
- **Contradictions.** None beyond findings 1, 2, 6 and 7.
- **Buildable in a fresh context.** Yes, with findings 1, 2, 3, 5 and 6 written in as their remedies state. None leaves a design choice after that. No further review of the plan is needed for them.

## Remediation (plan rev 5)

Every finding is adopted, as its remedy states. No design decision changed, so the review asks for no further one.

| finding | where |
| --- | --- |
| 1 | 2, 4, `pilot/results.md` |
| 2 | 2, 4 |
| 3 | 2, 4 |
| 4 | 2; `pilot/contrast.py` now reads the contrast's own df |
| 5 | 3 |
| 6 | 2, 4 |
| 7 | 5.1 |
| 8 | 9 |
| 9 | 1, 5.1; `pilot/cap.txt` regenerated |
