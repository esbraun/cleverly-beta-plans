# X237 Part B plan review 1

**Verdict: amend then implement.** Do not start code before findings 1 and 2 are resolved in a rev 2: the first changes the limit's
claim, probably the rule, and needs Eric.

Read: [plan-b.md](plan-b.md) rev 1 at plans main `41f0d63a`; code at cleverly-tmle `40bdbdc3`. Pilot files as they stood on 2026-12-23,
`rare.txt` included, which landed after rev 1.
**Counts:** 1 blocker, 7 majors, 7 minors, 1 nit.
Scripts and output: [pilot/longitudinal/review1](pilot/longitudinal/review1). All run with `OMP_NUM_THREADS=1 .venv/bin/python <script>`.

## Plan claims checked

| claim | verdict |
| --- | --- |
| Rows of an iterated-mean node are `masks.following(t)` | True (`sequential.py`, `trained_on = masks.following(time)`) |
| Columns are those of `outcome_design` | True. The code table's source for them, `history_width`, is wrong (finding 8) |
| The learner is `outcome_learner` at the horizon, `pseudo_learner` before it and at a bounded node | True (just above `:4120`) |
| `IPSI` uses the same fit function | True (`ipsi.py:394`) |
| Hazard fits use all rows at risk, over all plans | True for the first cause. A later cause drops rows with an earlier cause's event (`hazard.py`, `rows = at_risk & ~earlier`) |
| Continuation rows are the plan's rows that enter the next node | True (`hazard_backward.py`, `masks.at_risk(k + 1)`), but the fit also weights them (finding 12) |
| Loss of one node, two nodes, `LTMLE` and `SDR`, constant error variance | True. Rederived: `Var = σ²/n² [H'(I-P)H] + σ² x̄'(X'X)^-1 x̄`, `E SE² = σ²/n² Σ H²(1-h)` plus the spread of `Q_1`; the plan's first-order term follows |
| It does not compound: the sum `Σ d_t (1/m_t - 1/m_{t-1})` | True, also when `d_t` grows, which `exact.py` does not test. `exact2.py`: .941/.945, .876/.875, .953/.955, .912/.915 for `LTMLE` (exact/formula), `SDR` within .007 |
| Confounded treatment, least squares | No contradiction. A variable clever covariate shifts the loss between the two terms, and `d/m` still bounds it when leverage does not follow the covariate |
| Pooled or per-visit hazard, contrast between arms, even risk | `d/m` over the rows at risk is the right order |
| `1 - d_t/m_t` bounds the first-order `SE/SD` from below | **False** for a logistic regression with uneven risk (finding 1) |
| "No cell at the limit has a ratio that its error separates from .98" | True of the rev 1 table. **False now** (finding 1) |
| `G01` reads `supported` at any width | True. Two visits, censoring, 4,000 rows, 100 columns: all three estimates `supported G01` (`replay.py`) |
| `classify_longitudinal_fit` sets no width | True |
| Width before the target check keeps a measured band right | True. `qualify_target` returns a non-supported record unchanged, and `before_target_check` returns a record without `row_record` as it is |
| `_with_score_verdict`, replicate variance, jackknife and sparse-history labels all run before the new step | True. None of them can erase the sentence |
| Bootstrap records need their own step near `:10440` | True: `attach_bootstrap` builds them from the classification, which holds no width |
| Save and load, a contrast's components | No finding: the record is stored with the estimate |
| `StructuralNestedMean` has no in-sample row | True (`_support_rows.py:6989`: every fit of its study is cross-fitted) |
| `fit_continuation` at `hazard_backward.py:752` | Wrong line: it is `:778` |
| `G06` has a gated cell at 10 clusters | **False** (finding 5) |

## Findings

### 1. Blocker. The .02 limit does not hold the stated tolerance for a hazard or an uneven risk

