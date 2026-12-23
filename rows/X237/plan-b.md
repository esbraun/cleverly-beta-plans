# X237 Part B plan: read the width of an in-sample longitudinal fit

Rev 7, 2026-12-23

Part A is [plan.md](plan.md): point fits, limit .02 column per effective unit, module `src/cleverly/_design_width.py`. Part B
applies the rule to the in-sample fits of `LTMLE`, `SDR`, `IPSI`, `SurvivalCTMLE`, `SequentialGComputation` and `ParametricGFormula`.
Code is cited at cleverly-tmle `40bdbdc3` (`claude/x237-batch-head`), which merges through a batch PR. Branch from main once it is there.

## 0. Sources and evidence read

| source | what it gives |
| --- | --- |
| Part A's [plan](plan.md) sections 0 and 2, and its registered study `in-sample-design-width` (73 of 73 gated cells pass) | the loss of a point fit, the .02 limit, the .20 cap per cluster, the column count |
| Cattaneo, Jansson and Newey, arXiv 1507.02493v2, read in Part A | the uncorrected Eicker-White variance is biased downward unless `K/n → 0` |
| `sequential.py:3821` `outcome_design`, `:4014` `_fit_node_regression`; `hazard.py:1566` `fit_hazards`; `hazard_backward.py:778` `fit_continuation`; `pooled_hazards.py` | which rows and columns each regression is fitted on |
| [exact.py](pilot/longitudinal/exact.py), [output](pilot/longitudinal/exact.txt) | the loss of section 2, exact in the errors, for `LTMLE` and `SDR` |
| [pilot 8](pilot/longitudinal/pilot8.txt), 1,500 draws a cell | static regimens at two and three nodes, ratios .02 to .2 |
| [routes](pilot/longitudinal/routes.txt) and [routes2](pilot/longitudinal/routes2.txt), 1,000 draws a cell | the other estimators, survival, clusters, weights, policies and the size ladder |
| [widths.md](pilot/longitudinal/widths.md), [events-per-study.md](pilot/longitudinal/events-per-study.md) | the widest regression of every registered in-sample study, by rows and by events |
| [weight_units.py](pilot/longitudinal/weight_units.py), [event_units.py](pilot/longitudinal/event_units.py) and their output | which effective sizes bound the loss under weights, exact in the errors |
| [review 3](plan-b-review-3.md) and its [scripts](pilot/longitudinal/review3) | a state that persists, causes and horizons, the g-formula's models |
| [review 2](plan-b-review-2.md) and its [scripts](pilot/longitudinal/review2) | weights that follow risk, common uneven risk, `E` under declared bounds, the cells of section 4 |
| [review 1](plan-b-review.md) and its [scripts](pilot/longitudinal/review1) | uneven risk, closing sites, growing `d_t` |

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
| survival, held treatment, hazard, `r` of the rows at risk | .991, 1.004, .951 | .951, .866, .914 | |
| 50 or 100 clusters of 40, treated by row, .20 column per cluster | .973 to 1.009, .972 and .976, .930 and .939 | | |
| clusters treated whole, 2 columns on 400 and 200 clusters (about 100 and 50 follow) | .975 and .999, .968 and .969, .927 and .945 | | |
| clusters treated whole, 8 columns on 200 clusters (about 50 follow, `r` .16) | | | .889, .839, .891 |

No cell at the limit has a ratio that its error separates from .98, for these common and moderately uneven risks. Rare and strongly uneven risks do (section 2, "counts events too").
The lowest cell, the confounded three-visit `SDR` level at .942, was noise and a small sample: with 2,800 draws ([narrow.txt](pilot/longitudinal/narrow.txt)) that law reads .973 and .982 at 3 columns and
.974 and .982 at 10. Its 180 of 3,000 failures are intervals withheld for lack of support, at either width.
Further cells near .02, at 1,000 draws: weights of Kish size .8 n, `LTMLE` 1.001, .969, .936 and `SDR` .990, .957, .937. Stochastic policies, `LTMLE` .989, .971, .938 and `SDR` 1.001, .994, .941. One-step hazard
.975, .956, .946. Near .10 the contrasts read .883 (weights), .891 (policies), .866 (iterative hazard) and .912 (one-step hazard).
`IPSI` reads 1.013, .976, .943 near .02 and .942, .851, .906 near .10. The parametric g-formula reads .992, .976, .941 and .932, .916, .930.
A survival treatment at each visit reads .979, .994, .958 (`LTMLE`), .996, .991, .944 (`SDR`) and .986, 1.007, .954 (hazard). Sequential g-computation reads .977 and .978 at 10 columns against .990 and .996 at 2
([gcomp.txt](pilot/longitudinal/gcomp.txt), 4,000 draws), so its .916 and .933 in `routes.txt` were noise. The ladder of sizes at the limit reads .978, 1.003 (8,000 rows, two visits), .949, .969 (32,000 rows and 160 columns, 500 draws, error .03),
.976, .990 (16,000 rows, three visits) and 1.034, .972 (32,000 rows, four visits).

## 1. Scope

**Ships**

1. A width condition on each in-sample node regression. The columns it fits are compared with the rows it is fitted on, and for a target
   that is an event also with the events among those rows. An estimate that reads a regression past .02 column per unit reads experimental and says
   which plan, which visit and how many rows or events.
2. The condition **per estimate**, not per fit: an early horizon or a well-followed plan keeps its label when another does not.
3. The reason in the summaries, exported rows, the assessment, plots, bands, bootstrap records and derived contrasts, with advice.
4. The same count of events in Part A's point rule, if Eric agrees (section 10).
5. A registered study, `in-sample-design-width-longitudinal`.
6. Docs.

**Does not change:** any estimate, standard error, interval, reference or status; cross-fitted fits; the point estimate's own support.

**Out of scope, with the reason**

- `SurvivalDRTMLE` accepts `n_folds=1`, but its rows are cross-fitted only, so an in-sample fit reads experimental today. The reader skips it.
  `RieszLTMLE` is always cross-fitted.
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

