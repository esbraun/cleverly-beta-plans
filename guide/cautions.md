# Cautions, and when a study is needed

The owner's rule of 2026-12-31. It replaces the `supported` / `experimental` label. The options, evidence and reviews behind it are in the archived row X411 ([proposal](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X411/proposal.md)).
The library prints the old label until X413 merges. [Until then](#5-until-the-library-has-it) says what to do.

## 1. Three outcomes for an estimate

1. **Interval.** Theory covers it under its stated assumptions. Nothing is marked, whether or not a study ran this combination. The assumptions stand in one short note under the table.
2. **Interval with a caution.** Something measured on this fit, or a setting of it, can make the interval miss. The note gives the number found, the usual direction, and one thing to do.
3. **No interval.** No theory gives one, or the standard error is known to leave out a part that the data cannot bound. The reason is printed. All 20 withholding statuses keep their behavior in this change.

For a new problem the default is outcome 2. Withholding needs one of the two reasons in outcome 3. This follows the owner's choice on X391.

## 2. The cautions

A closed list of four. A new one needs the owner. A caution never causes a refusal and never changes a number. The user reads a sentence. Exports also hold the reason code and the count.

| caution | reason codes, and when each fires |
| --- | --- |
| `thin_data` | `few_rows`, `few_events`: few effective rows, few events or non-events, or few rows in a fold corrected on its own, counted where the estimate is decided: an arm, a level, the followers of a plan, a dose window, and the rows on which two compared policies differ or that decide a coefficient |
| | `poor_overlap`: few followers expected among the people who hold half of the weight or a group with about one expected follower that is large enough to move the estimate by more than its standard error |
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

**Costs and other outcomes without declared bounds.** `heavy_tail` reads the data. It fired in 99% of samples of a very skewed cost whose interval covers 0.82, and in none of a normal outcome ([counts_point.py](../rows/X413/evidence/counts_point.py)). It cannot see a rare large bill that the sample lacks: in the samples where it stays silent, coverage is lower still. So the note under the table and every export also say, for each continuous outcome without declared bounds, that unseen extreme values can make the interval miss. That is a sentence and not a caution, because it holds for every such fit. It replaces `OutcomeTailWarning`, which fires on yes/no fits too.

**DR-TMLE gets no mark, because its extra promise goes.** TMLE and DR-TMLE have the same standing when both models are close to right. DR-TMLE also offers a valid interval when one model is wrong. That is not established when a treatment, missingness or censoring model is estimated: coverage of 0.63 to 0.81 was measured ([theory page](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/dr-tmle/theorem.md)). So the library stops making the promise there. The result, its export, `available_methods()` and the guide state the plain condition, that both models must be close to right. The exceptions that are proved, such as fully known mechanisms, keep theirs.

The numbers at which each reason fires are set in [X413](../rows/X413/scope.md). [Its mapping](../rows/X413/mapping.md) gives a home to every reason that the code prints today.

## 3. Who checks what

| the library | the user |
| --- | --- |
| the formula is right: exact-law and influence-curve checks for each term | the design: confounding, overlap, no interference |
| the interval covers in ordinary data for each formula, once, by a registered study | their learners (decision of 2026-11-30, unchanged) |
| cautions fire when the data are thin | whether the interval holds for their sample size, outcome and setup |
| the evidence page of each method says what was simulated and what failed | reading that page when the stakes are high |

`result.check_interval()` ([X412](../archive/closed/2027-01-01-X412.md)) simulates from the user's own fit. It never prints a pass and never removes a caution.

## 4. When a study is needed

| change | evidence |
| --- | --- |
| a new estimator, a new term in an influence curve, variance or critical value, a changed default | a registered study, plus the independent check of each term |
| a new threshold for a caution | a declared reanalysis of committed study rows where they suffice, else a study |
| a new reported quantity, or a new pairing of tested parts that changes which rows decide the estimate: a ratio, a contrast of policies, a median over splits | the exact-law check and a **screen**: 1,000 draws on one ordinary and one thin law named in advance, committed and not registered. On the ordinary law it must cover 0.925 or more, with a standard error within 7% of the true spread. On the thin law it must cover 0.90 or more in the samples without a caution. Too few samples without a caution, or a result near the line, is inconclusive and gets more draws. A clear miss gets a repair or a study |
| another number of arms, folds, repeats, visits or clusters, where neither the deciding rows nor the dependence change; two options that do not touch each other | a test that it runs and agrees with its parts |

The screen is there because the exact-law check cannot see small-sample faults. X352, X384, X395 and X396 would all have passed without it. With 1,000 draws a method that covers 0.90 passes the ordinary law in 0.4% of tries, one that covers 0.92 in 30%, and one that covers 0.95 always. The spread check is there for the middle case.

**When undercoverage is urgent.** An interval that covers under 0.90, in data an ordinary user could have, with no caution. The first repair to try is an existing caution. A part of the variance known to be missing is always a defect, whatever the coverage, and gets a row of ordinary priority. Other shortfalls between 0.90 and 0.95 go on the evidence page.

## 5. Until the library has it

- Start no work that only changes which label prints, and no study or rerun that only restores a label or lowers a floor.
- Today's labels, floors and warnings stay as they are until X413 replaces them. None is loosened before.
- A row that repairs or withholds a wrong number goes on. Where its reviewed plan sets a label, build it as planned. A new plan names the caution and its reason code beside the label, so that X413 can carry it over.
- cleverly-tmle's development pages describe the label and the support rows until X413 and X414 change them. Where they ask for a study of a new combination, section 4 wins.