The plan says that .02 "loses at most half a percentage point of coverage" for longitudinal fits, that `1 - d/m` bounds the loss, and that
no new decision is needed. Its derivation takes least squares with constant error variance. The outcome regressions here are mostly
logistic, and a logistic regression's leverage is weighted by `v = p(1 - p)`. To first order the loss is then about `(1 - F) d / K`, with `K`
the Kish size of `v` over the followers. `K` is at most `m`, and well below it when risk varies.

- **The plan's own pilot** (`rare.txt`, held treatment, one hazard per visit, about 2,070 rows at risk, rarest risk, 4,000 draws):

  | columns | d/m | level SE/SD, coverage | contrast SE/SD, coverage |
  | --- | --- | --- | --- |
  | 3 | .001 | 1.008, .948 | 1.007, .950 |
  | 40 | .019 | .951, .939 | **.916, .933** |

  The error of a ratio at 4,000 draws is about .011, so .916 is 5 errors below .98. The 3-column control shows that width causes it.
  The two-visit `LTMLE` at intercept -3.5 reads .950 and .951 (1,500 draws) at the same ratio.
- **Exact given the design** (`logit_exact.py`, linearized, 25% follow, d/m .020): SE/SD .985 on an even law, **.973** and **.959** on
  two uneven ones, both below the claimed bound of .980.
- **Library fits** (`strong.py`, two visits, 8,000 rows, 2,000 followers, risk 8.6%, index SD 2.5, 1,500 draws): 2 columns 1.008 and 1.007.
  40 columns **.948** (level, coverage .937) and **.952** (contrast, .944). The corrected formula predicts .955 for the level.
- **`hazard-surv-held-r0.1`** also finished: contrast SE/SD .866, coverage .914 at d/m .092. That is below `1 - d/m` = .908. The plan's table
  still says "running".

At the rarest hazard the corrected formula (.63 `m`) explains about .03 of the .08 lost. The rest is higher order: 40 columns meet few events
at each visit. So a variance-weighted count alone does not repair the rule. The bias term of section 2 has the same gap.

This bears on Part A too, for a point logistic fit with uneven risk. What is new against the accepted .02 is that its premise (constant error
variance) fails in the direction of a larger loss. The point cells of `rare.txt` have 500 draws and do not settle Part A either way.

**Remediation.**
1. State the loss for a logistic regression in section 2 and drop the "bounds from below" sentence.
2. Pilot a second unit for a binary target: columns per event (the smaller of weighted events and non-events among the rows a regression is
   fitted on), at two or more event counts, with a narrow control and 4,000 draws a cell. Add it as a condition with its own limit. It reads the design and
   the outcome counts, not a learner's performance, so the nuisance standard allows it. For a fractional pseudo-outcome, define it on the
   sum of the target and of its complement.
3. Uneven risk with enough events (the `strong.py` law) remains after that. Give its measured loss in the row limits and docs.
4. Take the result to Eric. He accepted half a point; the rule delivers 1 to 1.5 points on these designs. Open question 1 cannot be closed "by the derivation".
5. Gate a rare-hazard cell and an uneven-risk cell in the study (finding 4).

### 2. Major. The cluster gate cannot see clusters that leave, so the .20 cap passes narrow intervals

`_follow_arms` reads `uncensored_through(t - 1)` and the treatment through `t`. The regression is fitted on rows also uncensored **at** `t`. When
whole sites close at the last visit, no indicator varies by cluster for that reason. `site.py`: treatment by row, half of the sites close before the
last outcome, covariates by cluster, clusters of 40, 1,500 draws (error about .018):

| clusters, columns | columns per row, per remaining cluster | gate fires | level SE/SD, coverage | contrast SE/SD, coverage |
| --- | --- | --- | --- | --- |
| 200, 20 | .020, .20 | .4% | **.912, .913** | **.869, .912** |
| 100, 10 | .020, .20 | .3% | .947, .929 | .901, .921 |
| 100, 2 (control) | .004, .04 | .4% | .983, .946 | .957, .940 |
| 100, 10, dropout by row (control) | .020, .10 | .4% | .980, .942 | .987, .941 |

