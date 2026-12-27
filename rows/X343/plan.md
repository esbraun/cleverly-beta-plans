# X343 plan: no interval for a working-model estimate that rows of one outcome value decide

Rev 1, 2026-12-27

Code is cited at cleverly-tmle `018cb821`, the head of PR 1333 (X336), because this row is built on it. `leverage` is `src/cleverly/inference/_projection_leverage.py`, `influence` is `src/cleverly/inference/influence.py`, `msm`, `blip` and `hazard` are in `src/cleverly/longitudinal/`. Numbers are in [probes/results.md](probes/results.md).

**In short.** When the rows that decide a coefficient all have the same outcome, the data show no noise there and the standard error leaves it out. X327 closed this for structural nested means. This row brings its two rules to every working-model and projection coefficient. The defect is wider than the scope says: it also hits point fits, `SDR`, survival and hazard fits, blips, yes/no outcomes, and continuous modifiers with a few high values. Those intervals covered .49 to .89 in the probes. No estimate and no shown standard error changes.

## 0. Sources read

| source | what it gives |
| --- | --- |
| [X327's plan](https://github.com/esbraun/cleverly-beta-plans/blob/1d7f3c3b926cde32cde52e436c9c4214b039aa89/rows/X327/plan.md), sections 2.4 and 2.6, and its code (`longitudinal/_structural_leverage.py:364-460`, `structural.py:973-1160`) | the events behind an estimate, the silent rows, the cuts 1/2, .10 and .01, and their reasons |
| [X345's plan](../X345/plan.md), sections 1, 2 and 2.2a | the rule for an arm or regimen with one outcome value, and what it leaves to this row |
| `docs/technical-reference/inference.md:966-993`; `docs/roadmap.md` F41 | the shipped rule for silent cells, and the open claim "a bound on the share of the variance such a cell leaves out" |

No paper was read. The plan makes no claim that needs one: section 2 is arithmetic on the variance estimate, and its cuts are measured.

## 1. Scope

**Ships**

1. An estimate takes `few_deciding_units_plugin`, and no interval, when less than half an event lies behind it, or when more than a tenth of its variance would lie in rows whose outcome never varies.
2. An estimate with 1% to 10% there keeps its interval under `sparse_arm_plugin`, with the reason `CONSTANT_OUTCOME_REASON`.
3. Both hold for `LTMLE(msm=)`, `SDR(msm=)` and `IPSI(msm=)`, `LTMLE(survival_model="hazard", msm=)`, `BlipProjection`, point `msm`, `effect_modification` projections of every point estimator, and the calibration coefficients of `assess_score()`. They hold for every outcome type and link, and for contrasts, curve points and groups of these.

**Changes for a user.** Intervals of thin groups disappear when the group shows no event. With 12 rows in the group and an event probability of .1, that is 36% to 64% of the intervals shown today, and they covered .13 to .74. A group that shows an event only in a row of low weight loses its interval too: 10% to 17% of the fits with an event, and those intervals would have covered (section 2.5). An average over many modifiers of a rare outcome loses it in 6% to 38% of the fits.

**Out of scope**

- The shipped rules for silent cells that withhold at any loading: `constant_cells` (`leverage:1800`) and the saturated case of a point model (`tmle.py`, `_coefficients_on_constant_cells`). They stay as they are, so nothing that is withheld today becomes visible. They withhold averages that cover; [X349](../X349/scope.md) holds that.
- A whole arm or regimen with one outcome value: X345.
- Arm means and ATEs over a constant stratum: F41.
- The risk rows of a score assessment: X336 bounds them.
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

| fit | entries | outcome value |
| --- | --- | --- |
| end-of-study or repeated outcome | the followers at the node of each reported horizon, over the cells with that horizon | the outcome of that time |
| survival or competing risks, iterated or hazard | the followers at risk at every node, over the cells whose horizon is not earlier; one set for each cause | the event of the cause at that node |
| blip | the entries of its stage-A model | as above |
| point fit | the observed rows with a nonzero covariate | the outcome |

Entries of weight 0 are left out. For the longitudinal estimators `scored_nodes` of each cell (`longitudinal/sequential.py:1319`) already gives the rows and $H$, for the hazard fit too, and `cell_outcomes` (`msm.py`) reads the outcomes the same way.

**Events behind the estimate.** With $v_{it} = \eta_{it}^2$, $K_t = (\sum_i v_{it})^2 / \sum_i v_{it}^2$ and $P_t(y)$ the share of $v$ at node $t$ on entries of value $y$,

$$e = \sum_t K_t - \max_y \sum_t K_t P_t(y).$$

With one node this is X327's count. One event among equal rows gives 1 at any number of rows. **$e < 1/2$ withholds.** The count goes by node, because an event at an early node carries a smaller inverse weight than a row that stays free of the event to the last node. One sum over all nodes withheld 25 of 38 good intervals on a survival panel; the sum by node withholds 6 of 98.

**Silent rows.** Take the design rows $\varphi_{ic}$ of the observed cells with their final outcomes. For a projection of a contrast the design is the basis times each arm's indicator, so each arm is read apart. A row is silent when its design row reads a direction that only rows of its outcome value read (`one_value_rows`, which exists). Let $\eta^s_{it}$ be $\eta_{it}$ over the silent cells of the entry alone, at the entry that shows the final outcome, and $\hat\sigma^2_t$ the mean squared outcome residual over the entries of node $t$. The variance that the estimate leaves out is about

$$\hat V^s(a) = n^{-2}\sum_t \hat\sigma_t^2 \sum_i (\eta^s_{it})^2, \qquad s = \frac{\hat V^s}{\hat V^s + \hat V},$$

with $\hat V$ the reported variance. **$s > .10$ withholds, $.01 < s \le .10$ takes the label.** A missing share $s$ shortens the standard error by $\sqrt{1-s}$, so a 95% interval covers .944 at .05 and .937 at .10.

$\hat\sigma^2_t$ is pooled and never the model variance $\bar Q(1-\bar Q)$ of a yes/no outcome. That is near 0 exactly where no event was seen, so it would give silent rows a share of 0.

**A guard.** A combination can cancel the outcome terms and keep only the projection's own spread. Its $v$ is then rounding error. $e$ is read only when $n^{-2}\sum_t \hat\sigma^2_t \sum_i \eta_{it}^2$ is above 1% of $\hat V + \hat V^s$.

**Clusters and replicate weights.** $e$ and $\hat V^s$ go by rows, as in X327: the question is whether any outcome differs. $\hat V$ is the variance of the corrected curve over the fit's own units.

**Repeats.** One split that withholds withholds the estimate, as the smallest count does today.

### 2.3 Why both parts are needed

| input | $e$ | $s$ |
| --- | --- | --- |
| a group of 12 rows without an event | finds it | finds it |
| 40 rows without an event, two regimens (`k40`) | misses 95 of 117, because the other rows add events | finds all |
| a few high doses without an event, the others near 0 | finds it | misses it: every dose reads the slope a little |
| an average over many cells, some silent | misses it: events are many | measures the share |

### 2.4 Alternatives rejected

| rule | why not |
| --- | --- |
| withhold at any loading on a silent direction, as `constant_cells` does | it withholds 241 of 300 average effects that cover .938. The share keeps 188 at .941 |
| extend `constant_cells` to every outcome value, no more | misses every dose law (.46 to .89), and point fits |
| the working variance of the fluctuation pieces as the denominator of $s$ | `SDR` and `IPSI` have one piece for the whole transform, with one pooled variance. The decisions differ in at most 5% of the draws for a thin group, and coverage is the same (results, section 6) |
| a lower cut for $e$ | on the dose law with 40 rows the 25 fits with $e$ between .3 and .5 cover 0 |
| X345's status at any loading | right for a whole regimen, where the loading is large; here it is the first line of this table |

### 2.5 Where the kept intervals are not .95

| case | today | kept | what the user reads |
| --- | --- | --- | --- |
| 12 rows, a zero-inflated cost, in sample | .62 to .87 | .80 to .93 | `sparse_arm_plugin`: few rows decide it |
| 12 rows, a yes/no outcome, in sample, `LTMLE` or `SDR` | .46 to .89 | .82 to .91 | the same |
| 24 rows, cost, high doses | .69 | .92 | the same |
| 24 rows and more, the other laws | .71 to .89 | .95 to .98 | the same |

The rest is skewness and the few rows themselves, which F44 holds. In the yes/no group law (`bin`) the exact cells are withheld today already. The new count withholds 35 more fits whose event sits in a row of low weight. All 35 cover, so the shown rest reads .84 in place of .89. That is a selection effect and no gain, and the docs say so. No cut on $e$ avoids it without showing the dose fits that cover 0.

## 2a. Four questions

1. **Can it work at all?** Yes. A rule that knows which fits have a constant group withholds 122 of 255 on the scope's law and keeps .932; this rule withholds 142 and keeps .920. On the dose laws no exact cell exists, and the rule separates .24 from .99 (hazard), .21 from .98 (`LTMLE`, 24 rows) and .18 from 1.00 (point).
2. **Which routes reach the code?**

| route | handling |
| --- | --- |
| in sample, cross-fitted | covered; both run |
| repeats | covered, section 2.2; test |
| clusters, weights, rows of weight 0 | covered; tests. Not probed, so the pilot holds a clustered and a weighted cell |
| replicate weights | covered: the row record does not depend on the replicates. A replicate refit reads its own estimate only |
| `contrast()`, `effect_curve()`, groups | covered: they read the same `DecidingDesign` with their own combination |
| joint test and simultaneous band | unchanged code: they refuse or leave out a withheld coefficient today; test |
| several horizons, repeated outcomes, competing causes | covered, entries by node and cause; tests |
| `BlipProjection` with a pre-node stage | covered: the stage-A weights carry the retention; test |
| fold and stratum targeting of point fits | flags read all rows. An arm that is constant in one fold only is chance |
| DR-TMLE, C-TMLE and CV-TMLE projections | covered: they share `effect_modification_coefficients` |
| saved results | the record is stored with the design; a loaded result answers `contrast()` |
| refits of refuters and the ordinary bootstrap | read estimates, no status |
| truncation replay | builds the coefficients again, so it takes the rule; test |
| the parametric g-formula | no working model; untouched |

3. **Which input would break the rule?** (a) The three known misses of X327: a direction read together by an all-0 and an all-1 cell; few high doses with common events at the low ones (`dose1c`: kept .89); an earlier node whose carried outcome is constant. (b) A term that enters only through a product, such as V times X without V (`nomain`): kept .91 of few fits. (c) A heavy row of the common value beside a light event (2.5). (d) An average with $s$ near .10: kept .93 to .98. Each gets a test that pins today's answer, and a line in the docs.
4. **What ends the row?** If the pilot shows a kept coverage below .94 on a gated cell of section 5, or if the census of 5.2 finds a registered gated cell in which the rule withholds more than 1% of the fits, stop and return to section 2.

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `longitudinal/_structural_leverage.py:364`, `:417` | `one_value_rows` and `events_behind` move to `leverage`, and the structural module imports them. `events_behind` takes the node of each entry; with one node it returns what it returns today |
| 2 | `leverage` | new frozen `OutcomeRows`: the `(m, p)` loadings $\eta$ in coefficient space, the entry's node and cause, the outcome codes, and the `(p, p)` form of $\hat V^s$ and of all entries. A constructor builds it from entries, design and outcomes, a block of rows at a time |
| 3 | `leverage:735` `DecidingDesign` | a field `outcomes: OutcomeRows or None` and the `(p, p)` form of the reported variance. New `events(a)` and `silent_shares(a)`, vectorised over combinations, and `withheld(a)`, which joins them with `unestimable_shares` |
| 4 | `leverage:861` `deciding_df`; `effect_curves.py:621` | read `withheld` in place of the comparison with `UNESTIMABLE_SHARE`. These are the only two readers |
| 5 | `leverage:916` `sparse_rows_note`, `DecidingDesign.sparse`; `effect_curves.py:652` | the label for $.01 < s \le .10$ and its reason `CONSTANT_OUTCOME_REASON` |
| 6 | `leverage:1480` `correct`, `correct_working_model` | take `outcomes=` and store it with the variance form of the corrected curve, over clusters when the fit has them |
| 7 | `msm` | `outcome_rows(data, model, fits)` beside `cell_outcomes`. The two callers of `read_constant_cells` pass it (`msm.py:889`, `:1454`), and `hazard.py:5250`, by cause |
| 8 | `blip:782` `_corrected` | maps the stage-A entries through the block loading that the pieces take |
| 9 | `influence:6495` `msm_coefficients`, `:6774` `effect_modification_coefficients` | build the record from the covariate, the outcome in its own units and the arm |
| 10 | `effect_curves.py`, `_corrected_scores` | the calibration columns; the risk and paired columns get a loading of 0 there, because X336 decides them |
| 11 | `_inference_status.py` | the two sentences "An estimate of a structural nested mean model is withheld in two more cases" name projections and working models as well; `CONSTANT_OUTCOME_REASON` loses "structural nested mean" in its comment |
| 12 | `estimators/_memory.py:361` and the longitudinal estimate | the record's size: at most $p$ numbers for each entry |
| 13 | constants | `_MINIMUM_EVENTS`, `_WITHHELD_SHARE` and `_LABELLED_SHARE` move from `structural.py:973-984` to `leverage`, so there is one of each |

A second status can meet the estimate: `constant_arm_cell_plugin` (point) and X345's `constant_node_plugin`. `precedent_status` decides, as today.

## 4. Tests

| test | fails when |
| --- | --- |
| $e$ by hand: one event among 12, 40 and 1,000 equal rows gives 1; none gives 0; two nodes with weights 2 and 4 and one event at node 1 gives 1 | the count goes over all nodes in one sum |
| the group law, one constant and one varying draw, for each of: `LTMLE`, `SDR`, `IPSI`, survival, competing risks, hazard, blip, blip with censoring, point `msm`, projection, DR-TMLE projection, score calibration | a route does not pass the record |
| the dose law, the same routes | $e$ is dropped |
| `k40` constant: $e > 1/2$ and $s > .10$ | $s$ is dropped |
| a yes/no silent group under an identity link in a pooled point model | $\hat\sigma^2$ is the model variance |
| a group constant at 4 on a score of 1 to 5, and at an interior value under a log link | only the ends of the range count |
| one arm constant in a projection, the other varying: withheld; swap the arms: the same | the design pools the arms |
| shares .005, .05 and .15: shown, labelled, withheld | a cut moves |
| a contrast in which two silent loadings cancel is shown, and one in which they add is withheld | the inputs' statuses decide |
| a contrast without outcome terms keeps its interval | the guard of 2.2 is dropped |
| a competing event is not an event of the cause | the outcome of the entry |
| two horizons on one panel: the same row counts once at a node | entries go by cell |
| a row of weight 0 with another value changes nothing; a row that was censored is no entry | the masks |
| scale the outcome by 1e-6 and 1e6, and shift it: the same decisions | the units enter |
| rows permuted, terms rescaled: the same decisions | the rank test |
| repeats: withheld in 1 of 3 splits | the median |
| save, load, `contrast()` | the record is not stored |
| the misses of 2a (3), asserted as they are | the docs and the code part ways |
| every estimate and standard error equals main's to the bit on the fits above | the row changes a number |
| the SNMM decisions of `test_structural_few_rows.py` unchanged | the shared helper moved them |
| memory prediction above the measured peak at $n$ = 100,000, $p$ = 8, three nodes | item 12 |

The three tests that pin the limits today, `test_a_model_that_pools_the_constant_cell_is_not_withheld` and its neighbours in `tests/unit/test_working_model_constant_cells.py`, stay: they test `constant_cells` alone.

## 5. Studies

### 5.1 New study `working-model-few-events`

One split of five folds unless noted, GLM nuisances with the terms of the law. Treatment is assigned at random in equal numbers within the thin rows, by node, and its probabilities are declared to the fit. So the deciding rows have equal weights, and the decision of the rule can be told from the data without the rule. The thin rows are drawn apart from the outcome's noise.

| cell | fit and law | gates |
| --- | --- | --- |
| `ltmle_group` | `LTMLE(msm=)`, cost, P(cost) .05 in 40 thin rows and .5 elsewhere, n = 600 | decision, coverage, control |
| `ltmle_dose` | the same, yes/no outcome, 40 doses near 1 and the others under .02, risk .3 to .1 | the same |
| `sdr_dose` | `SDR(msm=)` on that law | the same |
| `survival_dose` | `LTMLE(msm=)` on two event nodes, 40 high doses, n = 1,000 | the same |
| `hazard_dose` | the hazard fit on that law, in sample | the same |
| `blip_group` | `BlipProjection`, node 2, V and a continuous feature, yes/no, an effect in the group, 40 thin rows | the same |
| `point_group` | point `msm` on A, V and X, yes/no outcome, 24 thin rows | the same |
| `point_dose` | the same, 24 high doses | the same |
| `projection_group` | `effect_modification` on V and X, yes/no, risks .5 and .1 by arm, 24 thin rows | the same |
| `clustered_dose`, `weighted_dose` | `point_dose` with 24 high doses in 12 clusters; with weights of log SD .5 | decision on the clustered one; both coverage and control |
| `average` | `LTMLE(msm=)`, risk .05, three binary modifiers and their products | reported: withheld, labelled and shown rates, and their coverage |
| `cost_12` | `ltmle_group` with 12 thin rows, P .1 | reported: the limit of 2.5 |

- **Decision gate.** Every returned fit whose deciding rows show one value is withheld, and in the group cells every other fit is shown. In the dose cells a fit with exactly one event may go either way, and the study reports how often. The estimate that reads no thin row is always shown. At least 5% of the returned fits are constant and 5% vary.
- **Coverage gate.** The exact 99% interval of the shown coverage has its lower limit at .94 or above. No upper limit: the shown fits are the ones with an event, so they run wide.
- **Control.** Main's rule on the same fits, statuses of the new rule ignored: the 99% upper limit of its coverage is below .95.
- **Red reading, declared before the run.** A red decision gate points at the flags or the entries, a red coverage gate at the reference of few rows, a red control at a law that cannot show the defect. None moves a cut, a law, a size or a seed.
- **Comparator.** None. No package gives this rule for a targeted projection.

**Sizes.** 10,000 shown fits a cell. The lower limit of an exact 99% interval clears .94 with probability above .999 at a true .955 and .98 at .950. The control passes above .999 at a true .935 and with .96 at .940. The probes put the shown coverage of the gated laws at .95 to 1.00 and the controls at .71 to .94, `projection_group` being the nearest (.935 in 399 draws).

**Pilot before the declaration.** 2,000 shown fits a cell on excluded seeds. The design test computes the joint pass probability of all gates from it, averaged over the pilot's error, and the misses may sum to .10 at most. A gated cell with a pilot coverage below .943, or a control above .940, returns the plan to section 2, or the law of that cell to the design review, before any declaration.

**Budget.** The probes ran at .04 to .12 s a fit. Cross-fitted, with about 1.6 attempts for each shown fit, about 12 CPU-hours, and 3 for the pilot. It shards by replicate key. A Python run, placed by `guide/studies.md`.

### 5.2 Registered studies on the changed path

No estimate or standard error moves, so a study can only change where the rule withholds or labels a fit. A normal outcome has no repeated value, so its cells have no silent row, and $e$ falls below 1/2 only where fewer than 3 rows decide.

| study | judgement |
| --- | --- |
| `projection-thin-cells` | census first. `rows_binary`, `rows_hazard`, `rows_competing` and `packed_ratio` have discrete outcomes and 30 to 60 thin rows. `rows_binary` withholds .46% of its attempts today, for a constant cell. Its gate allows 1% |
| `replicate-thin-projections`, `few-cluster-longitudinal-msm`, `hazard-msm`, `blip-projection`, `blip-projection-ladder`, `projection-evidence`, `projection-methods`, `projection-compositions`, `conditional-projection`, `ltmle_msm`, `tmle3_msm`, `tmle3_stratified_msm`, `lmtp_ltmle_msm` | expected to stand: many rows and events behind each gated estimate |
| X336's new study, in PR 1333 | the same census |
| `snmm-few-rows` | unaffected: the shared helper returns the same numbers |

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

- `docs/technical-reference/inference.md`, "Leverage of a projection coefficient": the two rules, the entry table, the known misses, the costs of section 1, and the text on silent cells (966-993). The definitions stay in one place: `structural-dynamic-effects.md`, "Rare events and constant cells", links to it for what the two share.
- `docs/technical-reference/msm-projections.md`, `conditional-effects.md`, `longitudinal-tmle.md`, `scope-and-refusals.md`, `evidence.md`.
- `docs/user-guide/conditional-effects.md` and `longitudinal-plans.md`: one sentence each on a thin group without an event, and what to do.
- `docs/roadmap.md` F41: the paragraph "A model with more cells than terms pools them ... no check reads it" and the kept claim on pooled coefficients. The claim narrows to whole-sample means over a constant stratum. F44 gains the limits of 2.5.
- A page for the study under `method-evidence/`, `tests/docs_map.py`, `tests/tiers.py`, `tests/canonical/recorded-before.md`.
- `python -m tests.docs_impact` and `nox -s docs`.

## 8. Order of work and dependencies

1. **X336 (PR 1333) is on main first.** This row edits `correct`, `DecidingDesign` and `_corrected_scores`, which X336 rewrites. X327 is on main already.
2. Move the shared helpers (code 1 and 13), with the SNMM tests green.
3. The record and the rule, longitudinal routes, then blip, point and score routes. Before the score route, run the dose law on `assess_score()`, which the probes did not cover; if today's calibration covers there, the route still takes the rule, for one definition.
4. The census of 5.2.
5. Implementation review, then the independent review of the finished change.
6. Pilot, design review, declaration, run, registration, docs review, one PR.

**X338** does not have to wait for this row, nor this row for it, or for X340. X338 adds `bound_ratio` and `omitted_curve` in `_msm_estimates` and the status `truncated_cumulative_plugin`. This row changes what `DecidingDesign` holds and does not touch `_msm_estimates`. They meet in the callers in `msm`, `blip` and `hazard`, as added arguments. Whichever merges second takes main and adds one test with a clipped and silent coefficient, whose status `precedent_status` decides. While X338 waits for X340, this row goes first.

**X345** meets this row at the constant regimen and the saturated point model. Its status is set before, by its own rule, and precedence decides. Neither waits for the other. The second one to merge runs the other's tests.

## 9. Open questions

None needs an answer before the code. Two choices are worth stating. First, the row covers point fits, which the scope named as an open point: the gap there is as large, and the code is the same. Second, the cuts are X327's and were not tuned here.
