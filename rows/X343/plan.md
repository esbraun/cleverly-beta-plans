# X343 plan: no interval for a working-model estimate that rows of one outcome value decide

Rev 2, 2026-12-27

Code is cited at cleverly-tmle `018cb821`, the head of PR 1333 (X336), because this row is built on it. `leverage` is `src/cleverly/inference/_projection_leverage.py`, `influence` is `src/cleverly/inference/influence.py`, `msm`, `blip` and `hazard` are in `src/cleverly/longitudinal/`. Numbers are in [probes/results.md](probes/results.md).

**In short.** When the rows that decide a coefficient all have the same outcome, the data show no noise there and the standard error leaves it out. X327 closed this for structural nested means. This row closes it for every working-model and projection coefficient. At each node it asks whether the rows with the largest loadings on either side share one outcome value, and it withholds the interval when more than a tenth of the variance would lie in such rows. The defect is wider than the scope says: it also hits point fits, `SDR`, `IPSI`, survival and hazard fits, blips, yes/no outcomes, and continuous modifiers with a few high values. Where the deciding rows share one value, today's intervals covered 0 to .86 on eight laws. No estimate and no shown standard error changes.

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
3. Both hold for `LTMLE(msm=)`, `SDR(msm=)` and `IPSI(msm=)`, `LTMLE(survival_model="hazard", msm=)`, `BlipProjection`, point `msm`, `effect_modification` projections of every point estimator, and the calibration coefficients of `assess_score()`. They hold for every outcome type and link, and for contrasts, curve points and groups of these.

**Changes for a user.** Good intervals are lost with the bad ones. The rule sees that no noise was observed, not whether the interval misses.

| who | what disappears | how it covered |
| --- | --- | --- |
| a thin group, no event among the rows that follow a regimen | 44% to 54% of the intervals shown today with 12 rows and an event probability of .1 | .57 to .78, a score .94 |
| a survival fit with a thin group or few high doses | a node without an event is enough: 40% with 40 high doses, 60% to 72% with 24 | .68 to .87. A group of 24: .96 to 1.00 |
| an interaction of a thin group with the regimen | one side without an event is enough: 67% to 86% | .94 to 1.00 |
| a projection of an effect on a thin group | one arm without an event is enough: 31% with 24 rows | .88 |
| an average over many modifiers of a rare outcome | 4% to 39% | .73 to .91 |
| a dense, confounded fit | none at a risk of 2% and 1,000 rows or more; 7% at 1% | .91 |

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

Entries of weight 0 are left out. For a hazard fit $\eta$ comes from the solved design of `walk_piece` (`hazard.py:4245`), which is $P_t - A_{t}$ and not the plan's weight $q/(gG)$ that `scored_nodes` holds. A coefficient of cause $j$ then has one loading for the residual of its own cause and one for each competing cause. For the other longitudinal fits `scored_nodes` (`longitudinal/sequential.py:1319`) gives the rows and $H$.

**Leading rows.** The weights are taken out of the loading:

$$\ell_{it} = \frac{\eta_{it}}{w_i \max_c H^c_{it}} .$$

For a row that follows one regimen this is $h\,\varphi^\top g$. For the hazard fit it is $\sum_c h_{ic} H^c_{it}\varphi_{ic}^\top g/\max_c H^c_{it}$ with the plan's weight, the same for every cause. In each block take the entries with $\ell > 0$ and those with $\ell < 0$ apart. On each side the leading set is the smallest set of largest $|\ell|$, ties together, that holds .9 of that side's $\sum \ell^2$. It is **silent** when all its outcomes are one value, and that value is held by at least two entries of the block.

