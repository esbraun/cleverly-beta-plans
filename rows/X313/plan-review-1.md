**Verdict: amend, then implement.** The direction holds. The factor `1/E_a` is right, and the double count is real. But the df section would give wrong degrees of freedom as written, and the study cannot tell the df rule from wrong ones.

# X313 plan review 1

Read: plan rev 1 at plans commit `d7020ce6`, code at cleverly-tmle `fc29f27c`, X318 helper at `b19edeba`.

Counts: 1 blocker, 7 major, 7 minor, 0 nit.

My scripts are in `/tmp/x313-review/`. Run each from `/home/user/cleverly-tmle` as `PYTHONPATH=. .venv/bin/python /tmp/x313-review/<name>.py`. Readings on the pilot's fits are development readings, as the pilot's are.

## Verified claims

| claim | verdict |
| --- | --- |
| Lines cited in `C`, `I`, `L`, `S`, `results.py`, `two_phase.py`, `marginal.py` | right. Two citations point inside the call: the `with_arm_leverage` calls start at `tmle.py:5265` and `:5297`. `two_phase.py:1457` passes the record on and derives nothing |
| The clustered base divides by `1 - s_g`, and the factor multiplies it again | right (`C:190`, `I:1681`) |
| `E_a`, delete-one form | right. My trace of the shipped `influence_variance` equals it to 1e-10 on row, weighted, by-cluster and by-cluster weighted designs (`ea.py`) |
| `E_a`, fold form | right when every fold's curve has one scale; not for fold-specific mass (finding 9) |
| `(J-1)/(J-2)` for an arm in half of J equal clusters; 1 at equal clusters | right |
| The working covariance of `R` | right under its stated condition |
| `deciding_clusters_df` closed form | exact for one arm. Not exact for two arms (finding 3) |
| No new linear remainder; `DRTMLE` keeps its status | right. No nuisance or index is added |
| F5 plan lines 863 to 866, F5 v0212 section 4.3, F18 result and jump, sources-1 line 13 | each says what the plan says |
| 5.3 counts of red keys: 63, 34, 7, 2, 2, 1 | right (`last.py`, from `CLAIMS`) |
| Pilot numbers in sections 1 and 5.1 | match `sizing.txt` and the tables, but the ATT, ATC, PAR and PAF readings come from a wrong df (finding 1) |
| "5,217 of the 5,248" and the SE ratios beside it | not checked |
| Nuisance standard | met: no learner is added, read or tracked |

## Blocker

**1. The df mixes scales, and the pilot has the error. The ATT shortfall the plan would document is an artefact of it.**

- Section 2 adds `V_a`, "arm a's residual part `R_a` (`I:1550`)", to `V_P`, a variance of the curve. `R_a` is a sum over rows on the `[0, 1]` outcome scale (`L:_residuals`, `L:_piece`). The curve is on the outcome's scale and is normalised by the estimand's mass. An ATT curve carries `1/P(A=1)`. A PAR curve reads its arm with gradient -1 and a PAF curve with about `-1/E[Y]`, but `_gradient` (`L`) returns 1 for both. A continuous outcome adds its range.
- The gradient of a one-arm record had no effect until now, because one arm takes the whole share. In `p_g` it does.
- `scale.py` regresses the curve's cluster totals on the pilot's residual part. A right scale gives about 1. It gives 0.85 to 1.02 for the ATE and arm means, 1.81 to 2.06 for the ATT and ATC, -0.89 to -0.90 for PAR and -1.80 to -1.82 for PAF.
- So for the ATT the pilot leaves about half of the residual in the "plug-in part" and spreads it over the treated mass. `att_fix.py` puts it on the curve's scale:

| law, ATT | coverage, pilot df | median df | coverage, right scale | median df | shipped |
| --- | --- | --- | --- | --- | --- |
| `site` | 0.929 | 16.8 | 0.951 | 5.8 | 0.951 |
| `site24` | 0.953 | 8.0 | 0.960 | 6.8 | 0.982 |
| `within14` | 0.957 | 9.4 | 0.957 | 9.7 | 0.967 |
| `weights` | 0.964 | 12.8 | 0.964 | 12.1 | 0.977 |

- The plug-in share of `p` on `site` falls from 0.45 to 0.01.
- The stored fields cannot give `V_P` for a post-fit contrast. It needs each arm's residual total by cluster. `ArmLeverage` holds the scalar `residual`, and the plan adds only `cluster_mass`, `cluster_share` and `level`.

