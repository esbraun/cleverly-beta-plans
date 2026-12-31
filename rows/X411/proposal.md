# X411: one meaning for "experimental", and cautions in place of the support label

Draft 4, 2026-12-31. Reviewed three times: [draft 1](review-1.md), [draft 2](independent-review.md) by another reviewer, and a [closing read](independent-review-2.md) of draft 3. All support the direction and asked for changes. Draft 4 has not been read again. Section 10 says what changed. Nothing here is decided. The owner asked for options and a recommendation that make the library less confusing to use and easier to develop, with fewer studies, by moving part of the burden of checking coverage to the user.
Code and numbers are from cleverly-tmle main `810f4aeb`. Scripts are in [evidence/](evidence/).

## 1. In short

- **Today** every estimate reads `supported` or `experimental`. The word answers "did a registered study fit this exact configuration?", and not "can I rely on this interval?". Five different situations share it.
- **Recommendation: drop the label.** An estimate has one of three outcomes: an interval, an interval with a named **caution**, or no interval with the reason. "No study ran this combination" is never a reason.
- **Four cautions:** thin data, a setting of the fit, a step not solved, and `experimental`. That word keeps one meaning: the theory of this interval has an open gap. Four kinds of result carry it.
- **Studies** are needed for a new formula, and not for a new combination of tested parts. A new combination gets a short screen.
- **The user checks their own case** with one command that simulates from their fit. The tool that ships today does not do this well enough (section 5.4), so building it comes before the cautions. It covers simple designs first.
- Of 57 open rows, 18 close and 6 merge or shrink. Rows that repair a wrong number stay.

## 2. What "experimental" means today

`Support.label` is set by `_configuration_support` and the steps after it (`src/cleverly/_support.py:4828`).

| what triggers it | example | what a user should conclude |
| --- | --- | --- |
| 1. No study matched the configuration | three treatment levels; 200 clusters; `repeats=5` with ten folds; a risk ratio on a fit whose risks read `supported` | nothing about the data. The theory is the same |
| 2. The data are thin for this estimate | few effective rows in an arm, few clusters, few events | the interval may be too narrow |
| 3. An assumption that no data can check | a continuous outcome without declared bounds | it holds for every mean of an unbounded outcome |
| 4. A setting that leaves something out | a flexible learner without cross-fitting; a limit on propensities that binds; estimated weights held fixed | change the setting, or read with care |
| 5. The theory has a gap, or the method was measured to miss | the value of a learned treatment rule | a property of the method |

A separate mechanism withholds intervals. Of 28 inference statuses 20 withhold and 8 show an interval and add the label (`_inference_status.py`).

### 2.1 What an ordinary user sees

[ordinary.py](evidence/ordinary.py) runs `TMLE` in 16 plain setups with correct parametric models.

| result | setups |
| --- | --- |
| every estimate `supported` | yes/no outcome with two arms, whatever the folds; continuous outcome with declared bounds, cross-fitted |
| every estimate `experimental` | three arms; four arms; 30, 60 and 200 clusters; `repeats=5`; continuous without bounds; continuous with bounds and `cross_fit=False` |
| both in one fit | 200 rows without cross-fitting: ATT and ATC `supported`, ATE and arm means `experimental` |

- The README's own first example, on data the package simulates with correct models, prints `experimental`.
- 24 of the 28 example notebooks print the word in their output.
- With 200 clusters the reason reads "Nearest row: T10.unweighted (clustered-tmle), differing on family". A user cannot act on that.

Intervals in five of those `experimental` setups, 2,000 draws each ([coverage.py](evidence/coverage.py)), 95% nominal:

| setup | covers | Monte Carlo error | reads today |
| --- | ---: | ---: | --- |
| three arms | 0.954 | 0.005 | `experimental` |
| 60 clusters | 0.955 | 0.005 | `experimental` |
| 200 clusters | 0.950 | 0.005 | `experimental` |
| `repeats=3`, ten folds | 0.956 | 0.005 | `experimental` |
| continuous outcome without bounds, no cross-fitting | 0.950 | 0.005 | `experimental` |