- *Why without the weights.* The set answers one question: did the outcome vary where the estimate looks? An event answers it whatever its weight. With the weights in, an event in a row of low weight does not count, and dense confounded fits lose good intervals (2.4).
- *Why by side.* Rows that push an estimate up and rows that push it down are two samples: a group and the rest, or two arms. Events in one say nothing about the noise of the other.
- *Why by block.* An event at an early node says nothing about a later one.
- *Why two entries.* One row alone always has one value. With a normal outcome its value is no atom, and the leverage correction handles it. For two values, or a cost with zeros, the value is an atom.
- Loadings below $10^{-9}$ of the block's largest count as 0.

**Silent rows.** A row is also silent when its design row $\varphi_{ic}$ reads a direction that only rows of its outcome value read (`one_value_rows`, which exists). For a projection of a contrast the design is the basis times each arm's indicator. This finds the thin cells of an average, which no leading set shows.

**The share.** Let $\eta^s_{it}$ be $\eta_{it}$ for an entry of a silent leading set, and for any other entry the part of $\eta_{it}$ over its silent cells, at the block that shows their final outcome. Let $\hat\sigma^2_t$ be the mean squared outcome residual over the entries of the block. The variance that the estimate leaves out is about

$$\hat V^s(a) = n^{-2}\sum_t \hat\sigma_t^2 \sum_i (\eta^s_{it})^2, \qquad s = \frac{\hat V^s}{\hat V^s + \hat V},$$

with $\hat V$ the reported variance. **$s > .10$ withholds, $.01 < s \le .10$ takes the label.** A missing share $s$ shortens the standard error by $\sqrt{1-s}$, so a 95% interval covers .944 at .05 and .937 at .10. $\hat V^s$ is an approximation: the residual of a row is taken as the same over the cells it enters, and pooled over the block.

$\hat\sigma^2_t$ is pooled and never the model variance $\bar Q(1-\bar Q)$ of a yes/no outcome. That is near 0 exactly where no event was seen, so it would give silent rows a share of 0.

A combination that cancels the outcome terms has $\hat V^s \approx 0$ against the projection's own spread in $\hat V$, so it needs no guard. When every outcome is one value, $\hat\sigma^2_t = 0$ and $s = 0$; `constant_cells` withholds that fit today.

**Clusters and replicate weights.** Leading sets and $\hat V^s$ go by rows: the question is whether any outcome differs. With outcomes correlated inside a cluster $\hat V^s$ is too small, never too large. $\hat V$ is the quadratic form of the variance that the fit reports, from the corrected curve: over clusters with the centring mass when it has them, and `replicate_covariance` of the curve under a replicate design. A jackknife or a design whose replicates are refitted has its reported variance only later, so there the linearized form of the corrected curve stands in (`linearized`, which exists).

**Repeats.** One split that withholds withholds the estimate, as the smallest count does today.

### 2.3 Which part finds what

| input | leading set | silent rows |
| --- | --- | --- |
| a group without an event, 12 to 40 rows | finds it | finds it |
| high doses without an event, any number, the others near 0 | finds it | misses it: every dose reads the slope a little |
| an average over many cells, some silent | misses it | measures the share |

The leading set separates exactly. On eight laws, 200 draws each, with groups, doses, two survival panels and a hazard fit, the rule withheld all 559 fits in which the thin rows of some node had one value. It withheld none of the 880 whose rows varied, also after the lowest quarter of the doses was dropped. The other 158, whose only events sat in that quarter, went either way (42 withheld).

### 2.4 Alternatives rejected