*Remedy.* Define `p_g` on the curve's scale, with one formula for the scale of every estimand: outcome range, mean weight, the ATT or ATC mass, the stratum's mass, and the sign and slope of PAR and PAF. Store the per-cluster residual total on that scale (3 J floats an arm). Add a test that the curve less its scaled residual part has no residual left, on a continuous outcome with range far from 1, an ATT, an ATC, a PAR, a PAF, a log ratio and a weighted fit. Its mutations are gradient 1 for PAF and a dropped `1/P(A=1)`. Rerun the pilot. Remove the 0.929 limit from 5.1 and section 7 unless the rerun shows it, and reconsider the switch of the plug-in share from rows to squared mass, whose only effect was on the ATT. Then the ATT can be gated on `site`.

## Major

**2. No gate or control can catch a wrong df rule.** `gates.py` applies the coverage and both-sides gates at the declared sizes, with the plan's factor and other df rules. The joint pass probability is 0.9999 for the plan. It is also 1.0000 for the minimum over the arms, which the plan rejects, and 1.0000 for half the plan's df. The jump ratio of each stays at or under 1.41, below 1.5. The width gate reads the SE and never the df. No gate has an upper side on coverage, although F45's acceptance asks for a rule that "does not over-cover". `site24` covers 0.971 to 0.976, and its width gate is dropped because the pilot reads 1.04 to 1.08, while control 1 is still said to fail that gate there.
*Remedy.* Add df controls that must fail: the minimum over the arms, and the old `D` with the new factor. Gate the df itself, for example the 95% point of the t ratio against the declared df's, or a declared upper bound on coverage. Keep `site24`'s width gate with a diagnosed owner, as `guide/studies.md` "Sizing" requires, or state why it has none and drop control 1 there.

**3. `d` is not the Bell-McCaffrey df of the variance the fit reports.** `deciding_clusters_df(sum of p)` centres all clusters once. The variance centres each arm. `df.py` compares it with the exact two-moment df under the plan's own working law.

- Two arms with K clusters each give `2K - 1`, and the exact value is `2K - 2`. For 10 and 10 it is 18, not the plan's 19.
- The cluster reference `J - 2` hides this only when the two arms hold every cluster. In a contrast of two of three arms assigned by cluster it does not (`multi.py`, normal totals, 200,000 draws):

| clusters an arm | plan df | exact | coverage, plan | coverage, exact df | shipped |
| --- | --- | --- | --- | --- | --- |
| 3 | 5 | 4 | 0.939 | 0.951 | 0.957 |
| 4 | 7 | 6 | 0.945 | 0.951 | 0.960 |
| 5 | 9 | 8 | 0.947 | 0.951 | 0.961 |

- Fold centring is ignored too: an arm in half of 40 clusters on 10 folds gives 19.0 against 16.8 (`more.py`).
- With one dominant cluster in each arm it errs the other way: 15.1 against 24.0 at 80 clusters.

*Remedy.* Compute the df from the trace, `tr(MC)^2 / tr(MCMC)`, with `C = sum_a gamma_a^2 V_a (diag q_a - q_a l_a' - l_a q_a' + l_a l_a')` plus the plug-in term and `M` the base's form. `C` is diagonal plus low rank, so this stays O(J). Test it against a dense trace. The planned row-loop test would only confirm the same formula.

**4. One-row clusters get a narrower interval than the same data without `id`, and a listed test cannot pass.** Section 1 says that unclustered fits are excluded because their base prices only `1/n`. The base of a clustered fit with one row a cluster is the same number. `fits.py` fits 120 rows with no `id` and with `id` = row: base variance 7.142e-03 and count 13.05 in both, and factor 1.1659 in both today. The plan gives 1.0739 with `id` and keeps 1.1659 without. Section 4 lists "one-row clusters against no `id`" under "unchanged bit for bit". The effective df of such a fit also goes through the unclustered branch when it has no reference df (`I:2253`), with its floor of 5. The exclusion rests on X151's validation of `b = 0`, not on the double count.
*Remedy.* Say that. Then decide and declare the one-row case: route a fit whose clusters all hold one row to the unclustered rule, with a test, or accept the difference in the docs. Replace the listed test.