**A logistic regression counts events too.** The leverage of a logistic regression follows `v = p(1 - p)`, and its residuals have variance `v`. The share of the residual
variance that the fit absorbs is then `Σ v_i h_i / Σ v_i`, about `Σ v_i² d / (Σ v_i)² = d/K`, where `K` is the Kish size of `v` over the rows. `K = m` when all rows share one
risk, and it is smaller when risks differ. The linearized calculation of [review 1](pilot/longitudinal/review1/logit_exact.txt) gives .959 where the count of rows
promises .980.

With weights the loss is `d/K` with `K` the Kish size of `w v`. For least squares that is the Kish size of `w`, the row count Part A uses: [weight_units.txt](pilot/longitudinal/weight_units.txt) finds the exact
ratio within .011 of `1 - d/Kish(w)` on five weight laws. [event_units.txt](pilot/longitudinal/event_units.txt) finds the logistic loss within .012 of `d/K` on six laws, after the loss at one column.

- `K` depends on the fitted risks, and a rule that read them would follow how the learner did (the nuisance standard). A bound needs only the outcome. From `v ≤ 1/4`, `K = (Σ wv)² / Σ w²v² ≥ 4 (Σ wv)² / Σ w²v`. For a rare outcome `v` is
  about the risk, so this is about `4E` with **`E = (Σ wy)² / Σ w²y`**, the Kish size of the events. It equals their number when the weights are equal. `E` is the smaller of this size for the events and for the non-events.
- So `d ≤ .02 · 4E` keeps `d/K` near or below .02. That is one column per 12.5 events, from Eric's tolerance and with no new number.
- A sum such as `Σ wy · Σ w / Σ w²` would be wrong: it counts an upweighted event as several. With weights that follow the risk it passes a fit whose contrast reads .937 (review 2, finding 1).
- `4E ≥ m` at equal weights when the outcome's share is between .25 and .75, so the condition binds only outside that range.
- It also covers a loss beyond first order that a hazard shows when its events are fewer than its columns: at 40 columns and about 22 events a visit `d/K` is .03, and the contrast reads .916.

**What the count does not bound.** `Σ wv` is far below `Σ wy` when most events fall on rows of high risk, and then a few uncertain rows hold most of `v`. No count of the outcome alone can see this. Three examples, at the edge of the rule. They are sizes that were
found and not a maximum:

| design | size |
| --- | --- |
| covariates that nearly determine a common outcome | index SD 4: `(1 - F) d/K` is .029 to .036, and fits read .972 and .973 for the contrast against .994 and 1.000 at two columns. Index SD 6: .040 to .058 |
| heavy weights on a stratum of risk .6 | .044 lost at `d/(4E)` = .019, of which .008 at one column |
| a state that persists: 10% of rows keep it (risk .97), 2% are uncertain, the rest enter it at .004 | `d/K` = .09, linearized SE/SD .919. Fits read .953 at 17 columns against .983 at 2, a ratio of .970 with error .022, so its true size is open |

So the claim is: the loss is about half a point of coverage when the outcome's residual variance is spread over many rows. When few rows hold most of it, the loss can be larger, and the count does not show that. The study's page, the user guide and each row's limits say so and give the three
examples with their measured sizes. The advice there is to cross-fit such an outcome. Cells 32 and 33 gate the first two, and cell 35 reports the third.

**Pilots of the count of events** ([rare.py](pilot/longitudinal/rare.py), [events.py](pilot/longitudinal/events.py), 4,000 draws a cell, error of a ratio about .011). Entries are SE/SD of the level and of the
contrast, and the coverage of the contrast:

| law | columns | `d/m` | `d/(4E)` | result |
| --- | --- | --- | --- | --- |
| two visits, uneven risk, about 105 events on the rarer plan | 3 | .002 | .007 | .996, .991, .946 |
| | 11 | .006 | .026 | .982, .976, .946 |
| | 25 | .013 | .060 | .973, .963, .939 |
| | 40 | .020 | .096 | .957, .939, .931 |
| point `TMLE`, 4,000 rows, even and rare risk, 86 events | 3 | .001 | .009 | .984, 1.005, .956 |
| | 40 | .010 | .116 | .996, .975, .948 |
| | 80 | .020 | .232 | .961, .943, .940 |
| point `TMLE`, 4,000 rows, uneven risk, 239 events | 3 | .001 | .003 | 1.005, .989, .952 |
| | 40 | .010 | .042 | .984, .973, .941 |
| | 80 | .020 | .084 | .975, .929, .931 |
| held hazard, four visits, about 22 events a visit | 3 | .001 | .034 | .992, .996, .952 |
| | 6 | .003 | .067 | .996, .986, .948 |
| | 12 | .006 | .134 | .990, .986, .948 |
| | 20 | .010 | .224 | .991, .977, .948 |
| | 40 | .019 | .45 | .951, .916, .933 |

Every cell with `d/(4E)` at or below .026 is within its error of .98 or above. At `d/m` = .02 with few events every contrast falls short of .98, to between .916 and .943, and covers .931 to .940. The bound is tight
to within a factor of two or three where risks differ, and loose for a small and nearly even risk: those hazards lose little up to about one column per event. A looser limit on `E` would
pass the uneven laws at .96, and the reader cannot tell the two apart without fitted risks, so the limit stays at the bound.

These cells are unweighted, with a binary outcome at the last node or a hazard. `E` falls along a plan as `m` does, so an earlier node governs only when its learner is wider. Cell 34 covers that.

**When a target counts events.** Only when the data say so, never from the range of the target: a binary outcome, a survival or competing outcome, a hazard, a continuation, and an earlier node's prediction of one of these. The parametric g-formula adds each binary or categorical model whose score
enters its curve: the covariates' models and the natural treatment's. A categorical target takes its smallest class among those present, against the columns of one class. The targets of a continuation and of an earlier node are a later fit's predictions, so
`E` reads fitted values there, as a count and not as a measure of fit.

- A declared node bound rescales the target that the learner sees. `E` is read on the target before that scaling, so a declaration does not move the label. That is the smaller count for a bound that starts at 0. For a bound with a positive lower end
  the scaled count can be smaller and the rule is then not conservative. The docs state this beside the gap of the last item.