| rule | why not |
| --- | --- |
| X327's count, $e<1/2$, with $e$ the share of $\eta^2$ on events times $(\sum\eta^2)^2/\sum\eta^4$ | $\eta$ holds the squared inverse weight. On dense confounded fits it withheld 16% (risk 2%, 4,000 rows) to 71% (1%, 1,000), covering as well as the rest. It also misses a dose group of more than about 30 rows, because the low doses add events |
| the leading set of $\eta$, or of $w\ell$ | the same loss, smaller. With survey weights of log SD .5, 105 of 200 withheld in place of 79 on `k40` |
| both sides together | misses an interaction and one arm of a projection |
| the share held by the set at .8 or .95 in place of .9 | at .8 the fits it adds are mostly good: on a rare outcome and a lognormal modifier 51 more withheld, all covering. At .95 it shows bad ones: on the same law 41 more shown, .88. The laws of a thin group do not depend on it |
| withhold at any loading on a silent direction, as `constant_cells` does | it withholds 241 of 300 average effects that cover .938. The share keeps 184 at .962 |
| extend `constant_cells` to every outcome value, no more | misses every dose law, and point fits |
| the working variance of the fluctuation pieces as the denominator of $s$ | `SDR` and `IPSI` have one piece for the whole transform. The decisions differ in at most 5% of the draws for a thin group |
| a cut of .20 for $s$ | in the probes 149 fits with $s$ between .1 and .2 covered .946, but an average reached .85 there. The theory gives .92 at .20 and .937 at .10. The cut stays X327's, fixed before the probes |

### 2.5 Where the kept intervals are not .95

| case | today | kept | what the user reads |
| --- | --- | --- | --- |
| 12 rows, cost or yes/no, in sample, `LTMLE` | .46 to .89 | .88 to .95 | `sparse_arm_plugin`: few rows decide it |
| 12 rows, `SDR` | .52 to .65 | .86 to .89 | the same |
| 24 rows, cost, high doses | .69 to .81 | .89 to .94 | the same |
| a lognormal modifier with log SD 1.5, a yes/no outcome | .83 to .87 | .90 to .98 | the same; a normal outcome covers .84 there, so the rest is not this defect |
| 24 rows and more, the other laws | .70 to .94 | .94 to 1.00 | the same |

The rest is skewness and the few rows themselves, which F44 holds.

## 2a. Four questions

1. **Can it work at all?** Yes. A rule that knows which fits have thin rows of one value is matched exactly on eight laws (2.3), and what it keeps covers .96 to 1.00 there.
2. **Which routes reach the code?**

| route | handling |
| --- | --- |
| in sample, cross-fitted | covered; both run |
| repeats | covered, section 2.2; test |
| clusters, weights, rows of weight 0 | covered; tests. Probed: the decisions of a weighted and a clustered fit are those of the plain one (results, section 6) |
| replicate weights, jackknife | covered, section 2.2: $\hat V$ is the replicate form of the curve, or its linearized form when the replicates are refitted; test for each |
| `contrast()`, `effect_curve()`, groups | covered: they read the same `DecidingDesign` with their own combination |
| joint test and simultaneous band | unchanged code: they refuse or leave out a withheld coefficient today; test |
| several horizons, repeated outcomes, competing causes | covered, blocks by node and cause; tests |
| incremental and stochastic regimens | covered: a row that enters several cells has one $\ell$; probed for `IPSI`, test for both |
| `BlipProjection` with a pre-node stage | covered: the stage-A weights carry the retention; test |
| fold and stratum targeting of point fits | flags read all rows. An arm that is constant in one fold only is chance |
| DR-TMLE, C-TMLE and CV-TMLE projections | covered: they share `effect_modification_coefficients` |
| saved results | the record is stored with the design; a loaded result answers `contrast()` |
| refits of refuters and the ordinary bootstrap | read estimates, no status |
| truncation replay | builds the coefficients again, so it takes the rule; test |
| the parametric g-formula | untouched, run once (section 1) |

