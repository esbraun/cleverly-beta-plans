# X237 Part B plan: read the width of an in-sample longitudinal fit

Rev 1, 2026-12-23

Part A is [plan.md](plan.md): point fits, limit .02 column per effective unit, module `src/cleverly/_design_width.py`. Part B
applies the rule to the in-sample fits of `LTMLE`, `SDR`, `IPSI`, `SurvivalCTMLE`, `SequentialGComputation` and `ParametricGFormula`.
Code is cited at cleverly-tmle `40bdbdc3` (`claude/x237-batch-head`), which merges through a batch PR. Branch from main once it is there.

## 0. Sources and evidence read

| source | what it gives |
| --- | --- |
| Part A's [plan](plan.md) sections 0 and 2, and its registered study `in-sample-design-width` (73 of 73 gated cells pass) | the loss of a point fit, the .02 limit, the .20 cap per cluster, the column count |
| Cattaneo, Jansson and Newey, arXiv 1507.02493v2, read in Part A | the uncorrected Eicker-White variance is biased downward unless `K/n → 0` |
| `sequential.py:3821` `outcome_design`, `:4014` `_fit_node_regression`; `hazard.py:1566` `fit_hazards`; `hazard_backward.py:752` `fit_continuation`; `pooled_hazards.py` | which rows and columns each regression is fitted on |
| [exact.py](pilot/longitudinal/exact.py), [output](pilot/longitudinal/exact.txt) | the loss of section 2, exact in the errors, for `LTMLE` and `SDR` |
| [pilot 8](pilot/longitudinal/pilot8.txt), 1,500 draws a cell | static regimens at two and three nodes, ratios .02 to .2 |
| [routes](pilot/longitudinal/routes.txt) and [routes2](pilot/longitudinal/routes2.txt), 1,000 draws a cell | the other estimators, survival, clusters, weights, policies and the size ladder |
| [widths.md](pilot/longitudinal/widths.md) | the widest regression of every registered in-sample longitudinal study |

**The defect is live.** `G01` reads `supported` for a two-visit `LTMLE` with censoring at any width, and so does every row of section 4.
Nothing reads the width of a longitudinal fit: `classify_longitudinal_fit` (`_support.py:5938`) sets no `design_width`.

**What the pilots show** (SE/SD of a plan's level and of the contrast, coverage of the contrast; the Monte Carlo error of a ratio is about .018 at 1,500 draws and .022
at 1,000; `r` is columns per row that follows the plan at the last visit):

| design | r near .02 | r near .10 | r near .20 |
| --- | --- | --- | --- |
| `LTMLE`, 2 visits, baseline covariates | .992, .994, .949 | .907, .915, .937 | .870, .874, .904 |
| `LTMLE`, 2 visits, covariates at each visit | 1.002, .986, .941 | .946, .923, .931 | .893, .880, .917 |
| `LTMLE`, 3 visits, baseline covariates | .987, .992, .949 | .913, .881, .909 | .829, .809, .873 |
| `LTMLE`, 3 visits, covariates at each visit | .966, .962, .941 | .927, .943, .929 | .872, .849, .901 |
| `SDR`, 2 visits, confounded | .988, .967, .936 | .919, .925, .925 | |
| `SDR`, 3 visits, confounded, about 540 followers | .942, .964, .943 | .915, .943, .933 | |
| survival, held treatment, `LTMLE` | .999, .997, .942 | .963, .983, .955 | |
| survival, held treatment, `SDR` | .989, 1.023, .952 | .948, .952, .945 | |
| survival, held treatment, hazard, `r` of the rows at risk | .991, 1.004, .951 | running | |
| 50 or 100 clusters of 40, treated by row, .20 column per cluster | .973 to 1.009, .972 and .976, .930 and .939 | | |
| clusters treated whole, 2 columns on 400 and 200 clusters (about 100 and 50 follow) | .975 and .999, .968 and .969, .927 and .945 | | |
| clusters treated whole, 8 columns on 200 clusters (about 50 follow, `r` .16) | | | .889, .839, .891 |