- A continuous or repeated continuous outcome reads rows only. `LTMLE` and `SDR` scale every outcome to [0, 1], so a count on that scale would move with the declared `q_bounds`, from .007 to .39 for one regression.
- An `SDR` node before the last regresses a transformed outcome that leaves [0, 1]. It counts no events of its own, and the last node counts them.
- A linear learner on a binary target has leverage that does not follow `v`. It takes the same rule, because the package cannot tell the link of every learner.
- A quasi-binomial fit of a skewed bounded outcome has the leverage of `v` and no event to count. That gap is stated in the docs, and cell 6 has a skewed mean so that it is measured.

**The limit is Eric's .02.** For least squares `1 - d_t/m_t` bounds the first-order `SE/SD` from below, and for a logistic regression `1 - d_t/min(m_t, 4 E_t)` does, but
for the designs named above. So .02 loses about half a percentage point of coverage, the tolerance he set on 2026-12-22. It is Part A's rule for a regression fitted in one treatment group: columns per row of that group. The bound is
loose by `1 - F`, at most a factor of two for a plan that half of the rows or fewer follow. The sharper `d (1/m - 1/n)` is not used: it
assumes constant mechanisms, and it would let a plan that nearly everyone follows carry any width. The limit is one number for
both units. Whether events should count, here and in Part A, is asked of him (section 10).

**The bias term** at a fixed ratio has no theorem, as in Part A. The claim rests on the sizes measured, and the ladder of the study names them.

**Units.** `d` is counted by `design_columns` of Part A. Its flag `indicators=True` assumes that the product of two treatment columns is zero, which holds within one node only.
Pass it when the design holds the block of one node, and `False` with blocks of several. The number of treatment columns is the sum of the blocks in the design. `m` depends on the regression, and `E` is read on
the same rows with the same weights:

| regression | rows | columns |
| --- | --- | --- |
| iterated-mean node (`LTMLE`, `SDR`, `SequentialGComputation`), any plan | Kish size of the weights on `masks.following(t)`. For a label or rule node those are the followers. For a policy node they are the rows whose observed treatment the policy can draw | the columns of `outcome_design`: the covariates of `covariate_history(t)`, which holds no treatment, and the treatment block of every policy node. Under a Markov order the window's covariates, and the blocks of its policy and rule nodes |
| `IPSI` | the same function fits it, on every observed row, with the treatment blocks | the same |
| hazard at a node (`survival_model="hazard"`, `SurvivalCTMLE`) | Kish size on the rows at risk and observed at the node, over all plans. For a later cause, without the rows that had an earlier cause's event. The smallest over causes counts | `history_width(t, include_current=True)` |
| pooled hazards (`hazard_pooling="pooled"`) | **persons**: the Kish size of `w_i T_i`, with `T_i` the person's visits at risk | the same, and one column for time |
| continuation of a hazard fit with later covariates | **persons** in `train`, the plan's rows that enter the next node: the Kish size of each person's summed weights, which include the remaining risk | the slot design, and one column per later visit less one, because the visit indicators repeat the intercept |
| parametric g-formula, each outcome, covariate and hazard model, and the natural-treatment model where the curve reads its score | the rows the model is fitted on; persons when it pools visits | the model's design |
| a learner with treatment-by-covariate products, beside treatment columns | also the rows of the fit that follow the estimate's plan (at policy nodes, the smallest combination of levels on the plan, over the nodes whose blocks are in the design), against the columns that vary within them | Part A's `within_arm` |

A hazard node with no event, and any regression whose target is constant, fits nothing and is not counted.

*Persons and not person-visits.* The curve sums a person's residuals over visits. A baseline covariate has the same value at each visit, so
those residuals share one leverage and their losses add inside the square: with `T` visits a person's expected loss is `T² · d/(nT)` on a
variance of `T`, a share of `d/n`. The events of a pooled hazard are counted once a person, as they occur.

**A node reads either learner.** Node `t` is fitted by `outcome_learner` at the estimate's own horizon and by `pseudo_learner` before it
(`sequential.py:4120`), or by `pseudo_learner` at a bounded node, so the count uses the one that fitted. An estimate at horizon `h` reads nodes
`1..h`. That holds for hazards and iterated-mean nodes. A continuation of node `k` holds the visits after `k`, so an estimate at horizon `h` reads the continuations of nodes `1..h - 1` only.
A projected (isotonic) level takes the width of its own horizon: the projection moves the point, and the influence curve and its standard error stay those of that horizon. A contrast reads both plans. A working-model coefficient reads every plan and horizon of its cause.

**Clusters.** Part A's rule per regression, with `m` the Kish size of the cluster weights of its rows. The gate `arms_vary_by_cluster` gets its own indicators, one for each node through `t`: the
mask of the rows fitted there, tested over **all** rows of the data. `_follow_arms` (`estimator.py:5579`) reads retention only through `t - 1`, so it misses sites that close at the
last visit. There, 20 columns on 100 remaining clusters read .869 and cover .912 ([site.py](pilot/longitudinal/review1/site.txt)). Tested on the fitted rows alone, an indicator is constant
and the gate never fires. `_follow_arms` keeps its other use.

- The gate fires: the Kish size of the followers' cluster weights, limit .02.
- It is silent: that size with the .20 cap, and the rows with .02.
- A plan with a policy node or a modified treatment has no follow indicator, so it reads clusters, like a dose in Part A.
- A hazard fit reads the at-risk masks by treatment level.
- Events are counted by row, beside either cluster rule.

**Studied designs.** `STUDIED_DESIGNS` gains pairs with Part A's rule: no more columns and no fewer units, of the same kind, than a gated
cell that passed. Section 4 lists them. A lower bound never meets a pair.

**The nuisance standard.** As in Part A: the rule reads a class, its fixed basis, a declared width, and the outcome's count of events. At an earlier node that count is a sum of predictions. It reads no setting, penalty or performance.

**Linear-remainder check.** Not applicable: no estimator or interval changes.

## 3. Code