3. **Which input would break the rule?** (a) A single event among many silent rows: the set varies, the variance is read from one event, and the interval is shown. That is a few-events problem and not this one; the kept rows of 2.5 hold it. (b) A group read only through a product, such as V times X without V (`nomain`), kept 18 of 164, .94. (c) A direction read together by an all-0 and an all-1 cell. (d) High doses among doses spread evenly to .1 (`dose1`): kept .93. (e) An event only among the lowest loadings of the group: either way (2.3). (f) An average with $s$ near .10. (g) A heavy confounded fit with a rare outcome: 7% withheld at 1% and 1,000 rows. Each of (b) to (e) gets a test that pins today's answer, and a line in the docs.
4. **What ends the row?** If the pilot sends a gated cell back twice (5.1), if the rule withholds more than 1% of the fits of the confounded cell, or if the census of 5.2 finds a registered gated cell in which the rule withholds more than 1% of the fits, stop and return to section 2.

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `longitudinal/_structural_leverage.py:364` | `one_value_rows` moves to `leverage`, and the structural module imports it. `events_behind` stays where it is |
| 2 | `leverage` | new frozen `OutcomeRows`, one for each block: the `(m, p)` loadings $\eta$ in coefficient space, the same over the silent cells (absent when there are none), $w\max H$, the outcome codes and $\hat\sigma^2$. `silent_variance(a)` finds the leading sets of each combination and returns $\hat V^s$. It takes combinations one at a time and costs one sort of the entries |
| 3 | `leverage:735` `DecidingDesign` | a field `outcomes: tuple[OutcomeRows, ...]` and the `(p, p)` form of the reported variance (2.2). New `silent_shares(a)`, and `withheld(a)`, which joins it with `unestimable_shares` |
| 4 | `leverage:861` `deciding_df`; `effect_curves.py:621` | read `withheld` in place of the comparison with `UNESTIMABLE_SHARE`. These are the only two readers |
| 5 | `leverage`, new predicate `silent_label(a)`, apart from `sparse`; its readers `estimators/base.py:2399`, `_summary/_estimates.py:207`, `effect_curves.py:652-656` | the label for $.01 < s \le .10$ with the reason `CONSTANT_OUTCOME_REASON`. `sparse_rows_note` (`leverage:916`) keeps its row count and gets a second sentence of its own, so no text gives a row count as the reason for a silent share. Both reasons show when both hold |
| 6 | `leverage:1480` `correct`, `correct_working_model` | take `outcomes=` and store it with the variance form of 2.2, for rows, clusters with `centring`, and `replicates` |
| 7 | `msm` | `outcome_rows(data, model, fits)` beside `cell_outcomes`, for the two callers of `read_constant_cells` (`msm.py:889`, `:1454`). `hazard.py:5250` builds its own from the design and residuals of `walk_piece`, with $\ell$ from `_walk_design` read by the plan's weight |
| 8 | `blip:782` `_corrected` | maps the stage-A entries through the block loading that the pieces take |
| 9 | `influence:6495` `msm_coefficients`, `:6774` `effect_modification_coefficients` | build the record from the covariate, the outcome in its own units and the received arm. `msm_coefficients` does not get the treatment today, so its callers `targets/base.py:651` and `:665` pass it |
| 10 | `effect_curves.py`, `_corrected_scores` | the calibration columns; the risk and paired columns get a loading of 0 there, because X336 decides them |
| 11 | `_inference_status.py` | the two sentences "An estimate of a structural nested mean model is withheld in two more cases" name projections and working models as well; `CONSTANT_OUTCOME_REASON` loses "structural nested mean" in its comment |
| 12 | `estimators/_memory.py:361` and the longitudinal estimate | the record's size: at most $2p + 2$ numbers for each entry |
| 13 | constants | `_WITHHELD_SHARE` and `_LABELLED_SHARE` move from `structural.py:973-984` to `leverage`, so there is one of each. The new `_LEADING_SHARE = .9` sits beside them |

A second status can meet the estimate: `constant_arm_cell_plugin` (point) and X345's `constant_node_plugin`. `precedent_status` decides, as today.

## 4. Tests

