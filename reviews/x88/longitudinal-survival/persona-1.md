# Persona review, round 1: longitudinal-survival.ipynb

Reviewed cleverly-tmle branch claude/project-thread-rhauxq @ 13a75ce. Fresh Opus 5.5 medium reviewer; its report follows verbatim.

# Reader review: longitudinal-survival.ipynb

Persona: a data scientist with five years of Python, pandas, scikit-learn and regression experience, who has never studied causal inference or used cleverly. I read only packet.md and page.md.

## Part 1. Flags

### Blocking (11)

**B1. The word "plan" means two things** (cells plan, contrasts-heading, association, interpret; prose and code)
- In "each plan's share of patients readmitted … had every patient stayed in the plan", the first "plan" is the always/never schedule and the second is the health plan.
- The same clash appears in "Compare the follow-up plans", "under never", "followed a plan" and "leaving the plan".
- I had to reread several sentences to work out which plan was meant. Call the always/never options "schedules" or "strategies" and keep "plan" for the health plan.

**B2. plan (prose):** "One regression on both offers cannot handle that, so the method below adjusts for needs at the second offer only."
- The page doesn't say why a single regression fails. The reason would be that adjusting for needs blocks part of the first offer's effect, and leaving needs out leaves the second offer confounded.
- Without that, the step has no stated purpose.

**B3. title / At a glance (prose):** "Navigation does lower deaths before readmission (-13.8 per 100), and survivors can still be readmitted."
- The second clause hints at a mechanism but never states the conclusion.
- The plain version would be: patients kept alive stay at risk of readmission, so the readmission difference mixes a death effect with any readmission effect. The same gap appears in interpret ("preventing deaths keeps more patients at risk").

**B4. identify output:** "identified by explicit-adjustment: sequential g-formula …", "potential history", "required nuisances"
- The reading maps "required nuisances" to the models, but the page never says what the g-formula is or what "nuisance" means.
- "potential history" is never given a plain meaning.

**B5. estimate-heading and estimate code:** "`outcome_learner` and `pseudo_learner` are the outcome models for the last and first periods."
- The page doesn't say why the first period uses `LinearRegression` while the others use logistic regression.
- It also doesn't say what "pseudo" means (I'd guess the first-period model is fitted to predicted values from the later one).
- I would change this line for my own data and have no hint how.

**B6. estimate output footer** (output, grouped)
- No reading covers, or tells me to skip: `g_bounds: fixed [0.01, 1] … inspect truncation diagnostics`, `survival model: iterated_mean`, `targeting: iterative`, `isotonic projection: none`, `outcome family: binomial`, the `data … | folds …` hash line, and "max weight 14.5, effective n 786; max truncated share".
- The reading covers only the table rows, the follower counts and the p-values. Weights and the floor are explained only three sections later, in Check the fit.

**B7. assessment output:** `score_equations passed`, `support completed`, `nuisance_models completed`
- The reading says "Nothing needs attention" but doesn't say what each check is or what passing means.

**B8. refute-generated-reading:** "Twenty refits give intervals far wider than that, so no verdict prints."
- The output does print a verdict: `verdict descriptive`.
- Earlier, refute-checks-reading gave a different reason for `descriptive` (no simulation study backs the check). The DETAILS block then says plasmode passes at 400 refits "while the other two have no simulation study".
- So I can't tell which of the two reasons controls the verdict.

**B9. data code, contrasts, association, failure-mode (code):** "Real data have no `truth`, so drop every line that uses it."
- `truth` and `population` run through `report(label, estimate, target)`, the `target`, `truths` and `functional` variables, and several print statements.
- Dropping those lines breaks the code. The page needs a truth-free path, or comments marking which lines go.

**B10. estimate-heading (prose):** "here it leans on the second, which match the simulation by construction."
- With my own data I can't know which set of models is right.
- The page gives no advice on what to do then: use flexible learners, turn cross-fitting back on, or how to check.

**B11. identify and refute-fit (code and prose):** `RegimeMean`, `RegimeContrast`, and "regimen" in the output
- These are library vocabulary with no plain meaning. I inferred that "regime" means the always/never schedule.

### Tells (6 grouped flags)

