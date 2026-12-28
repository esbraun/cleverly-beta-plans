# X343 plan: no interval for a working-model estimate that rows of one outcome value decide

Rev 12, 2026-12-28. Rev 12 adds the third reading of the [repeat check](independent-repeat-check.md) to the netting (2.2) and the final sizes and laws of the study (5.1, "Sizes and laws at the declaration"). Rev 11: The independent review of the finished change found that a silent cell can hide itself beside a cell with another level. Rev 11 reads what chance explains twice and takes the smaller reading (2.2, "Net of what varies"), and makes the sample of the intercept gate fixed (5.1). Rev 10: rev 9 answered the census of 5.2, which met its stop, by moving the two cells to more thin rows. The [fifth review](plan-review-5.md) refused that. Rev 10 leaves both cells as they are and publishes them red. It changes 1 (two lines on the cost), 2a (question 4), 2.4 (two lines), 5.1 (three cells), 5.2, 7 and 8. The rule is that of rev 8.

Code is cited at cleverly-tmle `018cb821`, the head of PR 1333 (X336), which is on main since. `leverage` is `src/cleverly/inference/_projection_leverage.py`, `influence` is `src/cleverly/inference/influence.py`, `msm`, `blip` and `hazard` are in `src/cleverly/longitudinal/`. Numbers are in [probes/results.md](probes/results.md).

**In short.** When the rows that decide a coefficient all have the same outcome, the data show no noise there and the standard error leaves it out. X327 closed this for structural nested means. This row closes it for working-model and projection coefficients whose deciding rows stand apart from the others. At each node it asks whether the rows with the largest loadings on either side share one outcome value, and it withholds the interval when more than a tenth of the variance would lie in such rows. The defect is wider than the scope says: it also hits point fits, `SDR`, `IPSI`, survival and hazard fits, blips, yes/no outcomes, continuous doses, continuous modifiers with a few high values, and the calibration slope of a score, whose interval reads `supported` today. Where the deciding rows share one value, today's intervals covered .01 to .86 on 17 laws, and 0 to .30 for the slope of a score whose high values have no event. No estimate and no shown standard error changes.

## 0. Sources read