Both ratios are inside the plan's limits. These fits matched no row that licenses a Wald interval, so no label on this law is wrong today
(`label.py`: `G05.in_sample`, "licenses no Wald interval"). The clustered rows with censoring that remain (`G16`, `G31.clustered`) are where the rule would act.

A second trap sits in the wording "on the clusters that hold its rows". Among a node's own rows the follow indicator is constant.
`arms_vary_by_cluster` then skips the table and returns `False`, so the gate would always be silent.

**Remediation.** Give the width reader its own indicators: the masks of the rows fitted at each node through `t` (retention at `t` included), tested over all
rows of the data and not over the fitted rows. Do the same for hazards with the at-risk masks by level. Leave the few-cluster use unchanged. Add a
test with site closure at the last visit, a mutation that drops retention at `t`, and one that tests the gate on the fitted rows. Add a study cell.

### 3. Major. Reusing `design_columns` "unchanged" undercounts treatment products over several visits

With `indicators=True` it assumes that the product of two treatment columns is zero (`_design_width.py:183`). That holds for the levels of one node
and not for `A_1 A_2` across nodes. Measured with 5 covariates and binary nodes (count, then rank of the design):

| nodes | `GLM(interactions=2)` | `PolynomialFeatures(2)` pipeline |
| --- | --- | --- |
| 2 | 27, 28 | 32, 33 |
| 3 | 33, 36 | 38, 41 |
| 5 | 45, 55 | 50, 60 |

The rows with several blocks are policy plans, `IPSI`, multi-node hazards and rule nodes under a Markov order. At 500 rows the limit is 10 columns, so 10 missing columns matter.
The plan names neither the flag nor how many columns count as treatment.

**Remediation.** State both per regression. Pass `indicators=True` only when the design holds the block of one node, and otherwise `False`, which gave
28, 36 and 55 (exact) and 35, 44 and 65 (slightly high). Test the count against the rank at three nodes.

### 4. Major. The study can pass while the claim is false, and omits the designs at risk

- The gate is SE/SD inside .93 to 1.07 and coverage inside .92 to .98. At 20,000 replications a cell whose true ratio is .95 (coverage .937) passes the ratio gate with
  probability .95, and one at .96 always. The claim under test is .98 and .945. The pilots cannot fill the gap: at 1,000 draws the error is .022.
- No cell has a rare or uneven risk, treatment products on a plan's rows (the last row of the units table), a dose or modified treatment policy, site closure, or competing causes.
- Two controls are "below .95 where the pilot supports it, else reported". A control must be declared one way.

**Remediation.** Keep the registered gate. Beside it declare a reading of the tolerance for every cell at the limit: the claim fails when the upper end of
the 99% interval of SE/SD is below .98 (about ±.013 at 20,000). Declare its consequence, a change to the rule or the row's limits. Add the cells
above, or limit the claim in words to what is run. Settle both conditional controls from pilots of their exact design before the declaration.

### 5. Major. Section 4's list of moved rows is not established

- **`G06`.** `few_cluster_reference` holds no in-sample `LTMLE` cell at 10 clusters: `LTMLE_MINIMUM_CLUSTERS = 20`
  (`clustered_few_cluster_tmle.py`), and the package withholds the interval below 20 (`DEFAULT_LONGITUDINAL_INTERVAL_CLUSTERS`). So the "10 clusters of 10"
  pair, its test in section 5 and the .037 in `widths.md` are void. The smallest design is 20 clusters, near .0185 a row.
- **`G46` categorical.** `widths.md` gives .152 at the smallest gated size, and the proposed pair is 5 columns near 200 followers (.025).
  Either that cell does not license the row or the pair does not cover it. The plan does not say which.
- **Nine studies are "not scanned"**, among them `parametric-gformula`, `sequential-baselines`, `known-node-mechanisms` and `replicate-weight-ltmle`. "Four rows" covers the scanned ones only.

