# X413 · Replace the support label by named cautions
Rev 2, 2026-12-31 UTC (answers the [independent review](independent-plan-review-check.md) of rev 1) · cleverly-tmle `83bee4ba` · code paths are in `src/cleverly/` unless rooted at `tests` or `docs`

## 0. Sources

| source | what it gives |
| --- | --- |
| [guide/cautions.md](../../guide/cautions.md) | the owner's rule of 2026-12-31. This plan does not reopen it |
| [scope.md](scope.md), [mapping.md](mapping.md) | the work, the first numbers, and a home for every reason the code prints today |
| X391, X395, X406 and X357 at plans commit [`933699c6`](https://github.com/esbraun/cleverly-beta-plans/tree/933699c65a17cb9054ff94151423a9930bf87dce/rows) | the laws that must fire, the derivation of the fold rule, and the interval change of X395 |
| [evidence/groups/](evidence/groups/) | the scripts and draws behind rev 1 |
| [evidence/rev2/](evidence/rev2/) | the rule of rev 2 (`rule2.py`) and its runs, on the library's own fitted chances, weights and predictions |
| Committed study rows in cleverly-tmle, `tests/canonical/` | the cluster counts, 7,761 cells of `few_cluster_longitudinal_designs`, and `sparse_arm_support` |

No outside theorem is used. The counts are derived here from the binomial law of a small group and checked by simulation.

## 1. Scope

**Ships.** Estimates carry zero or more cautions from the closed list of four, each with a reason code and a count. Results, summaries, plots and exports print each once. The label `supported` / `experimental`, its reason, evidence and conditions leave every public surface. Three texts change with it: DR-TMLE, outcomes without declared bounds, and adjusted p-values.

**Does not change.** Every estimate, standard error, interval, p-value, status, refusal and withheld interval. The registry of support rows, its floors, its classifier and the field `support` stay in the code until X414 deletes them, because many places decide more than text from them (section 3.5). They only stop being shown.

**Out of scope, each with its place.**
- X395's repair of the risk-ratio interval. It changes intervals, and this row must be bit-identical, so it cannot travel here. It is its own row again, [X395](../X395/scope.md) (section 8). Its cleared plan and audit stay valid.
- Deleting the registry (X414). `check_interval()` (X412). A repaired interval for thin folds (X406): a new row only if ordinary data gain from it.

**Refusals.** None is added and none is removed.

## 2. Theory: when each caution fires

There is no new estimand, influence curve or variance, so there is no remainder to classify. What needs an argument is each count. The aim is one line for all of them: **a caution fires when the interval could cover under 0.90 for a reason the data show.** Shortfalls between 0.90 and 0.95 go on the evidence page.

### 2.1 Small groups that are rarely treated (`poor_overlap`)

This was the open problem. A group can be a small part of the sample, hold a large part of the error, and have almost no treated member. The standard error is then too small, because it is computed from the very rows that are missing. The half-weight count of the scope misses such a group when the rest of the sample hides it.

**The count.** Rank the rows by the weight a follower gets, largest first. For every leading set S of that ranking compute:

- `h` the row's part of the target: 1 for a mean, g1/P(A=1) for a control of an ATT, the policy's chance of the level for a policy (a row then gives one cell per level).
- `c` the weight that the fit applies, `h` over the limited chance, times the observation weight.
- `g` the fitted chance to follow **before any limit**, times the chance to be observed.
- `s = Σh/n` the share of the target in S, and `m = (Σ c g)² / Σ c² g` the effective number of followers expected in S.
- `q` the outcome model's mean prediction in S on the scale 0 to 1, and `SE_rest` the standard error from the influence curve of the rows outside S.

Rows of equal weight enter together, so the order of the data plays no part. The scan runs three times, on all rows, on those with a prediction under 0.5 and on the others, because a group with high and low predictions hides behind its mean. For an outcome that is not yes/no it runs once.

If the outcome model is wrong in S and the true risk there is r, the error of the estimate over its reported standard error is, with `d = s·R/SE_rest`,

    T = [Z + d((r − q) − (K1(1−q) − K0 q)/m)] / sqrt(1 + (d/m)²(K1(1−q)² + K0 q²)),
    K1 ~ Poisson(m r), K0 ~ Poisson(m(1−r)), Z ~ N(0,1).

R is the range of the outcome: 1 for a yes/no outcome, the declared range if smaller than the next, and 4 standard deviations with q = 0.5 for any other outcome, so the mean in an unseen group may be off by 2 standard deviations. `d*(m, q)` is the smallest d at which the worst r gives coverage 0.90, found with a search over r that refines each local maximum, up to d = 100. The **group shift** is the largest `d/d*(m, q)` over all S with `m ≤ 25`. `rule2.py` computes it, and `dstar2.npy` is the table, 16 values of m by 8 of q, read by interpolation in log d. The pivot is a reference and not a theorem: it assumes one chance and one risk in S, Poisson counts and a normal remainder of fixed size. The simulations below test it where these fail.

| d* at | m=0 | 1 | 2 | 3 | 5 | 10 | 20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| q=0.05 | 0.69 | 1.39 | 2.42 | 3.64 | 6.09 | 12.3 | 25.1 |
| q=0.5 | 1.30 | 2.65 | 4.64 | 9.65 | 27.6 | over 100 | over 100 |

In words: with no follower expected, the group matters once it can move the estimate by 0.7 to 1.3 standard errors. With several, it matters once a single follower does.

**One visit: fires above 1.** It replaces the half-weight count of 20, which marked 38% to 100% of samples in several sound laws.

**Several visits.** The same scan runs at each visit over the rows still on the plan, with `c` the weight so far. `m` is multiplied by the weighted harmonic mean of the chance to stay on the plan after that visit, because a follower who leaves later adds nothing. That factor is an average and not the group's own, so the count is coarser and the line is lower: **fires above 0.6, or when fewer than 12 followers are expected among the people who hold half of the weight at some visit.** The second count ranks the rows by their expected squared weight `c² g`, takes the first ones that hold half of its sum, and adds their chances g. A single row with a very large weight passes it and is caught by the first.

**Contrasts.** Each mean is counted against its own standard error. A contrast, native or derived, carries the cautions of the means it compares, as the rule says. The bootstrap column and the bands carry those of their estimates.

**Evidence, one visit** (56 laws, 500 draws each, contrasts by the rule above, `evidence/rev2/out-one2-*.txt`). The first block holds the laws of the closing read. "Silent misses" is the share of all samples that miss with no mark. An ordinary interval gives 0.05 there.

| law | covers | fires | covers where silent | silent misses |
| --- | ---: | ---: | ---: | ---: |
| 4% of 6,000 rarely treated, limit 0.05, two effects | 0.38, 0.73 | 1.0 | none | 0 |
| 8% of 1,200, declared chances | 0.62 | 1.0 | none | 0 |
| 2.1% of 4,000 | 0.73 | 1.0 | none | 0 |
| 0.4% of 6,000, limit 0.05 | 0.79 | 0.99 | 4 draws | 0 |
| 1% of 4,000 | 0.82 | 1.0 | 2 draws | 0 |
| 5% of 2,000 | 0.88 | 1.0 | none | 0 |
| 5% of 4,000 and 3.2% of 6,250, high and low risks mixed (the review's law and a wider one) | 0.87, 0.87 | 0.99, 0.98 | 6 and 11 draws | 0 |
| 3 further mixed laws | 0.95 to 0.97 | 0.22 to 0.76 | 0.94 or more | up to 0.034 |
| 17 further laws of the failing type | 0.74 to 0.97 | 0 to 0.98 | 0.93 or more, but 0.90 on 40 draws and 0.82 on 11 | up to 0.036; 0.07 for F14, which covers 0.93 and never fires |
| the 18th, F16: a group that neither model knows | 0.01 | 0 | 0.01 | 0.99 |
| 15 of 17 sound laws: trials, good and fair overlap, 200 to 10,000 rows, ATE and ATT, binary and normal | 0.94 to 0.98 | 0 to 0.08 | 0.94 or more | |
| the other two: ATE with a 5% outcome and fair overlap; a rarely treated group in which nothing happens | 0.96, 0.97 | 0.72, 0.55 | 0.97 or more | |
| poor overlap, 1,000 and 5,000 rows | 0.96, 0.96 | 0.86, 0.66 | 0.94 or more | |

The last two lines are the price: marked although the models are right. For the ATE with a rare outcome, one mean carries the mark. Against the ATE's own standard error it would fire in 3% (open question 3).

**Evidence, several visits.** 42 laws, 300 draws each, both means and their difference, with the library's fitted chances, applied weights and predictions (`evidence/rev2/out-vis3-*.txt`). The line of 0.6 and 12 was fixed before. Eight laws (N1 to N8) are new.

| law | estimate | covers | fires | covers where silent |
| --- | --- | ---: | ---: | ---: |
| group at visit 1, 1,500 rows (Z1) | mean; contrast | 0.850; 0.893 | 0.91; 0.91 | 0.96 (28 draws) |
| group at visit 1 of 8,000 rows (Z4); at visit 2 of 2,000 (V5); of 1,000 (N2) | mean | 0.863; 0.763; 0.803 | 0.98; 1.0; 0.99 | 6, 0, 2 draws |
| group whose risk falls, visit 3 of 2,500 rows (Z5); visit 2 of 2,000 (N3) | mean | 0.860; 0.867 | 0.77; 0.64 | 0.943; 0.953 |
| all 27 estimates that cover under 0.90 | | 0.76 to 0.897 | 0.64 to 1.0 | silent misses at most 0.023 |
| good overlap, 1,000 rows or more, 2 or 3 visits | all | 0.94 to 0.98 | 0 to 0.14; 0.25 for one rare outcome | 0.95 to 0.97 |
| good overlap, 300 to 800 rows, or 4 visits | all | 0.90 to 0.96 | 0.01 to 1.0 | 0.92 to 0.97 |
| fair overlap, 2 and 3 visits | all | 0.84 to 0.97 | 0 to 1.0 | 0.92 to 0.98 |

Every estimate that is silent in 100 draws or more covers 0.92 or more there. In the 45 estimates that are silent less often, the silent draws together cover 0.95 (958 draws). The three lowest looked bad on few draws (0.78 of 9, 0.81 of 32, 0.82 of 11). They were run again with 2,500 draws and cover 0.965, 0.949 and 0.979 where silent (`out-vis3-more.txt`).

**Few clusters** (`paired.py`, `pairtab.py`). The 12 designs with an outcome at the end of `few_cluster_longitudinal_designs`, clusters of 40 on average, new seeds, 80 draws per design, and 400 at 20 clusters. The interval and the counts come from the same fit.

| clusters | sizes | estimates | covers | fires | covers where silent | covers where fired |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 8 | equal; unequal | means | 0.87; 0.88 | 0.55; 0.55 | 0.942; 0.946 | 0.81; 0.82 |
| 12 | equal; unequal | means | 0.88; 0.89 | 0.44; 0.45 | 0.935; 0.942 | 0.80; 0.82 |
| 20 | equal; unequal | means | 0.91; 0.91 | 0.34; 0.34 | 0.941; 0.944 | 0.84; 0.83 |
| 30 | equal; unequal | means | 0.93; 0.92 | 0.27; 0.27 | 0.944; 0.940 | 0.87; 0.88 |
| 40 | equal; unequal | means | 0.92; 0.93 | 0.21; 0.21 | 0.938; 0.941 | 0.85; 0.87 |
| 8 to 40 | both | contrasts | 0.88 to 0.94 | 0.34 to 0.65 | 0.943 to 0.968 | 0.83 to 0.92 |

Coverage where silent does not grow from 8 to 40 clusters. At 20 clusters with 400 draws, each of the 124 estimates that is silent in 50 draws or more covers 0.912 or more there. The runs with 80 draws show single values down to 0.86, which is within their noise.

So a longitudinal fit that misses with few clusters misses mostly because few people followed the plan, and the count sees that. The number of clusters adds little. The plan still keeps one cluster line for every fit, **20 effective clusters**, so that a user learns one number. The 628 longitudinal floors of today go up to 40, and 113 of the 448 in one table lie above 20 (25 at 30, 7 at 39, 81 at 40). They go out of use only when the study of section 5 passes at 20 and 30 clusters. If it does not, those above 20 stay the line of `few_clusters` for their designs.

**X357's laws** (`x357.py`): a policy that gives 20% to a level 0.3% took covers 0.84, fires in 58%, and covers 0.98 where silent. A rule for a stratum in which 1% are treated covers 0.53, fires in 90%, and covers 0.97 where silent (61 draws, population truth). The pooled count of today is 143 and 190 followers.

**What it cannot see.** These go on the evidence page and in the guide:
- a group that neither model knows about (law F16 covers 0.01 and never fires). That is the assumption of a correct model and not a count;
- clusters of a kind too rare to be drawn (0.87 to 0.89 at 26 unequal clusters);
- a continuous outcome whose mean in an unseen group is off by more than 2 standard deviations.

### 2.2 The other numbers

| code | fires when | basis |
| --- | --- | --- |
| `few_clusters`, point estimates | under 20 effective clusters; under 15 design degrees of freedom | committed cells without learned rules, `out-clusters.txt`: lowest coverage 0.899 at 20, 0.892 at 15, 0.880 at 10 |
| `few_clusters`, longitudinal | the same line; the floors above 20 that a merged main holds, until the study clears them | 2.1 |
| `few_rows`, arm or level | today's lines: under 20 cross-fitted, 24 for ATT and ATC, 160 in sample | unchanged. See open question 1 for the 160 |
| `few_rows`, coefficient or policy contrast | under 24 deciding rows, `AdaptiveIPTW` contrasts included | scope |
| `few_rows`, dose window; followers in continuous time | under 60; under 49 | unchanged |
| `few_rows`, fold | an estimate that is centred, or an update that is fitted, inside each fold: under 10 effective rows (Kish, clusters as units, zero weights left out) of any arm or centring group in any fold; or `sqrt(c·A) ≥ 0.65`; or, for an update fitted in each fold, an uneven split of an arm over the folds | below |
| `few_events` | under 10 of the rarer outcome in an arm, a level, or the deciding rows; or the hidden-variance flag of `inference/influence.py:526` | below |
| `heavy_tail` | under 10 effective rows hold the variance (`inference/sparse.py`), outcome not yes/no | [counts_point.py](evidence/counts_point.py): 99% of samples of a very skewed cost, none of a normal outcome |
| `same_rows` | without cross-fitting: a learner outside the Donsker classes, over one column per 50 rows or 12.5 events, mediation, or reduced regressions of DR-TMLE with over four coefficients | unchanged from today's lines, now also for longitudinal fits |
| `limits_bind` | the bias that the limits can leave is over 0.65 standard errors | below |
| `fixed_weights` | status `estimated_weight` | unchanged |
| `not_solved` | score unsolved, separation, dropped direction, quadrature shift, extrapolated jumps, failed refits (bootstrap column) | unchanged conditions |
| `experimental` | the uses in the rule; `tied_edge` of the score assessment: the edge of a tied block within two standard errors `sqrt(q(1−q)/n)` of the cut at share q, n being effective rows or clusters, and the block itself at least one such standard error wide | [check, part 1](independent-plan-review-check.md): with the edge 2 standard errors away the interval covers 0.89, and today's flag, an edge in the sample, fires in under 1% |

**Folds (X391, X406).** Centring in a fold of m equal rows keeps 1 − 1/m of the variance, and a separate shift per arm costs one residual degree of freedom, so at 10 rows an arm loses about a tenth of its variance and the interval covers 0.93 (`folds.py`). Unequal weights add a bias of the weighted fold mean. X391's checked derivation bounds it by `sqrt(c·A)` standard errors, with c the squared coefficient of variation of the weights and A the sum of 1/m_v over folds. An error of 0.65 standard errors is the 0.90 line. Without that part, ten-fold weights on a tenth of the rows stay silent at 0.88 to 0.90. All settings of X406 that cover under 0.93 have fewer than 10 rows of an arm in some fold. The third part is X391's check of the split, kept as it was cleared: with k_v rows of an arm among n_v rows of fold v and g the mean of k_v/n_v, it fires when `Σ(k_v − 1)/n_v² < 0.8649·g²·Σ1/k_v`. Ten folds of 100 rows that alternate 10 and 90 treated cover 0.76, and 20 and 80 cover 0.88. Both fire, 40 and 60 cover 0.94 and do not (`folds2.py`). Random folds fire in 0 to 5%. X391's test of the centring loss, `1 − (2H − 1 − c)B/A ≥ .8649(1 + cA)`, withheld intervals. The owner chose the caution on 2026-12-31, and a count that a user can read is worth more here than the sharper line.

**Events (X395).** The failing laws of its plan expect 3 to 6 people without the outcome in the small arm. A sample of them holds 10 or more in 0.1% to 3% of cases. The count does not claim more: with 100 treated of 1,000 and a risk of 0.92, 28% of samples hold 10 or more. The interval itself is X395's work.

**Limits.** With `w = h(1 − g/g_b)`, `g_b` the limited chance and w⁺, w⁻ its positive and negative parts, the largest bias is R times the larger of `mean[w⁺(1−q) + w⁻q]` and `mean[w⁺q + w⁻(1−q)]`, over the standard error. The two forms are the worst risks above and below the prediction. Lower and upper limits work in opposite directions, so a net sum would cancel. For an outcome that is not yes/no, q is 0.5. A contrast carries the mark of its means. The scope proposed 0.25. At 0.65 coverage is 0.90, which is also the library's own `REACH_CUT` (`inference/influence.py:5322`) for cumulative bounds of longitudinal fits. The lower line adds firing and no protection: on law F18 in the runs of rev 1 (`evidence/groups/out-F.txt`) it fires in 65% of samples against 34%, and coverage where silent is already 0.939. Where the size cannot be computed (upper limits, shifts and tilts of longitudinal fits, `longitudinal/_omission.py:181-195`), the sentence "not checked" is printed.

**How silence is read.** Two readings, never mixed. *Silent misses*: the share of all draws whose interval is shown, misses and carries no caution. *Coverage where silent*: among shown intervals without a caution. When silence is rare, those draws are the lucky or unlucky ones, and the second reading is called inconclusive and not a pass.

**A count that cannot be read** prints "not checked" and never passes as a clear one.

## 2a. Early challenge

1. **Can it work at all?** The cheapest check was whether a count can separate the known failing laws from sound ones, before any library code. The pivot of 2.1 predicts the coverage of the failing laws well (0.68 against 0.71 seen, 0.81 against 0.85, 0.85 against 0.86), and the count separates them. For several visits two earlier forms failed on fresh laws and are recorded: without the chance to stay, a group at visit 1 stayed silent in 37% of samples at 0.86; with a line of 1, a group whose risk falls stayed silent in 58% at 0.86 (law Y3). The independent review then showed that rev 1 had counted contrasts by another rule than it stated, and means with stand-in inputs. The runs of rev 2 use the library's own inputs on every law, and the lines did not have to move.
2. **Which routes reach the code?**

| route | reading |
| --- | --- |
| `TMLE`, `CTMLE`, `DRTMLE`, `EP`, `AdaptiveIPTW`; levels, ATE, ATT, ATC, ratios, attributable fractions, strata, several arms | covered, test per estimator |
| policies, rules and marginal models on a discrete treatment | covered, one cell per row and level |
| missing outcomes, censoring | covered: the chance to be observed multiplies g |
| point survival and competing events | covered: treatment is visit 1, staying uncensored is the chance to stay |
| `LTMLE`, `SDR`, iterated means, longitudinal policies and survival | covered, 2.1 for several visits |
| shifts and tilts of a continuous dose, Riesz fits, continuous time | no chance before a limit exists, so today's counts of followers, window rows and effective rows stay; the note says that no expected count exists |
| repeats | each split has its own counts. The estimate over splits carries a caution when half of the shown splits or more do, with the count, line, place and share of the split in the middle of those that carry it. The hidden-variance flag keeps today's rule, which reads the median factor |
| a mean with missing outcomes and no treatment model (`estimators/_nuisance.py:403`) | the chance to be observed alone |
| sequential g-computation, which divides by no mechanism | no scan. The rate condition is stated |
| fits without a common treatment model for all arms (`estimators/_nuisance.py:237`), collaborative and weighted mechanisms | the chances that the estimate divides by |
| variance refits by replicate, cluster jackknife, node or unseen history | counted after the last variance, since every shift is over the standard error |
| folds | out-of-fold chances and predictions. Fold rule of 2.2 |
| clusters | the curve is summed by cluster in `SE_rest`, by scaling the squared curve with the design effect of the estimate. Where treatment is constant within clusters, m counts clusters |
| observation, replicate and two-phase weights | in c, s and h |
| refits of the bootstrap, retargets, sensitivity sweeps | cautions recomputed on a retarget; a refit for a variance or a bootstrap computes none |
| `result.contrast()`, ratios, medians, bands, E-values | the union of the inputs |
| saved results | none: no backward compatibility |
| an empty arm, no variance, an unconverged fit | withheld or `not_solved` as today. The scan returns "not checked" and never raises |
| adaptive TMLE with external data, mediation | their own reasons in the mapping; the scan reads the trial part or the exposure model |

3. **Which input breaks the rule?** Law F16 (nothing can see it). Beyond it, no law of the 98 covers under 0.92 on 100 silent draws or more. On the other side, the count for several visits marks most fits with fair overlap (0.4 to 1.0), and the marks of the means make an ATE with a rare outcome fire in 72%.
4. **What ends the row?** Each count of section 5 stands alone. If one fails twice, or its quiet reading or its control fails, it replaces nothing. Today's safeguards then stay for that kind of fit, printed as named cautions: for longitudinal fits the merged cluster floors (`few_clusters`), the follower counts (`few_rows`) and the narrowed-limit text (`limits_bind`), for clustered and unclustered fits apart. X414 deletes no safeguard that is still in use. If the count for one visit fails, the row stops and goes back to the owner. If the replay finds a changed number, the change that caused it is removed.

## 3. Code

### 3.1 The type

New `_cautions.py`:

- `Caution` (frozen dataclass): `name` (`thin_data`, `fit_setting`, `not_solved`, `experimental`), `code`, `count: float | None`, `line: float | None`, `where: str` (arm, level, visit, fold), `share: float | None`. `sentence()` returns the text; `advice()` one thing to do.
- `CODES`: one mapping from code to name and text. The text gives the number, the usual direction and the step. For `poor_overlap`: "About 240 people (4%) were very unlikely to be treated, and only 2 treated people are expected among them. If the effect differs there, this interval can miss. Compare with an estimate for the people who could get either treatment." It names a call only where the call runs: `interval_check_call(result, name)` of [X412](../X412/plan.md) gives the command, and `interval_check_refusal(result, name)`, which fits nothing, returns `None` where it runs. The command is printed for `few_rows`, `few_events`, `poor_overlap`, `heavy_tail`, `same_rows`, `limits_bind` and `not_solved`. `few_clusters` and `fixed_weights` point to `CoverageStudy`, and `experimental` names no command.
- `merge(cautions)`: one per code and place, keeping the record with the smallest count over its line. `Assumption` sentences live beside it: rate condition, cluster population, tied policies, one-sided rule, unseen extreme values.

### 3.2 The counts

New `inference/thin_data.py`, arrays in and a small record out, no result objects: `group_shift` (2.1), `half_weight_followers`, `limit_bias`, `fold_rows`, `fold_split`, `rarer_events`, `tail_rows`. The table `d*` is a literal in the module. Cost: one sort per arm and visit. It must add under 2% to a 10,000-row fit without learners, measured once.

Raw chances exist where they are needed: the point fits keep them (`nuisance.propensity.values`), and the longitudinal engine holds them beside the cumulative bound that `longitudinal/_omission.py` already reads.

### 3.3 Where cautions are set

| place | anchor | change |
| --- | --- | --- |
| estimate | `inference/influence.py:2385` | new field `cautions: tuple[Caution, ...]`, and `assumptions: tuple[str, ...]`; `support` hidden (3.5) |
| export | `inference/influence.py:3980-4131` | drop every key of the old label; add `cautions` (codes) and `caution_counts` (count, line, place), and the same two for the bootstrap, band and adjusted columns |
| hidden-variance flag | `inference/influence.py:526-545` | sets `few_events` beside the flag, which stays as it is |
| point fits | `estimators/tmle.py` (`:6215`, `:7411`, `:7620`), `estimators/_arm_leverage.py` (`:101`, `:932`, `:1272`, `:1384`) | counts computed after the final update, on the arrays the variance reads |
| other estimators | `estimators/iptw.py:2306`, `ctmle.py:1195`, `drtmle.py:2085`, `mediation.py:380-406`, `:700`, `dose_response.py:1470-1560`, `atmle_result.py:860`, `ep.py:985`, `base.py:441`, `:2466` | per the mapping |
| longitudinal | `longitudinal/estimator.py:3589`, `:5550-5953` (`sparse_history_labels` `:5568`), `longitudinal/structural.py:1294` | the several-visit count per regimen and horizon |
| survival | `survival/result.py:209-608`, `survival/longitudinal_result.py:113-384` | counts at the time point |
| bootstrap and bands | `inference/results.py:1068`, `:2415-2456`, `:2592`, `:2943-2959`, `inference/multiplier.py:597` | bootstrap column has its own cautions |
| curves and score assessment | `effect_curves.py:1549`, `:2916-2927`, `targeting_curves.py:176`, `:1920` | per the mapping |
| method list | `methods.py:2830`, `:3122`, `:3278`, `study.py:8023` (`available_methods`) | names a theory gap where the method decides it, and nothing about studies |
| status texts | `_inference_status.py` | the 8 shown statuses keep driving the reference distribution. Their text comes from the caution |

### 3.4 What a user reads

The estimate table loses its last column. Under it: one line per caution, each once, with the estimates it concerns; then one short note with the assumptions. An estimate with a caution has a mark `†` beside its interval, so that a table with some marked rows can be read. `_summary/vocabulary.py:649` (`EXPERIMENTAL_REASONS`) and `NOTE_TEXTS` are replaced by the texts of `_cautions.py`. Printers: `_summary/_estimates.py` (`:393`, `:545`, `:618`, `:701`, `:801`), `_setup.py:1220`, `_targeting.py:181`, `_effect_curve.py`, `_continuous_survival.py`, `inference/_summaries.py`, `longitudinal/_summary.py`, `longitudinal/_structural_summary.py:518`, `estimators/_mediation_summary.py:77`.

**Three texts.**
- *DR-TMLE.* Where a treatment, missingness or censoring model is estimated, the result, the export, `available_methods()`, `_summary/vocabulary.py:1485`, the class docstring (`estimators/drtmle.py:77`) and the guide say that the interval needs both models close to right. Mechanisms known in full, and the other proved exceptions of the theory page, keep the stronger sentence.
- *Continuous outcome without declared bounds.* A sentence under every such table and in every export: unseen extreme values can make the interval miss. `OutcomeTailWarning` is removed with its class (`exceptions.py:294`), its call (`estimators/tmle.py:1010`) and its four suppressions in `sensitivity/`.
- *Adjusted p-values.* Benjamini-Hochberg columns carry `experimental`. Max-T under 4,000 rows gets a note with the measured error rate (0.08 at 2,000 rows).

### 3.5 What stays until X414

**The field `support` keeps its name, its values and all its readers.** It is only no longer shown: `repr=False`, out of every export, summary, plot, documented attribute and docstring. Rev 1 wanted to rename it. That would have changed results without an error, because `sensitivity/missingness.py:783` and `sensitivity/omitted_variable.py:1866` catch a missing attribute and then read a weaker licence. Readers that decide more than text exist in at least 15 places (tilt and omitted-confounder licences, medians, ratios, replays of longitudinal bounds, learned rules, percentile intervals, bands). None of them is touched here. X414 gets the list from the review ([reading](independent-plan-review-reading.md), findings 1, 6 and 7) and must replace each before it deletes the field.

`cautions` is a new field with `compare=False`. It stays out of the cache token (`inference/influence.py:3743`), of the comparison of medians, and of the exact replay (`longitudinal/estimator.py:16728`), because it follows from what those already compare.

## 4. Tests

Every test of a caution names its code, place and count. A second assertion switches that one count off and expects this caution to go. "Some caution fires" proves nothing.

1. **Counts on hand-made arrays.** `group_shift` against a direct sum over all blocks. The fixture has a limited prefix, uneven predictions, curve mass inside and outside the group, tied weights, clusters, and a chance to stay strictly between 0 and 1. The test states the winning block, m, d and the shift. Mutations that must fail: h replaced by c·g, g after the limit in place of before, S left in the standard error, the chance to stay left out, q replaced by 0.5, a block cut in the middle, the split by prediction left out, observation weights used twice. `limit_bias`: one upper limit alone, and a lower and an upper one that would cancel. `half_weight_followers`: the review's example, one row of weight 60 and 950 of weight 2, gives 13.
2. **The table.** Points between the knots recomputed from the pivot to 3%, near q = 0, at q = 0.5, at m = 25 and where d* is over 100. Every knot by checksum, with the script that builds it.
3. **Each merged row's law.**
   - X357: its own longitudinal policy and rule contrast, through the real route, also where the fit falls back to the pooled count. The level that 0.3% took is large enough that no other count fires.
   - X391 and X406: nine positive rows and one of weight zero against ten positive; the check of the split alone; `sqrt(c·A)` alone; known scores against observed ones for ATT and ATC; pooled targeting, which stays silent; the side report of a fit against its headline.
   - X395: 9 and 10 people without the outcome, both arms above their own lines, for the native, the derived and the reversed ratio.
4. **Every mapping row**: one fit per row of `mapping.md` that prints a caution or a sentence, and one per "nothing printed" in which the reason that goes was the only one.
5. **Nothing without a home.** The registry's rows, the reason constants of all of `src/` and the literal reasons that the mapping lists by line are keys of one table. A reason that a fit of the replay emits and the table lacks fails too.
6. **No public leak.** Over the capability sweep: no export, `repr`, summary, plot text, warning or refusal holds the old labels or a key with `support` in it, prefixed ones included (`fold_evaluated_support`, `pooled_support`, `band_support`, `simultaneous_support`), down to nested records (`effect_curves.py:1345`, `:2015`; `longitudinal/estimator.py:3962`, `:4243`; `exposure_ranking.py:913`; `survival/result.py:1458`, `:1665`; `sensitivity/evalue.py:375`). The overlap diagnostics that use the word in its other sense are named exceptions. One leak planted per kind of record must be found.
7. **Merge rules**, each with its own expected output: union for a contrast, ratio and band with the same and with other codes; one of three and two of four splits; a derived estimate inside each split; a count that cannot be read; a mark on the bootstrap column alone. Again after a two-phase rebuild (`estimators/two_phase.py:1455`), stored components (`longitudinal/estimator.py:2330`, `:3263`), blip bands, narrowed bands (`study.py:4476`) and structural bands.
8. **Never raises**: empty arm, one row, all chances equal, zero variance, chances of 0 and 1. Each states which estimates remain, which are withheld and which flags stay. One row per fold with a zero-width interval keeps its fold caution.
9. **What must not change**: medians still combine splits with different cautions, and refuse those with different records; bound and trim replays still match a stored fit and refuse a changed one; tilt and omitted-confounder readings keep their licence, with the case of three columns and 34 events among them.
10. **Existing tests.** About 270 unit files name the label. One that checks a printed label or reason gets the caution in its place, or a line in the pull request on where that behaviour is now checked. Those that check the classifier stay until X414. Six study readers use the exported keys and get an adapter: `_design_width_law.py:365`, `_design_width_clusters_law.py:216`, `clustered_site_composition_properties.py:267` and `:520`, `ovb_limit_plain.py:799`, `x334_parts.py:168`, `thin_node_supplement.py:447`.

**A/B replay.** `tests/studies/cautions_replay.py` fits a fixed list at the base and at the head in two checkouts: every kind of the capability sweep (`tests/unit/_capability_sweep_support.py:3758`), the documentation examples, and 400 random samples of the laws of section 2 over the estimators of 2a.

- *Base*: the merge commit of main after X352, X385 and X392, frozen by hash.
- *Bit by bit*: every number of the estimate table, influence curve, bootstrap, bands and exports, the hidden field `support`, and the licence, rung and grid of every sensitivity reading.
- *Exactly*: which refusals, warnings and verdicts occur, with category, code and numbers.
- *Texts*: equal, except a closed list whose new wording is read on its own: `estimators/drtmle.py:567-581`, `estimators/tmle.py:5640-5642`, `inference/sparse.py:405-418` and `:534-549`, `methods.py:1561-1575` and `:1611-1617`, `OutcomeTailWarning`, and the clause of `assess()`. The flag that `assessment.py:4426` reads from the sparse warning stays.
- *Schemas*: the keys that go and those that come, as two lists.
- *Controls*: `nextafter` on one variance, one refusal, one warning, one licence and one verdict changed. Each must be found, else the replay counts for nothing.

Target: zero differences.

## 5. Study

One registered study, `caution_counts`, reporting policy "reporting" (it licenses no label). It confirms the counts as the library computes them. The label of today plays no part in it.

- **What is tested.** Three uses of one count, each alone: `poor_overlap` for one visit (shift over 1), for several visits (shift over 0.6 or under 12 followers), and for several visits with few clusters. The third decides whether the floors above 20 go, so the cluster line itself does not count there. "Silent" means an interval is shown and *this* count did not fire. Withheld intervals are counted apart. A second table gives the coverage under all cautions together. It decides nothing.
- **Laws.** One visit: the seven failing laws of the closing read, X1 to X5, F1, F5, F7, F8, F11, F14, F17, F18, X357's two with population truth. Several visits: V5, V6, W1, W5, Y1, Y2, Y3, Z1, Z3, Z4, Z5, N1 to N4. Few clusters: the 12 designs of `few_cluster_longitudinal_designs` with an outcome at the end, equal and unequal, 20 and 30 clusters, and 12 for the record. Sound, one visit: S1, S2, S4, S5, S10, S13, M1, M2. Sound, several visits: Z6, N5, N6, Y4. F16 is run and reported as the known limit, outside every gate. New seeds.
- **Draws.** Each law runs until 2,000 silent draws of every estimate, and at most 10,000 draws.
- **Protection.** For each law and estimate with 2,000 silent draws: the lower end of the one-sided exact 95% interval of their coverage is at least 0.87. That takes 1,766 of 2,000. A true coverage of 0.90 passes with probability 0.994, 0.88 with 0.36, 0.87 with 0.04 and 0.85 never.
- **Rare silence.** With fewer silent draws the conditional reading is printed as inconclusive, and never as passed. The gate is then on all draws: silent misses at most 0.04.
- **Quiet.** Each sound law fires in at most 10% of draws. This must pass before the count replaces anything.
- **Controls.** The same draws with the tested count switched off. Protection must then fail for the treated mean on six of the failing laws (the seventh, 5% of 2,000, covers 0.86 to 0.88 and is too close to the line), V5, N2 and Z1, and quiet must fail with the count always on. A control that does not fail stops the study, and nothing is read from it.
- **Pass probability.** The lowest coverage where silent, over estimates with 100 silent draws or more, is 0.93 for one visit, 0.92 for several and 0.91 for few clusters. At 0.92 a reading passes with probability over 0.9999, at 0.91 with 0.9999. Rare silence: the largest seen is 0.023 against 0.04. Quiet: the sound laws fire in 0 to 5%. Controls: the unmarked means cover 0.36 to 0.85, each under the 0.883 that passes. At 0.85 the chance that a control wrongly passes is under 0.0001. All readings together over 0.95, short of a law whose true coverage where silent is under 0.90. The runs here cannot rule that out for estimates that are rarely silent.
- **Red-cell reading, declared.** A failed protection reading moves that count one step (several visits: 0.6 to 0.5 and 12 to 15; one visit: 1 to 0.8) and reruns once on new seeds. A second failure, or a failed quiet reading that the step cannot mend, is section 2a, point 4: today's safeguards stay for that kind of fit.
- **Budget.** Up to 15 CPU-hours, in the cloud: 15 fits per second and core for several visits and for clusters, at most 10,000 draws for 16 one-visit laws, 15 several-visit laws and 24 clustered designs with 20 and 30 clusters. The 12-cluster runs take 2,000 draws and are reported without a gate. No comparator exists for these counts.

No other study reruns. Registered studies keep their results: numbers do not move.

## 6. Plots and assessment

| operation | change |
| --- | --- |
| every estimate plot (`plotting/_core.py:1832`, `_curves.py:155-176`, `:2144`, `_continuous_curve.py:414`, `_zipper.py`, `_targeting.py`) | the hollow marker of `experimental` stays for an estimate with a caution, and the legend names the caution |
| `plotting/_diagnostics.py:1366`, `_sensitivity.py:277`, `_weights.py` | caption with the cautions |
| `result.assess()` (`assessment.py:5470`) | the clause `experimental: …` becomes the caution's sentence. Verdicts unchanged, checked by the replay |
| sensitivity: E-value, omitted confounder, tilt, marginal bounds, positivity sweep | print the cautions of their inputs. Refusals and licensed ranges unchanged |
| refutation, simulation (`validation/simulation.py:998`) | column `cautions` in place of `support` |

No estimator, engine, target, option or refusal code is new, so `KINDS` and the plot result matrix get no entry. The matrix's expected captions change.

## 7. Docs

- `README.md` (`:103`, `:118`, `:168`), `docs/getting-started/quickstart.md`, `docs/workflow.md`, `docs/user-guide/*.md` (26 files name the label), 26 notebooks. `reading-output.md` gets the one place that explains the four cautions; the others link to it.
- `docs/technical-reference/`: 31 pages outside `method-evidence/`. `evidence.md` says what a study shows and that it licenses nothing. `dr-tmle/` states the plain condition. A new section in `validation-methods.md` gives the counts, their derivation and the limits of 2.1.
- Development pages: `method-benchmarking.md` ("Adding a method row", point 6; "When a study reruns"), `architecture-invariants.md` ("Support labels do not track nuisance learners"), `testing-strategy.md`, by section 4 of the rule. The invariant about learners stays, in terms of cautions.
- Release note: the removed export keys and the removed warning. Old release notes and `method-evidence/` records stay as written.
- `CLAUDE.md` names no label and stays.

## 8. Order of work and dependencies

The build starts from a main that has X352, X385 and X392. It rechecks the anchors and the mapping there first: X352 and X385 can add reasons.

1. `inference/thin_data.py`, `_cautions.py`, their tests. Nothing printed.
2. Cautions set on every route of 2a, beside the label. The replay runs here for the first time.
3. The study of section 5, on the counts of step 1. A changed number costs little here.
4. The switch: printers, exports, plots, texts; the field `support` goes out of sight.
5. Docs, notebooks, development pages. Replay again, then the independent review.

One pull request, five commits. It merges after X412, whose command some cautions name. Until then the texts of step 4 are written against X412's plan, and the commit that merges checks that each named call runs.

**X395 is not lost.** Its plan rev 2 was cleared, and its audit moved 53 of 444,600 readings and no verdict. It is open again as its own row, S1, waiting for X352 only: its [plan](../X395/plan.md) is built as written, with `few_events` named beside its label. Neither row waits for the other. Whichever merges second takes the first as the base of its replay.

**X414** then deletes the registry, the floors, the classifier, the field `support` and the tests that read it. First it gives every decision of 3.5 its own small input, and it deletes no fallback that section 2a, point 4 left in use.

## 9. Open questions

1. **The 160 rows for arms of a fit without cross-fitting.** It marks most small analyses. My runs with three covariates and no flexible learner show no shortfall from 10 rows up (`out-insample.txt`, 250 draws per setting), but an earlier selection saw a standard error 13% too small at 40 rows in three-arm fits, and the committed study marks every fit under 160, so its report has no coverage there. Recommendation: keep 160 here. A lower line is its own small row with a screen on the settings that failed.
2. **One more use of `experimental`.** At a cut near the edge of a tied block the score assessment has no single influence function, so no theory gives its ordinary interval. The rule's closed list does not name it. Taken for now, open to the owner until the merge. The other form shows the interval with a plain sentence. The tie rule for a score with atoms was a second candidate. The independent review closed that gap with a proof, and it prints nothing.
3. **A difference carries the marks of its two means.** That is the rule as written. Its price is an ATE with a rare outcome and fair overlap: it fires in 72% of samples and covers 0.96, because one mean is thin. Against the ATE's own standard error it would fire in 3%, and coverage where silent stays at 0.94 or more over all one-visit laws. Recommendation: keep the rule. The same number would otherwise carry a mark by one route (`contrast()` of the means) and none by the other (the native ATE).
