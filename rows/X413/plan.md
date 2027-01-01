# X413 · Replace the support label by named cautions
Rev 3, 2026-12-31 UTC, made exact on 2027-01-01 after the [review of part 2](build-review-2.md): which chances are read (2.1, 2a) and the study's laws and controls (5). No count or line moved. Final form after both rounds of the independent review ([check](independent-plan-review-check.md)) · cleverly-tmle `83bee4ba` · code paths are in `src/cleverly/` unless rooted at `tests` or `docs`

## 0. Sources

| source | what it gives |
| --- | --- |
| [guide/cautions.md](../../guide/cautions.md) | the owner's rule of 2026-12-31. This plan does not reopen it |
| [scope.md](scope.md), [mapping.md](mapping.md) | the work, the first numbers, and a home for every reason the code prints today |
| X391, X395, X406 and X357 at plans commit [`933699c6`](https://github.com/esbraun/cleverly-beta-plans/tree/933699c65a17cb9054ff94151423a9930bf87dce/rows) | the laws that must fire, the derivation of the fold rule, and the interval change of X395 |
| [evidence/rev3/](evidence/rev3/) | the two counts of this plan (`simple.py`) and their runs on the library's own fitted chances and weights |
| [evidence/groups/](evidence/groups/), [evidence/rev2/](evidence/rev2/) | the finer count of rev 1 and rev 2, dropped (section 2.1) |
| Committed study rows in cleverly-tmle, `tests/canonical/` | the cluster counts, and `sparse_arm_support` |

No outside theorem is used. The counts are plain descriptions of the data, checked by simulation.

## 1. Scope

**Ships.** Estimates carry zero or more cautions from the closed list of four, each with a reason code and a count. Results, summaries, plots and exports print each once. The label `supported` / `experimental`, its reason, evidence and conditions leave every public surface. Three texts change with it: DR-TMLE, outcomes without declared bounds, and adjusted p-values.

**Does not change.** Every estimate, standard error, interval, p-value, refusal and withheld interval, and every status that withholds one. The eight statuses of a shown interval are exported as `influence_curve` ([answer 7](build-answers-3.md)). The registry of support rows, its floors, its classifier and the field `support` stay in the code until X414 deletes them, because many places decide more than text from them (section 3.5). They only stop being shown.

**Out of scope, each with its place.**
- X395's repair of the risk-ratio interval. It changes intervals, and this row must be bit-identical, so it cannot travel here. It is its own row again, [X395](https://github.com/esbraun/cleverly-beta-plans/blob/a54da9704047066a0aa41cfcfbafe6724fbf3b71/rows/X395/scope.md) (section 8). Its cleared plan and audit stay valid.
- Deleting the registry (X414). `check_interval()` (X412). A repaired interval for thin folds (X406): a new row only if ordinary data gain from it.

**Refusals.** None is added and none is removed.

## 2. Theory: when each caution fires

There is no new estimand, influence curve or variance, so there is no remainder to classify. What needs an argument is each count. The aim is one line for all of them: **a caution fires when the interval could cover under 0.90 for a reason the data show.** Shortfalls between 0.90 and 0.95 go on the evidence page.

### 2.1 Small groups that are rarely treated (`poor_overlap`)

A group can be a small part of the sample, hold a large part of the error, and have almost no treated member. The standard error is then too small, because it is computed from the very rows that are missing.

**The rule names two counts, and the plan takes them as they are** ([guide](../../guide/cautions.md), section 2). Rev 1 and rev 2 put a finer count in their place, with a table of critical values and separate scans. Each round of the review found a new hole in it, the second one a blocker. It is dropped.

For one mean let

- `h` be the row's part of the target: 1 for a mean, g1/P(A=1) for a control of an ATT, the policy's chance of the level for a policy (a row then gives one cell per level);
- `c` the weight that the fit applies to a follower: `h` over the limited chance, times the observation weight;
- `g` the fitted chance to follow **before any limit**, times the chance to be observed, both under the level that the target asks for and not under the one received. These are the chances that targeting read. The calibrated ones behind the standard error of `TMLE` never enter a count: calibration merges a group without followers into its neighbours.

1. **Followers behind half of the weight.** Rank the rows by `c²g`, their expected squared weight, largest first. Take the leading rows until they hold half of `Σ c²g`, and add their g. Fires **under 12**.
2. **The people behind one follower.** Rank the rows by `c`, the weight of a follower, largest first. Take the leading rows until `Σ g` is 1, so that one follower is expected among them in all. If all rows together expect less than one, take all. Their share of the target `Σh/n`, times the largest error of an unseen group, over the standard error of the estimate. Fires **over 1**. The largest error is 1 for a yes/no outcome, and 2 standard deviations of the outcome otherwise, or the declared range if that is smaller.

**Ties.** Rows with the same key of the count at hand (`c²g` or `c`, equal to one part in 10⁹) enter together. The last block enters by the fraction that is needed, for g, for h and for the running sum alike. So the order of the data changes nothing. This closes the blocker of the second round with the fix that its reviewer tried: 11.304 followers in either order, where rev 2 gave 7.375 or 16.75.

**Several visits.** Both counts run at each visit over the rows still on the plan, with `c` the weight so far. The smaller first count and the larger second one stand. In the second, g at visit t is multiplied by ρ_t, the chance to stay on the plan after it, because a follower who leaves later adds nothing. ρ is 1 at the last visit. Before that, `ρ_t = ρ_{t+1} · Σc′ / Σ(c′/g′)`, over the rows still on the plan at visit t+1, with c′ their weight before that visit and g′ their chance at it, for a policy the sum over the levels it can give. The lines are the same.

**Contrasts.** Each mean is counted against its own standard error, from its own final curve. A contrast, native or derived, carries the cautions of the means it compares, as the rule says.

**Why the second count works.** When nobody of a rarely treated group was treated, the standard error comes out small, and the count is over it. So it fires in the samples that miss. For the review's law with 32% of 3,000 people treated with chance 0.03, the interval covers 0.78, the count fires in 29% of samples, and coverage in the others is 0.98.

**Evidence, one visit** (63 laws, 300 draws each, `out-plain1-*.txt`). Silence means that `poor_overlap` alone did not fire, as in the study. The line of 1 is that of the scope and 12 that of rev 1. Neither was chosen on these runs. The largest error of 2 standard deviations was: the scope had 4, which marked nearly all small sound fits with a continuous outcome and fair overlap. Silent misses are the share of all samples that miss with no mark. An ordinary interval gives 0.05 there.

| law | covers | fires | covers where silent | silent misses |
| --- | ---: | ---: | ---: | ---: |
| the seven failing laws of the closing read | 0.36 to 0.86 | 0.62 to 1.0 | 0.99 on 113 draws of one law; the others are silent in 0 to 19 draws | at most 0.003 |
| four failing means of the second review round | 0.78 to 0.87 | 0.12 to 0.30 | 0.98 to 0.99 | at most 0.020 |
| the failing difference of that round (seed 8641) | 0.84 | 0.29 | 0.98 | 0.013 |
| groups with high and low risks mixed, 5 laws | 0.85 to 0.99 | 0.16 to 1.0 | 0.96 or more | at most 0.020 |
| 17 further laws of the failing type, and seed 8643 | 0.72 to 0.97 | 0.01 to 1.0 | 0.93 or more; 0.91 on 33 draws of 8643 | at most 0.067 |
| the 18th, F16: a group that neither model knows | 0.01 | 0 | 0.01 | 0.99 |
| sound laws: trials, good overlap, 200 to 10,000 rows, yes/no and continuous | 0.94 to 0.97 | 0 to 0.12 | 0.94 or more | |
| fair overlap, 500 to 2,000 rows | 0.94 to 0.98 | 0 to 0.14; 0.37 for a continuous outcome with 500 rows; 0.94 for an ATT with 500 rows and for a 5% outcome | 0.95 or more | |
| a rarely treated group in which nothing happens | 0.97 | 0.81 | 0.98 | |
| strong confounding, 1,000 to 5,000 rows (slopes 1.5 and 2) | 0.95 to 0.97 | 0.07 to 1.0 | 0.96 or more | |

**Evidence, several visits** (43 laws, 250 draws each, `out-plain2-*.txt`).

| law | covers | fires | covers where silent |
| --- | ---: | ---: | ---: |
| the 20 estimates that cover under 0.90 | 0.75 to 0.90 | 0.28 to 1.0 | silent misses at most 0.020 |
| of these, the second review's law with chance 0.08 at visit 2 (seed 9217) | 0.87 | 0.28 | 0.97 (179 draws) |
| good overlap, 800 rows or more, 2 or 3 visits | 0.92 to 0.97 | 0 to 0.23 | 0.92 or more |
| good overlap, 300 to 600 rows, or 4 visits | 0.87 to 0.95 | 0.10 to 1.0 | 0.91 or more |
| fair and poor overlap | 0.84 to 0.97 | 0.07 to 1.0 | 0.90 or more |

The lowest estimates that are silent in 50 draws or more read 0.903 (V8, a wrong outcome model, 103 draws), 0.908 and 0.917. Four laws, two of the lowest among them, were run again with 1,500 draws and cover 0.925 to 0.971 where silent (`out-plain2-more.txt`). In the estimates that are silent less often, the silent draws together cover 0.98 (536 draws).

**Few clusters** (`paired2.py`, 12 designs at 20 and 30 clusters, interval and counts of the same fit, `out-plain3-*.txt`). Where the counts are silent, means cover 0.94 to 0.95, and where they fire 0.83 to 0.87. The count is a second mark beside the cluster floors here. It replaces none of them (section 2.2).

**X357's laws** (`x357b.py`): a policy that gives 20% to a level 0.3% took covers 0.84, and a rule for a stratum in which 1% are treated covers 0.50. Both fire in every sample (`out-x357.txt`). The pooled count of today is 143 and 190 followers.

**What it cannot see.** These go on the evidence page and in the guide:
- a group that neither model knows about (law F16 covers 0.01 and never fires). That is the assumption of a correct model and not a count;
- a limit that raises the chance of a dozen or fewer followers, when the outcome model is wrong for them and the reach stays under 0.65. On X338's law built for this case the intervals without a caution cover 0.93 in all, and 0.88 in the samples with a dozen or fewer (`mix.py`, 3,000 draws). The dozen is a split made after the fact, so it is no caution of its own. X338's own draws gave 0.887 there, and 0.957 with no bound. The page of X338 states it with the advice to try a smaller bound;
- clusters of a kind too rare to be drawn (0.87 to 0.89 at 26 unequal clusters);
- a continuous outcome whose mean in an unseen group is off by more than 2 standard deviations.

### 2.2 The other numbers

| code | fires when | basis |
| --- | --- | --- |
| `few_clusters`, point estimates | under 20 effective clusters; under 15 design degrees of freedom | committed cells without learned rules, `out-clusters.txt`: lowest coverage 0.899 at 20, 0.892 at 15, 0.880 at 10 |
| `few_clusters`, longitudinal | the merged floors of today, each for its own design, 5 to 40. A design without a floor takes 40. Under 15 design degrees of freedom with replicate weights | unchanged. No floor goes with this row. Whether they can go is [X418](../X418/scope.md) |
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
| `experimental` | the uses in the rule, and no other | [guide](../../guide/cautions.md) |

**Folds (X391, X406).** Centring in a fold of m equal rows keeps 1 − 1/m of the variance, and a separate shift per arm costs one residual degree of freedom, so at 10 rows an arm loses about a tenth of its variance and the interval covers 0.93 (`folds.py`). Unequal weights add a bias of the weighted fold mean. X391's checked derivation bounds it by `sqrt(c·A)` standard errors, with c the squared coefficient of variation of the weights and A the sum of 1/m_v over folds. An error of 0.65 standard errors is the 0.90 line. Without that part, ten-fold weights on a tenth of the rows stay silent at 0.88 to 0.90. All settings of X406 that cover under 0.93 have fewer than 10 rows of an arm in some fold. The third part is X391's check of the split, kept as it was cleared: with k_v rows of an arm among n_v rows of fold v and g the mean of k_v/n_v, it fires when `Σ(k_v − 1)/n_v² < 0.8649·g²·Σ1/k_v`. Ten folds of 100 rows that alternate 10 and 90 treated cover 0.76, and 20 and 80 cover 0.88. Both fire, 40 and 60 cover 0.94 and do not (`folds2.py`). Random folds fire in 0 to 5%. X391's test of the centring loss, `1 − (2H − 1 − c)B/A ≥ .8649(1 + cA)`, withheld intervals. The owner chose the caution on 2026-12-31, and a count that a user can read is worth more here than the sharper line.

**Events (X395).** The failing laws of its plan expect 3 to 6 people without the outcome in the small arm. A sample of them holds 10 or more in 0.1% to 3% of cases. The count does not claim more: with 100 treated of 1,000 and a risk of 0.92, 28% of samples hold 10 or more. The interval itself is X395's work.

**Limits.** With `w = h(1 − g/g_b)`, `g_b` the limited chance and w⁺, w⁻ its positive and negative parts, the largest bias for a yes/no outcome is the larger of `mean[w⁺(1−q) + w⁻q]` and `mean[w⁺q + w⁻(1−q)]`, over the standard error, with q the prediction. The two forms are the worst risks above and below it. Lower and upper limits work in opposite directions, so a net sum would cancel. For any other outcome it is 2 standard deviations times `mean|w|`, by the largest error of 2.1. A contrast carries the mark of its means. The scope proposed 0.25. At 0.65 coverage is 0.90, which is also the library's own `REACH_CUT` (`inference/influence.py:5322`) for cumulative bounds of longitudinal fits. The lower line adds firing and no protection: on law F18 in the runs of rev 1 (`evidence/groups/out-F.txt`) it fires in 65% of samples against 34%, and coverage where silent is already 0.939. For a longitudinal fit with a cumulative bound the bias is the sum over visits of the clipped share (`clipped_mass`, `longitudinal/_omission.py`) times the largest error, or the stored `omission_reach` if that is larger. Coefficients of working models and blips use their own stored reach. So every interval that is shown with a reach of 0.65 or more carries `limits_bind`, which covers the second case of [X338](x338-registration-reading.md): 31 intervals of its harmful cells, 12 of which miss, and 85 with rare treatment, 50 of which miss. Where the size cannot be computed (upper limits, shifts and tilts of longitudinal fits, `longitudinal/_omission.py:181-195`), the sentence "not checked" is printed.

**A cut near a tied block (score assessment).** This is a sentence and not a caution. It is printed when the edge of a tied block that is at least one standard error wide lies within two standard errors of the cut, `sqrt(q(1−q)/n)` with n effective rows or clusters: "The cut is close to the edge of a group of N people with the same score. The interval can miss there. Choose a share further from the edge." The rule's closed list for `experimental` does not name this case, so it is not added. The sentence is no protection where it is silent: with the true edge one standard error away, the silent samples cover 0.83 (second round, finding 7). That goes on the evidence page. The note also names the fraction of the tied block that is used, since the ordinary tie rule gives the requested share exactly.

**A count that cannot be read** prints "not checked" and never passes as a clear one.

## 2a. Early challenge

1. **Can it work at all?** The cheapest check was whether a count can separate the known failing laws from sound ones, before any library code. Three forms of a finer count did so on the laws at hand and then met a law they missed: a group at visit 1 without the chance to stay, a group whose risk falls, and in the second round a group with more than 25 expected followers (0.76, never marked). The two plain counts of the guide catch all of them, the review's laws included, and mark fewer sound fits.
2. **Which routes reach the code?**

| route | reading |
| --- | --- |
| `TMLE`, `CTMLE`, `DRTMLE`, `EP`, `AdaptiveIPTW`; levels, ATE, ATT, ATC, ratios, attributable fractions, strata, several arms | covered, test per estimator |
| policies, rules and marginal models on a discrete treatment | covered, one cell per row and level |
| missing outcomes, censoring | covered: the chance to be observed multiplies g |
| point survival and competing events | covered: treatment is visit 1, staying uncensored is the chance to stay |
| `LTMLE`, `SDR`, iterated means, longitudinal policies and survival | covered, 2.1 for several visits |
| shifts and tilts of a continuous dose, Riesz fits, continuous time | no chance before a limit exists, so today's counts of followers, window rows and effective rows stay; the note says that no expected count exists |
| repeats | each split has its own counts. The estimate over splits carries a caution when half of the shown splits or more do. It shows the record of the split in the middle of those that carry it, ordered by count over line, and of two middle ones the smaller. The hidden-variance flag keeps today's rule, which reads the median factor |
| a mean with missing outcomes and no treatment model (`estimators/_nuisance.py:403`) | the chance to be observed alone |
| sequential g-computation, which divides by no mechanism | no count. The rate condition is stated |
| fits without a common treatment model for all arms (`estimators/_nuisance.py:237`), collaborative and weighted mechanisms | the chances that the estimate divides by |
| variance refits by replicate, cluster jackknife, node or unseen history | counted after the last variance, since every shift is over the standard error |
| folds | out-of-fold chances and predictions. Fold rule of 2.2 |
| clusters | the cluster-robust standard error enters the second count. Where treatment is constant within clusters, a follower is a cluster, and g, h and c are taken once per cluster: sums of h and c, and the mean of g weighted by h |
| observation, replicate and two-phase weights | in c and h |
| refits of the bootstrap, retargets, sensitivity sweeps | cautions recomputed on a retarget; a refit for a variance or a bootstrap computes none |
| `result.contrast()`, ratios, medians, bands, E-values | the union of the inputs |
| saved results | none: no backward compatibility |
| an empty arm, no variance, an unconverged fit | withheld or `not_solved` as today. The counts return "not checked" and never raise |
| adaptive TMLE with external data | its own reasons in the mapping. It has no arm means, so each arm of the trial is read against the standard error of the difference, with h = 1 on the trial rows. Target `pooled`: the second count is "not checked" |
| mediation | its own reasons in the mapping. The counts read the exposure model, an incremental block with one cell per row and level, and the note says that the mediator ratio is not counted |
| a pair with a constant level that X385 pays | `few_events` with count 0 and the arm, one text for differences and ratios |

3. **Which input breaks the rule?** Law F16 (nothing can see it). Beyond it, the lowest coverage where silent on 1,000 silent draws or more is 0.925. On the other side, the counts mark sound fits: an ATT with fair overlap and 500 rows (94%), an ATE with a 5% outcome (95%), and most fits with fair overlap over three visits.
4. **What ends the row?** If the study of section 5 fails for one kind of fit (one visit, several visits, clustered), `poor_overlap` is not printed there. The note under the table then says in one sentence that the library does not check for small groups that are almost never treated. Nothing else depends on this count: every other safeguard of today is printed under its new name either way. If the replay finds a changed number, the change that caused it is removed.

## 3. Code

### 3.1 The type

New `_cautions.py`:

- `Caution` (frozen dataclass): `name` (`thin_data`, `fit_setting`, `not_solved`, `experimental`), `code`, `count: float | None`, `line: float | None`, `where: str` (arm, level, visit, fold), `share: float | None`. `sentence()` returns the text; `advice()` one thing to do.
- `CODES`: one mapping from code to name and text. The text gives the number, the usual direction and the step. For `poor_overlap`: "About 240 people (4%) were so unlikely to be treated that only one treated person is expected among them. If the effect differs there, this interval can miss. Compare with an estimate for the people who could get either treatment." It names a call only where the call runs: `interval_check_call(result, name)` of [X412](../../archive/closed/2027-01-01-X412.md) gives the command, and `interval_check_refusal(result, name)`, which fits nothing, returns `None` where it runs. The command is printed for `few_rows`, `few_events`, `poor_overlap`, `same_rows`, `limits_bind` and `not_solved`. `heavy_tail`, `few_clusters` and `fixed_weights` point to `CoverageStudy`, because the first version of the check refuses such fits (outcomes that are not yes/no, clusters, strata, weights). `experimental` names no command.
- `merge(cautions)`: one per code and place, keeping the record that is furthest past its line, by the ratio of count and line. For the second count of `poor_overlap` a larger number is worse, so the ratio is turned around. `Assumption` sentences live beside it: rate condition, cluster population, tied policies, one-sided rule, unseen extreme values.

### 3.2 The counts

New `inference/thin_data.py`, arrays in and a small record out, no result objects: `half_weight_followers` and `one_follower_shift` (2.1), `limit_bias`, `fold_rows`, `fold_split`, `rarer_events`, `tail_rows`. Cost: two sorts per arm and visit. It must add under 2% to a 10,000-row fit without learners, measured once.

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
| status texts | `_inference_status.py` | the 8 shown statuses keep driving the reference distribution inside the code. Every export shows them as `influence_curve`, and their text comes from the caution ([answer 7](build-answers-3.md)) |

### 3.4 What a user reads

The estimate table loses its last column. Under it: one line per caution, each once, with the estimates it concerns; then one short note with the assumptions. An estimate with a caution has a mark `†` beside its interval, so that a table with some marked rows can be read. `_summary/vocabulary.py:649` (`EXPERIMENTAL_REASONS`) and `NOTE_TEXTS` are replaced by the texts of `_cautions.py`. Printers: `_summary/_estimates.py` (`:393`, `:545`, `:618`, `:701`, `:801`), `_setup.py:1220`, `_targeting.py:181`, `_effect_curve.py`, `_continuous_survival.py`, `inference/_summaries.py`, `longitudinal/_summary.py`, `longitudinal/_structural_summary.py:518`, `estimators/_mediation_summary.py:77`.

**Three texts.**
- *DR-TMLE.* Where a treatment, missingness or censoring model is estimated, the result, the export, `available_methods()`, `_summary/vocabulary.py:1485`, the class docstring (`estimators/drtmle.py:77`) and the guide say that the interval needs both models close to right. Mechanisms known in full, and the other proved exceptions of the theory page, keep the stronger sentence.
- *Continuous outcome without declared bounds.* A sentence under every such table and in every export: unseen extreme values can make the interval miss. `OutcomeTailWarning` is removed with its class (`exceptions.py:294`), its call (`estimators/tmle.py:1010`) and its four suppressions in `sensitivity/`.
- *Adjusted p-values.* Benjamini-Hochberg columns carry `experimental`. Max-T under 4,000 rows gets a note with the measured error rate (0.08 at 2,000 rows).

### 3.5 What stays until X414

**The field `support` keeps its name, its values and all its readers.** It is only no longer shown: `repr=False`, out of every export, summary, plot, documented attribute and docstring. Rev 1 wanted to rename it. That would have changed results without an error, because `sensitivity/missingness.py:783` and `sensitivity/omitted_variable.py:1866` catch a missing attribute and then read a weaker licence. Readers that decide more than text exist in at least 15 places (tilt and omitted-confounder licences, medians, ratios, replays of longitudinal bounds, learned rules, percentile intervals, bands). None of them is touched here. X414 gets the list from the review ([reading](independent-plan-review-reading.md), findings 1, 6 and 7) and must replace each before it deletes the field.

`cautions` and `assumptions` are new fields with `compare=False`. That flag alone is not enough: the cache token (`inference/influence.py:3743`) and the exact replay (`longitudinal/estimator.py:16728`) walk over all fields, so both name the two as excluded, as does the comparison of medians. A test changes only an annotation and expects the same token and a match.

## 4. Tests

Every test of a caution names its code, place and count. A second assertion switches that one count off and expects its record to go. `poor_overlap` has two counts, so each has a fixture in which the other does not fire. "Some caution fires" proves nothing.

1. **Counts on hand-made arrays.** Both counts of 2.1 against a direct sum. The fixture has a limited prefix, tied weights with different chances, clusters, and a chance to stay strictly between 0 and 1. The test states both numbers. Mutations that must fail: h replaced by c·g, g after the limit in place of before, the chance to stay left out, a tied block taken whole or cut by row order, the range at 4 standard deviations, observation weights used twice. `limit_bias`: one upper limit alone, a lower and an upper one that would cancel, and a longitudinal coefficient shown with a reach over 0.65 and a ratio over 0.95. The review's example, one row of weight 60 and 950 of weight 2 with chance 0.5, gives 13.0 followers for the first count.
2. **Order.** The review's stratified trial, sorted either way and shuffled, gives 11.303906 and the same cautions, text and export. The same check runs over the capability sweep with the rows reversed.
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
- *Exactly*: which refusals, warnings and verdicts occur, with category, code and numbers. One occurrence may be missing at the head: `OutcomeTailWarning`.
- *Texts*: equal, except a closed list whose new wording is read on its own: `estimators/drtmle.py:567-581`, `estimators/tmle.py:5640-5642`, `inference/sparse.py:405-418` and `:534-549`, `methods.py:1561-1575` and `:1611-1617`, and the clause of `assess()`. The flag that `assessment.py:4426` reads from the sparse warning stays.
- *Schemas*: the keys that go and those that come, as two lists.
- *Controls*: `nextafter` on one variance, one refusal, one warning, one licence and one verdict changed. Each must be found, else the replay counts for nothing.

Target: zero differences.

## 5. Study

One registered study, `caution_counts`, reporting policy "reporting" (it licenses no label). It confirms `poor_overlap` as the library computes it, before the caution is printed. The other counts keep today's lines or rest on evidence named in 2.2, so they need none.

- **Laws, failing.** One visit: the seven of the closing read, the review's 6490, 6491 and 6495 (its 8641 is the same law as 6491), F2, F11, X1, and X357's two with the population truth, compared with level zero for everybody, cell means as learners. Several visits: V5, Z1, Z5, N2 and the review's 9217. Clustered, 30 equal clusters: `k3_l3_none_end`.
- **Laws, sound.** One visit: S1, S2, S4, S10, S13, M1, M2, and the normal laws with 200 and 1,000 rows. Several visits: Z6, N5, N6, Y4. Clustered: `k1_l2_none_end`, `k2_l2_none_end`. F16 is run and reported as the known limit, outside every gate. New seeds.
- **Estimates.** Every fit asks for both means and their difference. "Silent" means an interval is shown and `poor_overlap` did not fire. Tables show the two counts apart, the limit's bias, and all cautions together. Those tables decide nothing.
- **Draws.** Each law runs until every estimate has 2,000 silent draws, and at most 10,000. A reading uses the first 2,000 silent ones.
- **Protection.** The lower end of the one-sided exact 95% interval of coverage where silent is at least 0.87, which takes 1,766 of 2,000. A true 0.90 passes with probability 0.994, 0.88 with 0.36, 0.85 with 0.00001. With fewer than 2,000 silent draws the reading is called inconclusive, and the gate is silent misses at most 0.04 of all draws. That is enough here, because this caution is added and takes no safeguard away. A law with no shown interval, or a count that cannot be read, fails.
- **Quiet.** Each sound law fires in at most 10% of draws, for each kind of fit.
- **Controls.** For each kind of fit alone, the count switched off must fail protection (one visit: the first five laws of the closing read and 6491; several: V5 and N2; clustered: the mean of `never` in `k3_l3_none_end`), and the count always on must fail quiet. The field `cautions` of the estimate is read, not the helper's number. Each law named here fails in at least one of its estimates. A control that does not fail stops the study, and nothing is read from it.
- **Pass probability.** Coverage where silent is 0.925 or more in every rerun with over 1,000 silent draws, which passes with probability over 0.9999. The estimates with less evidence could be near 0.90, where one passes with 0.994. The sound laws fire in 0 to 1% of the screens, far under 10%. All together about 0.95.
- **Red-cell reading, declared.** No line moves and nothing is rerun on new seeds. A failure is section 2a, point 4: the sentence in place of the caution for that kind of fit.
- **Budget.** At the cap of 10,000 draws and at the speeds of the screens: one visit, 25 laws with F16 at 13 fits per core and second, 5.3 CPU-hours; several visits, 9 laws at 25, 1.0; clustered, 3 designs at 10, 0.9. Together about 7 CPU-hours, in the cloud. The run stops at 15. A law that has not reached its draws by then has no reading, and its kind of fit counts as failed. No comparator exists for these counts.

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
3. The study of section 5. It reads the field `cautions` that step 2 sets on each estimate, which the exports of step 4 only print. If it fails for a kind of fit, that kind gets the sentence of 2a, point 4.
4. The switch: printers, exports, plots, texts; the field `support` goes out of sight.
5. Docs, notebooks, development pages. Replay again, then the independent review.

One pull request, five commits. It merges after X412, whose command some cautions name. Until then the texts of step 4 are written against X412's plan, and the commit that merges checks that each named call runs.

**X395 is not lost.** Its plan rev 2 was cleared, and its audit moved 53 of 444,600 readings and no verdict. It went in as its own row, S1, with cleverly-tmle PR 1400 (`30b94302`): its [plan](https://github.com/esbraun/cleverly-beta-plans/blob/a54da9704047066a0aa41cfcfbafe6724fbf3b71/rows/X395/plan.md) is built as written, with `few_events` named beside its label. Neither row waits for the other. Whichever merges second takes the first as the base of its replay.

**X414** then deletes the registry, the floors, the classifier, the field `support` and the tests that read it. First it gives every decision of 3.5 its own small input, and it keeps the longitudinal cluster floors, which `few_clusters` reads, until [X418](../X418/scope.md) clears them.

## 9. Open questions

1. **The 160 rows for arms of a fit without cross-fitting.** It marks most small analyses. My runs with three covariates and no flexible learner show no shortfall from 10 rows up (`out-insample.txt`, 250 draws per setting), but an earlier selection saw a standard error 13% too small at 40 rows in three-arm fits, and the committed study marks every fit under 160, so its report has no coverage there. Recommendation: keep 160 here. A lower line is its own small row with a screen on the settings that failed.
2. **A difference carries the marks of its two means.** That is the rule as written. Its price is an ATE with a rare outcome and fair overlap: one mean is thin and the difference is marked with it, although it covers 0.95. Recommendation: keep the rule. The same number would otherwise carry a mark by one route (`contrast()` of the means) and none by the other (the native ATE).