| file | change |
| --- | --- |
| `_design_width.py` | `node_widths(estimator, data, plans, horizons, *, engine, row) -> NodeWidths`: every regression keyed by plan, cause, horizon, visit and role, because the recursion runs once for each plan, cause and horizon (`longitudinal/estimator.py:4536`, `:4993`). A key part is `None` when several estimates share the fit: a hazard has no plan and no horizon. The `visit` of a continuation is the node that fits it. `NodeWidths.of(plans, causes, horizon)` returns **every** ratio past its limit that the estimate reads, rows and events of each regression, before any pair: one cause for an iterated-mean estimate, every cause for a hazard one, whose incidence reads them all. It reads `plan.masks(data)`. The columns of an iterated-mean regression come from a new helper beside `outcome_design` (`sequential.py:3821`) that both call, so a count cannot drift from the design. `history_width` (`data.py:4212`) serves the hazard fits only, because it counts earlier treatments. New units: `plan_rows`, `plan_clusters`, `plan_equal_clusters`, `risk_rows`, `risk_clusters`, `risk_equal_clusters`, `persons`, `events`. `DesignWidth` gains `plan`, `cause`, `visit`, `role`, the `horizon` of the estimate that reads it, and `refits`, whether the fit's variance comes from refits (refit replicate weights, the cluster jackknife), each optional, and the sentence names the cause when there are several |
| `_design_width.py` | split `_candidates` so that the point and the longitudinal reader share the unit logic: weights, rows, cluster codes and arms go in, ratios come out |
| `longitudinal/estimator.py`, after the recursion | the events of an earlier node's or a continuation's target exist only after the later fit. So the masks and columns are read before the fits, and `E` is recorded by the fit functions (`_fit_node_regression`, `fit_hazards`, `_fit_pooled_hazards`, `fit_continuation`, and `_fit_response` of the g-formula, `gformula.py:999`) as `Σ wy` and `Σ w²y` for each class of the target: two for a binary one, one for each class of a categorical one. The intermediate records are not kept (`_NodeRegression` is dropped at `sequential.py:4457`, `sdr.py` and `ipsi.py` have a `_Node` of their own, `fit_continuation` returns a bare array), so the estimator passes one collector through the fit, and each fit function adds its sums under the key above. It is `None` when no width is read |
| `_design_width.py`, `_candidates` | a point fit adds the candidate `events` with the limit .02 on `4E`, per arm when a regression is fitted per arm, if Eric agrees |
| `_support.py:207` `Support` | gains `wide: tuple[DesignWidth, ...]`, what `of` returned, and `base: Support \| None`, the same record **without the width sentence and with every other condition**. `base` is set only when the width changed the record. Both have `compare=False, repr=False`, so that two supported records of one row stay equal. Functions such as `smooth_contrast`, `ratio_contrast` and `linear_functional` (`inference/results.py:812`, `:1598`, `:2013`) receive only estimates, also from a loaded result, so the record holds all that a later kind needs |
| `_design_width.py:665`, `STUDIED_DESIGNS` | a longitudinal pair names `Kind` (`_support.py:191`), interval, role, visit and horizon, all required, and a row can hold several for one unit. The interval is needed because `restricted_mean` has a Wald and a percentile cell. A point pair (`T11.in_sample`, `T12`) has `None` in all five, which answers every kind, so Part A keeps its labels. The reader iterates over the pairs in place of a dictionary by unit. `test_design_width_studies.py:213` and `test_in_sample_design_width_design.py:246` follow |
| `_design_width.py` | `states_wide_design` also recognizes the longitudinal opening, so one function serves both summaries |
| `_support.py`, beside `qualify_target` (`:5218`) | two functions, and the only ones that touch the width. `without_width(record)` returns `base`, or the record itself. `with_width(record, wide, kind, interval)` takes a record without width. It drops each ratio that a pair of the row answers for this kind, interval, role, visit and horizon, and **then** takes the largest excess of the rest, as Part A does (`_design_width.py:666`). If one remains it returns an experimental record: the sentence joins the reasons that are there, a supported record keeps its row, limits and kept conditions, and `base` is the input. Otherwise it returns the input. Both ways it stores `wide`. With the interval `"point"` it stores `wide` and writes nothing |
| every function that rebuilds or combines a `Support` | the **width rule** below. In `_support.py`: `combine_support` (`:341`), `qualify_target` (`:5218`), `before_target_check` (`:5182`), `replay_support`, `band_support` (`:5570`). In `inference/results.py`: `_finalize_bootstrap` (`:1816`) and `derived_bootstrap` with its count prefix (`:1920`, `:1929`), and the reason added at `:2243`. In `longitudinal/estimator.py`: `_qualify_restricted` (`:3320` to `:3375`) and the total-risk frame (`:3760`). `_noted` (`_arm_leverage.py:1034`), and `_narrow_bands` and `_narrow_bootstrap_band` (`study.py:4432`, `:4486`) |
| the same functions' callers | `combine_support` and `derived_bootstrap` gain `interval`, a `TargetInterval` (`wald`, `policy`, `percentile`, `bca`, `point`). `with_derived_bootstrap` (`:1959`) and `_linear` (`longitudinal/estimator.py:3470`) pass the quantity's own kind and `"percentile"` to the width, while the row check there stays `derived`. `smooth_contrast`, `ratio_contrast` and `band_support` pass `"point"` when the status of the new estimate withholds its interval. The narrowed bands pass the band's kind. The two calls of `sensitivity/evalue.py` (`:1239`, `:1336`) keep `derived` and pass the interval they read |
| `longitudinal/estimator.py:8423` | apply `with_width` to the report, each draw, the components of each contrast and the unprojected levels, as the **last** step, after the target check and before the bands. The order cannot lose a condition, because of the width rule |
| `longitudinal/estimator.py:10440` | the same for bootstrap records, after `with_bootstrap_target_check`, with the `wide` ratios of the **original** fit and the bootstrap's kind. A replicate reads none |
| `estimator.py:8190` | compute `node_widths` once after the classification, only for a single-fold fit that records support. Bootstrap replicates and refits of a refuter do not classify, and do not compute it |
| `longitudinal/_summary.py:754`, `_gformula_summary.py`, `vocabulary.py` | a `wide_design` note, as `_point_summary.py:811`: one note that names the estimates. The flexible-learner note still prints when another learner is not parametric |