**Remediation.** Scan the nine, read the `n` of each licensing cell instead of scaling a primary, and give `G06` and `G46` a pair from a named cell. Under the plan's own
stop rule this belongs in rev 2.

### 6. Major. One reason per estimate becomes a wall of text in bands and derived estimates

The plan says that `combine_support`, `band_support`, `contrast` and `rmst` carry the reason "with no change" and that surfaces state it "once each".
`_joined_reasons` drops a reason only when the whole string repeats. Part A has one string per fit. Here each estimate names its own plan, visit and
row count, so a band over 2 plans and 10 visits joins up to 20 different paragraphs, each with the same advice.

**Remediation.** When records are combined, keep the width sentence with the largest excess, and add "and N other estimates". Store the governing `DesignWidth` in structured form,
or give the sentence a parseable opening. Test a five-visit band, a restricted mean and a `contrast`.

### 7. Major. The interval kinds omit the cluster jackknife, and Part A's text is wrong for it

`cluster_variance="jackknife"` is available on these fits (`estimator.py`, `_jackknife`), and its variance comes from delete-one-cluster refits. The plan's list of
kinds leaves it out. `design_width_reason` treats only bootstrap kinds and `replicate_variance="refit"` as refits, so the jackknife would be
told that "the residuals the interval reads can be too small", which is not what it reads.

**Remediation.** Add it to the refit wording through the `cluster_variance` option of the key, and to the "Kinds" test. Fix Part A's branch in the same change if a point fit reaches it.

### 8. Major. `history_width` is the wrong width for the iterated-mean regressions

Section 3 has `node_widths` read `history_width` (`data.py:4212`). That counts the **mechanism** history, earlier treatment blocks included. `outcome_design` uses
`covariate_history(t)`, which holds none, and a policy plan then adds a block for policy nodes only. Reading `history_width` adds a column for each earlier binary visit, and on a policy
plan counts those blocks twice. Under a Markov order, rule nodes add a block that neither source gives. Hazard fits do use `history_design(include_current=True)`, so it is right there.

**Remediation.** Count the covariate columns of `covariate_history` or `window_covariates`, plus the blocks `outcome_design` adds, from one helper. The spy test on `d` must cover three visits, a mixed
plan (one policy node, one static) and a rule under a Markov order.

### 9. Minor. A replay can show an interval whose record never got the sentence

`_with_support_of` copies the fitted record. `replay2.py`: a fit at `g_bounds=(.2, 1)` has status `truncated_cumulative_plugin` and shows no interval. Its replay at `(.01, 1)` shows one
(`influence_curve`) under the same reason. A withheld estimate is a point kind and takes no width sentence, so the replayed interval has none.
It still reads experimental here, for its bound. **Fix:** qualify the replayed record for its own kind, or keep the width on the result. Test a withheld fit replayed to a shown interval.

### 10. Minor. `SurvivalDRTMLE` is neither in scope nor excluded

It subclasses `LTMLE` (`drift.py:1543`), fits with `fit_hazards`, and accepts `n_folds=1`. Its rows are cross-fitted only, so no label is wrong. Name it in section 1 and say whether the
sentence applies. `RieszLTMLE` is always cross-fitted; say so.

### 11. Minor. Nodes that fit no regression

`_fit_node_regression` and `fit_hazards` fit nothing when every target is one constant, as at a visit with no event. A reader that sees only masks counts that node as wide. That errs on
the safe side. State it, or skip a hazard node with no weighted event, which the data alone shows.

### 12. Minor. Details of the units table

- The continuation's later-visit indicators sum to one, so they repeat the intercept. Part A's rule then counts one fewer than "one column per later visit".
- The continuation weights each row by the remaining risk, so "persons in `train`" overstates its size. Use the Kish size of each person's summed weights, or say why the difference is small.
- With competing causes, a later cause's rows exclude earlier events. Use the smallest.

### 13. Minor. Docs list is incomplete