No cell at the limit has a ratio that its error separates from the formula's .98. The lowest is the confounded three-visit `SDR` level, .942 with an error of .022, where 70 of
1,000 fits also withheld an interval for lack of support. [narrow.py](pilot/longitudinal/narrow.py) runs that law at 3 and at 10 columns with 4,000 draws, to separate
width from the small number of followers. The remaining cells of `routes.py` and `routes2.py` are running. Revision 2 reports them, and a cell that contradicts the
limit changes section 2.

## 1. Scope

**Ships**

1. A width condition on each in-sample node regression. The columns it fits are compared with the rows it is fitted on. An estimate that
   reads a regression past .02 column per row reads experimental and says which plan, which visit and how many rows.
2. The condition **per estimate**, not per fit: an early horizon or a well-followed plan keeps its label when another does not.
3. The reason in the summaries, exported rows, the assessment, plots, bands, bootstrap records and derived contrasts, with advice.
4. A registered study, `in-sample-design-width-longitudinal`.
5. Docs.

**Does not change:** any estimate, standard error, interval, reference or status; cross-fitted fits; the point estimate's own support.

**Out of scope, with the reason**

- `SequentialIPW` fits no outcome regression on the covariates. Mechanisms are not counted (Part A, section 2).
- `StructuralNestedMean` and `BlipProjection` have no in-sample row, so an in-sample fit reads experimental today. Their
  regressions are of another kind (residual on residual), which this derivation does not cover.
- A learned regimen and `repeats` above 1 need folds, so neither has an in-sample fit.
- An outcome learner outside the Donsker classes. `IN_SAMPLE_ADAPTIVE_REASON` covers it.
- A corrected in-sample variance, as in Part A.

## 2. Theory

**Which rows.** The iterated-mean recursion of a plan regresses node `t` on the `m_t` rows that follow the plan and stay observed through
`t` (`masks.following(t)`), with `d_t` history columns. Along a plan `m_t` can only fall, and without a Markov order `d_t` can only
grow, so the last node read is the worst. With `n` rows, two fair visits leave `n/4`: 25 covariates on 1,000 rows are .025 column
per row of the sample and .10 per row fitted. That is why Part A's point formula understates the loss.

**The size of the loss.** Take least squares at each node, baseline covariates, constant known mechanisms, constant error
variance `σ²` at the last node `K`, `m = m_K`, `r = d/m` and `F = m/n`.

- The estimate is `mean_n(Q̂_1)`. The node-`K` error enters as `ē_K + (W̄_n - W̄_K)'(b̂ - b)`. The two parts are uncorrelated, because `b̂`
  reads deviations from the followers' mean. The first has variance `σ²/m`. The second has about `σ²/m · (1 - F) r/(1 - r)`.
- The influence curve reads the training residuals at node `K`, whose mean square is `σ²(1 - r)`. The error of `b̂` that leaves
  those residuals returns in the spread of `Q̂_1` over the `n` rows, which adds `σ²/m · F r`.
- So on the share of the variance that comes from the regression errors,
  `(SE/SD)² ≈ (1 - r + F r) / (1 + (1 - F) r/(1 - r))`, and to first order `SE/SD ≈ 1 - (1 - F) r = 1 - d (1/m - 1/n)`.

The rest of the variance, from the spread of `Q_1` over the rows, only dilutes the loss.

**It does not compound over nodes.** What the residual at node `t` loses to the fit there, the recursion carries to node `t - 1`,
whose residual shows it again except for the part lost in that fit. The losses add as
`Σ_t d_t (1/m_t - 1/m_{t-1})` with `m_0 = n`, which is at most `max_t(d_t) / m_K`. With one `d` it telescopes to `d (1/m_K - 1/n)`. `SDR`
regresses a transformed outcome, whose earlier residuals hold the later ones again, and has the same sum. `exact.py` computes
both sides exactly in the errors: at `d/m` near .1 the exact ratio, the formula and the first-order term agree within .005 on seven
follow patterns from one to five visits, for both estimators.