**The width rule.** The width is a layer over a record and never part of it. Each function that rebuilds or combines records (1) takes `without_width` of its inputs, (2) does what it does today, and (3) returns `with_width` of the result, with the union of the inputs' `wide` ratios, for
the kind and interval of the new estimate. So a condition that a step adds goes into the base, nothing restarts from an older record, and the sentence is written once.

- `row_record` stays what it is today: the base from before the target check. It holds no width sentence. `before_target_check` returns it with the outer record's `wide`.
- A step that returns early for a record that is not supported (`qualify_target`, `_qualify_restricted`) reads the base, so an estimate that only the width made experimental still gets its target check.
- A replay runs `replay_support` on the base and then `with_width` for its own kind.
- The sentence names the largest excess and "N other regressions": distinct ones by plan, cause, visit and role, and by horizon only where the fit has one. Rows and events of one regression count once.
- A record with no `wide` passes through unchanged, so a point fit combines as today.
- One test walks the package for every `Support(...)` and every `replace` of a record's label or reason that a longitudinal estimate can reach, and fails when one is outside this list.

A width that raises marks every estimate of the fit as unread, experimental, with Part A's sentence. It never fails the fit and never makes a label
`UNCLASSIFIED`. `band_support`, `combine_support`, `contrast`, `rmst` and a saved result follow the width rule, and so does a replay (`_with_support_of`, `:14746`): a withheld fit can be replayed to a shown interval, and a replay at the fitted bound returns the same record. `support_for` and `Classification.design_width` do not change.

**Text**

> At visit 2 the outcome model of plan "always" fits 50 columns to the 488 effective rows that follow the plan and are still observed (0.102 per
> row), and is evaluated on the same rows. Above 0.02 the residuals the interval reads can be too small, and the interval too narrow. The
> count is of columns offered to the learner, not of those a penalty keeps.

For events: "At visit 4 the hazard model fits 40 columns to 88 events (0.455 per event). This label needs at least 12.5 events per column." For a hazard past the rows: "At visit 4 the hazard model fits 54 columns to the 1,190 effective rows at risk". For a pooled one: "the 1,000 people it
reads". A policy plan says "the rows on the plan". The cap, refit intervals, a studied pair and a lower bound use Part A's sentences with this opening.

A percentile or BCa interval, and a variance from refits (`refits`: refit replicate weights and `cluster_variance="jackknife"`), read no training residual. They take Part A's refit wording, and Part A's branch gains it too.

**Advice.** "Cross-fit (n_folds of two or more, or cross_fitting=CrossFitting() on a study), or adjust for fewer covariates chosen before looking at
the outcomes." An unbounded outcome takes Part A's second form. `SequentialGComputation` and `ParametricGFormula` cannot be cross-fitted, so
theirs is "Adjust for fewer covariates chosen before looking at the outcomes, or fit LTMLE with n_folds of two or more."

## 4. Rows and studies that move

[widths.md](pilot/longitudinal/widths.md) (rows) and [events-per-study.md](pilot/longitudinal/events-per-study.md) (events) hold the largest ratio in one replicate of every registered in-sample
study: 49 longitudinal and 54 point. **No point row moves:** the largest point ratio on events is .0086. `parametric-gformula` and the two band studies fit through paths the scan does not watch, or fit constants, so the
implementer reads them with `node_widths`.

A row licenses the sizes of its own cells, not of its study's smallest cell. So the .152 of `long-horizon-categorical-ltmle` in `widths.md` is not a finding: its five-visit rows are gated at n = 64,000 or more
(`_support_rows.py:7373`), where its five columns meet over 500 followers. `G06` has no `LTMLE` cell under 20 clusters, because the interval is withheld there. Rows that may need a pair, each
with the cell it comes from:

| row | cell | rows: fitted columns on rows | events |
| --- | --- | --- | --- |
| `G01`, percentile interval | `boot_ey_end_of_study`, n = 1,000 | 2 on 48, .042, past in every draw | .026, past in every draw |
| `G05.in_sample` | `boot_ey_clustered`, n = 1,500 | 2 on 75, .026, past in every draw | .016, past in .30 |
| `G06` | `few_cluster_reference/ltmle_in_sample` at 20 clusters of 10 | 2 on about 108, .0185, near the edge. As clusters, 2 on about 20 where the gate fires | 2 on 40, .0125 |
| `G11.nodes4`, percentile interval | `boot_risk2_survival`, n = 1,000 | 2 on 133, .015 | 2 on 20, .025. The .5% quantile of the events is 10 |
| `G11.nodes4`, percentile interval | `boot_risk4_survival`, n = 1,000 | 2 on 55, .036, past in every draw (5 offered) | 2 on 9. The .5% quantile is 3, so the floor holds |
| `G11.nodes4`, restricted means | `rmst_survival`, `rmst_contrast_survival`, n = 2,000 | horizon 4: 2 on 115, .017 (5 offered), past in .04 | horizon 4: .026, past in .88. Horizon 3: .018, past in .28 |
| `G11.nodes4`, restricted mean, percentile | `boot_rmst_survival`, n = 1,000 | horizons 3 and 4: .023 and .035, past in .88 and 1.00 | horizons 1 to 4: .023 to .056, past in .72 to 1.00 |
| `G14.competing` | `competing_t4`, n = 2,000 | inside | cause death, visit 4 of horizon 4: 2 on 17.5, .029, past in .95. At horizon 3 past in .50, at 2 in .25, at 1 in .15. Relapse, `survival_t5` and `policy_t5` stay inside |
| `G27` | `interval_calibration`, n = 3,000 | .0152 | .018, near the edge |
| `G28.g.gcomp` | `g_ice`, n = 2,000 | 5 on 175, .0285, past in every draw | .015 |
| `G29.*` | their calibration cells at n = 8,000 and `n_2000` | not read yet | not read yet |
| `G31.isotonic` | `isotonic_t2` of `point-survival-curve` | 2 on about 60, .033, past in every draw | 2 on about 24, .020, past in half |
| `G31.isotonic` | `projected_t1` of `isotonic-binding`, n = 2,000 | inside | inside, .002. The 4 events of the scan are its horizon 2, which the projection averages in and no gated standard error reads |
| `G46.tmle.categorical_k3` | `categorical_k3`, n = 28,000 | inside at three visits, to confirm | to confirm |
| `G46.sdr.sdr_categorical_k3`, `_k4` | their `known_mechanism` cells, n = 4,000 | 5 on about 207, .0242 | 5 on 31, .040 |
| `G48.in_sample` | `ltmle_time_varying`, `tv_rule_t2`, `tv_never_t2`, `ltmle_always_t2`, n = 16,000 | 2 offered on about 91; `CellMeans` builds more | the same, on 33 |
| `G63.held.in_sample`, `G63.held.competing`, `G63.multinode.in_sample` | their cells at n = 2,000 | .0185 and .015 | continuations, by cause: up to 5 on 32 and 4 on 26, .039. Medians of the last one read: .023, .029 and .026 |