Missing: `docs/user-guide/longitudinal-estimators.md:348` (an in-sample `GLM` fit reports "the influence-curve intervals, valid when every `GLM` is correct", which this row contradicts),
`survival-fitting.md` and `inference.md` in the user guide, and `docs/technical-reference/nuisance-learners.md:612` (what the package reads of a learner). In tests: `docs_map.py`,
`tiers.py`, the study registry and the claim lists of `test_method_evidence.py`, all of which name the Part A study or module.

### 14. Minor. The tests cannot see findings 1 to 3

Add: a logistic exact-loss test with uneven risk, whose control uses constant `v`; growing `d_t` in the exact test; the site-closure mutation; the cross-node product count.

### 15. Minor. A plan with a rare cell of treatment levels

For products at a policy node the plan reads "the smallest treatment level on the plan". With blocks for several nodes, a product such as `A_1 A_2 W` is fitted in a combination of levels. Say that order-3
products read the smallest combination, or refuse them as unread.

### 16. Nit

Cite `fit_continuation` at `hazard_backward.py:778`.

## Checks with no finding

- **Linear remainder.** Not applicable: no estimator, interval or reduced regression changes.
- **Persons rule.** A person's residuals over visits are uncorrelated and share a baseline leverage, so the loss is `d` over persons. No passing narrow design found beyond finding 1, which applies to it too.
- **Per-cluster rule** when clusters stay: the by-row control reads .980 and .987. Finding 2 is the exception.
- **Order of the label step**: no path doubles the sentence. Findings 6 and 9 are the only losses or repeats found.
- **Nuisance standard.** Points 1 to 4 hold. The plan ships no learner. It reads the class, basis and declared width of `outcome_learner` and `pseudo_learner`, a theory condition the standard allows. Study learners are declared parametric ones.
- **Sources.** The plan adds none to Part A's; its arXiv locators were not re-read here.
- **Plots and assessment.** The list "nothing added" is right for result classes, engines, targets and support-key values. New width units and `DesignWidth` fields are internal.
- **Existing studies** stand: no number changes.

## Open questions

1. *Is .02 right for longitudinal fits?* Not as argued. It fits the loss for least squares and for even, common risks. It fails for rare hazards. Put it to Eric with finding 1's table.
2. *Per estimate or per fit?* Per estimate, with finding 6 fixed.
3. *Should a penalty lower the count?* No.

## What the running pilots could change

- `narrow.py`: if the three-column cell also reads near .94, the confounded three-visit loss comes from few followers. If it reads near 1.00, the limit fails there too, and finding 1 widens to confounded fits.
- `hazard-surv-multi`: a contrast below .95 at .02 would mean the rows at risk are the wrong unit when few follow the plan.
- `stoch`, `ipsi`: the same for policy rows. `weights`: a ratio below .95 at .02 would reject the Kish size.
- No outcome of these removes finding 1 or 2.

## Remediation, rev 2 (2026-12-23)

| finding | verdict | section and reason |
| --- | --- | --- |
| 1 | adopted, with a derived limit | Section 2, "counts events too". The unit is `4E`, from `v <= 1/4`, so Eric's .02 gives one column per 12.5 events and no second number is chosen. 16 new cells at 4,000 draws support it. The question to Eric is on a decision card, and covers Part A's point fits, whose edge loses about as much |
| 2 | adopted | Section 2, "Clusters"; test and mutation in section 5; cell 31 and a control in section 6 |
| 3 | adopted | Section 2, "Units" |
| 4 | adopted | Section 6: a second reading declared before the run, cells 25 to 31, no conditional control |
| 5 | adopted | Section 4 is rewritten. All 49 studies are scanned, and each row names its licensing cell. `G46`'s .152 was an artifact of scaling by `n` across horizons |
| 6 | adopted | Section 3: one width sentence, and `Support.width` |
| 7 | adopted | Section 3, for both parts |
| 8 | adopted | Section 3: one helper beside `outcome_design` |
| 9 to 14, 16 | adopted | Sections 1, 2, 3, 5, 8 |
| 15 | adopted | Section 2, the last row of the units table: the smallest combination of levels |
