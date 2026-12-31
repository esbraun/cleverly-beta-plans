# X413 · Replace the support label by named cautions
Rev 1, 2026-12-31 UTC · cleverly-tmle `83bee4ba` · code paths are in `src/cleverly/` unless rooted at `tests` or `docs`

## 0. Sources

| source | what it gives |
| --- | --- |
| [guide/cautions.md](../../guide/cautions.md) | the owner's rule of 2026-12-31. This plan does not reopen it |
| [scope.md](scope.md), [mapping.md](mapping.md) | the work, the first numbers, and a home for every reason the code prints today |
| X391, X395, X406 and X357 at plans commit [`933699c6`](https://github.com/esbraun/cleverly-beta-plans/tree/933699c65a17cb9054ff94151423a9930bf87dce/rows) | the laws that must fire, the derivation of the fold rule, and the interval change of X395 |
| [evidence/groups/](evidence/groups/) | the scripts and draws behind section 2. `out-*.txt` are the tables. Laws marked "held out" were committed before their run |
| Committed study rows in cleverly-tmle, `tests/canonical/` | the cluster counts, 7,761 cells of `few_cluster_longitudinal_designs`, and `sparse_arm_support` |

No outside theorem is used. The counts are derived here from the binomial law of a small group and checked by simulation.

## 1. Scope

**Ships.** Estimates carry zero or more cautions from the closed list of four, each with a reason code and a count. Results, summaries, plots and exports print each once. The label `supported` / `experimental`, its reason, evidence and conditions leave every public surface. Three texts change with it: DR-TMLE, outcomes without declared bounds, and adjusted p-values.

**Does not change.** Every estimate, standard error, interval, p-value, status, refusal and withheld interval. The registry of support rows, its floors and its classifier stay in the code as a private record until X414 deletes them, because a few places decide something other than text from it (section 3.5).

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

If the outcome model is wrong in S and the true risk there is r, the error of the estimate over its reported standard error is, with `d = s·R/SE_rest`,

    T = [Z + d((r − q) − (K1(1−q) − K0 q)/m)] / sqrt(1 + (d/m)²(K1(1−q)² + K0 q²)),
    K1 ~ Poisson(m r), K0 ~ Poisson(m(1−r)), Z ~ N(0,1).

R is the range of the outcome: 1 for a yes/no outcome, the declared range if smaller than the next, and 4 standard deviations with q = 0.5 for any other outcome, so the mean in an unseen group may be off by 2 standard deviations. `d*(m, q)` is the value of d at which the worst r gives coverage 0.90. The **group shift** is the largest `d/d*(m, q)` over all S with `m ≤ 25`. `reach.py` computes it, and `dstar.npy` is the table, 16 values of m by 8 of q, read by interpolation in log d.

| d* at | m=0 | 1 | 2 | 3 | 5 | 10 | 20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| q=0.05 | 0.69 | 1.39 | 2.42 | 3.64 | 6.09 | 12.4 | 25.3 |
| q=0.5 | 1.30 | 2.65 | 4.64 | 9.65 | 27.6 | none | none |

In words: with no follower expected, the group matters once it can move the estimate by 0.7 to 1.3 standard errors. With several, it matters once a single follower does.

**One visit: fires above 1.** It replaces the half-weight count of 20, which marked 38% to 100% of samples in several sound laws.

**Several visits.** The same scan runs at each visit over the rows still on the plan, with `c` the weight so far. `m` is multiplied by the weighted harmonic mean of the chance to stay on the plan after that visit, because a follower who leaves later adds nothing. That factor is an average and not the group's own, so the count is coarser and the line is lower: **fires above 0.6, or when fewer than 12 effective followers are expected among the people who hold half of the weight at some visit.** Both numbers were fixed before the last held-out run.

Each estimate reads its own standard error. An estimate derived from others (`contrast()`, ratios, bands, bootstrap) carries the cautions of its inputs.

**Evidence, one visit** (51 laws, 1,000 draws each, `gate.txt`). The first block holds the laws of the closing read.

| law | covers | fires | covers where silent | samples that miss with no mark, today and proposed |
| --- | ---: | ---: | ---: | ---: |
| 4% of 6,000 rarely treated, limit 0.05, two effects | 0.36, 0.74 | 0.999 | too few | 0, 0 |
| 8% of 1,200, declared chances | 0.62 | 1.0 | none | 0.356, 0 |
| 2.1% of 4,000 | 0.71 | 1.0 | none | 0.253, 0 |
| 0.4% of 6,000, limit 0.05 | 0.75 | 0.99 | too few | 0, 0 |
| 1% of 4,000 | 0.85 | 1.0 | none | 0.142, 0 |
| 5% of 2,000 | 0.86 | 1.0 | none | 0.023, 0 |
| 17 further laws of the failing type, held out | 0.75 to 0.97 | 0 to 0.91 | 0.939 or more | up to 0.168; up to 0.041 |
| the 18th, F16: a group that neither model knows | 0.01 | 0 | 0.01 | 0.99, 0.99 |
| 17 sound laws, held out: trials, good and fair overlap, 200 to 10,000 rows, ATE and ATT, binary and normal | 0.94 to 0.97 | 0 to 0.08; 0.39 for a rarely treated group in which nothing happens | 0.94 or more | |
| poor overlap, 1,000 and 5,000 rows. The price: marked though the models are right | 0.98, 0.96 | 0.88, 0.68 | 0.95 or more | |

(An ordinary interval misses in 0.05 of samples, so 0.04 with no mark is the normal rate.)

**Evidence, several visits.** Independent rows (`out-hold2-rule.txt`, ten laws held out from the final rule, 600 draws, contrast and both means):

| law | estimate | covers | fires | covers where silent |
| --- | --- | ---: | ---: | ---: |
| group at visit 1, 1,500 rows | mean; contrast | 0.858; 0.902 | 1.0; 0.35 | none; 0.889 (388 draws) |
| group at visit 2 of 4; at visit 1 of 8,000 rows | mean | 0.894; 0.820 | 1.0; 1.0 | none |
| group at visit 3, 2,500 rows | mean | 0.893 | 0.76 | 0.876 (145 draws) |
| good overlap, 2 to 4 visits | all | 0.93 to 0.96 | 0 to 0.02; 0.29 for one rare outcome | 0.93 to 0.96 |
| fair overlap, 2 and 3 visits | all | 0.93 to 0.94 | 0.12 to 0.56 | 0.93 to 0.95 |

A second run of all 34 laws on new seeds, 250 draws each, agrees (`out-all.txt`): 0.90 or more where silent, except five estimates that are silent in 8% to 27% of samples (0.79 to 0.895 on 19 to 68 draws) and a few that are silent in under 5%. None has more than 0.040 silent misses. The contrast of the first line covers 0.942 there.

Few clusters, on committed cells. The pick of 12 used the equal clusters. The unequal ones confirm it.

| cells of `few_cluster_longitudinal_designs`, 4 to 39 clusters | under 0.90 and marked | 0.94 or more and marked | lowest where silent |
| --- | ---: | ---: | ---: |
| means, equal clusters | 338 of 343 | 1% | 0.888 |
| means, unequal clusters | 324 of 329 | 1% | 0.892 |
| contrasts, equal; unequal | 100 of 100; 80 of 80 | 19%; 18% | 0.916; 0.921 |

Where the count is silent, coverage does not depend on the number of clusters (0.94 on average at 5 and at 39). So longitudinal fits need **no cluster floor of their own**, and 628 floors go without replacement.

**X357's laws** (`x357.py`): a policy that gives 20% to a level 0.3% took covers 0.84, fires in 58%, and covers 0.98 where silent. A rule for a stratum in which 1% are treated covers 0.49, fires in 90%, and covers 0.99 where silent. The pooled count of today is 143 and 190 followers.

**What it cannot see.** These go on the evidence page and in the guide:
- a group that neither model knows about (law F16 covers 0.01 and never fires). That is the assumption of a correct model and not a count;
- clusters of a kind too rare to be drawn (0.87 to 0.89 at 26 unequal clusters);
- a continuous outcome whose mean in an unseen group is off by more than 2 standard deviations.

### 2.2 The other numbers

| code | fires when | basis |
| --- | --- | --- |
| `few_clusters`, point estimates | under 20 effective clusters; under 15 design degrees of freedom | committed cells without learned rules, `out-clusters.txt`: lowest coverage 0.899 at 20, 0.892 at 15, 0.880 at 10 |
| `few_clusters`, longitudinal | never on its own; under 15 design degrees of freedom with replicate weights | 2.1 |
| `few_rows`, arm or level | today's lines: under 20 cross-fitted, 24 for ATT and ATC, 160 in sample | unchanged. See open question 1 for the 160 |
| `few_rows`, coefficient or policy contrast | under 24 deciding rows, `AdaptiveIPTW` contrasts included | scope |
| `few_rows`, dose window; followers in continuous time | under 60; under 49 | unchanged |
| `few_rows`, fold | an estimate or update that is centred or fitted inside each fold: under 10 effective rows (Kish, clusters as units) of any arm or centring group in any fold, or `sqrt(c·A) ≥ 0.65` | below |
| `few_events` | under 10 of the rarer outcome in an arm, a level, or the deciding rows; or the hidden-variance flag of `inference/influence.py:526` | below |
| `heavy_tail` | under 10 effective rows hold the variance (`inference/sparse.py`), outcome not yes/no | [counts_point.py](evidence/counts_point.py): 99% of samples of a very skewed cost, none of a normal outcome |
| `same_rows` | without cross-fitting: a learner outside the Donsker classes, over one column per 50 rows or 12.5 events, mediation, or reduced regressions of DR-TMLE with over four coefficients | unchanged from today's lines, now also for longitudinal fits |
| `limits_bind` | the bias that the limits can leave is over 0.65 standard errors | below |
| `fixed_weights` | status `estimated_weight` | unchanged |
| `not_solved` | score unsolved, separation, dropped direction, quadrature shift, extrapolated jumps, failed refits (bootstrap column) | unchanged conditions |
| `experimental` | the uses in the rule; `tied_edge` of the score assessment: the edge of a tied block within two standard errors `sqrt(q(1−q)/n)` of the cut at share q, n being effective rows or clusters, and the block itself at least one such standard error wide | [check, part 1](independent-plan-review-check.md): with the edge 2 standard errors away the interval covers 0.89, and today's flag, an edge in the sample, fires in under 1% |

**Folds (X391, X406).** Centring in a fold of m equal rows keeps 1 − 1/m of the variance, and a separate shift per arm costs one residual degree of freedom, so at 10 rows an arm loses about a tenth of its variance and the interval covers 0.93 (`folds.py`). Unequal weights add a bias of the weighted fold mean. X391's checked derivation bounds it by `sqrt(c·A)` standard errors, with c the squared coefficient of variation of the weights and A the sum of 1/m_v over folds. An error of 0.65 standard errors is the 0.90 line. Without that part, ten-fold weights on a tenth of the rows stay silent at 0.88 to 0.90. All settings of X406 that cover under 0.93 have fewer than 10 rows of an arm in some fold. X391's own test, `1 − (2H − 1 − c)B/A ≥ .8649(1 + cA)`, withheld intervals. The owner chose the caution on 2026-12-31, and a count that a user can read is worth more here than the sharper line.

**Events (X395).** Its laws expect 3 to 6 people without the outcome in the small arm. Exact sums (`events.py`) show that a sample of these laws with 10 or more is rare.

**Limits.** The largest bias is `R·max(q, 1−q)·mean(|h|·(1 − g/g_b)) / SE`, with `g_b` the limited chance and q the mean prediction where the limit binds. The scope proposed 0.25. At 0.65 coverage is 0.90, which is also the library's own `REACH_CUT` (`inference/influence.py:5322`) for cumulative bounds of longitudinal fits. The lower line adds firing and no protection: on law F18 it fires in 65% of samples against 34%, and coverage where silent is already 0.939.

**How the gate reads coverage where silent.** The scope asks for coverage in the samples without a caution. When silence is rare, those samples are the lucky ones and their coverage says little, in either direction. So the reading is: where at least 20% of samples are silent, their coverage; and always the share of all samples that miss and are silent, at most 0.10.

## 2a. Early challenge

1. **Can it work at all?** The cheapest check was whether a count can separate the known failing laws from sound ones, before any library code. The pivot of 2.1 predicts the coverage of the failing laws well (0.68 against 0.72 seen, 0.81 against 0.83, 0.85 against 0.83), and the count separates them. For several visits two earlier forms failed on fresh laws and are recorded: without the chance to stay, a group at visit 1 stayed silent in 37% of samples at 0.86; with a line of 1, a group whose risk falls stayed silent in 58% at 0.86 (law Y3). The present form passed ten laws written after it was fixed.
2. **Which routes reach the code?**

| route | reading |
| --- | --- |
| `TMLE`, `CTMLE`, `DRTMLE`, `EP`, `AdaptiveIPTW`; levels, ATE, ATT, ATC, ratios, attributable fractions, strata, several arms | covered, test per estimator |
| policies, rules and marginal models on a discrete treatment | covered, one cell per row and level |
| missing outcomes, censoring | covered: the chance to be observed multiplies g |
| point survival and competing events | covered: treatment is visit 1, staying uncensored is the chance to stay |
| `LTMLE`, `SDR`, iterated means, longitudinal policies and survival | covered, 2.1 for several visits |
| shifts and tilts of a continuous dose, Riesz fits, continuous time | no chance before a limit exists, so today's counts of followers, window rows and effective rows stay; the note says that no expected count exists |
| repeats | the count of each split; a caution when half of the splits or more carry it, its count from the median split |
| folds | out-of-fold chances and predictions. Fold rule of 2.2 |
| clusters | the curve is summed by cluster in `SE_rest`. Where treatment is constant within clusters, m counts clusters |
| observation, replicate and two-phase weights | in c, s and h |
| refits of the bootstrap, retargets, sensitivity sweeps | cautions recomputed on a retarget; a bootstrap draw computes none |
| `result.contrast()`, ratios, medians, bands, E-values | the union of the inputs |
| saved results | none: no backward compatibility |
| an empty arm, no variance, an unconverged fit | withheld or `not_solved` as today. The scan returns no count and never raises |
| adaptive TMLE with external data, mediation | their own reasons in the mapping; the scan reads the trial part or the exposure model |

3. **Which input breaks the rule?** Law F16 (nothing can see it). A contrast with a group at visit 1 covers 0.889 and 0.942 where silent in two runs, and a mean with a group at visit 3 covers 0.876 and 0.853: both are close to the line and inside the reading above, not proof of 0.90. Five of 343 committed cells of means stay silent at 0.888 to 0.90. On the other side, a mean under a rare outcome with good overlap fires in 29% of samples, and contrasts over few clusters in 19%.
4. **What ends the row?** If the study of section 5 fails its reading twice, the count for several visits is dropped and today's cluster floors and follower counts stay for longitudinal fits, printed as `few_clusters` and `few_rows`. The rest of the row still ships. If the count for one visit fails, the row stops and goes back to the owner. If the replay finds a changed number, the change that caused it is removed.

## 3. Code

### 3.1 The type

New `_cautions.py`:

- `Caution` (frozen dataclass): `name` (`thin_data`, `fit_setting`, `not_solved`, `experimental`), `code`, `count: float | None`, `line: float | None`, `where: str` (arm, level, visit, fold), `share: float | None`. `sentence()` returns the text; `advice()` one thing to do.
- `CODES`: one mapping from code to name and text. The text gives the number, the usual direction and the step. For `poor_overlap`: "About 240 people (4%) were very unlikely to be treated, and only 2 treated people are expected among them. If the effect differs there, this interval can miss. Compare with an estimate for the people who could get either treatment." It names a call only where the call runs: `interval_check_call(result, name)` of [X412](../X412/plan.md) gives the command, and `interval_check_refusal(result, name)`, which fits nothing, returns `None` where it runs. The command is printed for `few_rows`, `few_events`, `poor_overlap`, `heavy_tail`, `same_rows`, `limits_bind` and `not_solved`. `few_clusters` and `fixed_weights` point to `CoverageStudy`, and `experimental` names no command.
- `merge(cautions)`: one per code and place, keeping the smallest count. `Assumption` sentences live beside it: rate condition, cluster population, tied policies, one-sided rule, unseen extreme values.

### 3.2 The counts

New `inference/thin_data.py`, arrays in and a small record out, no result objects: `group_shift` (2.1), `half_weight_followers`, `limit_bias`, `fold_rows`, `rarer_events`, `tail_rows`. The table `d*` is a literal in the module. A test recomputes six entries from the pivot. Cost: one sort per arm and visit. It must add under 2% to a 10,000-row fit without learners, measured once.

Raw chances exist where they are needed: the point fits keep them (`nuisance.propensity.values`), and the longitudinal engine holds them beside the cumulative bound that `longitudinal/_omission.py` already reads.

### 3.3 Where cautions are set

| place | anchor | change |
| --- | --- | --- |
| estimate | `inference/influence.py:2385` | field `cautions: tuple[Caution, ...]` in place of the public `support`; `assumptions: tuple[str, ...]` |
| export | `inference/influence.py:3980-4131` | drop `support`, `support_reason`, `support_evidence`, `support_limits`, `bootstrap_support*`; add `cautions` (codes), `caution_counts`, `bootstrap_cautions` |
| hidden-variance flag | `inference/influence.py:526-545` | sets `few_events`; medians, dropped and derived forms use `merge` |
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

### 3.5 The private record

`Support` moves to a private attribute `_support` of the estimate, computed as today. Six places decide more than text from it and keep doing so until X414: `validation/_interpretation.py:4566`, `:4762`, `sensitivity/omitted_variable.py:1887`, `estimators/base.py:1530`, `:1590`, `exposure_ranking.py:254`, `longitudinal/estimator.py:3532-3556`, `inference/influence.py:1573`. No printer, exporter or plot reads it. Test 4.6 enforces that.

## 4. Tests

1. **Counts on hand-made arrays.** `group_shift` against a direct sum over all leading sets. Mutations that must fail: h replaced by c·g (shrinks the share where a limit applies), g after the limit in place of before, S left in the standard error, the chance to stay left out, q replaced by 0.5.
2. **The table.** Six entries of d* recomputed from the pivot to 2%.
3. **Each merged row's law fires**, from fixed samples that `x357.py`, X391, X406 and X395 supply: policy level taken by 0.3%, one to five rows of an arm per fold, thin folds under fold targeting, 3 to 6 people without the outcome. Beside each a sound sample stays silent.
4. **Every mapping row**: one fit per row of `mapping.md` that prints a caution or a sentence, with its code and count, and one per "nothing printed" that carries neither.
5. **Nothing without a home.** Every reason constant of `_support.py`, `_inference_status.py`, `targeting_curves.py` and `effect_curves.py` is a key of one table in the test, so a new one fails until it has an outcome.
6. **No public leak.** Over the capability sweep's fits: exports hold no `support*` key, and no summary, repr or plot text holds `supported` or `experimental`, except the caution `experimental`.
7. **Merge rules**: contrast, ratio, median, band and bootstrap carry the union, once each.
8. **Never raises**: empty arm, one row, all chances equal, zero variance, chances of 0 and 1.
9. Existing tests. About 270 unit files name the label. Those that check a printed label or reason change to the caution or go. Those that check the classifier read `_support` and go with X414.

**A/B replay.** `tests/studies/cautions_replay.py` fits a fixed list at the base and at the head in two checkouts: every kind of the capability sweep (`tests/unit/_capability_sweep_support.py:3758`), the documentation examples, and 400 random samples of the laws of section 2 over the estimators of 2a. It compares every number of the estimate table, influence curve, bootstrap, bands and exports bit by bit, then every refusal code and text, every warning except `OutcomeTailWarning`, and every assessment verdict, with a list of the text differences for the reader. Control: a mutation that adds 1e-15 to one variance must be found. Target: zero differences.

## 5. Study

One registered study, `caution_counts`, reporting policy "reporting" (it licenses no label). It confirms with the library's own counts, from fitted chances, what the scripts showed from true chances for several visits.

- **Laws.** One visit: the seven failing laws of the closing read, F5, F8, F11, F17, F18, X357's two, X395's first; sound S1, S2, S4, S5, S6, S10, S13, M1, M2. Several visits: V5, V6, W1, W5, Y1, Y2, Y3, Z1, Z3, Z4, Z5; sound V1, V2, Z6, Z10. F16 is recorded as the known limit. New seeds. 2,000 draws per law.
- **Reading, protection.** For each estimate with at least 400 silent draws, the upper end of the exact 99% interval of their coverage is at least 0.90 for one visit and 0.88 for several. The allowance of 0.02 is for longitudinal fits as such: sound laws of these sizes cover 0.93 to 0.94. For every estimate, at most 0.10 of all draws miss and are silent (lower end of the 99% interval).
- **Reading, quiet.** Each sound law fires in at most 10% of draws.
- **Control.** The same draws with the count switched off must fail protection on the seven failing laws, V5, V6 and Z4.
- **Pass probability.** Quiet: over 0.999 per law (rates seen are 0 to 2.2%). Protection: the estimate closest to its line is the contrast of Z1, seen 0.889 ± 0.016 and 0.942 ± 0.019. At 0.889 its upper end on 1,300 draws is about 0.91, so it passes over 0.999. The mean of Z5, at 0.87 on 500 draws, has an upper end near 0.905, over 0.95. All readings together about 0.95. Control: V6 covers 0.846, upper end 0.865 against 0.88; Z4 covers 0.820.
- **Red-cell reading, declared.** A failed protection reading moves that count one step (several visits: 0.6 to 0.5 and 12 to 15; one visit: 1 to 0.8) and reruns once on new seeds. A second failure is section 2a, point 4. A failed quiet reading alone is reported and does not block, because a caution removes nothing.
- **Budget.** Under 4 CPU-hours, in the cloud. No comparator exists for these counts.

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
4. The switch: printers, exports, plots, texts; `support` becomes `_support`.
5. Docs, notebooks, development pages. Replay again, then the independent review.

One pull request, five commits. It merges after X412, whose command some cautions name. Until then the texts of step 4 are written against X412's plan, and the commit that merges checks that each named call runs.

**X395 is not lost.** Its plan rev 2 was cleared, and its audit moved 53 of 444,600 readings and no verdict. It is open again as its own row, S1, waiting for X352 only: its [plan](../X395/plan.md) is built as written, with `few_events` named beside its label. Neither row waits for the other. Whichever merges second takes the first as the base of its replay.

**X414** then deletes the registry, the floors, the classifier, `_support` and the tests that read it, and settles the six places of 3.5.

## 9. Open questions

1. **The 160 rows for arms of a fit without cross-fitting.** It marks most small analyses. My runs with three covariates and no flexible learner show no shortfall from 10 rows up (`out-insample.txt`, 250 draws per setting), but an earlier selection saw a standard error 13% too small at 40 rows in three-arm fits, and the committed study marks every fit under 160, so its report has no coverage there. Recommendation: keep 160 here. A lower line is its own small row with a screen on the settings that failed.
2. **One more use of `experimental`.** At a cut near the edge of a tied block the score assessment has no single influence function, so no theory gives its ordinary interval. The rule's closed list does not name it. Taken for now, open to the owner until the merge. The other form shows the interval with a plain sentence. The tie rule for a score with atoms was a second candidate. The independent review closed that gap with a proof, and it prints nothing.
3. **Contrasts over few clusters fire in 19% of cells that cover 0.94 or more.** Recommendation: accept. A line of 10 for contrasts alone would give 15% and a second number to explain.