| test | fails when |
| --- | --- |
| $\eta$ times the residual, summed over the entries and blocks, equals the outcome part of the shipped first-order curve, for `LTMLE`, `SDR`, `IPSI`, hazard, blip, point `msm` and projection; for the survival and hazard fits with three nodes and two causes | an entry, a weight or a covariate is wrong; the hazard record reads `scored_nodes` |
| $\hat V^s$ and $s$ by hand on 12 rows and two blocks | a block, a side or $\hat\sigma^2$ is wrong |
| the group law, one constant and one varying draw, for each of: `LTMLE`, `SDR`, `IPSI`, survival, competing risks, hazard, blip, blip with censoring, point `msm`, projection, DR-TMLE projection, score calibration | a route does not pass the record |
| the dose law with 40 and 80 high doses, the same routes | the leading set is dropped, or an event count takes its place |
| a silent node 2 and events at node 1: withheld | blocks are summed |
| an interaction: one side silent, the other not: withheld | the sides are read together |
| one event in the row with the smallest inverse weight, and in the row with the smallest survey weight: shown | a weight stays in $\ell$ |
| the confounded law of 5.1, one draw at 4,000 rows: shown for both coefficients | the same |
| a normal outcome with one row holding .95 of a side: shown; a cost of 0 in that row: withheld | the rule of two entries |
| 30 doses with ties at the cut: the same set for any row order | ties are split |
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
| a competing event is not an event of the cause | the outcome of the entry |
| two horizons on one panel: the same row counts once at a node | entries go by cell |
| a row of weight 0 with another value changes nothing; a row that was censored is no entry | the masks |
| scale the outcome by 1e-6 and 1e6, and shift it: the same decisions | the units enter |
| rows permuted, terms rescaled: the same decisions | the rank test |
| repeats: withheld in 1 of 3 splits | the median |
| save, load, `contrast()` | the record is not stored |
| the misses (b) to (e) of 2a (3), asserted as they are | the docs and the code part ways |
| every estimate and standard error equals main's to the bit on the fits above | the row changes a number |
| the SNMM decisions of `test_structural_few_rows.py` unchanged | the shared helper moved them |
| memory prediction above the measured peak at $n$ = 100,000, $p$ = 8, three nodes | item 12 |

The three tests that pin the limits today, `test_a_model_that_pools_the_constant_cell_is_not_withheld` and its neighbours in `tests/unit/test_working_model_constant_cells.py`, stay: they test `constant_cells` alone.

## 5. Studies

### 5.1 New study `working-model-few-events`

One split of five folds unless noted, GLM nuisances with the terms of the law. Treatment is assigned at random in equal numbers within the thin rows, by node, and its probabilities are declared to the fit. So the decision of the rule can be told from the data without the rule. The thin rows are drawn apart from the outcome's noise. High doses are uniform on .9 to 1 and the others on 0 to .02.

| cell | fit and law | gates |
| --- | --- | --- |
| `ltmle_group` | `LTMLE(msm=)`, cost, P(cost) .05 in 40 thin rows and .5 elsewhere, n = 600 | decision, coverage, control |
| `ltmle_dose` | the same, yes/no outcome, 40 high doses, risk .3 to .1 | the same |
| `ltmle_large_dose` | the same, 60 high doses, risk .3 to .03 | the same |
| `sdr_dose`, `ipsi_dose` | `SDR(msm=)` on the law of `ltmle_dose`; `IPSI(msm=)` at odds .5 and 2 on that law with 24 high doses | the same |
| `survival_dose` | `LTMLE(msm=)` on two event nodes, 40 high doses, node risk .25 to .05, n = 1,000 | the same |
| `survival_late` | the same, 24 high doses, node risk .15, falling to .05 with the dose at node 2 only | the same |
| `hazard_dose` | the hazard fit on the law of `survival_dose`, in sample | the same |
| `blip_group` | `BlipProjection`, node 2, V and a continuous feature, a cost, an effect in the group, 20 thin rows | the same |
| `point_group`, `point_dose` | point `msm` on A, V and X, yes/no outcome, 24 thin rows or 24 high doses | the same |
| `projection_group` | `effect_modification` on V and X, yes/no, risks .5 and .1 by arm, 24 thin rows | the same |
| `clustered_dose`, `weighted_dose` | `point_dose` with its 24 high doses in 12 clusters that share an outcome effect; with weights of log SD .5 | the same |
| `confounded` | `LTMLE(msm=)`, X normal, L = .5X + noise, logit P(A1) = X, logit P(A2) = L + A1 - .5, risk .02 exp(.5L), a modifier of prevalence .5, n = 4,000, fitted treatment models | loss: at most 1% of the shown intervals of either coefficient withheld. Coverage reported |
| `average` | `LTMLE(msm=)`, risk .05, three binary modifiers and their products | reported: withheld, labelled and shown rates, and their coverage |
| `cost_12` | `ltmle_group` with 12 thin rows, P .1 | reported: the limit of 2.5 |