The table comes from the scans and from review 2's `cells.py` (20 draws). It may miss rows. **The count is the first deliverable of the implementation:** `node_widths` on every cell that every in-sample longitudinal row names, at that
cell's own `n`, over 2,000 draws (masks and targets only where that suffices), with `parametric-gformula`, `canonical-ltmle-competing` and the two band studies read too. A row that the count finds joins this table.

**Pairs.** If at least 99.5% of a cell's draws keep every ratio of the estimate inside, nothing changes. Otherwise the row gets one pair for each regression and unit that is past, with
the most columns and the fewest units that **together** keep 99.5% of the draws, under these conditions:

- The cell passed its calibration, for the interval kind that the pair licenses, and its estimate reads that regression.
- The pair names the `Kind` and the interval (Wald, percentile) of the cell's estimate, the role (outcome node, hazard, continuation), the visit and the horizon. It answers only the same kind and role, at that visit or later, for estimates at the cell's horizon or later. A visit that is a small part of a five-visit estimate says nothing about an estimate at that visit.
- A restricted mean, a ratio, a contrast and a band have kinds of their own. Each of their ratios is matched at the horizon of the **member** that reads it, so the cell of a restricted mean gives pairs at its members' horizons. Such a pair answers that kind only: the evidence of an average does not
  license its parts, and a Wald pair of a level does not license a band of it.
- A pair for a continuation, or for a node before the last, rests on the calibration of the late estimate. The row's limits say so.
- The evidence test checks the 99.5% with all of the row's pairs together.
- The units have a floor of one event per column. A cell whose draws do not hold it gives no pair.

Where no pair is possible the label moves, and the PR lists it with its numbers. **Stop rule:** never raise a limit. For each interval kind of a row, count the row's measured targets, its restricted calibrations (`RESTRICTED_CALIBRATIONS`) and its measured bands at the `n` of their cells. A kind that
loses all of them goes back to a plan revision, and the list goes to Eric before the code depends on it.

**Result of the count (2026-12-23).** Every passed cell of every registered in-sample longitudinal study was counted: 10 draws each, then 2,000 draws of the cells near a limit, or all 1,600 of a study that has no more. 214 of 1,049 targets in
26 studies are past a limit in more than .5% of draws. All of them get studied designs, 220 in total, that keep at least 99.5% of the draws together. So no scored target loses its label and the stop rule does not apply. The tables are
`tests/studies/longitudinal_width_cells.csv` and `longitudinal_width_designs.csv` in cleverly-tmle, and `tests/unit/test_design_width_studies.py` checks both.

Study learners that build their own columns (`CellMeans` and similar) are lower bounds. Those whose study needs a pair declare
`cleverly_design_columns`, in the study's own module and with no refit. `MarkovCellMeans` needs it too: it is offered 5 columns and fits 2.

## 5. Tests

New `tests/unit/test_design_width_longitudinal.py`:

- **The loss, exactly.** The algebra of `exact.py` in one test: two and three nodes, `LTMLE` and `SDR`, a narrow and a wide design, and one whose `d_t` grows. The ratio
  matches the formula within .01. The reported standard error of a fit equals the matrix form on one draw. Controls that must fail: true errors in
  place of training residuals, and `n` for `m`.
- **The logistic loss, exactly.** The algebra of `logit_exact.py` with even and uneven risk. The ratio matches `Σ w v h / Σ w v` from the actual leverages within .01, and a control with
  constant `v` must miss it by more on the uneven law. A second law has weights that follow the risk.
- **Events.** `E` equals the count from the target the spy saw, for a binary outcome, a mostly-events outcome, an earlier node, unequal weights, and a hazard with two causes. One
  event fewer than 12.5 per column moves the label. A constant target is not counted. A continuous outcome has none, and its label is
  the same under three choices of `q_bounds`. A binary one keeps its label under three node bounds that start at 0. A three-level
  covariate takes its smallest class, and a cause absent at a visit is not counted. An `SDR` node before the last has none. With weights that follow the risk, `Σ wy · Σ w / Σ w²` in place of the Kish size must fail.
- **The rows.** `m` equals the rows of the mask handed to the learner, read by a spy on `cross_fit_predictions`, for each regression of the table in
  section 2: static, dynamic, stochastic and shifted plans, censoring, an event, a competing cause, weights, a Markov order, a held treatment, pooled
  hazards and a continuation. `d` equals the columns that the spy sees, over three visits, on a plan with one policy node and one
  static node, and for a rule under a Markov order. With products across the blocks of three nodes `d` equals the rank of the design.
- **Causes and horizons.** A panel with one rare and one common cause: under iterated means only the rare one moves, under hazards both do. Dropping the cause, or the horizon, from the key must fail.
- **The g-formula's models.** A rare binary covariate moves the label with a common outcome, and so does a rare natural treatment where the curve reads its model.
- **Which learner.** A wide `pseudo_learner` with a narrow `outcome_learner`, and the reverse, at horizons 1 and 2.
- **Per estimate.** A three-visit survival fit that is inside at visit 1 and past at visit 3: only visit 3 is experimental, and
  the contrast, the restricted mean and the band that read it. A rare plan beside a common one: the common level stays supported.
  A hazard fit whose only wide regression is its last continuation: the last horizon moves and the one before it does not. Reading continuations of nodes `1..h` must fail this.