**T1. Output restated digit by digit**
- data-reading: "451 … 457 … 253 … 2,839" and "(0.2467 under always, 0.2443 under never)".
- estimate-reading: "0.2508 … 0.2285 … 938 … 671".
- assessment-reading: "28.7 … 529 … 78.8%".
- refute-checks-reading: "-0.0006 … 0.0223 to 0.0224 … 1.16 … 0.0183 against 0.0181".
- DETAILS (100 refits): "between -0.0011 and 0.0003, with p between 0.5401 and 0.8782 … 0.9226 and 1.0698 … 0.2913 and 0.9943".
- DETAILS (400 refits): three intervals to four decimal places.

**T2. Repeated defensive caveats**
- The full assumption list appears in At a glance, identify-reading and interpret, and partly in protocol.
- "No simulation study" appears in refute-checks-reading, the failure DETAILS, method-evidence, and the 400-refit DETAILS.
- "None can detect a missing confounder" (refutation-heading) and "That is a comparison, not a bound" (sensitivity-heading) make the same point.

**T3. Stacked qualifiers (prose)**
- interpret: "assume that the recorded characteristics and needs capture every common cause of the offers, leaving the plan, and the events, that an offer means the same for everyone, and that patients do not affect each other."
- identify-reading packs four assumptions into one long sentence.

**T4. Narration of the page**
- contrasts-reading: "The last three lines give the answer."
- estimate DETAILS: "which this page reads".
- refutation-heading: "The first cell refits the difference as a named estimate".

**T5. Abstract vocabulary**
- failure DETAILS: "this construction".
- refute-checks-reading: "this kind of fit".
- refute-limits: "a fit like this one".

**T6. Runs of one-idea sentences or cells**
- setup-reading is a one-sentence cell.
- identify-reading opens with a stand-alone sentence that repeats the cell above it: "Only the day-31 offer's history includes `identified_needs`."

The "X, not Y" contrasts ("a competing event, not missing data"; "a comparison, not a bound") are each the point being made, so I didn't flag them. I found no em dashes in the prose.

### Minor (27)

| # | cell | where | quoted text | problem |
| --- | --- | --- | --- | --- |
| M1 | title | prose | "moves the readmission difference by more than its size" | It's unclear whether "its" refers to age or to the difference. |
| M2 | title | prose | estimate +2.2 against true +0.2 | The gap of 2 per 100 is never commented on. |
| M3 | plan | prose | "reported with deaths" | Vague. |
| M4 | plan | prose | the diagram says "each box", but nothing is drawn as a box | The "not drawn: an unrecorded cause …" line has no stated purpose. |
| M5 | setup-heading | prose | "## The data" | The section opens with imports and a version print, not data. |
| M6 | data | code | `key.replace("relapse", "readmission")` | "relapse" is never explained. |
| M7 | data-reading | prose | "about 0.21 of patients" | Units shift between rounded shares, 4-digit shares, and "per 100" elsewhere. |
| M8 | association-reading | prose | "less ready at discharge" | `baseline_readiness` is never defined. |
| M9 | association-reading | prose | "It also drops patients who left the plan, which depended on navigation and needs." | It doesn't say how that biases the comparison, or why the naive death comparison lands close to the truth. |
| M10 | protocol output | output | "(hypothetical strategy)", "schema 1; 9b9cb1dda3683cf0" | Both are unexplained until much later, or never. |
| M11 | protocol-reading | prose | "the answer describes everyone had they stayed enrolled" | Garbled grammar. |
| M12 | estimate | code | `CrossFitting(enabled=False)` | "out of fold" is explained only in a code comment, and cross-fitting is never defined. |
| M13 | estimate output (warning) | output | "Edgeworth coverage loss", "BCa", "Refit with n_bootstrap=199" | The page doesn't say whether I should follow the warning's advice. |
| M14 | failure-heading | prose | "one minus a Kaplan-Meier curve" | Term used without definition. |
| M15 | failure-mode | code | "K_k = C_k (1 - D_k)", "(the page's tests recompute them)" | Unexplained notation, plus a contributor-facing aside. |
| M16 | failure-reading | prose | "turns the increase (0.0223) into a decrease" | Calls 0.0223 an increase after the page concluded "no clear change". |
| M17 | failure DETAILS | DETAILS | "not doubly robust", "consistent", "misspecified" | Undefined terms. |
| M18 | assessment-heading | prose | weights explained here | The link to the "correction step" in TMLE is not made. The "0.01 floor" first appears in prose here. |
| M19 | refute-checks output | output | `statistic_name`, `t -0.1327`, `scatter ratio rho`, `paired shift in standard errors` | The statistic column is never read. |
| M20 | refute DETAILS | DETAILS | `reviews/notebook-review/probes/…/probe.log`; "p between …" | An internal path a reader can't open, and the p-value's test is unnamed. |
| M21 | sensitivity-reading | prose | "Each refit also drops the characteristic from the model of staying enrolled." | So what? Also, "could flip its sign" holds only for a factor pushing the other way, which the reader has to work out. |
| M22 | contrasts, refute-generated, association | code | `report` (a function) is later overwritten by `report = …refute(...)`; `rows` and `target` are reused | `truths["event-free"]` silently takes `target` from the last loop pass. |
| M23 | refute-generated | code | `adjustment_scale`, `history_effect=0.3`, "log-odds" | There's no guidance for choosing these values beyond "plausible". |
| M24 | refute-limits | prose | "negative-control outcome", "future-treatment check" | Undefined terms. |
| M25 | where-next | prose | "MSM projections" | MSM is undefined. |
| M26 | method-evidence | prose | "no study fits those models from data, as this page does" | It doesn't say what that means for how much I should trust the result. |
| M27 | estimate-heading | prose | "works backward from day 60" | No reason is given for working backward. |