- **Decision gate.** *The deciding rows* are, for each node, the thin rows at risk there that follow a declared regimen; for `ipsi_dose` all thin rows; for `projection_group` the thin rows of each arm; for `blip_group` the thin rows of each arm of node 2. A fit is *silent* when one of these sets has one value. Every returned silent fit is withheld. In the group cells every other fit is shown. In the dose cells every fit is shown whose sets still vary without the lowest quarter of their doses, and the study reports how often the rest goes each way. The estimate that reads no thin row is always shown. At least 5% of the returned fits are silent and 5% vary.
- **Coverage gate.** The exact 99% interval of the shown coverage has its lower limit at .94 or above: 9,461 of 10,000. No upper limit: the shown fits are the ones with an event, so they run wide.
- **Control.** Main's rule on the same fits, statuses of the new rule ignored: the 99% upper limit of its coverage is below .95, at most 9,442 of 10,000.
- **Loss gate.** The exact 99% upper limit of the withheld share is at most 1%.
- **Red reading, declared before the run.** A red decision gate points at the entries or the leading set, a red coverage gate at the reference of few rows, a red control at a law that cannot show the defect, a red loss gate at a weight left in $\ell$. None moves a cut, a law, a size or a seed.
- **Comparator.** None. No package gives this rule for a targeted projection.

**Sizes.** 10,000 shown fits in each cell with a coverage gate or a report, 2,000 in `confounded`. A coverage gate passes with probability .964 at a true .950, .9994 at .953 and above .9999 at .955. A control passes with .964 at .940 and .9999 at .935. In the probes, which run in sample with the treatment models fitted, the gated laws kept .96 to .98, `point_dose` (.960 in 272), `projection_group` (.962 in 208) and `blip_group` (.964 in 193) being the lowest. The controls stood at .85 to .94, `projection_group` being the nearest (.930 in 600). At .957 kept and .930 for the control, the 14 cells pass jointly with probability above .99. In `confounded` the probes withheld 0 of 200 fits, and 0 of 200 with treatment effects of X and L half as large again; at a true .2% the gate passes with probability above .99.

**Pilot before the declaration.** 5,000 shown fits a cell on excluded seeds, 500 in `confounded`. The design test computes each cell's pass probability averaged over the pilot's error, and the joint one. A gated cell goes on when its own is at least .95, which means a pilot coverage of .952 or more and a control of .937 or less. A cell with a true .957 is sent back in 5% of pilots, one with .960 in under 1%, and a control with a true .930 in 2%. A cell that is sent back goes to the design review for its law, or to section 2 when its kept coverage is the reason. The misses of all cells may sum to .10 at most.

**The floor of 5% silent fits** is computed from each law and not from the pilot: the chance that a set of the assigned size has no event. The nearest is `ipsi_dose`, 24 rows at a mean risk of .11: 6.1%, with a standard error of .2 points in 11,000 fits.

**Budget.** The probes ran at .03 to .12 s a fit. A shown fit needs 1.1 to 2.6 attempts, most on the survival laws. About 260,000 cross-fitted fits, 12 CPU-hours, and 6 for the pilot. It shards by replicate key. A Python run, placed by `guide/studies.md`.