- **The edge.** Exactly .02 is supported and one more column is not.
- **Persons.** A pooled hazard over five visits counts people. A mutation that counts person-visits must fail.
- **Clusters.** Whole and by-row treatment, the cap, a policy plan, and 20 clusters at the `G06` design. **Site closure:** half of the sites close at the last visit, and
  the gate must fire. Dropping retention at `t`, or testing the gate on the fitted rows alone, must fail this.
- **Kinds.** Influence curve, percentile and studentized bootstrap, linearized and refit replicate weights, `cluster_variance="jackknife"`, `variance="policy_weighted"`. A percentile record names the events of the original fit.
- **Not counted:** cross-fitted fits, `SequentialIPW`, mechanisms, constant learners, adaptive learners (their own reason stays).
- **Surfaces.** Summary, `to_frame`, assessment, plot, `curve`, `contrast`, `rmst`, band, save and load, truncation replay: one width sentence each, with
  the advice of the estimator. A five-visit band past at every visit, a restricted mean and a contrast name the worst regression and the number of others. A withheld fit replayed to a shown
  interval
  gets the sentence once, and a replay at the fitted bound returns the same record. A contrast and a band of two withheld levels of one row stay supported. `wide` and `base` survive a contrast, a target check, a
  replay, save and load.
- **The width rule.** On a narrow fit, a fit answered by a pair and a wide one, each of these keeps every sentence that it has today, and the wide one adds the width's: a band with one unmeasured member, a measured band, the total-risk frame over unmeasured levels, a replay at a bound outside the
  studied ones, a percentile summary with a failed refit and then a ratio of it, a narrowed band, a sparse-history note, and a fit with a truncation condition. On the narrow fit every record equals today's. A restricted mean of wide, unmeasured levels with a pair of its own kind stays supported.
  Mutations that must fail: a combination that starts from `row_record` or from a base without the target check, and one that reads the full record in place of its base.
- **Percentile restricted mean.** `boot_rmst_survival`'s design with its pair reads supported, its percentile ratio does not, and the sentence is the refit one.
- **Failure.** A reader that raises leaves the fit intact, with the unread sentence.
- **Pairs.** Two regressions past the limit with a pair for the larger one: the estimate is experimental and names the other. A percentile pair does not answer a Wald interval. A level answered by a Wald pair is supported, and its
  band and its ratio are not. A restricted mean with a pair of its own kind is supported while a member level is not, and that pair does not answer the level. Each is tested on a loaded result too. A point pair answers every kind, and a longitudinal pair with a missing field cannot be registered. A pair for rows does not answer events. A pair from horizon 5 does not answer horizon 1, a pair for a continuation does not answer an outcome node, two pairs of one row in one unit are both read, and a pair below one event per column cannot be registered.
- **Mutations**, each of which must fail a test: rows of the sample for followers, rows at risk for followers, the first node for the
  last, raw rows for the Kish size, events of the sample for events of the plan, events without non-events, current-visit covariates for the history, no policy blocks, one plan's width for all, no width at all.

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
| 6 | continuous bounded outcome with a skewed mean, error variance and treatment depend on the covariates | 4,000 | 2 |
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
| 20 | clusters of 5, treated whole, covariates by cluster, 8 columns at the limit | 1,900 clusters, of which about 475 follow | 2 |
| 21 | working-model coefficient over cumulative treatment | 4,000 | 2 |
| 22, 23 | `SequentialGComputation` and `ParametricGFormula` | 2,000 | 2 |
| 24 | low-dimensional control, 3 columns | 2,000 | 2 |
| 25 | the rarest hazard law of `events.py`, held treatment, at 12.5 events per column | 10,000 | 4 |
| 26 | `LTMLE`, uneven risk (intercept -5, index SD 2.5), at 12.5 events per column | 8,000 | 2 |
| 27 | point `TMLE`, the same law, at 12.5 events per column, if Part A gains the count | 4,000 | 1 |
| 28 | treatment products on a policy plan, at the smallest combination of levels | 8,000 | 2 |
| 29 | a shifted dose | 2,000 | 2 |
| 30 | two competing causes, hazard | 4,000 | 3 |
| 31 | sites that close at the last visit, clusters read at .02 | enough for 2 columns on the clusters that remain | 2 |
| 32 | common outcome, index SD 4, at the row limit | 2,000 | 2 |
| 33 | weights of 5 on a stratum with risk .6, others .01, at the event limit | 16,000 | 2 |
| 34 | rare outcome with a wider `pseudo_learner`, so that visit 1 governs. It shows safety, not the size of a loss there, which visit 2 dilutes | 8,000 | 2 |
| 35 | **reported, not gated:** the state that persists, at the event limit | 8,000 | 2 |
| 36 | `ParametricGFormula` with a rare binary covariate at the event limit and a strong effect of it. It shows safety, because that model holds a small part of the variance | 8,000 | 2 |

**Controls, past the limit.** Every draw must carry the condition by its text.

| control | must show |
| --- | --- |
| `LTMLE`, two and three nodes, ratio .2 | upper end of the SE/SD interval below .95 |
| `LTMLE`, two nodes, .10 column per row of the sample (ratio .4), the audit's kind of width | the same, below .80 |
| `SDR`, two nodes, ratio .2 | the same, below .95 |
| hazard, a treatment at each visit, and held, ratio .25 of the rows at risk | the same, below .95 |
| clusters treated whole, 8 columns on 200 clusters | the same, below .95 |
| sites that close at the last visit, 20 columns on the 100 that remain | the same, below .95 |
| rare hazard, 40 columns on about 22 events a visit | the same, below .95 |
| uneven risk, two visits, 80 columns on about 170 events | the same, below .95 |
| an early horizon of a fit whose last horizon is past | the early estimate keeps its label in every draw |

Each control's exact design gets a pilot of 4,000 draws before the declaration. If its upper end is not below .95 there, make the design wider, and declare it only once it is.

