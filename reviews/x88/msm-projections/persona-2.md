# Reader review: msm-projections.ipynb (persona: data scientist, no causal-inference training, has to brief a manager tomorrow)

## 1. Flags

### Blocking

| # | cell | quoted text | where | why I stumble |
|---|---|---|---|---|
| B1 | glance, plan, association-reading | "how much does the average 30-day transition score rise per assigned contact?" / "In these data a higher risk raises the score" | prose | The page never says whether a higher transition score is good or bad. Higher discharge risk *raising* the score makes me unsure which way is good. I can't tell my manager whether "rises by 0.27" is good news. |
| B2 | trend-reading | "no simulation study covers this setup … In 4,000 simulated data sets for this page, the interval contained the true slope 94% of the time (0.9405)." | prose | These two sentences seem to contradict each other: was this setup checked by simulation or not? Later, in sensitivity-reading, "`False` means no simulation study checks the slope's limits" adds to the confusion. I don't know how much to trust the interval, or what "experimental" should mean to my manager. |
| B3 | trend-reading / trend output | "Nearest row: T18 (point-msm), differing on treatment." / "No registered study covers this configuration" | output + prose | "T18", "registered study" and "configuration" are library vocabulary. The reading says T18 uses a two-level treatment, but never says what a "registered study" is or whether I should worry. |
| B4 | sensitivity-heading | "the share of the variation in the correction-step weights that only it adds (`cf_d`, the weight side)" | prose | "Correction-step weights" was only loosely introduced. I can't picture what a weight-side strength of 0.57 means for a real patient factor, and the main conclusion ("could erase the trend") rests on this number. |
| B5 | sensitivity-reading | "At the alignment the recorded characteristics actually show (`rho`), the range stays above zero" | prose (output `rho=-0.34`, `rho=-1.00`) | "Alignment" and `rho` are not defined in the main text; the definition is only in a collapsed Details block. I don't know why a negative rho is less harmful, or which range (worst case or own alignment) I should report. |
| B6 | sensitivity-reading | "Among the differences from `low`, `medium` is weaker (0.204)." | prose | "Weaker" could mean a smaller effect or a less robust result. The page also never says why I should care about the ATE robustness values for a question about the trend. |
| B7 | sensitivity-reading | "the slope refitted without discharge risk is 0.148" | prose | I don't know what to do with this number. Is it a worst case, an estimate, or a warning? |
| B8 | surface-heading / surface-reading | "The treatment strength swaps the schedules `high` and `low` for patients in the upper tail" … "that movement comes from mislabeling who got which schedule" … "the number to report stays the bound of 'What if a confounder is missing?'" | prose | The purpose of this step is unclear. It is headed "hidden confounder" but simulates mislabeled treatment, and its reading ends by telling me not to report it. I don't know what decision this section informs. |
| B9 | sensitivity code | `for name in ("ate[medium vs low]", "ate[high vs low]")` | code | These hard-coded estimand names would break on my own data, and nothing marks them as lines to change. |
| B10 | saturated code; surface code; failure-mode code; msm-step-coding code | `float(arm == "medium")`, `arm_pair=("high", "low")`, `[1]` row for medium, `/ 14` formula, `np.ones(3)` | code | These lines are tied to these three labels, and only some carry a "for your own data" hint. `ARMS = ("low", "medium", "high")` has no hint at all, although msm-step-coding-reading says the order matters. |
| B11 | estimate-arms-heading | "With flexible models, use out-of-fold predictions, `CrossFitting(n_folds=5)`, which for a continuous score also need its known range, `Targeting(q_bounds=(low, high))`. This simulated score has no fixed range." | prose | It doesn't say what to do when my real score has no known range either. It also doesn't say why the range is needed. |
| B12 | failure-mode code | `misfit_weights = (design @ np.linalg.pinv(design))[1] - np.eye(len(ARMS))[1]` and the `contrast(..., gradient=...)` call | code | The reading tells me to run this check on my own data, but the code is opaque linear algebra with a lambda and a gradient. I couldn't adapt it confidently. |
| B13 | assessment-reading | "a simulation for this page (`reviews/notebook-review/probes/msm-projections-final/shortfall.py`)" | prose | This is an internal repository path that I can't open from the docs. "Smooth over thin edges" is a metaphor without a plain meaning. |
| B14 | generated output / reading | "level L1" … "The band is set for at least 400 refits" | output + prose | "Level" is library vocabulary (the code uses `test.rung`). "The band is set for at least 400 refits" doesn't tell me what a band is set by, or whether I should run 400. |

### Tells