| source | what it gives |
| --- | --- |
| [X327's plan](https://github.com/esbraun/cleverly-beta-plans/blob/1d7f3c3b926cde32cde52e436c9c4214b039aa89/rows/X327/plan.md), sections 2.4 and 2.6, and its code (`longitudinal/_structural_leverage.py:364-460`, `structural.py:973-1160`) | the silent rows, the cuts .10 and .01, and their reasons. Its event count is not used here (section 2.4) |
| [X345's plan](../X345/plan.md), sections 1, 2 and 2.2a | the rule for an arm or regimen with one outcome value, and what it leaves to this row |
| `docs/technical-reference/inference.md:966-993`; `docs/roadmap.md` F41 | the shipped rule for silent cells, and the open claim "a bound on the share of the variance such a cell leaves out" |

No paper was read. The plan makes no claim that needs one: section 2 is arithmetic on the variance estimate, and its cuts are measured.

## 1. Scope

**Ships**

1. An estimate takes `few_deciding_units_plugin`, and no interval, when more than a tenth of its variance would lie in rows whose outcome never varies, as section 2.2 defines them.
2. An estimate with 1% to 10% there keeps its interval under `sparse_arm_plugin`, with the reason `CONSTANT_OUTCOME_REASON`.
3. Both hold for `LTMLE(msm=)`, `SDR(msm=)` and `IPSI(msm=)`, `LTMLE(survival_model="hazard", msm=)`, `BlipProjection`, point `msm` with a discrete or a continuous dose, `effect_modification` projections of every point estimator, and the calibration coefficients of `assess_score()`. They hold for every outcome type and link, and for contrasts, curve points and groups of these.

**Changes for a user.** Good intervals are lost with the bad ones. The rule sees that no noise was observed, not whether the interval misses.

| who | what disappears | how it covered |
| --- | --- | --- |
| a thin group, no event among the rows that follow a regimen | 44% to 54% of the intervals shown today with 12 rows and an event probability of .1 | .56 to .78, a score .94 |
| a survival fit with a thin group or few high doses | a node without an event is mostly enough: 35% to 46% with 40 high doses, 55% to 61% with 24 | .63 to .90. A group of 24: .97 to 1.00 |
| a thin group over four nodes, or with two causes | four nodes: 51% with 80 rows, 65% with 24. Two causes: 64% to 71% with 24 to 40 | .89 to .97 with four nodes, where the kept half covers less (.90). .93 to 1.00 with two causes |
| an interaction of a thin group with the regimen | one side without an event is enough: 41% to 88% | .91 to .98 |
| a projection of an effect on a thin group | one arm without an event is enough: 31% to 49% with 24 rows | .88 to .97 |
| a difference between two causes of a hazard fit, thin group | one cause without an event at one node is enough: 56% to 92% | .92 to 1.00 |
| the calibration slope of a score with 24 high values | one arm without an event among them is enough: 58% to 67% | .94 to .97. With no event in either arm: 0 to .34 |
| the same slope or a dose, with the other values spread out | the same fits, and where the others have common events all of them covered: 83% of the intervals with low scores to .15 and a risk of .4 there, 78% with low scores to .25 | .957, .964 |
| an average over many modifiers of a rare outcome | 1% to 17% | .47 to .82 |
| a group of 100 to 300 rows whose risk is near 0 | up to 60% (200 of 1,000 rows, risk .5%); none at 500 of 1,000 | .95 |
| a thin group over four visits of a hazard fit with a held treatment (rev 10) | 60 thin rows, about 24 of them treated: 8% of the intervals of A V, and with two causes 22% of the fits lose at least one interval of the group. With a lower risk in the group (log odds -.8) 41% of A V. About 140 rows for one cause, or 200 for two, bring it under 1% when the group has the risk of the others; 140 still lose 2.6% when it is lower | good ones are lost: all intervals cover .95 there today, the withheld ones .81 to .93, and their standard errors are not short (5.2) |
| dense data with few events | a confounded fit: none at a risk of 2%, 5% at 1% and 1,000 rows. 10 modifiers and about 15 followers with an event: 4% to 6%. 20 nodes: 5% | .72 to 1.00 |

**Out of scope**

- The shipped rules for silent cells that withhold at any loading: `constant_cells` (`leverage:1800`) and the saturated case of a point model (`tmle.py`, `_coefficients_on_constant_cells`). They stay as they are, so nothing that is withheld today becomes visible. They withhold averages that cover; [X349](../X349/scope.md) holds that.
- A whole arm or regimen with one outcome value: X345.
- Arm means and ATEs over a constant stratum: F41.
- The risk rows of a score assessment: X336 bounds them.
- The parametric g-formula with one regimen whose followers are constant, which X345 handed to this row. It was run (results, section 8) and needs no rule. The followers do not decide the standard error, because the outcome model pools every history. With an additive cost model the standard error is within 9% of the spread among the constant fits, and 223 of them cover .93 (.94 over all 1,500). With a logit model and a risk of .02 the interval covers .90, from the skew of a small risk, which F44 holds.
- X327's own rule for structural nested means. On dose groups of 24 to 60 rows and on confounded data it shows no such gap: it withheld at most 2 of 200 confounded fits, and the intervals it showed covered .89 to .98 (results, section 9). Its loadings carry no inverse weight.
- Clipped bounds: X338 and X340.

**Refused.** Nothing new.

## 2. Theory

The estimand, identification, estimate and first-order influence curve are unchanged. **Linear-remainder verdict: not affected.** No reduced regression is fitted.

### 2.1 The defect

Let $a$ be the combination of coefficients that an estimate is, $J$ the Jacobian of the projection and $g = J^{-\top}a$. At node $t$ the curve of $a$ holds for row $i$ the term $\eta_{it}\, r_{it}$, with $r_{it}$ the residual of the outcome that the node reads, and

$$\eta_{it} = w_i \sum_{c \in R_t} h_{ic} H^c_{it}\, \varphi_{ic}^\top g .$$

$c$ runs over the cells whose outcome node $t$ shows, $h$ is the projection weight and $H$ the clever weight. If the rows with large $\eta$ all have one outcome value, the fit follows them, their $r$ is near 0, and the variance estimate holds almost nothing for them. Their true share is $\sum \eta_{it}^2 \operatorname{Var}(Y \mid \cdot)$. The data hold no sign of its size, so no factor on the standard error repairs it.

`constant_cells` finds only exact cells, and with more than two outcome values only a cell that alone sets a direction, or cells at an end of the link's range. A group with two regimens has two cells, so neither is alone. That is the scope's case.

### 2.2 The rule

**Entries.** One entry is a row at a node that shows it an outcome:

| fit | block | entries | outcome value |
| --- | --- | --- | --- |
| end-of-study or repeated outcome | the node of each reported horizon | the rows there with a nonzero clever weight, over the cells with that horizon | the outcome of that time |
| survival or competing risks, iterated | each node | the same rows among those at risk, over the cells whose horizon is not earlier | the event of the fit's cause at that node |
| hazard | each node and each cause $l$ | the rows at risk with a nonzero covariate | the event of cause $l$ |
| blip | the node of the stage-A model | its entries | the outcome |
| point fit | one | the observed rows with a nonzero covariate | the outcome |

Entries of weight 0 are left out. The outcomes that a cell shows, and at which node, are those of `cell_outcomes` (`msm.py:1241`): a row whose event of any cause came before the horizon shows its outcome at the node of that event. For the longitudinal fits other than the hazard fit `scored_nodes` (`longitudinal/sequential.py:1319`) gives the rows and $H$. For a continuous dose the design row and the projection weight of an entry are those at its own dose, `observed_design` and `observed_weights` (`msm.py:1454-1467`), and not a node of the integration grid. Rows with a dose outside the model's range have weight 0.

**Hazard fits.** A hazard walk solves all causes and horizons at once, and its loading is not the plan's weight $q/(gG)$ that `scored_nodes` holds. For the residual of cause $l$ at node $t$ it is linear in the coefficients of every cause:

$$\eta_{itl} = w_i\sum_c\Bigl\{P_{ict}\,\varphi_{ic}^\top g_l - \sum_j A_{ictj}\,\varphi_{ic}^\top g_j\Bigr\} = \mathcal{L}_{itl}\bigl[\varphi^\top g\bigr],$$

with $g_j$ the part of $g$ that belongs to cause $j$, and $P$ and $A$ the two arrays that `_walk_design` returns, taken cell by cell with the projection weight $h$ inside them (`hazard.py:4189-4295`). A coefficient of one cause so has a loading for its own residual and one for each competing cause, and a contrast over causes or horizons has the sum. A walk in which the loadings of two cells cancel in the plan's weight can still have $\eta \ne 0$. So the plan's weight is not read anywhere in the rule.

**Leading rows.** The weights are taken out of the loading:

$$\ell_{it} = \frac{\eta_{it}}{w_i \max_c H^c_{it}} .$$

For a row that follows one regimen this is $h\,\varphi^\top g$. For the hazard fit $\eta$ is the solved loading above and $H$ the clever weight of `scored_nodes`, the same for every cause. In each block take the entries with $\ell > 0$ and those with $\ell < 0$ apart. On each side let $\ell_0$ be the smallest loading in the smallest set of largest $|\ell|$ that holds .9 of that side's $\sum \ell^2$. The leading set is all entries of the side with $|\ell| \ge .8\,|\ell_0|$. It is **silent** when all its outcomes are one value, and the set has at least three entries or at least 5% of the block's entries hold that value.

**A separated top group.** When the other rows have spread loadings, they hold more than a tenth of the side together, and the leading set takes some of them in. So when the leading set varies, look at the top alone. Order the side's entries by $|\ell|$. The gaps are the places at which the next $|\ell|$ is at most .5 of the last one. Take the first gap whose entries above it are at least three and hold at least half of the side's $\sum\ell^2$. Both comparisons with .5 allow a relative $10^{-12}$, so an exact tie does not turn on the row order or the units. If the group above that gap has one outcome value, it is silent and counts as a silent leading set does. The rest of the leading set then stands for the set that varies.

- *Why without the weights.* The set answers one question: did the outcome vary where the estimate looks? An event answers it whatever its weight. With the weights in, an event in a row of low weight does not count, and dense confounded fits lose good intervals (2.4).
- *Why by side.* Rows that push an estimate up and rows that push it down are two samples: a group and the rest, or two arms. Events in one say nothing about the noise of the other.
- *Why by block.* An event at an early node says nothing about a later one.
- *Why the .8.* In a thin group with other terms in the model, or among doses of .9 to 1, the loadings are nearly equal. The .9 alone would leave out the lowest tenth of such a group and ignore an event there. The .8 takes in all rows that look alike, and none of the low doses.
- *Why not simply the first gap.* One or two rows far above the group would hide it.
- *Why a gap.* Without one, the top entries of a smooth range of loadings share a value by chance: the alternatives without the gap lose good intervals (2.4). A group that stands apart by a factor of two is one that the data themselves mark off.
- *Why the last condition of the leading set.* One row alone always has one value, and two rows of a rounded normal outcome sometimes share one. Neither says that the outcome is constant, and the leverage correction handles such rows. A single 0 of a yes/no outcome or a cost does say so, because many rows hold it.
- Loadings $\eta$ below $10^{-9}$ of the largest one of the fit before cancellation, $\max \sum_k |\eta_{itk}a_k|$ over the coefficients $k$, all entries and all blocks, count as 0. In a contrast a whole block can cancel to rounding. Outcomes within $10^{-14}$ of the outcome's scale are one value.

**Silent directions.** No leading set shows the thin cells of an average. Let $\Phi$ hold the design rows $\varphi_{ic}$ of the cells whose final outcome is observed, for a projection of a contrast the basis times each arm's indicator. Let $Q$ be an orthonormal basis of its columns and $U_y$ the directions of $Q$ that only rows of outcome value $y$ read, the ones `one_value_rows` finds. The silent part of a loading is

$$\varphi_{ic}^\top g \;\to\; Q_{ic} U_y U_y^\top Q^\top \Phi g \quad\text{for a row of value } y,$$

carried by the weights to the block that shows the final outcome. Only this part counts, not the whole row. When a model has about as many terms as there are events, the events do not span the terms, and nearly every row reads some silent direction a little. A direction needs a value that two rows of the design hold. The condition on the size of a leading set does not apply here: a level with one row is read by that row alone, and its residual is 0 whatever its outcome.

**The variance of silent rows.** A silent set $G$, or the silent parts of one value $y$ on one side of a block, adds $\sigma_G^2 \sum_{i\in G} (\eta^s_{it})^2$. For a leading set or a top group $\eta^s = \eta$. For the silent parts $\eta^s$ is what $\eta$ becomes when each $\varphi_{ic}^\top g$ is replaced by its silent part $\tilde\varphi_{ic}$ defined above, at the cells whose outcome the block shows. Outside the hazard fit this is $w_i\sum_c h_{ic}H^c_{it}\tilde\varphi_{ic}$. For the hazard fit it is $\mathcal{L}_{itl}[\tilde\varphi]$, with the silent directions of the outcomes of cause $l$ and the part of every $g_j$ along them. Both are linear in $a$, so one matrix for each block serves every contrast. Its own sign gives its side. The entries of a silent leading set or top group are left out of the parts, so nothing counts twice. Here

$$\sigma_G^2 = \min\Bigl(\hat\sigma_t^2,\; \frac{3}{m_G}\,\overline{(Y-y)^2}\Bigr), \qquad m_G = \frac{(\sum_G z^2)^2}{\sum_G z^4},$$

with $z = \ell$ for a leading set or a top group and $z = \eta^s$ for silent parts.

$\hat\sigma_t^2$ is the mean squared outcome residual over the block, and the average runs over the block's entries of another value. When the block holds one value there are none, and $\sigma_G^2 = \hat\sigma_t^2$. The second term is the rule of three: $m$ equal rows of one value leave a rate of other values up to about $3/m$ at 95%. So a silent set of 500 rows counts for little and one of 12 rows in full. $\hat\sigma^2_t$ is pooled and never the model variance $\bar Q(1-\bar Q)$ of a yes/no outcome, which is near 0 exactly where no event was seen.

**Net of what varies.** With many nodes some are silent by chance, while others show more events than their share, and the variance is right in sum. The same holds inside one node for an average over many cells. So the silent variance of a side is netted over all blocks, the block of the silent rows included. A block of the side whose leading set varies, or varies without its silent top group, has the excess $E_t = \sum_{G}\eta_{it}^2\{(Y_{it}-\bar Y_G)^2 - \hat v_t\}$, with $\hat v_t$ the variance of the outcome over the block, and the noise $N_t = \sum_G \eta_{it}^4 (Y_{it}-\bar Y_G)^4$. Let $E = \sum_t E_t$, $D = \sqrt{\sum_t N_t}$ and $S$ the sum of the silent variances of a side. Then

$$\hat V^s(a) = n^{-2}\sum_{\text{sides}} \max\Bigl(0,\; S - \max\bigl(0,\min(E, D) + D\bigr)\Bigr), \qquad s = \frac{\hat V^s}{\hat V^s + \hat V},$$

with $\hat V$ the reported variance. **Rev 11:** $E$ and $D$ are formed twice, and the smaller $\max(0,\min(E,D)+D)$ counts. The second reading puts the squared outcome residual in place of $(Y_{it}-\bar Y_G)^2$ and $\hat\sigma_t^2$ in place of $\hat v_t$. The outcomes about their mean hold the fitted difference between two cells, which is no noise: with a silent cell at 0 beside a cell with costs near .1, it cancelled the whole of $S$. Residuals alone do not do. At a node before the last horizon the outcome of the regression is a later prediction, the residuals of a thin group are above those of the block at equal risk, and 6 of 20 right withholdings of `survival_late` were lost. The rule of rev 11 withholds whatever that of rev 10 did.

**Rev 12:** a third reading takes the outcomes with $\eta$ less its silent part, because a row that shows a level alone shows no variation. The level of the residual reading is the mean of the row squares. The smallest of the three counts ([patch](evidence-review/net_parts.patch), taken unchanged).

What counts is silence that the noise of the rows that vary cannot explain. The excess enters up to the noise bound $D$. That is a choice, made on the probe laws (2.4), and not a limit of what chance can do. A larger excess is read as a real difference: a thin group with a higher risk at node 1 has a large $E$ in every sample, and that says nothing about node 2. A silent leading set at a single node has $E = D = 0$ and counts in full. Beside a silent top group the rest of the leading set gives $E$ and $D$. A late node with a large inverse weight still counts, because few early events with small weights leave a small $D$. A large late share is not always caught (2a, 3 (i)). A hazard fit nets within one cause. **$s > .10$ withholds, $.01 < s \le .10$ takes the label.** If a share $s$ of the variance were truly missing, the standard error would be short by $\sqrt{1-s}$, and a normal 95% interval would cover .944 at .05 and .937 at .10.

$\hat V^s$ is a cautious figure and no estimate: the rate behind it is an upper limit or the rate of other rows. Several cells of one row are taken to share their residual, although at a node that several horizons read each cell has its own. Two causes of one row have the covariance $-p_1p_2$, which the sum over the causes leaves out: for the sum of two causes at the rule-of-three rate of 24 rows the figure is 17% too high. $D$ is the root of the raw fourth moment, a bound on the noise of $E$ and not its standard deviation.

A combination that cancels the outcome terms has $\hat V^s \approx 0$ against the projection's own spread in $\hat V$, so it needs no guard. When every outcome is one value, $\hat\sigma^2_t = 0$ and $s = 0$; `constant_cells` withholds that fit today.

**Clusters and replicate weights.** Leading sets and $\hat V^s$ go by rows: the question is whether any outcome differs. The figure goes by rows also in a clustered fit. With outcomes correlated inside a cluster it can be too small, when the loadings of a cluster have one sign, or too large, when they have two: two rows with loadings 1 and -1 add $2-2\rho$ and not 2. No data identify the correlation of rows that show no event. $\hat V$ is the quadratic form of the variance that the fit reports, from the corrected curve: over clusters with the centring mass when it has them, and `replicate_covariance` of the curve under a replicate design. A jackknife or a design whose replicates are refitted has its reported variance only later, so there the linearized form of the corrected curve stands in (`linearized`, which exists).

**Repeats.** One split that withholds withholds the estimate, as the smallest count does today.

### 2.3 Which part finds what

| input | leading set | silent rows |
| --- | --- | --- |
| a group without an event, 12 to 40 rows | finds it | finds it |
| high doses without an event, any number, the others near 0 | finds it | misses it: every dose reads the slope a little |
| high doses or scores without an event, the others spread out | finds it as a separated top group, when a gap of a factor of two sets it off and it holds half of the side | misses it |
| an average over many cells, some silent | misses it | measures the share |

**Against the thin rows themselves** (results, section 7). A fit is *silent* when at some node, or in some arm of a projection, all thin rows have one value; for a score its high values in each arm, for two causes the thin rows for each cause. For `IPSI` the loading follows the treatment path: a row on an unmixed path has .6 of the loading of a mixed one. There a fit goes *either way* when its thin rows vary but those on mixed paths, or those outside the lowest quarter of the doses, do not. All 56 that were withheld come from the model with the interaction, which the study does not use.

| fits | silent, withheld | either way, withheld | varying, withheld |
| --- | --- | --- | --- |
| one node: `LTMLE`, `SDR`, `IPSI`, blip, weights and clusters, 11 laws | 1,797 of 1,797 | 56 of 336 | 0 of 3,849 |
| point fits and projections with X in the model, 3 laws | 1,000 of 1,000 | | 0 of 2,000 |
| a continuous dose, 2 laws | 283 of 283 | | 0 of 717 |
| the calibration slope of a score, 4 laws, in sample and with five folds | 1,296 of 1,296 | | 0 of 304 |
| hazard fits: the difference between two causes, 7 laws | 1,211 of 1,253 | | 0 of 482 |
| hazard fits: the group by horizon, 2 laws | 243 of 243 | | 0 of 192 |
| two nodes: survival and hazard, 3 laws | 645 of 672 | | 0 of 819 |
| spread doses, 48 high ones, plain, weighted, clustered, and with two of them far above the others, 9 laws | 798 of 799 | | 0 of 2,801 |
| spread low scores, 24 high ones, five folds, 3 laws | 1,209 of 1,242 | | 0 of 258 |
| spread doses, survival with horizons 1 and 2, 3 laws | 288 of 434 | | 0 of 766 |
| two nodes, a higher risk in the group at node 1, 2 laws | 98 of 146 | | 0 of 854 |

The 22 silent fits of the late law that are shown all covered: their early events carry the variance.

### 2.4 Alternatives rejected

| rule | why not |
| --- | --- |
| X327's count, $e<1/2$, with $e$ the share of $\eta^2$ on events times $(\sum\eta^2)^2/\sum\eta^4$ | $\eta$ holds the squared inverse weight. On dense confounded fits it withheld 16% (risk 2%, 4,000 rows) to 71% (1%, 1,000), covering as well as the rest. It also misses a dose group of more than about 30 rows, because the low doses add events |
| the whole loading of every row that reads a silent direction | 10 modifiers of prevalence .2, risk 3%, 1,000 rows: it withheld the regimen coefficient in 92 of 200 fits, covering .978. The part withholds 7. |
| no netting of nodes | a hazard fit with 20 nodes and 1,000 rows, a group of 30%: withholds 75 of 100 that cover .99, in place of 7. On an average it withholds twice as many, covering .91 |
| netting without the cap on the excess | a thin group of 60 with node risks .3 and .1 against .05 and .1: withholds 1 of 20 fits with a silent node 2, in place of 10 |
| netting without the noise term, or with twice it | without: 30 of 100 on that law. Twice: 90 of 200 in place of 114 on `late24`, and 76 in place of 130 on a panel of four nodes |
| the pooled variance alone, without the rule of three | a group of 500 of 1,000 rows and a risk of .2%: withholds 129 of 200, covering .94, in place of 0 |
| the leading set of $\eta$, or of $w\ell$ | the same loss, smaller. With survey weights of log SD .5, 105 of 200 withheld in place of 79 on `k40` |
| both sides together | misses an interaction and one arm of a projection |
| the share held by the set at .8 or .95 in place of .9 | at .8 the fits it adds are mostly good: on a rare outcome and a lognormal modifier 51 more withheld, all covering. At .95 it shows bad ones: on the same law 41 more shown, .88. The laws of a thin group do not depend on it |
| the set that holds .9 alone, without the .8 | it withheld 25 of 1,848 varying fits of `point_group` and 20% of the dose fits whose only event sits in the lowest quarter of the doses, all covering. On a normal modifier and a risk of .02 it withholds 59 of 296 in place of 36. A factor of .5 shows bad ones on a lognormal modifier: 40 more of 292, covering .83 |
| no separated top group | 24 high scores of 2,000, the low ones spread to .13 with a risk of .05: the shown intervals cover .857, and those without an event among the high scores .267. A longitudinal dose spread to .3 has it too: .86 shown, .22 without an event |
| the first gap alone, in place of the first one whose group qualifies | two of the 48 high doses at 2: 29 of 40 silent fits stay shown, and the kept intervals cover .862 in place of .967 |
| a leading set of .5 beside that of .9, in place of the gap | it withholds 129 more fits of a rare outcome on a lognormal modifier, covering .930, 144 more on a normal modifier, covering .951, and 88 of 315 varying `IPSI` fits |
| all entries within .8 of the largest loading, in place of the gap | the same, with 38, 61 and 100 |
| a gap at .3 or .7 in place of .5 | on the spread scores the same decisions. On the lognormal modifiers .3 adds no loss and .7 loses 17 to 27 fits more |
| withhold at any loading on a silent direction, as `constant_cells` does | it withholds 241 of 300 average effects that cover .938 |
| extend `constant_cells` to every outcome value, no more | misses every dose law, and point fits |
| the working variance of the fluctuation pieces as the denominator of $s$ | `SDR` and `IPSI` have one piece for the whole transform. The decisions differ in at most 5% of the draws for a thin group |
| a cut of .20 for $s$ | the theory gives .92 at .20 and .937 at .10. The cut stays X327's, fixed before the probes |
| a cut of .20, .30 or .50, to lose less in the registered hazard cells (rev 9, after the census; results, section 10) | none of them passes there and holds on the laws with an early risk, `surv-early40` and `surv-early60`. In `rows_hazard` they withhold 4.9%, 2.8% and .7% of the shown intervals of `a_V` in place of 8.1%, and in `rows_competing` 8.9%, 5.8% and 3.8% of `a_V_2` in place of 13%. Only .50 brings one of the two cells under 1%, and on `surv-early40` it keeps 299 of 300 intervals that cover .913, where .10 keeps 268 that cover .951 |
| a larger noise bound $D$ that adds the noise of the silent sets (rev 9) | in `rows_hazard` five versions withhold 218 to 227 of 3,000 in place of 243. The version that helps most on `late24` withholds none of the 300 fits of `surv-early40`, which then cover .910 |
| a rate of $1/m$ or $1.5/m$ in place of $3/m$; or a longer standard error, times $1/\sqrt{1-s}$, for every $s>.10$ or up to .30 ([fifth review](plan-review-5.md)) | the three that withhold still lose 2.6% to 5.5% of `rows_hazard`, and $1/m$ shows 36 fits of `surv-early60` that cover .750. The longer standard error alone loses none, and what the rule withholds covers .54 to .79 on three early laws |

### 2.5 Where the kept intervals are not .95

| case | today | kept | what the user reads |
| --- | --- | --- | --- |
| 12 rows, cost or yes/no, in sample, `LTMLE` | .46 to .92 | .88 to .95 | `sparse_arm_plugin`: few rows decide it |
| 12 rows, `SDR` | .58 | .80 | the same |
| 24 rows, cost, high doses | .67 to .80 | .85 to .92 | the same |
| a lognormal modifier with log SD 1.5, a yes/no outcome | .83 to .87 | .89 to .98 | the same; a normal outcome covers .90 at log SD 1, so the rest is not this defect |
| 24 rows and more, the other laws | .65 to .95 | .93 to 1.00, with three exceptions: .90 with four nodes and 80 rows, 4 of 7 with eight nodes and 24 rows (hazard), .91 for 200 of 1,000 rows at a risk of .5% | the same |

The rest is skewness and the few rows themselves, which F44 holds.

## 2a. Four questions

1. **Can it work at all?** Yes. A rule that knows which fits have thin rows of one value is matched in 8,482 of 8,585 silent fits and in all 11,422 varying ones (2.3), the early-risk laws and the spread doses with two horizons of 3 (i) apart, and what it keeps covers .94 to 1.00 there.
2. **Which routes reach the code?**

| route | handling |
| --- | --- |
| in sample, cross-fitted | covered; both run |
| repeats | covered, section 2.2; test |
| clusters, weights, rows of weight 0 | covered; tests. Probed: the decisions of a weighted and a clustered fit are those of the plain one (results, section 6) |
| replicate weights, jackknife | covered, section 2.2: $\hat V$ is the replicate form of the curve, or its linearized form when the replicates are refitted; test for each |
| `contrast()`, `effect_curve()`, groups from one design | covered: they read the same `DecidingDesign` with their own combination |
| a contrast over causes or horizons of a hazard fit | covered: one record for the walk, its loadings from the walk's own linear map (2.2). Probed (results, section 3); a study cell and tests |
| the same contrast with replicate refits | today each cause gets a design object of its own, so the contrast has no record. Code row 14 keeps one; test |
| a contrast of estimates from different designs: separate fits, separate blip nodes | outside the rule: `derived_deciding` (`influence:1184`) reads each input by itself and takes the worse one, as today. Test, and a line in the docs |
| point `msm` with a continuous dose | covered, with the design row at the row's own dose. Probed (results, section 5); a study cell and a test at a dose that is no node of the grid |
| the calibration slope of `assess_score()` | covered. Probed (results, section 5); a study cell and tests. On the log-ratio scale a high group without an event stops earlier, with the error `separation_suspected` |
| joint test and simultaneous band | unchanged code: they refuse or leave out a withheld coefficient today; test |
| several horizons, repeated outcomes, competing causes | covered, blocks by node and cause; probed with two causes and with 2 to 8 horizons (results, section 3), also on an average over many cells with two causes; tests |
| incremental and stochastic regimens | covered: a row that enters several cells has one $\ell$; probed for `IPSI`, test for both |
| `BlipProjection` with a pre-node stage | covered: the stage-A weights carry the retention; test |
| fold and stratum targeting of point fits | flags read all rows. An arm that is constant in one fold only is chance |
| DR-TMLE, C-TMLE and CV-TMLE projections | covered: they share `effect_modification_coefficients` |
| saved results | the record is stored with the design; a loaded result answers `contrast()` |
| refits of refuters and the ordinary bootstrap | read estimates, no status |
| truncation replay | builds the coefficients again, so it takes the rule; test |
| the parametric g-formula | untouched, run once (section 1) |

3. **Which input would break the rule?** (a) A single event among many silent rows: the set varies, the variance is read from one event, and the interval is shown. That is a few-events problem and not this one; the kept rows of 2.5 hold it. (b) A group read only through a product, such as V times X without V (`nomain`), kept 20 of 164, .95. (c) A direction read together by an all-0 and an all-1 cell. (d) High doses among doses spread evenly to .1 (`dose1`): kept .93. (e) An event only at a loading below .8 of the group's: `IPSI` rows on unmixed paths (2.3). (f) An average with $s$ near .10. (g) Dense data with few events: 4% to 6% withheld with 10 modifiers and about 15 followers with an event, 5% to 8% with 20 nodes, 5% on a confounded fit at 1% and 1,000 rows, 12% to 16% with 20 modifiers at 2% and 2,000 rows (.86 to .92). (h) A thin group over many nodes. With 80 rows and four nodes the kept intervals cover .90, from few events and not from silence. With 24 rows and eight nodes of a hazard fit the rule withholds 93 of 100 intervals that cover .99: the group shows almost no event after the first nodes. (i) A silent late node after an early node with a high risk in the group. The cap withholds 37 of 58 and 61 of 88 of these fits on two laws. The share depends on the law: on nine others in the [fourth review](plan-review-4.md) it ran from 0 to 89%, lowest for a group of 12 and for groups of 100 and more. The credit is at most $2D$, so with $m$ equal early events a missing share of up to .44 ($m=9$), .34 (25) or .24 (100) can go unseen, where a normal interval covers .86, .89 and .91. With two early events it is .60, and .79. Spread doses with a rare outcome and two horizons show it: with a node risk of .03 + .06v the rule withholds 4 of 58 fits in which one node is silent, and the other 54, carried by two or three events at the other node, cover .83, as they do today. On the two laws 20 of 21 and 24 of 27 of the shown rest covered. (j) A few rows with loadings a little below a silent group and another risk: 80 rows at dose 1 (risk .03) and 14 at .82 (risk .5). The .8 lets an event there speak for the group. It shows 45 of 396 fits that the .9 alone withholds (.867); all 396 cover .929. Those rows hold less than a tenth of the side's $\sum\ell^2$, and their own variance enters $\hat V$. (k) A top group without a gap below it. With ten scores between .13 and .9 the rule shows 7 of 117 fits without an event among the high scores. Low doses spread so far that the high ones hold less than half of a side are the same case: with low scores to .5 it withholds nothing. Each of (b) to (e) and (h) to (k) gets a test that pins today's answer, and a line in the docs.
4. **What ends the row?** One table; section 5 refers to it.

| when | what is counted | the row stops, and goes back to section 2, when |
| --- | --- | --- |
| census (5.2), before the code is final | new withholdings among the first 400 fits of a registered gated cell that main shows. A new label removes no interval and is reported only | there are 5 or more (above 1%). **Met on 2026-12-28** by two hazard cells. The rule was kept on the evidence of the other laws (2.4), and the two cells are published red (5.2) |
| pilot (5.1), before the declaration | the averaged pass probability of a gated or loss cell | a cell is sent back for the second time |
| study (5.1) | the declared gates | a decision or loss gate is red. A red coverage gate or control is read as 5.1 says |

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `longitudinal/_structural_leverage.py:364` | the search for the directions that one value alone reads moves to `leverage` as `one_value_directions(design, weights, values)`. It returns $Q$ and $U_y$. `one_value_rows` stays, reads it, and returns what it returns today. `events_behind` stays where it is |
| 2 | `leverage` | new frozen `OutcomeRows`, one for each block: the `(m, p)` loadings $\eta$ in coefficient space, the `(k, p)` silent parts for the rows that have one, $w\max H$ (their quotient is $\ell$), the outcome codes and values, $\hat\sigma^2$, and the cause. `silent_variance(blocks, a)` finds the leading sets and top groups of each combination, nets over the blocks of a cause and returns $\hat V^s$. It takes combinations one at a time and costs one sort of the entries |
| 3 | `leverage:735` `DecidingDesign` | a field `outcomes: tuple[OutcomeRows, ...]` and the `(p, p)` form of the reported variance (2.2). New `silent_shares(a)`, and `withheld(a)`, which joins it with `unestimable_shares` |
| 4 | `leverage:861` `deciding_df`; `effect_curves.py:621` | read `withheld` in place of the comparison with `UNESTIMABLE_SHARE`. These are the only two readers |
| 5 | `leverage`, new predicate `silent_label(a)`, apart from `sparse`; its readers `estimators/base.py:2399`, `_summary/_estimates.py:207`, `effect_curves.py:652-656` | the label for $.01 < s \le .10$ with the reason `CONSTANT_OUTCOME_REASON`. `sparse_rows_note` (`leverage:916`) keeps its row count and gets a second sentence of its own, so no text gives a row count as the reason for a silent share. Both reasons show when both hold |
| 6 | `leverage:1480` `correct`, `correct_working_model` | take `outcomes=` and store it with the variance form of 2.2, for rows, clusters with `centring`, and `replicates` |
| 7 | `msm` | `outcome_rows(data, model, fits)` beside `cell_outcomes`, for the two callers of `read_constant_cells` (`msm.py:889`, `:1454`). `hazard.py:5250` builds its own, one for the walk: $\eta$ and the residuals from `walk_piece`, the silent parts from the arrays of `_walk_design` cell by cell, $\max H$ from `scored_nodes`. $p$ counts the coefficients of all causes there |
| 8 | `blip:782` `_corrected` | maps the stage-A entries through the block loading that the pieces take |
| 9 | `influence:6495` `msm_coefficients`, `:6774` `effect_modification_coefficients` | build the record from the covariate, the outcome in its own units and the received arm. `msm_coefficients` does not get the treatment today, so its caller (`targets/base.py:665`) passes it. For a continuous dose the received dose does not index the design: `estimators/tmle.py:11173` passes `observed_design` and `observed_weights` of the `MSMSet` as well, and the record reads those |
| 10 | `effect_curves.py`, `_corrected_scores` | the calibration columns; the risk and paired columns get a loading of 0 there, because X336 decides them. `SCORE_REASONS` (`:1532`) gets a reason of its own for a silent share, set by the share and not by the row count; today's text would say that fewer than 40 rows decide the estimate, with 92 of them |
| 11 | `_inference_status.py` | the text of `few_deciding_units_plugin` (`:1646`) gets a sentence of its own for projections and working models: the rows with the largest loadings share one outcome value. The sentence on X327's event count stays with structural nested means; `CONSTANT_OUTCOME_REASON` loses "structural nested mean" in its comment |
| 12 | `estimators/_memory.py:361` and the longitudinal estimate | the record's size: at most $2p + 2$ numbers for each entry |
| 13 | constants | `_WITHHELD_SHARE` and `_LABELLED_SHARE` move from `structural.py:973-984` to `leverage`, so there is one of each. The new `_LEADING_SHARE = .9`, `_NEAR_LEADING = .8`, `_TOP_GAP = .5` and `_TOP_SHARE = .5` sit beside them |
| 14 | `longitudinal/estimator.py:6968`, `_msm_estimates` | one corrected record for all causes of a walk also under replicate refits. A [patch](evidence-review/shared-record.patch) was tried: every estimate, standard error, status and count of six fits stayed the same to the bit |

A second status can meet the estimate: `constant_arm_cell_plugin` (point) and X345's `constant_node_plugin`. `precedent_status` decides, as today.

## 4. Tests

| test | fails when |
| --- | --- |
| $\eta_{ic}$ times the residual of its cell, summed over the cells, entries and blocks, equals the outcome part of the shipped first-order curve, for `LTMLE`, `SDR`, `IPSI`, hazard, blip, point `msm` and projection; for the survival and hazard fits with three nodes and two causes | an entry, a weight or a covariate is wrong; the hazard record reads `scored_nodes` |
| $\hat V^s$ and $s$ by hand on 12 rows and three blocks, one silent, one varying and one in which every outcome is the same value, with a row that is in the silent set and also reads a silent direction | a row counts twice; a block, a side, $\hat\sigma^2$, the excess or the noise is wrong |
| 12 modifiers and 8 events, risk the same for all: the regimen coefficient is shown | the whole row counts |
| a hazard fit of 15 nodes with a dense group in which some nodes are silent by chance: shown. The same with the silent node last and carrying half of the variance: withheld | no netting; netting without regard to the weights |
| two nodes, 40 thin rows with more events at node 1 than the block's share and none at node 2: withheld | no cap on the excess |
| a silent group of 500 rows: shown; of 12 rows: withheld | the rule of three |
| a normal outcome of SD 1 with two decimals on a lognormal modifier: shown | the 5% condition |
| the group law, one constant and one varying draw, for each of: `LTMLE`, `SDR`, `IPSI`, survival, competing risks, hazard, blip, blip with censoring, point `msm`, projection, DR-TMLE projection, score calibration | a route does not pass the record |
| the dose law with 40 and 80 high doses, the same routes | the leading set is dropped, or an event count takes its place |
| a silent node 2 with events at node 1, 24 high doses: withheld | blocks are summed |
| an interaction: one side silent, the other not: withheld | the sides are read together |
| one event in the row with the smallest inverse weight, and in the row with the smallest survey weight: shown | a weight stays in $\ell$ |
| the confounded law of 5.1, one draw at 4,000 rows: shown for both coefficients | the same |
| a normal outcome with one row holding .95 of a side: shown; a cost of 0 in that row: withheld | the condition on the set's size |
| a thin group of 24 with X in the model and its one event in the row of smallest loading: shown | the .8 is dropped |
| a score with 24 high values, low ones to .15 and a risk of .4 there, seeds 7 and 16 of the [second independent review](independent-plan-review-2.md): withheld | no separated top group |
| 48 high doses, the others to .3, risk .03 + .06v, one draw without an event at the high doses and one with: withheld, shown. The same with survey weights and with clusters | the same; the group is not checked for one value |
| a top group of two entries, one that holds .45 of the side, one below a ratio of .55, and one that varies: no change of the decision | the conditions of the top group |
| two of the 48 high doses at 2, one draw without an event: withheld. A score with four levels, as in the [third independent review](independent-plan-review-3.md) | the first gap alone |
| score levels in the ratio 10 to 5 to -1, and a top group with exactly half of a side, in several row orders and units: one decision | the tolerance is removed |
| a silent top group with events in the rest of the leading set: $S$, $E$ and $D$ by hand | the group's entries count in both |
| two arms of a score with one event each, in the row next to the cut of .8: the decision with the fitted weights | the loading is rebuilt with a weight of 2 |
| $v - vh$ in a fit with two horizons: the rounding cut goes by the coefficients | the cut goes by the cells |
| 30 doses with ties at $.8\,\ell_0$: the same set for any row order | ties are split |
| `IPSI` at odds .5 and 2, the coefficient of the regimen: $\ell$ is $\eta$ over $wH$ and not the sum of $h\varphi^\top g$, which cancels | the weights are dropped by cell |
| an average with a silent thin cell: the share by hand, no leading set silent | the silent rows are dropped |
| a yes/no silent group under an identity link in a pooled point model | $\hat\sigma^2$ is the model variance |
| a group constant at 4 on a score of 1 to 5, and at an interior value under a log link | only the ends of the range count |
| one arm constant in a projection, the other varying: withheld; swap the arms: the same | the design pools the arms |
| shares .005, .05 and .15: shown, labelled, withheld | a cut moves |
| a contrast in which two silent loadings cancel is shown, and one in which they add is withheld | the inputs' statuses decide |
| a contrast without outcome terms keeps its interval | $\hat V$ holds the outcome terms only |
| $s$ of .05: the note, the summary and the curve name the silent rows and no row count; with few rows too, both | one predicate for both labels |
| a clustered fit, a replicate design with and without refits, a jackknife: $\hat V$ is the variance of 2.2 | the row form is used |
| a competing event is not an event of the cause, and shows the outcome 0 of the later nodes at its own node | the outcome of the entry |
| two horizons on one panel: the same row counts once at a node | entries go by cell |
| a row of weight 0 with another value changes nothing; a row that was censored is no entry | the masks |
| scale the outcome by 1e-6 and 1e6, and shift it: the same decisions | the units enter |
| rows permuted, terms rescaled: the same decisions | the rank test |
| repeats: withheld in 1 of 3 splits | the median |
| save, load, `contrast()` | the record is not stored |
| a hazard fit with two causes and a group without an event of one: the difference of the two group coefficients is withheld, and their sum | $\ell$ reads the plan's weight, which cancels |
| the walk's map applied to $\varphi^\top g$ equals $\eta$, for one cause, a difference of causes, and a group by horizon with two horizons | a sign or an index of $A$ |
| a hazard fit whose early node is silent only through the outcomes of the last node: the cells of `cell_outcomes` are read | rows with an earlier event are left out |
| replicate refits, a contrast of two causes: it has one record, and the silent one is withheld | code row 14 is missing |
| a continuous dose, 24 thin rows, no row at a node of the grid: withheld without an event, shown with one | the grid is read |
| a score with 24 high values, difference scale: no event, one arm without an event, both arms with one. Status, support and the reason text of each | the score route; the reason names the row count |
| the same score on the log-ratio scale: `separation_suspected` | the order of the checks |
| two rows of one cluster with loadings 1 and -1, and 1 and 1: $\hat V^s$ is that of two rows in both | the text and the code part ways |
| a contrast of two separate fits: the worse of the two statuses | the fallback |
| the misses (b) to (e) and (h) to (k) of 2a (3), asserted as they are | the docs and the code part ways |
| every estimate and standard error equals main's to the bit on the fits above | the row changes a number |
| the SNMM decisions of `test_structural_few_rows.py` unchanged | the shared helper moved them |
| memory prediction above the measured peak at $n$ = 100,000, $p$ = 8, three nodes | item 12 |

The three tests that pin the limits today, `test_a_model_that_pools_the_constant_cell_is_not_withheld` and its neighbours in `tests/unit/test_working_model_constant_cells.py`, stay: they test `constant_cells` alone.

## 5. Studies

### 5.1 New study `working-model-few-events`

One split of five folds unless noted, GLM nuisances with the terms of the law. Treatment is assigned at random in equal numbers within the thin rows, by node, and its probabilities are declared to the fit. So the decision of the rule can be told from the data without the rule. The thin rows are drawn apart from the outcome's noise. High doses are uniform on .9 to 1 and the others on 0 to .02, unless a cell says otherwise.

| cell | fit and law | gates |
| --- | --- | --- |
| `ltmle_group` | `LTMLE(msm=)`, cost, P(cost) .05 in 40 thin rows and .5 elsewhere, n = 600 | decision, coverage, control |
| `ltmle_dose` | the same, yes/no outcome, 40 high doses, risk .3 to .05 | decision, coverage, control |
| `ltmle_large_dose` | the same, 60 high doses, risk .3 to .03 | decision, coverage, control |
| `sdr_dose`, `ipsi_dose` | `SDR(msm=)` on the law of `ltmle_dose`; `IPSI(msm=)` at odds .5 and 2 on that law with 24 high doses, model 1, d, v | decision, coverage, control |
| `survival_dose` | `LTMLE(msm=)` on two event nodes, 40 high doses, node risk .25 to .05, n = 1,000 | decision, coverage, control |
| `survival_late` | the same, 24 high doses, node risk .15, falling to .05 with the dose at node 2 only | decision, coverage, control |
| `survival_early` | the same, 40 thin rows, node 1 risk .2 in the group and .05 elsewhere, node 2 risk .1 for all | decision, silent limit .45. Coverage and control reported |
| `hazard_dose` | the hazard fit on the law of `survival_dose`, in sample | decision, coverage, control |
| `hazard_causes` | the hazard fit with two causes, two nodes, 40 thin rows, node risk .25 of each cause, that of the first .05 in the group, n = 1,000, in sample. The difference of the two group coefficients | decision. Coverage and control reported |
| `blip_group` | `BlipProjection`, node 2, V and a continuous feature, a cost uniform on .5 to 1.5, its probability .1 and .9 by arm in the group and .3 and .5 elsewhere, 24 thin rows | decision, coverage, control |
| `point_group`, `point_dose` | point `msm` on A, V and X, yes/no outcome, 24 thin rows or 24 high doses, risk .05 there against .5 or .3 | decision, coverage, control |
| `projection_group` | `effect_modification` on V and X, yes/no, risks .9 and .1 by arm in the group and .5 and .3 elsewhere, 24 thin rows | decision, coverage, control |
| `continuous_dose` | point `msm`, linear in a dose uniform on 0 to 1 and in the group, over the doses .1 to .9; 24 thin rows, risk .05 against .35, n = 600 | decision, coverage, control |
| `score_slope` | `assess_score()` with an external score, difference scale, 24 high scores among 2,000 rows, risk .02 untreated and .12 treated there, .4 elsewhere. The calibration slope | decision, coverage, control |
| `score_spread` | `score_slope` with low scores to .13 and a risk of .05 there | decision, coverage, control |
| `dose_spread` | `LTMLE(msm=)`, two nodes, yes/no outcome, 48 doses of .9 to 1 among 2,000 rows, the others uniform on 0 to .3, risk .03 + .06v | decision, coverage, control |
| `clustered_dose`, `weighted_dose` | `point_dose` with its 24 high doses in 12 clusters that share a normal effect with correlation .5 on the scale of the outcome's threshold, so the risks stay as they are; with weights of log SD .5 | decision, coverage, control |
| `loss_confounded` | `LTMLE(msm=)`, X normal, L = .5X + noise, logit P(A1) = X, logit P(A2) = L + A1 - .5, risk .02 exp(.5L), a modifier of prevalence .5, n = 4,000, fitted treatment models | loss, limit 1%. Coverage reported |
| `loss_terms` | `LTMLE(msm=)` on d and 10 binary modifiers of prevalence .2, risk 3%, n = 1,000 | loss of d and of the first modifier, limit 12%. Coverage reported |
| `loss_nodes` | the hazard fit on 20 nodes of risk .5%, treatment kept with probability .98 at each node, a modifier of prevalence .3, n = 1,000, in sample | loss of d and v, limit 10%. Coverage reported |
| `hazard_140`, `competing_200` (rev 10) | the laws of `rows_hazard` and `rows_competing` of `projection-thin-cells` with 140 and 200 thin rows, under new names and seed codes | those of that study, unchanged: coverage in [.94, .97], SE ratio in [.93, 1.07], width of the intercept, at most 1% of attempts withheld |
| `hazard_60_low` (rev 10) | the hazard law with 60 thin rows and a log odds of -.8 for V at every visit | reported: withheld share, coverage today and kept |
| `average` | `LTMLE(msm=)`, risk .05, three binary modifiers and their products | reported: withheld, labelled and shown rates, and their coverage |
| `cost_12` | `ltmle_group` with 12 thin rows, P .1 | reported: the limit of 2.5 |

- **Decision gate.** *The deciding rows* are, for each node, the thin rows at risk there that follow a declared regimen; for `ipsi_dose` all thin rows; for `projection_group` the thin rows of each arm; for `score_slope` and `score_spread` the high scores of each arm; for `continuous_dose` the thin rows with a dose in the range; for `hazard_causes` the thin rows at each node for each cause; for `blip_group` the thin rows of each arm of node 2. A fit is *silent* when one of these sets has one value. In `ipsi_dose` it is *either way* when it is not silent but the thin rows on mixed treatment paths are, whose loading is the larger by the declared probabilities. All other fits *vary*. The study reports the either-way fits. The pilot, the declaration and the report use this one definition. Two gates: the exact 99% lower limit of the withheld share among silent fits is at least .98, or .85 in `survival_late`, `survival_dose`, `hazard_dose`, `hazard_causes` and `score_spread`, where netting may show a silent node or arm, and .45 in `survival_early`; and the exact 99% upper limit of the withheld share among varying fits is at most 1%. The intercept is withheld in at most 1% of the fits (exact 99% limit); in the dose cells it reads the thin rows a little, through the slope it shares. At least 5% of the returned fits are silent and 5% vary. The first gate reads the first 1,500 silent fits that main shows (500 in `survival_early`), the second the first 8,000 varying ones (3,000 in `survival_early` and `hazard_causes`).
- **Coverage gate.** The exact 99% interval of the shown coverage has its lower limit at .94 or above: 9,461 of 10,000. It reads the first 10,000 fits that the new rule shows, in the order of the replicate keys. No upper limit: the shown fits are the ones with an event, so they run wide.
- **Control.** Main's rule: the 99% upper limit of the coverage of the first 10,000 fits that main shows, whatever the new rule says of them, is below .95, at most 9,442 of 10,000. Coverage, control and decision each have a fixed sample of their own from one stream, so each limit is an exact binomial one.
- **Loss gate.** The exact 99% upper limit of the share of today's shown intervals that the rule withholds is at most the cell's limit, for each coefficient named.
- **Sizes and laws at the declaration (rev 12).** `hazard_140` and `competing_200` have 60,000 kept fits each, from pilots of 20,000 and 10,000 fits. The second pilot was stopped at half its plan, because its predicted misses, averaged over the pilot's error, are .002 against the .05 that the rule of sizes allows. `blip_group` has a cost uniform on .9 to 1.1 and `loss_confounded` twice the confounding of the first draft ([design review](design-review.md)). The predicted misses of all gates sum to .015.
- **Red reading, declared before the run.** A red decision gate points at the entries or the leading set, a red coverage gate at the reference of few rows, a red control at a law that cannot show the defect, a red loss gate at a weight left in $\ell$ (`loss_confounded`), at whole rows in place of parts (`loss_terms`) or at the netting (`loss_nodes`), a red `survival_early` at the cap, a red `score_spread` or `dose_spread` at the separated top group, and a red `hazard_causes` at the walk's map. None moves a cut, a law, a size or a seed.
- **Comparator.** None. No package gives this rule for a targeted projection.

**Sizes.** Attempts run until every sample of the cell is full: 10,000 shown fits in each cell with a coverage gate or a report, 2,000 in each loss cell, and the samples of the decision gate, with at least 4,000 shown fits, in `survival_early` and `hazard_causes`. A coverage gate passes with probability .964 at a true .950, .9994 at .953 and above .9999 at .955. A control passes with .964 at .940 and .9999 at .935. In the probes, which run in sample with the treatment models fitted, today's intervals and the kept ones of each gated cell covered:

| cell | today | kept |
| --- | --- | --- |
| `ltmle_group`, `ltmle_dose`, `ltmle_large_dose` | .904, .800, .900 | .978, .994, .981 |
| `sdr_dose`, `ipsi_dose` | .806, .828 | .975, 1.000 |
| `survival_dose`, `survival_late`, `hazard_dose` | .854, .908, .904 | .981, .990, .990 |
| `blip_group` | .915 | .966 |
| `point_group`, `point_dose`, `projection_group` | .819, .776, .910 | .999, .995, .990 |
| `score_spread` (five folds), `dose_spread` | .858, .863 | 1.000, .976 |
| `continuous_dose`, `score_slope` (five folds) | .792, .807 | .997, 1.000 |
| `clustered_dose`, `weighted_dose` (as `LTMLE`) | .666, .720 | .992, .988 |

At those rates the coverage and control gates of all 18 cells pass jointly with probability above .99.

**Decision gates.** Of 1,500 silent fits the limit of .98 allows 16 misses, and that of .85 allows 189. Of 8,000 varying fits the limit allows 57, of 3,000 it allows 16. Averaged over a pilot of half the size (Jeffreys prior), the silent gate at .98 passes with .987 after 2 misses in 750, and the varying one with .995 after 14 in 4,000. The probes had no miss on any one-node cell of the study, and the varying gate no miss at all. The limit of .85 passes with above .99 at the 1% to 7% of silent fits shown in the probes; `hazard_causes` withheld 159 of 160 and `score_spread` 403 of 414. `survival_early` withheld 61 of 88, and at that rate its limit of .45, which allows 245 of 500, passes with above .99; without the cap it withheld 12 of 44 in the [third review](plan-review-3.md). All of these enter the joint probability. The loss cells stood in the probes at 0 of 500 (`loss_confounded`, both coefficients), 18 of 499 for d and 26 of 472 for the modifier (`loss_terms`), and 0 of 300 for d and 16 of 300 for v (`loss_nodes`). At those rates each passes with probability above .99. Whole rows in place of parts would put `loss_terms` near 46%, and no netting `loss_nodes` near 75%.

**Pilot before the declaration.** Half of every sample, on excluded seeds, and all 2,000 in each loss cell. The design test computes each cell's pass probability averaged over the pilot's error, and the joint one. A gated cell goes on when its own is at least .95, which means a pilot coverage of .952 or more and a control of .937 or less. A cell with a true .957 is sent back in 5% of pilots, one with .960 in under 1%, and a control with a true .930 in 2%. A loss cell goes on by the same rule. A cell that is sent back goes to the design review for its law, or to section 2 when its kept coverage is the reason. The misses of all cells may sum to .10 at most.

**The two larger hazard cells (rev 10).** Pilot of 20,000 fits each, on seeds outside every published stream. The kept count is the smallest of 60,000, 100,000 and 160,000 at which the predicted probability of passing all gates of the cell, averaged over the pilot's error, is at least .95; its miss enters the sum of .10. A cell that reaches .95 at none of them is published as reported, and its size, law and bands do not move. A red gate in the declared run is published red with an owner row. First draws of the author and the fifth review, pooled, cover .956 and .947 (V, A V at 140, 3,600 fits) and .947, .943, .950, .950 (V_1, a_V_1, V_2, a_V_2 at 200, 1,700 fits). A gate of 60,000 fits passes with probability .30 at a true .942, .71 at .943 and .95 at .944, so the pilot decides. Budget: 7.5 CPU-hours for the pilot, 22 to 60 for the run, 1 for `hazard_60_low`.

**The floor of 5% silent fits** is computed from each law and not from the pilot: the chance that a set of the assigned size has no event. The lowest are `dose_spread`, 11%, `survival_early`, 16%, and `ipsi_dose` and the other cells of 24 doses, 22%. The lowest share of varying fits is that of `score_slope`, 17%.

**Budget.** The probes ran at .03 to .35 s a fit. A shown fit needs 1.1 to 2.6 attempts, and 5 to 6 in `score_slope` and `score_spread`. About 440,000 fits, 26 CPU-hours, and 13 for the pilot. It shards by replicate key. A Python run, placed by `guide/studies.md`.

### 5.2 Registered studies on the changed path

No estimate or standard error moves, so a study can only change where the rule withholds or labels a fit. An unrounded normal outcome has no silent leading set, and no new withholding.

| study | judgement |
| --- | --- |
| `projection-thin-cells` | **targeted rerun of `rows_hazard` and `rows_competing`, reason: invalidated** (the census is a probe that projects a failed `withheld` verdict). The other cells stand and take the `recorded-before` row: no new withholding in 2,000 attempts of `rows_binary`, 1,000 of `packed_ratio` and 400 of `dense_hazard` |
| `replicate-thin-projections`, `few-cluster-longitudinal-msm`, `hazard-msm`, `blip-projection`, `blip-projection-ladder`, `projection-evidence`, `projection-methods`, `projection-compositions`, `conditional-projection`, `ltmle_msm`, `tmle3_msm`, `tmle3_stratified_msm`, `lmtp_ltmle_msm` | expected to stand: many rows and events behind each gated estimate |
| `score_assessment`, `score_assessment_compositions` | census: the calibration rows of the yes/no cells |
| X336's new study | the same census |
| `snmm-few-rows` | unaffected: the moved helper returns the same numbers |

**Census**, before the code is final: in the order of the study's own seeds, until main has shown 400 intervals of each gated estimate of a cell with a discrete outcome, counting new withholdings, and labels apart. The stop is the first line of the table in 2a, question 4. A study that the rule moves without a verdict at risk gets its `recorded-before` row.

**Outcome of the census, 2026-12-28** (results, section 10). The stop was met. Among the first 400 shown intervals of each coefficient the rule withholds 39 of `a_V` in `rows_hazard`, and 40 of `a_V_1`, 48 of `a_V_2`, 3 of `V_1` and 6 of `V_2` in `rows_competing`. All other census cells, the score cells included, have none.

*Why, and what it does not show.* The cells have 60 thin rows, four visits and a held treatment, so about 24 thin rows are treated, and at some visit none of them has an event. The intervals of these cells are right today: in 3,000 fits of `rows_hazard` all intervals of `a_V` cover .951. The 243 that the rule withholds cover .868, but that is selection and no defect. They are the samples with few events, their estimates are low, and their standard error is as long as in the others (ratio 1.01). With the true standard deviation in its place they cover .860. For `a_V_2` of `rows_competing` the figures are .807, 1.13 and .790. On the laws of 2.1 it is otherwise: there the standard error of the withheld fits is .44 to .83 of that of the kept ones, and the true standard deviation brings their coverage to .87 to 1.00 (results, section 10). So the rule is conservative in these two cells, and its reason is the other laws. It stays, because the data do not tell these fits from those of the early laws, and no other cut or rate tried does (2.4).

*What it costs* is in section 1. In `rows_hazard` 4.9% of all fits show an interval that misses today, and 3.9% with the rule. For that the user loses 211 intervals that cover and 32 that miss in 3,000 fits.

**What happens to the two cells.**

1. Both stay as they are: names, laws, seed codes, 60 thin rows, sizes and gates. They are run again as a targeted rerun with its record (`method-benchmarking.md`), all their keys, and the other rows are inherited.
2. They are expected to read red, and this is declared before the run: `withheld` for certain. It counts attempts, so it covers the rows of V, V_1 and V_2 too. The SE ratio of `a_V_2` may follow (1.10 in the 779 kept draws, against 1.07). The diagnosis is "no defect, a finite-sample limit". The study becomes `reporting`, with an owner row in the roadmap that says that the rule withholds there by design. No size, law or band moves.
3. The page of the study says that a kept fit shows every interval, so the coverage at 60 rows is conditional on that, and gives beside it the share of attempts lost and the coverage under main's rule.
4. The evidence rows for V in `rows_hazard` and V_1 and V_2 in `rows_competing` (`support_dispositions.py:154-155`) no longer pass at 60 rows. After the run the hazard projection cites the new cells of 5.1 at 140 and 200 rows, if they pass, and its claim starts at those counts. If they do not pass, the label follows the evidence that is left.

Budget: 160,000 fits at .37 CPU-seconds and 60,000 at .97, 33 CPU-hours.

## 6. Plots and assessment

No result class, engine, estimator, target, estimand, method, status or support-key value is added. So there is no new sweep kind and no new entry in the plot result matrix.

| operation | answer |
| --- | --- |
| forest, influence and regimen plots | unchanged: a withheld estimate draws as a point, the path of `few_deciding_units_plugin`. One test on a point `msm` |
| effect curve plot | withheld points already leave a gap; test with a constant group and with a dose |
| simultaneous bands and joint test | section 2a |
| `refute`, `simulate`, placebo and subset refits | unchanged, they read estimates |
| omitted-variable bounds, truncation curve and other operations that read a standard error | they refuse or replay a withheld coefficient today; one test each on a new withheld fit |
| validation tools for learners | unchanged: they read no status |

## 7. Docs

- `docs/technical-reference/inference.md`, "Leverage of a projection coefficient": the rule, the entry table, the known misses, the costs of section 1, and the text on silent cells (966-993). The definitions stay in one place: `structural-dynamic-effects.md`, "Rare events and constant cells", links to it for what the two share.
- `docs/technical-reference/msm-projections.md`, `conditional-effects.md`, `longitudinal-tmle.md`, `scope-and-refusals.md`, `evidence.md`.
- `docs/user-guide/conditional-effects.md` and `longitudinal-plans.md`: one sentence each on a thin group without an event, and what to do. For a hazard fit over several visits: use fewer visits or wider intervals, a coarser group, or read the point estimate.
- The cost over several visits (section 1, the line of rev 10) stands in the rule's section of `inference.md`, the hazard part of `msm-projections.md`, `scope-and-refusals.md` and the pages of both studies. They say that good intervals are lost, and do not cite the coverage of the withheld set as proof of a defect.
- `docs/roadmap.md`: the owner row of the two red cells.
- `docs/roadmap.md` F41: the paragraph "A model with more cells than terms pools them ... no check reads it" and the kept claim on pooled coefficients. The claim narrows to whole-sample means over a constant stratum. F44 gains the limits of 2.5.
- A page for the study under `method-evidence/`, `tests/docs_map.py`, `tests/tiers.py`, `tests/canonical/recorded-before.md`.
- `python -m tests.docs_impact` and `nox -s docs`.

## 8. Order of work and dependencies

1. **X336 (PR 1333) and X327 are on main.** The row starts from main. It edits `correct`, `DecidingDesign` and `_corrected_scores`, which X336 rewrote.
2. Move the shared helpers (code 1 and 13), with the SNMM tests green.
3. The record and the rule, with the sum test of section 4 first on each route: longitudinal, hazard, blip, point, score. The score route and the continuous dose are probed (results, section 5).
4. The census of 5.2 (done). The rerun of the two cells of `projection-thin-cells` runs beside the new study.
5. Implementation review, then the independent review of the finished change.
6. Pilot, design review, declaration, run, registration, docs review, one PR.

**X338** does not have to wait for this row, nor this row for it, or for X340. X338 adds `bound_ratio` and `omitted_curve` in `_msm_estimates` and the status `truncated_cumulative_plugin`. This row changes what `DecidingDesign` holds and does not touch `_msm_estimates`. They meet in the callers in `msm`, `blip` and `hazard`, as added arguments. Whichever merges second takes main and adds one test with a clipped and silent coefficient, whose status `precedent_status` decides. While X338 waits for X340, this row goes first.

**X345** waits for X336 and X337. It meets this row at the constant regimen, at the saturated point model, and in `calibration` (`effect_curves.py`), which both edit beside code row 10. Its status is set before, by its own rule, and precedence decides. Neither waits for the other. The second one to merge takes main, runs the other's tests, and adds one on a score with a constant arm and a silent calibration group.

## 9. Open questions

None needs an answer before the code. Two choices are worth stating. First, the row covers point fits, which the scope named as an open point: the gap there is as large, and the code is the same. Second, the cuts of $s$ are X327's and were not tuned here. The .9 and .8 of the leading set, the two .5 of the top group and the noise bound of the netting are new. They were chosen on the probe laws, and the study checks them on other sizes and on loss cells.