## Part 2. Quiz

**Q1. What decision or question does this analysis answer?**
- Should the health plan offer a navigator at discharge and again on day 31 ("always"), rather than never?
- Specifically, does that change the share of patients readmitted within 60 days, counting patients who die first as not readmitted, had everyone stayed enrolled? Deaths are reported alongside.
- Cells: title (At a glance), plan, interpret.

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
- Readmissions by day 60 change by +2.2 per 100 patients (95% CI −1.3 to +5.8), so there is no clear change.
- Deaths before readmission fall by 13.8 per 100 (−16.8 to −10.7), and the share alive and not readmitted rises by 11.5 per 100 (+7.5 to +15.6).
- Leaving out age moves the readmission number by more than its size, so an unmeasured factor as strong as age could flip its sign. The death result holds up.
- Cells: title, contrasts-reading, interpret, sensitivity-reading.

**Q3. Why is the simple comparison wrong here?**
- Offers went to higher-risk patients: those offered at discharge were older and less ready, and the day-31 offer went to patients with more needs.
- The naive day-60 readmission difference is 0.0610 against a true 0.0024, and at day 30 it has the wrong sign.
- It also drops patients who left the plan, and leaving depended on navigation and needs.
- Needs are both a result of the first offer and a confounder of the second.
- Cells: association-reading, plan.

**Q4. What must be true for the answer to be trusted, and which conditions can the data not check?**
- The recorded characteristics and needs capture every common cause of the offers, leaving the plan, and the events.
- An offer means the same contacts for everyone.
- Patients don't affect each other's events.
- Every kind of patient had a real chance of following each schedule and staying enrolled (overlap).
- The offer and enrollment models must also be reasonably accurate.
- Only overlap can be partly checked. The weights and effective sample size are checked under Check the fit, and even those come from the fitted models. The other conditions can't be checked.
- Cells: identify-reading, interpret, title, assessment-reading, estimate-heading.

**Q5. Which lines would you change to run this on your own data?**
- data: the `make_longitudinal_competing` and `rename` lines become `pd.read_csv` in the layout the comment describes, and the truth lines go.
- protocol: the `replace(...)` fields, or a fresh `cleverly.StudyProtocol(...)` with the ten fields; the comment names the key ones.
- identify: `navigation_nodes` (treatment, baseline, time_varying), `plans`, `horizons`, and the outcome and censoring columns.
- estimate: the learners in `ModelSpec`. Drop `cross_fitting=` for flexible learners.
- sensitivity: the tuple of dropped confounders.
- refute-generated: the `MultinomialHazardOutcome` intercepts and effects.
- Caveat (see B9): the page doesn't make removing the truth-dependent lines workable.
- Cells: data, protocol, identify, estimate, sensitivity, refute-generated.

