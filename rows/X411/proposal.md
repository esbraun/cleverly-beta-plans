# X411: one meaning for "experimental", and cautions in place of the support label

Draft 2, 2026-12-31. Draft 1 had an [independent review](review-1.md) (1 blocker, 7 majors, 6 minors). Section 10 says what changed. Nothing here is decided. The owner asked for options and a recommendation that make the library less confusing to use and easier to develop, with fewer studies, by moving part of the burden of checking coverage to the user.
Code and numbers are from cleverly-tmle main `810f4aeb`. Scripts are in [evidence/](evidence/).

## 1. In short

- **Today** every estimate reads `supported` or `experimental`. The word answers "did a registered study fit this exact configuration?", and not "can I rely on this interval?". Five different situations share it.
- **Recommendation: drop the label.** An estimate has one of three outcomes: an interval, an interval with a named **caution**, or no interval with the reason. "No study ran this combination" is never a reason.
- **`experimental` stays as one of seven cautions, with one meaning:** the theory of this interval has an open gap. Four kinds of result carry it.
- **Studies** are needed for a new formula, and not for a new combination of tested parts. A new combination gets a short screen.
- **The user checks their own case** with one command that simulates from their fit. The tool that ships today does not do this well enough (section 5.4), so building it comes before the cautions.
- Of 57 open rows, 21 close and 9 shrink or merge. The rest are unaffected.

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
- **Longitudinal estimates:** the count of clusters is not what fails. In the study's law with three visits, three levels and 40 rows a cluster, the mean under never treating covers 0.78 at 39 clusters, 0.89 at 60, 0.86 at 100 and 0.90 at 200 ([longitudinal.py](evidence/longitudinal.py), 300 draws each, error about 0.02). A floor of 40, the default of 554 entries, does not see that. Nor do counts of rows or events. Section 5.3 deals with it.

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

1. **Interval.** Theory covers it under its stated assumptions. Nothing is marked, whether or not a study ran this combination.
2. **Interval with a caution.** Something measured on this fit, or a setting of it, can make the interval miss. The note gives the number found, the usual direction, and one thing to do.
3. **No interval.** No theory gives one, or the standard error is known to leave out a part that the data cannot bound. The reason is printed. All 20 withholding statuses keep their behavior in this change.

For a new problem the default is outcome 2. Withholding needs one of the two reasons in outcome 3. This follows the owner's choice on X391.

### 5.2 The cautions

A closed list of seven. A new entry needs the owner. A caution never causes a refusal and never changes a number.

| caution | fires when |
| --- | --- |
| `thin_data` | few effective rows, few events or non-events, or few rows in a fold corrected on its own. Counted where the estimate is decided: an arm, a treatment level, the followers of a plan, a dose window, **and the rows on which two compared policies differ or that decide a coefficient** |
| `few_clusters` | few effective clusters, or few design degrees of freedom with replicate weights |
| `same_rows` | without cross-fitting: a flexible learner, too many columns for the rows or events, or a method whose theorem needs cross-fitting (mediation) |
| `limits_bind` | limits on propensities or other weights change more than 5% of the rows that the estimate reads |
| `not_solved` | a step stopped before it solved its equation, has no finite solution, or has a numerical error the interval leaves out |
| `fixed_weights` | weights declared as estimated are held fixed |
| `experimental` | the theory of this interval has an open gap |

`experimental` applies to:
- the value of a learned or optimal treatment rule, for one decision or several, and contrasts with it;
- adaptive TMLE with external data, whose interval is for a working model;
- the bootstrap interval of a cross-fitted fit, and of an in-sample fit in continuous time. The mark is on the bootstrap column and not on the usual interval;
- Benjamini-Hochberg adjusted p-values. The mark is on that column.

A contrast, ratio, band or bootstrap carries the cautions of the estimates it reads. `available_methods()` names the gap too, where the method decides it.

The unbounded-outcome text becomes one sentence among the assumptions in the full summary and the guide. `OutcomeTailWarning` goes: it fires on every yes/no fit too. `SparseInfluenceWarning` stays, because it reads the data.

