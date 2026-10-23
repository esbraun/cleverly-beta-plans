# Reader review: msm-projections.ipynb (persona: data scientist, new to causal inference and cleverly)

## 1. Flags

### Blocking

| # | cell | quoted text | where | path | why I stumble |
|---|---|---|---|---|---|
| B1 | data-reading (also interpret) | "The score is in simulated units, with no fixed range and no good or bad direction." | prose | main | I was asked whether the program *worked*. The page never says whether a higher score is better, so I can't tell my manager that more contacts help. "Rises by 0.27" has no value judgment attached, and the board summary (interpret) doesn't supply one either. |
| B2 | protocol (code comment) | "For your own study, write all ten fields with cleverly.StudyProtocol(...), in the order the output prints them" | code | main | This is code I must change for my data, but I'm never given the field names. I can guess six from `replace(...)`. The other four (target population, eligibility, horizon, interference unit) show only as printed labels, not as keyword names. |
| B3 | protocol / protocol-output | "intercurrent_event_handling", "intercurrent-event handling: [...]", "interference unit: Individual patient" | code + output | main | "Intercurrent event" is never defined in plain words. The reading explains the death rule but not the term. "Interference unit" is explained only later, in identify-reading, as "no interference". |
| B4 | estimate-arms-heading | "for a continuous score also need its known range, `Targeting(q_bounds=(low, high))`" | prose | main | My score may be like this one, which "has no documented range" (protocol). What do I pass as `low, high` when there is no known range? It's a hint for code I'd change, but I can't act on it. |
| B5 | sensitivity output / reading | "robustness value 0.394 (at the 95% limit 0.367)" | output | main | "At the 95% limit" (rva) is never explained. The reading uses 0.394 and later "pull the lower limit to zero". I can't tell which of 0.394 or 0.367 I should report, or how they differ. |
| B6 | sensitivity-heading | "the share of the variation in the correction-step weights that only it adds (`cf_d`, the weight side)" | prose | main | I can't picture this quantity well enough to judge whether a real missing factor would exceed 0.57. Yet the conclusion hands that judgment to "program staff", who will understand it even less. |
| B7 | sensitivity-reading | "Lined up as discharge risk and age are (`rho` -0.34 and -0.44), the range stays above zero." | prose | main | What a negative `rho` means is not said: helpful direction? partial alignment? Nor do I know whether I should report the worst case or this case. "The worst case has a size of 1" ("size" = absolute value?) adds to the confusion. |
| B8 | surface-heading | "The treatment strength swaps the schedules `high` and `low` for patients in the upper tail of the hidden variable" | prose | Go deeper | The page doesn't say why swapping labels counts as simulating a confounder. The purpose of the step is unclear. |
| B9 | surface output | "strength 0.300 (unpenalized multinomial class-prediction change fraction)", "(signed standardized marginal coefficient)" | output | Go deeper | Library vocabulary with no plain meaning in the main text. The reading says only that these are "other scales". |
| B10 | generated (code + output) | `test.rung`, "level L1" | code + output | Go deeper | "Rung" is library vocabulary. "Level L1" gets only a partial explanation ("shows the numbers without a pass or fail"), and the page never says what other levels exist. |

### Tells