**The limit is Eric's .02.** `1 - d_t/m_t` bounds the first-order `SE/SD` from below, so .02 loses at most half a percentage point of coverage,
the tolerance he set on 2026-12-22. It is Part A's rule for a regression fitted in one treatment group: columns per row of that group. The bound is
loose by `1 - F`, at most a factor of two for a plan that half of the rows or fewer follow. The sharper `d (1/m - 1/n)` is not used: it
assumes constant mechanisms, and it would let a plan that nearly everyone follows carry any width. No other number is
proposed, so no new decision is asked of him.

**The bias term** at a fixed ratio has no theorem, as in Part A. The claim rests on the sizes measured, and the ladder of the study names them.

**Units.** `d` is counted by `design_columns` of Part A, unchanged. `m` depends on the regression:

| regression | rows | columns |
| --- | --- | --- |
| iterated-mean node (`LTMLE`, `SDR`, `SequentialGComputation`), any plan | Kish size of the weights on `masks.following(t)`. For a label or rule node those are the followers. For a policy node they are the rows whose observed treatment the policy can draw | the columns of `outcome_design`: the covariate history, and the treatment block of every policy node |
| `IPSI` | the same function fits it, on every observed row, with the treatment blocks | the same |
| hazard at a node (`survival_model="hazard"`, `SurvivalCTMLE`) | Kish size on the rows at risk and observed at the node, over all plans | `history_width(t, include_current=True)` |
| pooled hazards (`hazard_pooling="pooled"`) | **persons**: the Kish size of `w_i T_i`, with `T_i` the person's visits at risk | the same, and one column for time |
| continuation of a hazard fit with later covariates | **persons** in `train`, the plan's rows that enter the next node | the slot design, and one column per later visit |
| parametric g-formula, each outcome, covariate and hazard model | the rows the model is fitted on; persons when it pools visits | the model's design |
| a learner with treatment-by-covariate products, beside treatment columns | also the rows of the fit that follow the estimate's plan (at a policy node, the smallest treatment level on the plan), against the columns that vary within them | Part A's `within_arm` |

*Persons and not person-visits.* The curve sums a person's residuals over visits. A baseline covariate has the same value at each visit, so
those residuals share one leverage and their losses add inside the square: with `T` visits a person's expected loss is `T² · d/(nT)` on a
variance of `T`, a share of `d/n`.

**A node reads either learner.** Node `t` is fitted by `outcome_learner` at the estimate's own horizon and by `pseudo_learner` before it
(`sequential.py:4120`), or by `pseudo_learner` at a bounded node, so the count uses the one that fitted. An estimate at horizon `h` reads nodes
`1..h`. A contrast reads both plans. A working-model coefficient reads every plan and horizon of its cause.

**Clusters.** Part A's rule per regression, on the clusters that hold its rows. The gate `arms_vary_by_cluster` reads the plan's follow
indicators through the node, the arms `_follow_arms` (`estimator.py:5579`) already builds for the effective count.

- The gate fires: the Kish size of the followers' cluster weights, limit .02.
- It is silent: that size with the .20 cap, and the rows with .02.
- A plan with a policy node or a modified treatment has no follow indicator, so it reads clusters, like a dose in Part A.
- A hazard fit reads the indicators of the treatment levels, as a point fit does.

**Studied designs.** `STUDIED_DESIGNS` gains pairs with Part A's rule: no more columns and no fewer units, of the same kind, than a gated
cell that passed. Section 4 lists them. A lower bound never meets a pair.

**The nuisance standard.** As in Part A: the rule reads a class, its fixed basis and a declared width, and no penalty or performance.

**Linear-remainder check.** Not applicable: no estimator or interval changes.

## 3. Code