**DR-TMLE is not on the list, and its text changes.** With both models close to right its interval has the same standing as that of TMLE. Its extra promise, a valid interval when one model is wrong, is not established with an estimated treatment model: coverage of 0.63 to 0.81 was measured ([theory page](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/dr-tmle/theorem.md)). A mark would make TMLE, which makes no such promise, look safer. So the summary, `available_methods()` and the guide state the condition instead. The review preferred a mark. The owner can choose it without any other change.

Example, in place of today's note [1]:

```text
Cautions:
[1] thin_data: 4 of the 60 treated patients had the event. The 95% interval can cover
    less than 95%. To check it on data like yours: result.check_interval()
```

### 5.3 The thresholds

Simpler than today where the evidence allows it, and unchanged elsewhere. The user sees one name and the count, not the threshold.

| count | today | proposed |
| --- | --- | --- |
| clusters, point estimates | 117 floors, 8 to 40 | 20 |
| clusters, longitudinal | 628 floors, 5 to 40 | 40, **and an open point:** the law of section 2.4 stays silent past 40. The plan of X413 finds a count that fires there, or marks every clustered fit with three or more visits and levels |
| design degrees of freedom, replicate weights | 15 | 15 |
| rows in a cross-fitted arm or level | 20; 24 for ATT, ATC | the same |
| rows in an in-sample arm | 160 | the same, until committed data show that a lower one holds |
| deciding rows of a coefficient or of a policy contrast | several rules; none for `AdaptiveIPTW` contrasts | 24 |
| rows in a dose window; followers in continuous time | 60; 49 | the same |
| events or non-events | 10, near a limit of the outcome model only | 10 in each place that `thin_data` counts |
| rows of an arm, or of the group that centers the estimate, in a fold corrected on its own | none | 10 |
| columns without cross-fitting | one per 50 rows or 12.5 events | the same, and four coefficients for the reduced regressions of DR-TMLE (X361) |

Two cases stay silent and go on the evidence page: clusters of a kind too rare to be drawn (0.87 to 0.89 at 26 unequal clusters), which no count can see, and shortfalls above 0.90.
[mapping.md](mapping.md) gives a home to every reason that the code can print today.

### 5.4 Who checks what

| the library | the user |
| --- | --- |
| the formula is right: exact-law and influence-curve checks for each term | the design: confounding, overlap, no interference |
| the interval covers in ordinary data for each formula, once, by a registered study | their learners (decision of 2026-11-30, unchanged) |
| cautions fire when the data are thin | whether the interval holds for their sample size, outcome and setup |
| the evidence page of each method says what was simulated and what failed | reading that page when the stakes are high |

**`result.check_interval()`** is new and comes first (X412). It draws rows or clusters from the user's data, treatments from the fitted treatment model and outcomes from the fitted outcome model with the fitted effect. It refits the same analysis each time and prints coverage with its simulation error. It can show a problem and never prints a pass.

Today's `refute(tests=("plasmode",))` cannot carry this. On 1,000 rows with 2 events among 77 treated ([call](evidence/refute_call.py), [settings](evidence/refute_default.py)):

| call | result |
| --- | --- |
| no settings | an error: a yes/no outcome needs another outcome process |
| the default yes/no process, risks near one half | passes, coverage 0.948 |
| a process set by hand to resemble the data | fails, coverage 0.882 |

It also refuses weighted fits, learned rules, mediation and dose curves, among others. Each caution prints the command only where it runs, and otherwise points to `CoverageStudy`, for which the user writes the simulation.

What the check cannot see, and says so: a missing confounder, a model that is wrong in the same way in the data and the simulation, and outcomes that the sample does not hold. An arm without any event is the hardest case: the fitted risk is near zero, so the check uses an upper limit for it.

### 5.5 When a study is needed

| change | evidence |
| --- | --- |
| a new estimator, a new term in an influence curve, variance or critical value, a changed default, a new threshold for a caution | a registered study, plus the independent check of each term |
| a new reported quantity, or a new pairing of tested parts that changes which rows decide the estimate: a ratio, a contrast of policies, a median over splits | the exact-law check and a **screen**: a few hundred draws on one ordinary and one thin law, under an hour, committed and not registered. It must show coverage of at least 0.90 or a caution |
| another number of arms, folds, repeats, visits or clusters; two options that do not touch each other | a test that it runs and agrees with its parts |