**5. After repeated splits a contrast has no correction today, so "`ey1 - ey0` keeps equalling the ATE" is false.** `contrast()` combines per-draw estimates (`base.py:1174`), and draws carry no leverage record. `fits.py`, clustered, 11 splits: the ATE has SE² 4.22e-03 and df 1; `contrast(ey1 - ey0)` has `leverage None`, SE² 1.51e-03 and df 8. `more.py`, unclustered, 3 splits: SE 0.0950 against 0.0890. `inference.md:1381` says that the derived estimate has its own factor. This is a shipped defect in the short direction, and the section 4 test "on 11" would expose it. Also, `_record` (`L:851`) sees only the median's curve, so it cannot form each draw's `V_P`.
*Remedy.* Fix it in this row, as `guide/science.md` "Defects found along the way" asks, for unclustered fits and `ratio()` too. State how `E`, `m` and `d` combine over draws, and pass each draw's curve to `_record`.

**6. Section 6 says that omitted-variable bounds are unchanged and read the uncorrected SE. They do not.** `_clamped_limit` multiplies the limits' error by `leverage.multiplier` (`omitted_variable.py:3880`), so that at zero strength a limit equals the estimate's interval. Its limits narrow on clustered fits. E-value limits read the interval and move as well.
*Remedy.* Correct the row. Name a clustered test that the zero-strength limit equals `ci`, factor and df both. Name the other readers of the multiplier: `replicate.py:737`, `multiplier.py:1428`, `base.py:191` and `plotting/_diagnostics.py:1794`.

**7. No cell has treatment assigned by cluster with clusters of unequal size.** There the shares `q` (about cluster size) sit far from the truth under strong within-cluster correlation (about size squared). `multi.py`, one arm assigned by cluster, true variance of a total proportional to size squared:

| arm | SE over SD, plan | coverage, plan | coverage, shipped |
| --- | --- | --- | --- |
| 10 of 60 clusters, log SD of size 1 | 0.91 | 0.941 | 0.899 |
| 45% of the arm in one cluster | 0.75 | 0.952 | 0.917 |
| 60% of the arm in one cluster | 0.61 | 0.966 | 0.897 |

Coverage holds and beats today's, through the df. The SE is short, and the declared red reading ("the working shares misstate within-cluster correlation") has no by-cluster cell that could show it. Both `site` cells have equal sizes.
*Remedy.* Add a `site` cell with unequal sizes and a cluster effect of SD 0.8 or more, gated on coverage, with its width gate or a declared owner. State the SE limit in the docs.

**8. The no-jump and fold cells have no sizing, and the plan misstates what the pilot has.** 5.1 says that the no-jump gate has no pilot at these laws. `sizing.txt` has it: the ratios are 1.06 to 1.17. The bound of 1.5 is then not derived from anything, and a rule with half the df passes it (1.41 at most). `fold14` and `insample14` are gated with no reading.
*Remedy.* Derive the bound from the rule's own width as a function of the count, and size it so that a declared mutant fails. Read the two fold and in-sample cells in the sizing pilot after finding 1 is fixed, with a joint pass probability of at least 0.90.

## Minor

**9. The fold weight should be the fold's centring mass.** Section 2 writes `(n^2 / (V n_v)^2)` in rows, where the curve is normalised by the fold's mass. `ea.py` on a weighted design: the shipped `cross_validated_variance` has trace 1.1702, the plan's form 1.5878 and `(W/(V W_v))^2` 1.1702. `fold_evaluated_cluster_refusal` refuses most unequal masses, so this is reached only at equal cluster masses with unequal rows. Use the mass, as `read.py` does.

**10. Declare what happens to fits with no interval.** The pilot lost 22 of 4,000 `site24` fits to separation, and 26 of 4,000 `weights` fits are withheld below 3 effective clusters. "Kept fits" conditions on both. Declare a denominator, a cap on the lost share, and both in the report.

**11. "The reference does not shrink on the draws whose variance happens to be small" is too strong.** `V_a` is the realised residual variance of the arm. With three deciding clusters it is itself noisy, and it sets the arm shares. Say that no single cluster's residual enters, and report coverage by count in [3, 5) and [5, 8) as well. On `site`, EY0 covers 0.929 in [5, 8), the same as today.

**12. The bars of 5% and 10% in 5.2 sit just above F18's readings (3.0, 1.4, 1.8 and 6.2%).** The label is a function of the design, so the expected share can be computed from the law. Declare that value with a two-sided band, so that the gate can fail in both directions.