### 5.2 Registered studies on the changed path

No estimate or standard error moves, so a study can only change where the rule withholds or labels a fit. A normal outcome has no value that two entries hold, so its cells have no silent leading set and no new withholding.

| study | judgement |
| --- | --- |
| `projection-thin-cells` | census first. `rows_binary`, `rows_hazard`, `rows_competing` and `packed_ratio` have discrete outcomes and 30 to 60 thin rows. `rows_binary` withholds .46% of its attempts today, for a constant cell. Its gate allows 1% |
| `replicate-thin-projections`, `few-cluster-longitudinal-msm`, `hazard-msm`, `blip-projection`, `blip-projection-ladder`, `projection-evidence`, `projection-methods`, `projection-compositions`, `conditional-projection`, `ltmle_msm`, `tmle3_msm`, `tmle3_stratified_msm`, `lmtp_ltmle_msm` | expected to stand: many rows and events behind each gated estimate |
| `score_assessment`, `score_assessment_compositions` | census: the calibration rows of the yes/no cells |
| X336's new study, in PR 1333 | the same census |
| `snmm-few-rows` | unaffected: the moved helper returns the same numbers |

**Census**, before the code is final: 400 replicates of each gated cell with a discrete outcome, on the study's own seeds, counting new withholdings and labels. A cell above 1% ends the row's plan as it stands (2a, question 4). A study that the rule moves without a verdict at risk gets its `recorded-before` row.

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
- `docs/user-guide/conditional-effects.md` and `longitudinal-plans.md`: one sentence each on a thin group without an event, and what to do.
- `docs/roadmap.md` F41: the paragraph "A model with more cells than terms pools them ... no check reads it" and the kept claim on pooled coefficients. The claim narrows to whole-sample means over a constant stratum. F44 gains the limits of 2.5.
- A page for the study under `method-evidence/`, `tests/docs_map.py`, `tests/tiers.py`, `tests/canonical/recorded-before.md`.
- `python -m tests.docs_impact` and `nox -s docs`.

## 8. Order of work and dependencies

1. **X336 (PR 1333) is on main first.** This row edits `correct`, `DecidingDesign` and `_corrected_scores`, which X336 rewrites. X327 is on main already.
2. Move the shared helpers (code 1 and 13), with the SNMM tests green.
3. The record and the rule, with the sum test of section 4 first on each route: longitudinal, hazard, blip, point, score. Before the score route, run the dose law on `assess_score()`, which the probes did not cover; if today's calibration covers there, the route still takes the rule, for one definition.
4. The census of 5.2.
5. Implementation review, then the independent review of the finished change.
6. Pilot, design review, declaration, run, registration, docs review, one PR.

**X338** does not have to wait for this row, nor this row for it, or for X340. X338 adds `bound_ratio` and `omitted_curve` in `_msm_estimates` and the status `truncated_cumulative_plugin`. This row changes what `DecidingDesign` holds and does not touch `_msm_estimates`. They meet in the callers in `msm`, `blip` and `hazard`, as added arguments. Whichever merges second takes main and adds one test with a clipped and silent coefficient, whose status `precedent_status` decides. While X338 waits for X340, this row goes first.

**X345** waits for X336 and X337. It meets this row at the constant regimen, at the saturated point model, and in `calibration` (`effect_curves.py`), which both edit beside code row 10. Its status is set before, by its own rule, and precedence decides. Neither waits for the other. The second one to merge takes main, runs the other's tests, and adds one on a score with a constant arm and a silent calibration group.

## 9. Open questions

None needs an answer before the code. Two choices are worth stating. First, the row covers point fits, which the scope named as an open point: the gap there is as large, and the code is the same. Second, the cuts of $s$ are X327's and were not tuned here. The .9 of the leading set is new, was chosen on the probe laws, and is checked by the study on laws of other sizes.