The screen is there because the exact-law check cannot see small-sample faults. X352, X384, X395 and X396 would all have passed without it.

**When undercoverage is a defect.** An interval that covers under 0.90, in data an ordinary user could have, with no caution. The first repair to try is an existing caution. A new interval formula needs a gain for ordinary data. Coverage between 0.90 and 0.95 goes on the evidence page. 0.90 is the bound that the few-cluster studies already certify.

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
| X386, X401, F47, X314 | close: no interval known to cover under 0.90 in ordinary data. The measured limits go on the evidence page |
| X387, X399 | close: they give back intervals that would show with `thin_data` |
| X357, X391, X406, X384, X395, X396 | merge into X413, with their failing laws as its test cases |
| X352 | shrinks to the caution, unless its variance is built when the owner decides |
| X385 | shrinks: withhold for a cost or other continuous outcome, where the interval covered 0 of 5,975 draws, and show it with `thin_data` for a yes/no outcome, where most cover |
| X403 | shrinks: one split of a repeated fit shows no interval |
| X334, X338, X361, X392, X393, X404, X408, X410 | go on: they repair or withhold a wrong number. A label in their plan becomes a caution |
| every other open row | no effect |

## 8. New rows, top priority

| row | work | gate |
| --- | --- | --- |
| **X411** rules | write sections 5.1 to 5.5 into the rules, the decisions and the library's development docs; close and shrink the rows of section 7 | the owner's choice; docs review |
| **X412** check | `result.check_interval()` of section 5.4 | a statistical plan with an independent challenge. It reports low coverage on the known failing laws of section 7 and near-nominal coverage on ordinary ones |
| **X413** cautions | add the cautions, print them, remove the label from results, summaries, plots, exports, README, guides and notebooks | a statistical plan with an independent challenge. Every estimate, standard error, interval and p-value is bit-identical before and after, by the A/B replay. Refusals, warnings and assessment verdicts are compared too, because some read a status: the marginal sensitivity bounds are refused at 8 clusters and given at 9. Thresholds are checked on committed rows, and each failing law of section 7 fires. [mapping.md](mapping.md) has no trigger without a home |
| **X414** removal | delete the support registry, the floors, their tests and dispositions; move the limits worth keeping to the evidence pages; stop CI from rechecking studies that only licensed labels | after X413. The replay again; no evidence page loses a failed cell |

X411 first, because it stops label work at once. X412 and X413 can be planned side by side. X413 merges after X412, and X414 after X413.

## 9. Decisions this changes

| date | decision | change |
| --- | --- | --- |
| 2026-10-15 | every estimate carries a support label | replaced by section 5.1 |
| 2026-12-15 | cluster support is strict, by the counts and imbalance a study drew | replaced by `few_clusters` |
| 2026-12-31 | X391: keep the interval and only change the label | kept, as `thin_data` |

Changed in part: `experimental` stays a word on an estimate, for theory gaps only. Unchanged: users own their nuisance learners (2026-11-30), no check prints a pass for a nuisance (2026-12-02), and no threshold moves to make a study pass.

## 10. What the first review changed

| finding | answer |
| --- | --- |
| the printed check fails or passes falsely | confirmed by its scripts. A new check comes first (5.4, X412) |
| one threshold for longitudinal fits is false | confirmed. A longer run found that 40 is not enough either (2.4, 5.3) |
| cautions miss the rows that decide a contrast | `thin_data` counts them (5.2) |
| the experimental list was wrong and off the estimate | now a caution on the estimate, with four entries. DR-TMLE gets text instead of a mark, for the reason in 5.2 |
| stricter numbers would have been dropped | kept (5.3) |
| reasons without a home | [mapping.md](mapping.md) |
| the gate missed refusals; the study rule let known faults through | gate of X413; screen in 5.5 |
| six minors | corrected. X410 stays open, X314 closes instead of merging |