| # | cell | quoted text | where | tells-table row |
|---|---|---|---|---|
| T1 | surface-reading | "The takeaway: a hidden variable…" | prose | boilerplate opener / bold-style lead-in |
| T2 | trend-reading | "94% of the time (0.9405)" | prose | output restated digit by digit |
| T3 | assessment-reading, share-weight-reading, sensitivity Details, trend-heading, estimate-arms-heading | "only that the correction step solved its equation, not that overlap…"; "it is not a test of two fitted slopes"; "contains its own true value and not the equal-weight one"; "applies to the differences from `low` and not to the slope"; "set in advance rather than estimated"; "The slope is not the gain from one more contact" | prose | "X, not Y" used as a habit (about six instances) |
| T4 | glance, failure-reading, interpret | "do not read 0.27 as the gain from one extra contact" / "It describes no single extra contact … says nothing about ten" / "The slope is not the gain from one more contact, and it says nothing beyond six contacts" | prose | repeated defensive caveat (three times) |
| T5 | interpret; trend-reading; estimate-arms-reading | "The page shows one simulated sample." / "valid in large samples when both models are reasonably accurate" (twice) | prose | repeated caveats |
| T6 | association-heading, failure-heading, msm-step-coding-heading, share-weight-heading, saturated-heading, data-heading | "The code compares…", "The code fits…", "The code renames…" | prose | narration of the page (one fixed mold per section) |
| T7 | trend-reading | "The answer is the bottom table." | prose | narration of the page |
| T8 | protocol-heading | "The page edits six fields of the program's description." | prose | narration of the page |
| T9 | generated code; sensitivity Details | `law = GaussianAdjustmentOutcome(...)`; "it is on this simulated law (probe `truth.py`)" | code + prose (Details) | abstract vocabulary ("law") |
| T10 | estimate-arms-reading, sensitivity-reading, generated-reading | backticked `psi`, `rho`, `low`, `medium`, `high`, `L1`, `False`, `PASS`, `descriptive` throughout | prose | backticks on every output token (moderate) |
| T11 | refute-reading | "All three behave as expected." followed by a restatement of each number | prose | output restated |

### Minor

| # | cell | quoted text | where | note |
|---|---|---|---|---|
| M1 | setup-heading | "## The data" followed by "Every fit names its scikit-learn models and seeds" | prose | The heading doesn't match the first cell, which is setup and seeds. |
| M2 | protocol-heading / protocol | "intercurrent-event handling", "hypothetical strategy", "interference unit", "schema 1; ec77f97f713c2306" | prose + output | Heavy for me. I can't tell whether I may skip the protocol under a deadline. |
| M3 | identify output | "E_W[E(transition_score \| cadence=a, W)]", "Y^a", "almost surely" | output | The reading paraphrases this, which is fine, but the notation is unexplained. |
| M4 | trend-heading | "`cleverly` calls `contacts_design` once per schedule with the patients' data, so a line could use their characteristics" | prose | A hard sentence that I don't need for this page. |
| M5 | trend-reading | "The simultaneous bands cover both coefficients at once, so quote the ordinary interval for the slope alone." | prose | "Multiplier bootstrap" and "critical value" in the output are unexplained. Acceptable once I'm told to skip them. |
| M6 | failure-mode output / Details | "-0.2084" vs "-0.2092" | output | Two different "miss at medium" numbers appear in the main output. The reason is only in Details. |
| M7 | failure-mode code | `contrast_slope = (...) / 14  # true values` | code | Computed and never printed or used in the main path. Dead line. |
| M8 | refute output | "scatter ratio rho = 1.1242" | output | The name `rho` is reused with a different meaning from the sensitivity `rho`. The reading also ignores the 1.1242. |
| M9 | share-weight output | "standard error of the fitted slope: 0.0086" printed beside "shift … 0.0065" | output | The reading doesn't say why the two are side by side, or whether 0.0065 against 0.0086 is small. |
| M10 | Details (sensitivity) | "second moment of the Riesz representer", "E[1/g]", "influence curve", "identity link" | prose (Details) | These are opaque even in Details. Acceptable because the block is collapsed. |
| M11 | saturated output | "influence curves agree within 1e-12" | output | The column name uses a term that the reading translates only loosely ("per-patient contributions to the standard error"). |
| M12 | — | no estimated per-segment gains | output gap | The page prints the true gains per contact (0.60, 0.21) but never the estimated ones, which are the numbers I'd hand the board instead of 0.27. |
| M13 | assessment heading vs share-weight heading | "Check overlap and the weights" vs "The weights are part of the question" | headings | "Weights" means two different things on one page: inverse-probability weights, then schedule weights in the line. |
| M14 | sensitivity-reading | "Even one that explained all the remaining score variation would then need only 0.18" | prose | "Then" is confusing. Does it mean in the worst case? |

## 2. Quiz

**Q1. What question does the analysis answer?**
If every eligible patient got the same navigation schedule (1, 2 or 6 contacts), what would the average 30-day transition score be under each one? And what is the best straight-line rise in that average per assigned contact, with each schedule counting equally? (glance, plan)

**Q2. The answer, with its uncertainty, for a manager.**
Across the three schedules, the best straight-line summary rises about 0.27 score units per assigned contact, with a 95% interval of 0.25 to 0.29. The rise isn't even: the averages are about 0, 0.64 and 1.46, so going from one to two contacts adds much more than later contacts do. The interval reflects sampling noise only. The result is causal only if no unrecorded factor drives both the schedule and the score. (glance, trend-reading, estimate-arms output, failure-reading, interpret)