**Q6. What should you not conclude from this page?**
- That navigation leaves each patient's readmission risk unchanged. Preventing deaths keeps more patients at risk.
- That this is the readmission risk in a world without death.
- That it gives the effect of other offer schedules.
- That one simulated sample shows how the method performs in general.
- That the refutation checks rule out a missing confounder (none can detect one).
- That the leave-one-out refits give a bound.
- Cells: interpret, refutation-heading, sensitivity-heading.

**Q7. Why does treating death as ordinary dropout (censoring) answer a different question?**
- Censoring at death pretends each patient who died stayed at risk of readmission. It therefore estimates readmission in a world where nobody dies, which the program can't create.
- That question needs extra assumptions: no unrecorded common cause of death and readmission, a defended order of death and readmission within each period, and a defined intervention that prevents death.
- The competing-event answer describes the real world, where a dead patient can't be readmitted.
- Here the shortcut turns +0.0223 into −0.0180, mostly by raising the never-schedule risk, because more patients die under never. Each result records its question in its study description ID.
- Cells: failure-heading, failure-reading, failure DETAILS.

## Part 3. Structure

**From the headings alone, I would describe the page as:**
1. Title
2. At a glance
3. The question
4. The data
5. Why a simple comparison misleads
6. Set up the analysis
7. Estimate readmission and death risk by day 30 and 60
8. Compare the follow-up plans
9. Why treating death as dropout answers a different question
10. Check the fit
11. Try to break the result
12. How much does each recorded variable move the answer?
13. What we can and can't conclude
14. Go deeper, with three sub-sections: How we know the method works; Test the method on events with a known answer; Checks that do not apply to this fit
15. Where to go next

**Headings that did not predict their content:**
- **"The data"** starts with imports and a version print.
- **"Set up the analysis"** also holds the identification step (`study.identify`) and the only plain statement of the assumptions. A reader scanning headings for "what must be true" would not find it.
- **"Compare the follow-up plans"** is where the actual answer lives, but the heading doesn't say so. "plans" also collides with "health plan" (B1).
- **"Check the fit"** is an overlap and weights check, not the goodness-of-fit check (calibration, residuals) a data scientist expects from that phrase.
- **Placement:** the death-as-dropout section sits between the answer and the checks of that answer. It breaks the flow from estimate, to checks, to conclusion, and would read better after the checks or under Go deeper.

**Did "At a glance" give the answer before any code?**
Yes. It gives the question, the readmission effect with its 95% interval in per-100 terms, the death effect, the key untestable assumption, the age sensitivity, and the fact that the data are simulated. Two weak spots: the unclear clause "survivors can still be readmitted" (B3), and the estimate of +2.2 against the truth of +0.2, which is left unreconciled (M2).

## Counts
- Blocking: 11
- Tell: 6 grouped flags
- Minor: 27

## Top five changes
1. Rename the always/never "plans" to "schedules" or "strategies" everywhere, including the headings, so "plan" means only the health plan.
2. Give every output a reading.
   - The estimate summary's footer: say which lines matter and which to skip, and explain `g_bounds`.
   - The identify output: give the g-formula, "nuisance" and "potential history" a plain meaning.
   - The `assess()` checks: say what each check is and what passing means.
3. State the death–readmission link in plain words in At a glance and in interpret: fewer deaths leave more patients who can be readmitted. Also remove "increase" for 0.0223 in failure-reading.
4. Make the own-data path work.
   - Isolate the truth-dependent code so "drop every line that uses truth" is literally doable.
   - Explain `pseudo_learner`, and what to do when you can't know which models are right.
   - Stop reusing the names `report`, `target` and `rows`.
5. Cut restated digits and repeated caveats: list the assumptions once and refer back to them. Fix the contradiction between "no verdict prints" and "verdict descriptive". Remove the internal `reviews/…/probe.log` path from the reader-facing DETAILS.