One law each, with correct models. They show that the label marks sound intervals, not that every such fit is sound.

### 2.2 The label does not protect where it says `supported`

Recent S1 rows all found undercoverage under `supported`: 0.51 (X361), 0.60 (X391), 0.80 (X384), 0.86 (X396), 0.87 (X357), 0.89 (X395). In each the cause is few rows or events where they decide the estimate, thin folds, or a flexible in-sample regression. A count on the fit can see most of these. A list of studied configurations cannot see any.

### 2.3 What it costs

| item | size |
| --- | --- |
| support code (`_support*.py`, `_support_families/`) | 19,500 lines, 424 rows with 1,296 stated limits, 11 key axes |
| studies cited by rows; studies listed as licensing nothing | 147; 104 |
| minimum cluster counts, one per estimate kind and design | 745 entries. 554 of the 628 longitudinal ones are the default, 40 |
| unit test files that name the label or the registry | 269 of 1,410 |
| rows closed in December whose title is about a label, support or an interval | 48 of 156 |
| open rows that only change which label prints | 13 (section 7) |

X364 shows the mechanism: "80 labels in 18 rows, no wrong number known".

### 2.4 Do the 745 cluster floors earn their place?

[floors.py](evidence/floors.py) reads the committed cells of the three few-cluster studies (positive role, at least 98% of draws shown). Share of cells whose interval covers under 0.90:

| effective clusters | point estimates, all | point, without learned rules | longitudinal means and contrasts | working-model coefficients |
| --- | ---: | ---: | ---: | ---: |
| 5 to 9 | 2.2% | 0.8% | 9.0% | 0.5% |
| 10 to 19 | 1.9% | 0.4% | 3.0% | 0.3% |
| 20 to 29 | 1.1% | 0.04% | 2.4% | 0.04% |
| 30 and more | 0.8% | 0 | 2.0% | 2.7% |

Clusters are the nominal count of the cell. The 98% rule leaves out 12,934 of 166,553 cells.

- **Point estimates:** the t interval does the work. From 20 clusters on, 1 of 7,404 cells without a learned rule is under 0.90. One threshold replaces 117 floors.
- **Longitudinal estimates:** the count of clusters is not what fails. In the study's law with three visits, three levels and 40 rows a cluster, the mean under never treating covers 0.78 at 39 clusters, 0.89 at 60, 0.86 at 100 and 0.90 at 200 ([longitudinal.py](evidence/longitudinal.py), 300 draws each, error about 0.02). A floor of 40, the default of 554 entries, does not see that.

**One count does.** Count the followers *expected* among the people who hold half of the weight, from the treatment probabilities. It sees a group that should have had followers and has none, which counts of actual followers cannot. For the means of fixed plans without censoring in the same study, at least 98% of draws shown ([counts_committed.py](evidence/counts_committed.py)):

| expected deciding followers | cells | lowest coverage | median | cells under 0.90 |
| --- | ---: | ---: | ---: | ---: |
| up to 1 | 46 | 0.576 | 0.765 | 100% |
| 1 to 3 | 106 | 0.775 | 0.884 | 75% |
| 3 to 10 | 183 | 0.716 | 0.910 | 26% |
| 10 to 20 | 128 | 0.888 | 0.926 | 5% |
| over 20 | 480 | 0.916 | 0.943 | 0 |

The 480 cells have 4 to 39 clusters, and 376 have fewer than 20. In the failing law above the count is under 3 in 95% of samples at every size ([counts_panel.py](evidence/counts_panel.py)). So one count can replace the longitudinal floors for means. The closing read tried it on censored plans: at 20 it catches all 155 means and 40 contrasts under 0.90. It also marks 22 of 337 sound means and 183 of 510 sound contrasts, so contrasts need a number of their own. It was found on these cells, with true probabilities, so X413 must confirm it on other laws. Today's floors stay until then.

## 3. What other packages do