| # | cell | quoted text | tells-table row | where |
|---|---|---|---|---|
| T1 | surface-reading | "The takeaway: a hidden variable that only pushes the scores..." | fixed boilerplate opener / lead-in label | prose |
| T2 | generated-reading, refute-reading, surface-reading | "average -0.0004 for pure noise, and 0.2631 and 0.2654 ... against the true 0.2657"; "-0.0003 ... 0.0063 against 0.0056 ... -0.0013"; "-0.0124 (-1.44 standard errors) ... (0.0372) ... -0.1696 (-19.74 standard errors) ... 0.0991" | output restated digit by digit | prose |
| T3 | share-weight-reading, assessment-reading, sensitivity Details, trend-heading | "it is not a test of two fitted slopes"; "contains its own true value and not the equal-weight one"; "not that overlap or the assumptions hold"; "applies to the differences from `low` and not to the slope"; "set in advance rather than estimated" | "X, not Y" as a habit (about 6). Keep the one in At a glance. | prose |
| T4 | failure-heading, msm-step-coding-heading, association-heading, saturated-heading | "The code compares the line with the three averages, first the true ones and then the estimates."; "The code fits a second line ... and prints both slopes beside their true values." | narration of the page | prose |
| T5 | sensitivity Details | "it is on this simulated law" | abstract vocabulary ("the law") | prose (Details) |
| T6 | estimate-arms-reading + interpret | "valid in large samples when both models are reasonably accurate" / "needs both models to be reasonably accurate"; "one simulated sample" (interpret) plus "on this draw"-style "here covered 94%" | repeated caveats (mild) | prose |
| T7 | protocol-heading | "The page edits six fields of the program's description." | narration | prose |

### Minor

- **protocol-heading / estimate-arms (prose + output):** "each result carries its ID" and "The last line repeats the description's ID." I'm never told why I'd care about the fingerprint.
- **protocol (output):** "Every cadence uses the same script and access rules, which supports consistency". "Consistency" appears before identify-reading defines it.
- **identify (output):** "almost surely", "E_W[E(...)]", "explicit-adjustment". The reading covers these well enough, but the output is dense.
- **trend-heading (prose):** "gives every patient two numbers for each schedule". It's unclear why the design is per patient when the line is over schedules.
- **trend (output):** The header block has "fluctuation: logistic (iterative)", "ATT/ATC", "Gram matrix", "phi nor h". The page tells me to skip these, which helps, but it is a wall of text.
- **trend-reading (prose):** "Nearest row: T18". The label is meaningless to me. "A separate simulation for this page, on 4,000 data sets, found ... 94%" gives no source I can follow.
- **failure-mode (code):** "`gradient` gives those weights to contrast" is unclear wording. `frame.iloc[:1]` is an odd idiom with no explanation.
- **assessment (output):** "checks that need attention:" prints in one block and "('support',)" in the next. At first glance it reads as empty or none.
- **assessment-reading (prose):** "(`reviews/notebook-review/probes/msm-projections-final/shortfall.py`)" is an internal repo path I can't open. The sensitivity Details has the same problem with `truth.py`.
- **sensitivity output (output):** "cf_y 1.000" for discharge_risk looks suspicious. The cap is explained only inside the collapsed Details.
- **sensitivity-reading (prose):** "support need reaches 0 on the weight side". The "so what" is missing.
- **interpret (prose):** "here covered 94% of the time". "Here" is ambiguous. It was a separate simulation, not this data.
- **failure Details (prose):** "joint influence curve" is fine inside Details. The main path never needs it.

## 2. Quiz

**Q1. What question does the analysis answer?** If every eligible patient got the same schedule, how fast would the average 30-day transition score rise per assigned contact, summarized as one straight line through the three schedules' averages? (At a glance; question cell.) Caveat: it does not answer "did the program work", because higher scores are never called better (data-reading).

**Q2. The answer, with its uncertainty, for a manager.** Averaged as a straight line across the 1, 2 and 6-contact schedules, the score rises by about 0.27 units per contact, with a 95% interval of 0.252 to 0.286. The line doesn't fit well: the three schedules average about 0, 0.64 and 1.46, so the second contact adds much more than later ones. The answer is causal only if no unrecorded factor drives both schedule and score. A missing factor as strong as discharge risk or age could erase the trend. (At a glance, trend-reading, failure-reading, interpret.)

**Q3. Why is the simple comparison wrong?** Staff chose schedules using discharge risk and age, which also affect the score. Medium patients have higher risk and are younger, and both push their raw average up. So the raw averages put medium (1.324) above high (0.808), the reverse of the true order (0.60 vs 1.44). (association-heading, association output, association-reading.)