| file | change |
| --- | --- |
| `_design_width.py` | `node_widths(estimator, data, plans, horizons, *, engine, row) -> NodeWidths`: every regression as `(plan or None, visit, role, DesignWidth)`. `NodeWidths.of(plans, horizon)` returns the governing one, the largest excess over its limit, or `None`. It reads `plan.masks(data)`, `history_width` (`data.py:4212`) and the block widths, and builds no design. New units: `plan_rows`, `plan_clusters`, `plan_equal_clusters`, `risk_rows`, `risk_clusters`, `risk_equal_clusters`, `persons`. `DesignWidth` gains `plan: str \| None` and `visit: int \| None` |
| `_design_width.py` | split `_candidates` so that the point and the longitudinal reader share the unit logic: weights, rows, cluster codes and arms go in, ratios come out |
| `_design_width.py` | `states_wide_design` also recognizes the longitudinal opening, so one function serves both summaries |
| `_support.py`, beside `qualify_target` (`:5218`) | `qualify_width(record, width, kind, options)` appends the sentence. A supported record becomes experimental with its row, limits and kept conditions. It leaves `row_record` empty |
| `longitudinal/estimator.py:8423` | after the last step that stamps a label and **before** the target check, apply `qualify_width` to the report, each draw, the components of each contrast and the unprojected levels. Before, because `before_target_check` hands a measured band the record from before that check, which must hold the width |
| `longitudinal/estimator.py:10440` | the same for bootstrap records, at the place `with_bootstrap_target_check` runs |
| `estimator.py:8190` | compute `node_widths` once after the classification, only for a single-fold fit that records support. Bootstrap replicates and refits of a refuter do not classify, and do not compute it |
| `longitudinal/_summary.py:754`, `_gformula_summary.py`, `vocabulary.py` | a `wide_design` note, as `_point_summary.py:811`: one note that names the estimates. The flexible-learner note still prints when another learner is not parametric |

A width that raises marks every estimate of the fit as unread, experimental, with Part A's sentence. It never fails the fit and never makes a label
`UNCLASSIFIED`. `band_support`, `combine_support`, `contrast`, `rmst` and a saved result carry the reason with no change, because it is part of the record. A replay
(`_with_support_of`, `:14746`) copies the source record; a test pins it. `support_for` and `Classification.design_width` do not change.

**Text**

> At visit 2 the outcome model of plan "always" fits 50 columns to the 488 effective rows that follow the plan and are still observed (0.102 per
> row), and is evaluated on the same rows. Above 0.02 the residuals the interval reads can be too small, and the interval too narrow. The
> count is of columns offered to the learner, not of those a penalty keeps.

For a hazard: "At visit 4 the hazard model fits 54 columns to the 1,190 effective rows at risk". For a pooled one: "the 1,000 people it
reads". A policy plan says "the rows on the plan". The cap, refit intervals, a studied pair and a lower bound use Part A's sentences with this opening.

**Advice.** "Cross-fit (n_folds of two or more, or cross_fitting=CrossFitting() on a study), or adjust for fewer covariates chosen before looking at
the outcomes." An unbounded outcome takes Part A's second form. `SequentialGComputation` and `ParametricGFormula` cannot be cross-fitted, so
theirs is "Adjust for fewer covariates chosen before looking at the outcomes, or fit LTMLE with n_folds of two or more."

## 4. Rows and studies that move

[widths.md](pilot/longitudinal/widths.md) lists the largest ratio in one replicate of each registered study's primary, scaled to the smallest
`n` among its calibration cells. One replicate puts four rows past .02 at a gated size or close to it: `G48.in_sample`, `G06`, and
the five-visit categorical rows of `G46`. The nearest inside are `longitudinal-sdr` (.0194), `hazard-time-varying` (.0185) and `long-horizon-ltmle` (.0154).

The implementer reads every gated cell, not only primaries: at least 99.5% of its registered draws must stay inside, or the row gets a pair from
that cell, or the cell is named here by a plan revision. **Stop rule:** never raise a limit. Expected pairs:

| row | pair | from |
| --- | --- | --- |
| `G06` | 2 columns on the fewest followers that 99.5% of draws at 10 clusters of 10 hold, as rows and as clusters | `few_cluster_reference/ltmle_in_sample`, if the gated cell at 10 clusters licenses the row |
| `G48.in_sample` | the columns that `CellMeans` builds, on the smallest group it is fitted on in 99.5% of draws, near 90 rows | its calibration cells at n = 16,000 |
| `G46.tmle.categorical_*`, `G46.sdr.sdr_categorical_*` | 5 columns on the fewest followers that 99.5% of draws hold, near 200 | the `known_mechanism` cells of `long-horizon-categorical-ltmle` and `long-horizon-sdr` |

Study learners that build their own columns (`CellMeans` and similar) are lower bounds. Those whose study needs a pair declare
`cleverly_design_columns`, in the study's own module and with no refit.