**Second reading, declared before the run.** The family gate passes a cell whose true ratio is .95, so it does not test the tolerance. Ten cells at the limit, one for each family the claim names, get a **narrow twin**: the same law and size at 1 or 2 columns.
They are 3 (confounded `LTMLE`), 8 (confounded `SDR`), 10 (policies), 13 (hazard), 18 (weights), 20 (clusters), 25 (rare hazard), 26 (uneven risk), 32 (common, index SD 4) and 33 (weights that follow the risk). These cells and their twins run 40,000 replications. Cell 35 and a twin run 20,000 each and are reported
with the same ratio.

- The reading is the SE/SD of the cell over that of its twin, so the size of the sample cancels. Its standard error is about .005. The interval has joint level 99% over the ten (z = 3.29). If Eric's answer drops a cell, its twin goes too and z follows the number that remains.
- A cell reads **past the tolerance** when the upper end of that interval is below .98. The probability is about .76 at a true .96, .96 at .955, and .10 at .97. So for the other eight a silent reading rules out a loss of about 4.5%, not one of 2.5%, and the page says so.
- Cells 32 and 33 are named exceptions. Their claim is the size in section 2, so the reading uses .96 for both. There a silent reading rules out
  a loss of about 6.5% only, and the page's evidence is the measured ratio with its interval.
- A cell past the tolerance makes the claim false for its family. Then the rule changes, or the family's limits state the loss that was measured. The gate does not change.

**Sizing.** 20,000 replications a cell at the limit (40,000 for the ten and their twins) and 8,000 a control, as in Part A. Before the declaration each cell gets a pilot of its exact design of at least
4,000 draws. The design test computes the pass probability of all gated cells together, which must reach .90. The declaration gives each cell's expected SE/SD, and the joint
probability uses those: .98 or more by the formula, about .97 for cell 32 and .956 for cell 33.
A design that cannot reach the eligibility gate is made less confounded before the declaration, never after a run.

**Budget.** About 1,430,000 fits at .03 to .56 s, near 80 CPU-hours: five shards of a 4-core session.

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
- `docs/user-guide/longitudinal-estimators.md:348`, which says that a `GLM` fit's intervals are valid when every `GLM` is correct, `survival-fitting.md` and the user guide's `inference.md`.
- `docs/technical-reference/nuisance-learners.md:612`, what the package reads of a learner: now also the count of events.
- `tests/docs_map.py`, `tests/tiers.py`, the study registry and the claim lists of `test_method_evidence.py`, each beside Part A's entry.
- `docs/architecture-invariants.md`: the Donsker condition is read per node regression.
- The limits of the rows in section 4, the study's evidence page, the evidence, index and validation-grid pages.
- Tutorials and examples whose label moves draw more rows, or say why the label moved. Then `python -m tests.docs_impact` and `nox -s docs`.

## 9. Order of work

1. The count of section 4: units shared between readers, `node_widths`, the declared widths of study learners, then every cell. 2. Pairs, the width rule, texts and tests, and the list of moved labels.
3. Implementation review. 4. Study pilots, declaration, design review, run, read. 5. Docs and docs review. 6. PR.

X320 edits `validation/_interpretation.py` and not these files. X276 (#1281) and X238 (#1269) edit `_support.py`: whichever lands second merges main.

## 10. Open questions

1. *Is .02 right for longitudinal fits?* Yes for the rows each regression is fitted on. A two-visit trial of 1,000 people has about 250 on each static plan, so an in-sample fit is supported up to 5
   columns at visit 2. The handoff says so in plain words.
2. *Should events count, and in point fits too?* **Yes, in both. Eric chose it** on 2026-12-23 ("Yes, point and longitudinal fits", on
   "Should rare events also count toward the 2% column limit?"), at the same .02, one column per 12.5 events. Nothing in this plan drops out. The reason: Part A's rule supported
   just under 80 columns on 4,000 rows. With 86 events in them SE/SD is .961 for a level and .943 for the effect, coverage .940, against .984 and 1.005 at 3 columns.
   Cell 27 is not in the longitudinal study, which was declared before the answer. It is in a study of its own, `in-sample-design-width-events` (section 11).
3. *Per estimate or per fit?* Per estimate. A fit-level label would hold back a well-measured early horizon because of a late one.
4. *Should a penalty lower the count?* No, as in Part A.

## 11. The study of events in point fits

`in-sample-design-width-events` reads cell 27 and the other branches of the point count. Every design is a `TMLE` with a correct logistic regression on `W ~ N(0, I)`, a
randomized treatment and the observed share as its mechanism, far inside the limit on rows. `Y ~ B(expit(b + s S + .4 A))`: "uneven" is `b = -5`, `s = 2.5`, and "rare" is `b = -4.5`, `s = 1`.

| design | rows | columns | effective events, mean | what it reads |
| --- | --- | --- | --- | --- |
| `uneven_4k` | 4,000 | 16 | 239 | cell 27 |
| `rare_4k` | 4,000 | 5 | 86 | an even, rare risk |
| `by_arm_8k`, uneven | 8,000 | 13 within an arm | 209 in the rarer arm | the count within each arm |
| `weighted_4k`, uneven, lognormal weights | 4,000 | 12 | 192 | the Kish size of the events |
| `uneven_wide`, control | 4,000 | 80 | 239 | at the limit on rows, past it on events |
| `rare_wide`, control | 4,000 | 80 | 86 | the same |

- Each width is the largest that keeps 99.5% of draws inside. Every design runs 20,000 replications, and the primary phase is `uneven_4k` at 2,800.
- At a limit: the calibration bands and the bias margin of Part A, and the shares of supported and inside labels at or above .99. The arm means are reported.
- Controls: the upper end of the SE-ratio interval below **.98**, the ratio that the limit itself allows by its formula, and every completed fit names the width. A ceiling of .95 as in Part A
  is too near: the pilot's ratios are .922 and .931 (8,000 draws each, error .008), because at the limit on rows a rare or uneven risk loses only that much.
- A red calibration cell withdraws the count of events for its branch. The limit does not move.
- **Pilot** (4,000 to 8,000 draws a design, `tests/studies/in_sample_design_width_events_pilot.csv`): the ratios at a limit are .986 to .994, coverage .950 to .951, and no fit failed. The design test
  puts the chance that every gated cell passes above .99.