The page never says whether a higher score is better (B1), so I can't say "good news".

**Q3. Why is the simple comparison wrong?**
Staff chose schedules based on discharge risk and age, which also affect the score. The `medium` patients had higher risk and were younger, and both of those push the score up. So the raw averages rank `medium` (1.324) above `high` (0.808), while the true order is the reverse (0.60 against 1.44). (association-heading, association output, association-reading)

**Q4. What must be true, and what can't the data check?**
- **Not checkable from the data:**
  - no unmeasured confounding (no unrecorded factor drives both schedule and score);
  - consistency (a schedule means the same contacts for everyone);
  - no interference (one patient's schedule doesn't change another's score).
- **Partly checkable:** positivity, or overlap. Every kind of patient needs a real chance of each schedule. Here it was flagged for `high`, though the slope barely moved under other caps.
- **Also needed:**
  - both models reasonably accurate for the interval to hold;
  - the line's numbers and weights fixed in advance;
  - the contact counts differ between schedules.

Whether a straight line fits is checkable, and here it fails. (plan, identify-reading, estimate-arms-reading, trend-reading, assessment-reading, failure-reading, interpret)

**Q5. Which lines to change for my own data?**
- data cell: replace `make_multi_arm` with `pd.read_csv`, fix the rename map, `ARMS` and `CONTACTS_30D`, and drop the lines marked "true values";
- protocol cell: write a `StudyProtocol` with all ten fields;
- identify cell: the outcome, treatment and adjustment names;
- estimate-arms cell: the learners, plus cross-fitting for flexible models;
- trend cell: `contacts_design`;
- sensitivity cell: the benchmark covariate list;
- generated cell: `arm_effects`.

(data, protocol, identify, estimate-arms, trend, sensitivity, generated; each has a "For your own data" comment)

Several hard-coded label lines carry no hint: the estimand names in sensitivity, the medium/high indicators in saturated, `arm_pair` in surface, and row `[1]` in failure-mode (B9, B10).

**Q6. What should I not conclude?**
- that 0.27 is the gain from one extra contact;
- anything beyond six contacts;
- causality, if a missing factor as strong as discharge risk or age could exist (such a factor could erase the trend in the worst case);
- that `PASS` means overlap or the assumptions hold;
- that the refutation checks rule out a missing confounder;
- that "descriptive" verdicts are passes;
- that the simultaneous bands are the interval to quote for the slope alone;
- that the stress surface gives a number to report.

(glance, failure-reading, assessment-reading, refute-heading, refute-reading, sensitivity-reading, surface-reading, trend-reading, interpret)

**Q7. "Each extra contact raises the score by 0.27."**
No. The 0.27 is the slope of the best straight line through the three schedule averages. The line demonstrably misses: the estimated miss at `medium` is -0.2084, with a 95% CI of -0.2566 to -0.1602, which excludes zero. I'd write instead:

> "Averaged over the three schedules tested (1, 2 and 6 contacts), the best straight-line summary rises about 0.27 score units per assigned contact (95% CI 0.25 to 0.29). The gain is not constant: the averages are about 0, 0.64 and 1.46, so the second contact adds far more than each later one. This does not extend beyond six contacts."

This is backed by:
- the failure-mode output (miss at medium and its CI);
- the estimate-arms output (the three averages);
- the trend output (slope and CI);
- the data output (true gains of 0.60 and then 0.21 per contact).

The page doesn't print the estimated per-segment gains (M12).

## 3. Structure from the headings

The headings, in order: title → At a glance → The question → The data → Why a simple comparison misleads → Set up the analysis → Estimate each schedule's average score → Fit the trend line → Does a straight line fit the three schedules? → Check overlap and the weights → What if a confounder is missing? → What the analysis tells the board. Then Go deeper: How we know the method works / Try to break the result / Code the schedules to match the board's question / The weights are part of the question / Check the line against the per-schedule results / Test the method on a score with a known slope / Simulate a hidden confounder. Then Where to go next.

From the headings alone I'd read it as: the question, the data, why naive is wrong, setup, estimates, trend, fit check, diagnostics, sensitivity, conclusion, then optional extras. That arc is clear.

**Headings that didn't predict their content:**
- **"The data"** opens with package setup and seeds, not data.
- **"Set up the analysis"** hides two separate steps: the protocol, and naming the assumptions. The second step has no heading of its own.
- **"Check overlap and the weights"** vs **"The weights are part of the question"** use "weights" for two different things.
- **"Simulate a hidden confounder"** actually swaps treatment labels, and tells me not to report the result.
- **"Check the line against the per-schedule results"** is really "a line that cannot miss reproduces the per-schedule results". The heading suggests a fit check, but its reading says it cannot show misfit.

**At a glance:** yes, it gave the answer before any code. It has the 0.27 slope with its interval, the caveat that the line doesn't fit, the three averages, and the main assumption with the sensitivity result. The one gap is that it never says whether a higher score is better (B1).