## 5. Tests

New `tests/unit/test_design_width_longitudinal.py`:

- **The loss, exactly.** The algebra of `exact.py` in one test: two and three nodes, `LTMLE` and `SDR`, a narrow and a wide design. The ratio
  matches the formula within .01. The reported standard error of a fit equals the matrix form on one draw. Controls that must fail: true errors in
  place of training residuals, and `n` for `m`.
- **The rows.** `m` equals the rows of the mask handed to the learner, read by a spy on `cross_fit_predictions`, for each regression of the table in
  section 2: static, dynamic, stochastic and shifted plans, censoring, an event, a competing cause, weights, a Markov order, a held treatment, pooled
  hazards and a continuation. `d` equals the columns that the spy sees.
- **Which learner.** A wide `pseudo_learner` with a narrow `outcome_learner`, and the reverse, at horizons 1 and 2.
- **Per estimate.** A three-visit survival fit that is inside at visit 1 and past at visit 3: only visit 3 is experimental, and
  the contrast, the restricted mean and the band that read it. A rare plan beside a common one: the common level stays supported.
- **The edge.** Exactly .02 is supported and one more column is not.
- **Persons.** A pooled hazard over five visits counts people. A mutation that counts person-visits must fail.
- **Clusters.** Whole and by-row treatment, the cap, a policy plan, and 10 clusters at the `G06` pair and one column past it.
- **Kinds.** Influence curve, percentile and studentized bootstrap, linearized and refit replicate weights, `variance="policy_weighted"`.
- **Not counted:** cross-fitted fits, `SequentialIPW`, mechanisms, constant learners, adaptive learners (their own reason stays).
- **Surfaces.** Summary, `to_frame`, assessment, plot, `curve`, `contrast`, `rmst`, band, save and load, truncation replay: the reason once each, with
  the advice of the estimator.
- **Order.** A band over exactly the row's measured targets, with one member past its limit, is experimental. Applying the width after the target check must fail this.
- **Failure.** A reader that raises leaves the fit intact, with the unread sentence.
- **Mutations**, each of which must fail a test: rows of the sample for followers, rows at risk for followers, the first node for the
  last, raw rows for the Kish size, current-visit covariates for the history, no policy blocks, one plan's width for all, no width at all.

`test_design_width_studies.py` gains the longitudinal rows: one replicate of each primary, and each row's case in `support_cases.CASES`. Its
`UNREAD` list loses the longitudinal studies, so none can pass by reading nothing.

## 6. Study: `in-sample-design-width-longitudinal`

Python only, no comparator: no implementation claims this label. Gates, families, replications and readers are those of `in-sample-design-width`, and
its law module supplies what it can. The truth is Gauss-Hermite quadrature over the normal index, exact at any width.

**Cells at the limit** (`d` is the most columns for which 99.5% of draws stay inside .02; the design test recomputes it). Each gates one contrast,
and one level is reported.

| cells | design | rows | nodes |
| --- | --- | --- | --- |
| 1, 2 | `LTMLE`, baseline covariates, randomized | 4,000 and 16,000 | 2 |
| 3, 4 | `LTMLE`, covariates at each visit, treatment depends on the past, logistic mechanism | 4,000 and 16,000 | 2 and 3 |
| 5 | as 3, with 10% censored at each visit, so that it matches `G01` | 4,000 | 2 |
| 6 | continuous bounded outcome, error variance and treatment depend on the covariates | 4,000 | 2 |
| 7, 8 | `SDR`, the laws of 3 and 4 | 4,000 and 16,000 | 2 and 3 |
| 9 | `IPSI`, odds ratio 3 against the natural course | 2,000 | 2 |
| 10 | `LTMLE`, two stochastic policies | 2,000 | 2 |
| 11, 12 | iterated-mean survival, one held treatment; a treatment at each visit | 4,000 and 8,000 | 4 and 3 |
| 13, 14 | hazard survival, held, iterative and one-step targeting | 2,000 | 4 |
| 15 | hazard survival, a treatment at each visit | 4,000 | 3 |
| 16 | hazard survival with later covariates (the continuation) | 8,000 | 3 |
| 17 | pooled hazards | 2,000 | 4 |
| 18 | `LTMLE` with weights of Kish size .8 n | 5,000 | 2 |
| 19 | clusters of 40, treated by row, covariates by cluster, at the cap | 100 clusters | 2 |
| 20 | clusters of 20, treated whole, covariates by cluster | enough for 2 columns | 2 |
| 21 | working-model coefficient over cumulative treatment | 4,000 | 2 |
| 22, 23 | `SequentialGComputation` and `ParametricGFormula` | 2,000 | 2 |
| 24 | low-dimensional control, 3 columns | 2,000 | 2 |