**13. The lists of pages and pins are incomplete.** Add `docs/technical-reference/cv-tmle.md`, `_support_rows.py` (`:3237`, `:3258`, `:10120`), `support_dispositions.py` (`:1424`, `:1545`), `_inference_status.py:351`, `tests/canonical/few_cluster_floor_tmle/README.md`, and the strict xfails and pins in `test_few_cluster_floor_design.py` (`:1785`, `:1850`, `:2145`, `:2389`), `test_few_cluster_point_estimands_record.py` (`:153`, `:201`), `test_fold_training_floor.py:65`, `test_red_cell_ledger.py` (`:104`, `:168`) and `test_sparse_arm_support.py:688`. In `inference.md`, "A fit whose treatment is assigned by cluster already covers under the cluster rule" also changes. The note in `vocabulary.py` that the df fall "as fewer rows carry" the uncertainty is wrong when the cluster df binds.

**14. The cause paragraph says "already unbiased".** That holds for the arm's residual part at equal clusters under the working covariance. Say so there, since section 2 shows `E_a` below 1 for an arm in half of the clusters.

**15. The rerun of `sparse-arm-support` is wider than its reason.** 11 of its 51 cells are clustered, by `BY_NAME`. The other 40, with the two default-learner cells that take 114 of the 125 core-hours, are unclustered, and the plan says that those fits do not change by a bit. "It changes every clustered interval it gates" does not cover them. Either carry their committed readings forward and say how, or give the reason that a single verdict needs them all on one commit.

## Checks with no finding

- **Cap and floor.** `m_a` is continuous at both. The floor only widens. The cap binds where one cluster holds over half the arm; there the df is 2 to 4, and the pilot covers 0.976 or more under a count of 2 for the ATE and arm means.
- **Limit theory.** Shares are `O(1/J)`, so `m` tends to 1 and `d` grows.
- **Rejected alternatives.** The reasons match the tables, except the ATT readings of finding 1.
- **Scope and refusals.** No new option or composition. Nothing needs a refusal.

## Open questions

1. *A declared share for by-cluster laws.* Yes, recommend it to Eric, with the share derived from the law (finding 12).
2. *`X313-held-factor`.* Agree. It is an unclustered fit, too wide and labelled. State that the exclusion is by validation scope (finding 4).
3. *The few-cluster floors.* Agree that they stay in the first PR. They are the pre-X151 records' floors (`S:348` to `S:355`), read on intervals with no factor. The new interval is never narrower than those on the factor, and its df is never larger than the reference's.

## Remediation (plan rev 2)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted. One scale for every estimand, per-cluster totals stored, pilot rerun. The `site` ATT reads 0.951 and is gated; the 0.929 limit is gone. The plug-in share stays on squared mass, because that part can be shared in a cluster | 2, 3, 4, 5.1 |
| 2 | adopted. Upper coverage gate at 0.98; four df controls that must fail, each with its pass probability; `site24` width gated with a diagnosed owner (true-propensity cell `site24k`) | 5.1 |
| 3 | adopted, and extended. The exact trace df enters. It is short under strong within-cluster correlation with unequal sizes (0.926 on the `siteu` ATT), so the rule takes the smaller of it and the deciding-clusters df | 1, 2, 4 |
| 4 | adopted. The exclusion is stated as validation scope, the one-row case is declared and documented, and the listed test is replaced | 1, 2, 4, 7 |
| 5 | adopted. Fixed in this row, clustered or not, `ratio()` included | 1, 2, 3, 4 |
| 6 | adopted | 4, 6 |
| 7 | adopted. Cell `siteu`, every gate on. The SE limit is documented | 2, 5.1, 7 |
| 8 | adopted. The bound of 1.3 is derived from the rule, and the half-df mutant also fails the coverage gate. `fold15` replaces `fold14`; it and `insample14` have readings | 5.1 |
| 9 | adopted | 2 |
| 10 | adopted. Every requested fit counts, with a cap of 1.5% | 5.1 |
| 11 | adopted | 2, 5.1 |
| 12 | adopted. Share derived from the law, two-sided band | 5.2 |
| 13 | adopted | 4, 7 |
| 14 | adopted | 1 |
| 15 | adopted. Only the 11 clustered cells rerun, and a refit proves the carry of the rest | 5.2 |