| package | practice |
| --- | --- |
| [lifecycle (R)](https://lifecycle.r-lib.org/articles/stages), [scikit-learn](https://scikit-learn.org/1.8/api/sklearn.experimental.html) | "experimental" belongs to a function or feature and says that it may change. It says nothing about one result |
| [grf (R)](https://rdrr.io/cran/grf/src/R/average_treatment_effect.R) | warns from the data: estimated propensities at or under 0.05 or at or over 0.95, with the values and what to use instead. No statement on which setups were simulated |
| [Stan](https://mc-stan.org/learn-stan/diagnostics-warnings) | named warnings with a threshold, what each means and what to do. The user decides |
| [lme4 (R)](https://search.r-project.org/CRAN/refmans/lme4/html/pvalues.html) | lists the ways to get a p-value and leaves the choice to the user |

None of the pages read marks a single estimate by whether a simulation covered its configuration. A cleverly user who knows these packages will read "experimental" as "this may change" or "do not use this".

## 4. Options

| | A. Keep the label, narrow it | **B. Named cautions** | C. Warnings only | D. A coverage check with every fit |
| --- | --- | --- | --- | --- |
| what prints | `experimental` for triggers 2, 4 and 5 | nothing, a named caution, or no interval | Python warnings, no record on the estimate | a simulated coverage figure |
| user | better, still one word for three things | says what is wrong and what to do | familiar, but lost in tables, exports and plots | concrete, but slow, and easily read as proof |
| protection | thin data flagged | the same, and it reaches fits that read `supported` today | weaker | cannot see a wrong model or an unseen outcome |
| development | registry can go | registry can go | least code | hundreds of refits per fit, and a study of the check itself |
| studies | fewer | fewest that still test each formula | fewest | more |

**B is recommended.** A keeps the word that confuses. C loses the flag as soon as a result is exported. D as a default conflicts with the decision of 2026-12-02 that a check never prints a pass. As a command that the user runs it is part of B.

## 5. The recommended rule

### 5.1 Three outcomes for an estimate

1. **Interval.** Theory covers it under its stated assumptions. Nothing is marked, whether or not a study ran this combination. The assumptions stand in one short note under the table.
2. **Interval with a caution.** Something measured on this fit, or a setting of it, can make the interval miss. The note gives the number found, the usual direction, and one thing to do.
3. **No interval.** No theory gives one, or the standard error is known to leave out a part that the data cannot bound. The reason is printed. All 20 withholding statuses keep their behavior in this change.

For a new problem the default is outcome 2. Withholding needs one of the two reasons in outcome 3. This follows the owner's choice on X391.

### 5.2 The cautions

A closed list of four. A new one needs the owner. A caution never causes a refusal and never changes a number. The user reads a sentence. Exports also hold the reason code and the count.

| caution | reason codes, and when each fires |
| --- | --- |
| `thin_data` | `few_rows`, `few_events`: few effective rows, few events or non-events, or few rows in a fold corrected on its own, counted where the estimate is decided: an arm, a level, the followers of a plan, a dose window, and the rows on which two compared policies differ or that decide a coefficient |
| | `poor_overlap`: few followers expected among the people who hold half of the weight (section 2.4), or a group with about one expected follower that is large enough to move the estimate by more than its standard error (section 5.3) |
| | `few_clusters`: few effective clusters, or few design degrees of freedom |
| | `heavy_tail`: a few rows hold most of the variance |
| `fit_setting` | `same_rows`: without cross-fitting, a flexible learner, too many columns, or a method whose theorem needs cross-fitting (mediation) |
| | `limits_bind`: the bias that limits on propensities or weights can leave is large beside the standard error |
| | `fixed_weights`: weights declared as estimated are held fixed |
| `not_solved` | a step stopped before it solved its equation, has no finite solution, or has a numerical error that the interval leaves out |
| `experimental` | the theory of this interval has an open gap |

`experimental` applies to:
- the value of a learned or optimal treatment rule, for one decision or several, and contrasts with it;
- adaptive TMLE with external data, whose interval is for a working model;
- the bootstrap interval of a cross-fitted fit, and of an in-sample fit in continuous time. The mark is on the bootstrap column and not on the usual interval;
- Benjamini-Hochberg adjusted p-values. The mark is on that column.

A contrast, ratio, band or bootstrap carries the cautions of the estimates it reads, each printed once. `available_methods()` names the gap too, where the method decides it.

**Costs and other outcomes without declared bounds.** `heavy_tail` reads the data. It fired in 99% of samples of a very skewed cost whose interval covers 0.82, and in none of a normal outcome ([counts_point.py](evidence/counts_point.py)). It cannot see a rare large bill that the sample lacks: in the samples where it stays silent, coverage is lower still. So the note under the table and every export also say, for each continuous outcome without declared bounds, that unseen extreme values can make the interval miss. That is a sentence and not a caution, because it holds for every such fit. It replaces `OutcomeTailWarning`, which fires on yes/no fits too.

**DR-TMLE gets no mark, because its extra promise goes.** TMLE and DR-TMLE have the same standing when both models are close to right. DR-TMLE also offers a valid interval when one model is wrong. That is not established when a treatment, missingness or censoring model is estimated: coverage of 0.63 to 0.81 was measured ([theory page](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/dr-tmle/theorem.md)). So the library stops making the promise there. The result, its export, `available_methods()` and the guide state the plain condition, that both models must be close to right. The exceptions that are proved, such as fully known mechanisms, keep theirs. Of the two reviews one asked for a mark, and the other for a mark or this.

Example, in place of today's note [1]:

```text
Cautions:
[1] Thin data: 4 of the 60 treated patients had the event. The 95% interval can cover
    less than 95%. To check it on data like yours: result.check_interval()
```

### 5.3 The thresholds

Simpler than today where the evidence allows it, and unchanged elsewhere. The user sees the count and, in the detailed view, the threshold.

| count | today | proposed |
| --- | --- | --- |
| clusters, point estimates | 117 floors, 8 to 40 | 20 |
| clusters, longitudinal | 628 floors, 5 to 40 | none of their own, if the next line is confirmed. Until then 40 |
| followers expected among the people who hold half of the weight | none | 20, for one visit and for several |
| people least likely to be treated, up to one expected treated person in all: their share times the outcome range, over the standard error | none | 1 |
| design degrees of freedom, replicate weights | 15 | 15 |
| rows in a cross-fitted arm or level | 20; 24 for ATT, ATC | the same |
| rows in an in-sample arm | 160 | the same, until committed data show that a lower one holds |
| deciding rows of a coefficient or of a policy contrast | several rules; none for `AdaptiveIPTW` contrasts | 24 |
| rows in a dose window; followers in continuous time | 60; 49 | the same |
| events or non-events | 10, near a limit of the outcome model only | 10 in each place that `thin_data` counts |
| rows of an arm, or of the group that centers the estimate, in a fold corrected on its own | none | 10 |
| effective rows that hold the variance (`heavy_tail`) | 64, as a Python warning of longitudinal fits only | 10, continuous outcomes of every estimator |
| largest bias a limit can leave, over the standard error | a limit narrower than studied | a quarter, which costs at most 1 point of coverage |
| columns without cross-fitting | one per 50 rows or 12.5 events | the same, also in longitudinal fits, and four coefficients for the reduced regressions of DR-TMLE (X361) |

The new counts on fits of one visit, 400 draws each:

| law | covers | fires |
| --- | ---: | ---: |
| 4% of people rarely treated, limit of 0.05 set by the user, 6,000 rows | 0.36 | 100% |
| 8% of people rarely treated, declared probabilities, 1,200 rows | 0.64 | 100% |
| the same law reads `supported` today in 36% of samples, and covers 0.10 in those (second review) | | |
| good or fair overlap, 200 and 1,000 rows | 0.95 to 0.97 | 0 to 2% |
| poor overlap, 1,000 rows | 0.98 | 100% |

The last line is the price: poor overlap is marked also where the models happen to be right. These runs used 10 for the expected followers. X413 sets the final numbers.

**Smaller groups.** The closing read found groups that pass the count of 20, because the rest of the sample hides them. The line on one expected treated person was added for them ([small_groups.py](evidence/small_groups.py), 300 draws each):

| law | covers | fires without that line | with it | covers where silent |
| --- | ---: | ---: | ---: | ---: |
| 2.1% of 4,000 people treated with chance 0.015 | 0.72 | 0 | 95% | 16 of 16 |
| 0.4% of 6,000 people, chance 0.003, limit 0.05 | 0.75 | 10% | 96% | 12 of 12 |
| 1% of 4,000 people, chance 0.02 | 0.83 | 0 | 91% | 28 of 28 |
| 5% of 2,000 people, chance 0.03 | 0.83 | 16% | 54% | 0.99 of 138 |
| yes/no outcome, good or fair overlap, 200 and 1,000 rows | 0.95 to 0.97 | 0 to 4% | 0 to 4% | 0.95 to 0.97 |
| normal outcome, 200 rows | 0.95 | 4% | 24% | 0.95 |

It is a candidate and not a rule yet. It was built on these laws, no reviewer has read it, and it fires too often for a continuous outcome in small samples.
Two cases stay silent and go on the evidence page: clusters of a kind too rare to be drawn (0.87 to 0.89 at 26 unequal clusters), which no count can see, and shortfalls above 0.90.
[mapping.md](mapping.md) gives a home to every reason that the code can print today.

### 5.4 Who checks what

| the library | the user |
| --- | --- |
| the formula is right: exact-law and influence-curve checks for each term | the design: confounding, overlap, no interference |
| the interval covers in ordinary data for each formula, once, by a registered study | their learners (decision of 2026-11-30, unchanged) |
| cautions fire when the data are thin | whether the interval holds for their sample size, outcome and setup |
| the evidence page of each method says what was simulated and what failed | reading that page when the stakes are high |

**`result.check_interval()`** is new and comes first (X412). It draws rows or clusters from the user's data, treatments from the fitted treatment model and outcomes from the fitted outcome model with the fitted effect. It refits the same analysis each time and prints coverage with its simulation error, the failed and withheld refits, and what it assumed. It never prints a pass and never removes a caution.

Today's `refute(tests=("plasmode",))` cannot carry this. On 1,000 rows with 2 events among 77 treated ([call](evidence/refute_call.py), [settings](evidence/refute_default.py)):

| call | result |
| --- | --- |
| no settings | an error: a yes/no outcome needs another outcome process |
| the default yes/no process, risks near one half | passes, coverage 0.948 |
| a process set by hand to resemble the data | fails, coverage 0.882 |

It also refuses weighted fits, learned rules, mediation and dose curves, among others. Each caution prints the command only where it runs, and otherwise points to `CoverageStudy`, for which the user writes the simulation.

**It can reassure falsely, so it reports more than one world.** The second review tried it on a sample whose rarely treated group had no treated member. Simulated from the fitted model it shows 0.95. With a higher risk in that empty group, which the data allow as well, it shows 0.64. So the check runs once on the fitted model and once for each direction in which the data still allow another outcome in the thin group, and prints all. Truth is computed anew in each world, and the counts of requested, failed, withheld and shown refits are printed. Where no such limit exists, as for a cost, it says so.

| caution | what the check can show |
| --- | --- |
| `few_rows`, `few_events`, `poor_overlap` | the effect of the counts, in both worlds |
| `heavy_tail` | the skew of the sample, and never an unseen value |
| `same_rows`, `not_solved` | overfitting and failed steps under the fitted model |
| `limits_bind` | only if it simulates from the propensities before the limit, so it does |
| `few_clusters`, `fixed_weights` | nothing in the first version: it needs a model of the dependence within clusters, or of the weights. It says so and does not run |
| `experimental` | nothing about the missing theorem |

The first version covers one-visit fits with independent rows. Others come when a user needs them. No check sees a missing confounder.

### 5.5 When a study is needed

| change | evidence |
| --- | --- |
| a new estimator, a new term in an influence curve, variance or critical value, a changed default | a registered study, plus the independent check of each term |
| a new threshold for a caution | a declared reanalysis of committed study rows where they suffice, else a study |
| a new reported quantity, or a new pairing of tested parts that changes which rows decide the estimate: a ratio, a contrast of policies, a median over splits | the exact-law check and a **screen**: 1,000 draws on one ordinary and one thin law named in advance, committed and not registered. On the ordinary law it must cover 0.925 or more, with a standard error within 7% of the true spread. On the thin law it must cover 0.90 or more in the samples without a caution. Too few samples without a caution, or a result near the line, is inconclusive and gets more draws. A clear miss gets a repair or a study |
| another number of arms, folds, repeats, visits or clusters, where neither the deciding rows nor the dependence change; two options that do not touch each other | a test that it runs and agrees with its parts |

The screen is there because the exact-law check cannot see small-sample faults. X352, X384, X395 and X396 would all have passed without it. With 1,000 draws a method that covers 0.90 passes the ordinary law in 0.4% of tries, one that covers 0.92 in 30%, and one that covers 0.95 always. The spread check is there for the middle case.

**When undercoverage is urgent.** An interval that covers under 0.90, in data an ordinary user could have, with no caution. The first repair to try is an existing caution. A part of the variance known to be missing is always a defect, whatever the coverage, and gets a row of ordinary priority. Other shortfalls between 0.90 and 0.95 go on the evidence page.

## 6. What is lost, and what covers it

| risk | answer |
| --- | --- |
| A combination nobody tried has a coding fault, and no label hints at it | exact-law checks stay required per term, plus a test per combination. The label did not find such faults: it marks sound combinations the same way |
| A configuration with a known miss goes silent | the mapping is part of the gate of X413, and each known failing law must fire a caution or stand on the evidence page |
| A user takes silence as proof | the summary's note on assumptions and the evidence page say what was tested. No text says "validated" for an estimate |
| Known shortfalls vanish from the output: five rows have one (measured coverage 0.91 to 0.96) | they go on the evidence page. All are above 0.90. The five-visit pricing policy also points to `variance="policy_weighted"` there |
| Fewer thresholds see less | section 5.3 keeps today's number wherever the evidence does not support a simpler one |

## 7. What it does to open rows

| rows | effect |
| --- | --- |
| X364, X383, X348 part 2, X211, X212, X222, X223, X232, X234, X235, X243, X258, X259 | close: they only change which label or limit prints. The wrong figures some of them name are corrected on the evidence pages in X414 |
| X316; the rerun left in X54 (60 CPU-hours) | close: they measure cells to restore a label or a floor |
| X386, F47, X314 | close: no interval known to cover under 0.90 in ordinary data. The measured limits go on the evidence page, and X401 checks the earlier visits of X386 |
| X357, X391, X406, X395 | merge into X413, with their failing laws as its test cases |
| X399 | merges into X352 |
| X403 | shrinks: one split of a repeated fit shows no interval |
| X334, X338, X352, X361, X385, X387, X392, X393, X401, X404, X408, X410 | go on: they repair or withhold a wrong number, or an interval shown under one name and withheld under another (X401). A label in their plan becomes a caution |
| X384, X396 | go on at ordinary priority: the caution covers the user first, and the missing variance is then repaired |
| every other open row | no effect |

## 8. New rows, top priority

| row | work | gate |
| --- | --- | --- |
| **X411** rules | write sections 5.1 to 5.5 into the rules, the decisions and the library's development docs; close and shrink the rows of section 7 | the owner's choice; docs review |
| **X412** check | `result.check_interval()` of section 5.4 | a statistical plan with an independent challenge. One-visit fits with independent rows. It reports low coverage in at least one of its worlds on the known failing laws, the empty group of 5.4 among them, and near-nominal coverage on ordinary ones |
| **X413** cautions | add the cautions, print them, remove the label from results, summaries, plots, exports, README, guides and notebooks | a statistical plan with an independent challenge. Every estimate, standard error, interval and p-value is bit-identical before and after, by the A/B replay. Refusals, warnings and assessment verdicts are compared too, because some read a status: the marginal sensitivity bounds are refused at 8 clusters and given at 9. Thresholds are checked on committed rows, and each failing law of section 7 and of both reviews fires. The two counts of `poor_overlap` are confirmed on laws that did not suggest them, the four small-group laws of 5.3 among them: coverage where silent, and how often they fire on sound fits. Until both hold, today's floors and today's text on a narrowed limit stay. [mapping.md](mapping.md) has no trigger without a home |
| **X414** removal | delete the support registry, the floors, their tests and dispositions; move the limits worth keeping to the evidence pages; stop CI from rechecking studies that only licensed labels | after X413. The replay again; no evidence page loses a failed cell |

X411 first, because it stops label work at once. X412 and X413 can be planned side by side. X413 merges after X412, and X414 after X413.

## 9. Decisions this changes

| date | decision | change |
| --- | --- | --- |
| 2026-10-15 | every estimate carries a support label | replaced by section 5.1 |
| 2026-12-15 | cluster support is strict, by the counts and imbalance a study drew | replaced by `few_clusters` |
| 2026-12-31 | X391: keep the interval and only change the label | kept, as `thin_data` |

Changed in part: `experimental` stays a word on an estimate, for theory gaps only. Unchanged: users own their nuisance learners (2026-11-30), no check prints a pass for a nuisance (2026-12-02), and no threshold moves to make a study pass.

## 10. What the reviews changed

First review, of draft 1:

| finding | answer |
| --- | --- |
| the printed check fails or passes falsely | confirmed by its scripts. A new check comes first (5.4, X412) |
| one threshold for longitudinal fits is false | confirmed. Draft 3 has a count that works on the study's cells (2.4) |
| cautions miss the rows that decide a contrast | `thin_data` counts them (5.2) |
| the experimental list was wrong and off the estimate | now a caution on the estimate, with four entries |
| stricter numbers would have been dropped; reasons without a home | kept (5.3); [mapping.md](mapping.md) |
| the gate missed refusals; the study rule let known faults through | gate of X413; screen in 5.5 |

Second review, of draft 2. Its two blockers and the X401 case were run again and hold:

| finding | answer |
| --- | --- |
| B1. A small, rarely treated group passes the 5% rule and the counts per arm | `poor_overlap` counts expected followers, and `limits_bind` reads the possible bias and not the share of rows. Both failing laws now fire in every sample (5.3) |
| B2. Very skewed costs lose their only warning | `heavy_tail`, and a sentence on every continuous outcome without bounds (5.2). The warning that the review expected to catch it is raised by longitudinal fits only |
| M1. DR-TMLE: the text named the treatment model only | the promise is dropped wherever a treatment, missingness or censoring model is estimated (5.2) |
| M2. The fallback for three visits and levels marks the wrong thing | dropped. The width rule fires on that law up to 100 clusters, and the new count at every size. A shortfall at 200 clusters is small: 0.90 to 0.94 in three runs |
| M3. The own-data check can simulate the problem away | two worlds, a table of what it cannot show, and a smaller first version (5.4) |
| M4. A screen of 300 draws clears a method that covers 0.89 a third of the time | 1,000 draws, a higher bar and a check of the standard error (5.5) |
| M5. Six closures would have left wrong numbers | X352, X384, X385, X387, X396 and X401 stay open (7) |
| m1. Seven cautions are too many to read | four, with reason codes behind them |

Closing read, of draft 3. It closed B2, M1, M5 and m1, and left M2, M3 and M4 partly open and B1 open:

| finding | answer |
| --- | --- |
| B1. Smaller groups than the two tried still pass | the count of one expected treated person (5.3), as a candidate. X413 cannot merge before it holds |
| M2. The count marks many sound contrasts | a number of its own for contrasts, set in X413 (2.4) |
| M3. The second world was not defined | both directions, truth anew, all counts printed (5.4) |
| M4. Few silent samples can clear the screen by chance | inconclusive, and more draws (5.5) |