**Controls, past the limit.** Every draw must carry the condition by its text.

| control | must show |
| --- | --- |
| `LTMLE`, two and three nodes, ratio .2 | upper end of the SE/SD interval below .95 |
| `LTMLE`, two nodes, .10 column per row of the sample (ratio .4), the audit's kind of width | the same, below .80 |
| `SDR`, two nodes, ratio .2 | the same, below .95 |
| hazard, a treatment at each visit, and held, ratio .25 of the rows at risk | the same, below .95 where the pilot supports it, else reported |
| clusters treated whole, 8 columns on 200 clusters | the same, below .95 where the pilot supports it, else reported |
| an early horizon of a fit whose last horizon is past | the early estimate keeps its label in every draw |

**Sizing.** 20,000 replications a cell at the limit and 8,000 a control, as in Part A. Before the declaration each cell gets a pilot of its exact design of at least
4,000 draws. The design test computes the pass probability of all gated cells together, which must reach .90. Expected SE/SD at the limit is .98 or more by the formula.
A design that cannot reach the eligibility gate is made less confounded before the declaration, never after a run.

**Budget.** About 550,000 fits at .04 to .3 s, near 25 CPU-hours: 6 to 8 hours on one 4-core session, or two shards.

**Red reading.** None is predicted. A red cell at the limit means that the count of rows or the limit is wrong for that design. Diagnose it, revise the plan, and never move
a limit or a threshold to pass it. A control that is not narrow is a finding about the formula, not a pass.

**Existing studies** all stand: no estimate or interval changes.

## 7. Plots and assessment

No result class, method, engine, target, estimand, support-key value or sweep kind is added. Every plot and every refutation, validation and sensitivity operation
keeps its answer. Those that print a support reason print this one (section 5, surfaces).

## 8. Docs

- `docs/technical-reference/inference.md`, "Width of an in-sample outcome model": the derivation, the table of units and the limits.
- `docs/technical-reference/longitudinal-tmle.md`: the single-fold section (`:2916`), and the studied pairs near `:2316`.
- The survival, incremental, g-formula and replicate-weight pages where they describe an in-sample fit.
- `docs/user-guide/reading-output.md`, `methods-learners.md`, `longitudinal-plans.md`: how to count the rows on a plan, and what to do.
- `docs/architecture-invariants.md`: the Donsker condition is read per node regression.
- The limits of the rows in section 4, the study's evidence page, the evidence, index and validation-grid pages.
- Tutorials and examples whose label moves draw more rows, or say why the label moved. Then `python -m tests.docs_impact` and `nox -s docs`.

## 9. Order of work

1. Units shared between readers, then `node_widths`, `qualify_width`, texts and tests. 2. The list of moved labels, pairs and declared widths.
3. Implementation review. 4. Study pilots, declaration, design review, run, read. 5. Docs and docs review. 6. PR.

X320 edits `validation/_interpretation.py` and not these files. X276 (#1281) and X238 (#1269) edit `_support.py`: whichever lands second merges main.

## 10. Open questions

1. *Is .02 right for longitudinal fits?* Yes, on the rows each regression is fitted on. A two-visit trial of 1,000 people has about 250 on each static plan, so
   an in-sample fit is supported up to 5 columns at visit 2. It follows from Eric's tolerance and the derivation, so it is not put to him again. The handoff says so in plain words.
2. *Per estimate or per fit?* Per estimate. A fit-level label would hold back a well-measured early horizon because of a late one.
3. *Should a penalty lower the count?* No, as in Part A.