**Q4. What must hold, and what can't the data check?**
- **Cannot be checked:** no unmeasured confounding (no unrecorded common cause of schedule and score), consistency (a schedule always means the same contacts), and no interference (one patient's schedule doesn't affect another's score). (identify-reading, interpret, plan.)
- **Partly checkable:** positivity/overlap. It was flagged here, but the slope was stable across caps. (identify-reading, assessment-reading.)
- **Also needed:**
  - Both models reasonably accurate, for the interval (estimate-arms-reading).
  - The line's numbers and weights set in advance, and the contact counts differ (trend-reading).
  - If deaths occur, the recorded characteristics must also explain who dies (protocol-reading).

**Q5. Lines to change for my own data.**
- **data:** `make_multi_arm` becomes `pd.read_csv`. Change the rename map, `ARMS` and `CONTACTS_30D`, and skip the `truth`/`population` lines marked "true values".
- **protocol:** write a full `StudyProtocol(...)`. Field names are not given (B2).
- **identify:** `PointTreatment` outcome, treatment and adjustment.
- **estimate-arms:** the learners, `CrossFitting(n_folds=5)` and `Targeting(q_bounds=...)` for flexible models (B4).
- **trend:** the `contacts_design` numbers.
- **failure-mode:** the misfit row index.
- **sensitivity:** the contrast names and the benchmark covariate list.
- **share-weight:** the weights, if not equal.

**Q6. What not to conclude.**
- Don't read 0.27 as the gain from one extra contact (At a glance, failure-reading).
- Don't extend it beyond six contacts (interpret).
- Don't call it causal proof: it rests on the untestable no-unmeasured-confounding assumption (interpret, sensitivity-reading).
- The PASS line doesn't mean overlap or the assumptions hold (assessment-reading).
- The refutation checks can't detect a missing confounder (refute-heading).
- The interval covers sampling variation only, and the page shows one simulated sample (interpret).
- The "experimental" label means no registered study validates this setup (trend-reading).

**Q7. "Each extra contact raises the score by 0.27."** No. Write instead: "Across the 1, 2 and 6-contact schedules, the best straight-line summary rises 0.27 units per contact. The step from one to two contacts adds about 0.64, and each later contact adds about 0.21. Report the three schedule averages (about 0, 0.64, 1.46) alongside the trend."
- **Backed by:**
  - The failure-mode output: estimated gain per contact 0.644 (low to medium) and 0.206 (medium to high). The miss at medium is -0.2084 with CI (-0.2566, -0.1602), which excludes zero.
  - failure-reading and At a glance.
  - estimate-arms output for the averages.
- **Caveat:** the page never tells me whether "raises" means better (B1).

## 3. Structure from the headings alone

**What the headings suggest:** a title stating the problem, then At a glance, The question, and Load the tools and the data. Next come the problem with naive comparison, setup, estimation per schedule, and fitting the trend. Then three checks: does a line fit, overlap/weights, missing confounder. Then the board summary. Go deeper is optional: validation evidence, refutation, coding choice, weighting choice, a saturated-line cross-check, a known-slope test, and a hidden-confounder simulation. Last is Where to go next. The order reads as a sensible arc: question, why naive fails, estimate, check, report, optional extras.

**Headings that did not predict their content:**
- **"Set up the analysis":** I expected loading or config. It holds the study-description object and the identify step, with assumptions listed. The second half, `PointTreatment`/identify, has no heading of its own.
- **"Check the line against the per-schedule results":** I expected another fit check of the 0.27 line. It actually fits a *different*, saturated line and shows that it matches the per-schedule results.
- **"Simulate a hidden confounder":** This is accurate in name. It does not predict that the mechanism is label swapping (B8).
- **"The weights are part of the question":** It's understandable only once you know "weights" means per-schedule weighting of the line, not the overlap weights from "Check overlap and the weights". The two uses of "weights" clash.

**At a glance:** Yes. It gave the answer before any code: 0.27 per contact (0.252 to 0.286), the line doesn't fit, report 0, 0.64 and 1.46, 0.27 is not the gain from one extra contact, and the confounding caveat. That is enough for a manager, except that it never says whether a higher score is good (B1).
