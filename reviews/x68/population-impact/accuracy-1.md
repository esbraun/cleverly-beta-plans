# X68 N1 accuracy review, round 1 (full)

Reviewer: Opus 5.5 medium with repository access, on page commit `a9fbe475`.

## Accuracy review: docs/examples/population-impact.ipynb at HEAD a9fbe475

Scope: I read CLAUDE.md, the reader-review section of writing-for-readers.md, key.md, label-probe.md, persona-3.md and the reader's view. I re-rendered the notebook at HEAD; the view is byte-identical to `population-impact.reader.md` (PASS, 2,596 of 2,600 words). I checked the law, the callback, library source and the method-evidence pages, and ran targeted probes using the notebook's own code. I edited no files. The probe scripts are in /tmp/claude-0/-home-user/7adfdea1-6ad2-584e-b0a5-c167df45ed54/scratchpad/.

### Findings

**F1 (accuracy, should fix): cell generated-outcomes-reading**
- Quote: "The `dummy_outcome` interval reaches 0.00, so ten refits cannot tell its bias from none."
- Problem: the interval does not reach 0. Its lower end is **+0.00465**. It prints as 0.00 only because of rounding, so the interval (0.005, 1.24) just excludes 0 and the sentence is false as written. Persona 3 was right to call this result borderline.
- Evidence: a probe re-running the notebook gives `readings[0].lower = 0.0046547`. The interval is a normal 95% interval over 10 draws, mean ± 1.96·sqrt(s²/R) in units of s (`src/cleverly/validation/_readings.py` ~L363–380). The callback (`tests/unit/tutorial_semantics/population_impact.py:300`) asserts only `abs(dummy.lower) < 0.005`, which allows the sign that makes the prose false.
- Fix: reword along these lines: "The `dummy_outcome` interval only just excludes 0. Its mean is 0.008 from the truth, small beside the 0.18 effect, and ten refits are too few to call that a bias." Print the bounds to 3 decimals if the reader should see it. Tighten the callback to `0.0 < dummy.lower < 0.01`, or to whatever sign the prose states.

**F2 (condition narrowed, should fix): cell identify-reading**
- Quote: "The two overlap rows for recorded outcomes ask for a real chance of answering under the offer, and of the offer and an answer together".
- Problem: the first row is response positivity *for the natural-course term*. That needs P(answer | offer status, W) > 0 for patients with **and** without the offer, not only under the offer. The stored output says "share the treatment and adjusted-for values that the question reads".
- Evidence: `gain_question.identification.assumptions` gives "response positivity for responded: P(responded = 1 | transition_navigation, W) > 0 … for the natural-course term". The assessment output already prints "answering under an option".
- Fix: "a real chance of answering, with or without the offer, and of the offer and an answer together".

**F3 (minor): cell sensitivity-reading Details**
- Quote: "`age` reads 0 because the refits without it fit no worse".
- Verified:
  - `cf_y` and `cf_d` are `np.clip(..., 0, 1)` (`src/cleverly/sensitivity/omitted_variable.py:3029–3030`).
  - Age's raw gains are negative: `gain_y = -0.00146` (residual variance 0.17183 without age against 0.17208 with it) and `gain_d = -0.00180` (nu² 3.2110 without against 3.2052 with).
- Problem: "fit no worse" describes the outcome side exactly. On the weight side, the precise statement is that the weights vary no less without age. It is loose but not false.
- Background: age *is* a confounder in the law (offer −0.3, outcome −0.2, visit +0.3). Its net effects nearly cancel for this outcome regression, which leaves out the visit, and for the offer × answer product. The Details does not say age is irrelevant, so no claim is wrong.
- Optional: "the refits without it fit the outcome no worse and leave the weights no less variable".
- Main path: the 0.000 row is explained only in the dropdown. That is acceptable as a "something looks wrong" detail, but at 2,596/2,600 words, check it was not moved there just to meet the budget.

**F4 (minor, optional): cell title**
- Quote: "An unrecorded cause of the outcome much stronger than anything recorded could erase the gain".
- Problem: the key's condition, that it also needs a link to the offer (weaker than discharge risk's 0.047 suffices), is now only implied by the sentence before it.
- Evidence: tipping `cf_d` is 0.016 at `cf_y` = 1 and 0.032 at `cf_y` = 0.5, both below 0.047.

**F5 (minor, optional): cell generated-outcomes-heading**
- Quote: "its default strengths imply the printed true value".
- This is accurate: the defaults are `intercept=-0.5`, `effect=1.0` on the log-odds scale and `adjustment_scale=1.0` (`src/cleverly/validation/outcome_processes.py:554–556`), and 0.2040 is the implied marginal risk difference.
- Optional: name `effect=1.0` on the log-odds scale so the reader can trace 0.2040.

**Specific checks requested**
- **Benchmark clipping and age reads 0:** correct (F3).
- **No cross-fitting of the CDE fit with missing outcomes:** correct. With `CrossFitting(n_folds=10)` the fit raises `CapabilityError`: "No audited result covers controlled-direct-effect targets under cross-fitting with missing outcomes. X53 … fit in sample … (CrossFitting(enabled=False))". The CDE study is in sample and uses exact predictions against R `tmle` 2.1.1, as `controlled-direct-effect-tmle.md` states.
- **assessment-reading on the correction step and PASS:** accurate. The score report has 3 equations (natural_course, outcome means, par), all with error 0 against an allowed 1.749e-07. The library's own note says solving them "is needed for the standard error to describe this estimate, but it does not show that it does", which matches "which the interval relies on". The caps 0.0095 and 0.01, the zero share at the caps, the slopes within 0.1 of 1 and the triple minimum of 0.0045 are all checked in the callback (L207–221).
- **protocol-reading on deaths:** accurate. Deaths would be recorded as Y=0 with R=1, so P(R=1 | Y, A, W) would depend on Y and missing at random fails. "This page does not cover that case" states the scope honestly.
- **"about 10 more top-box patients per 100":** 0.0956 × 100 = 9.56. Correct.
- **"from 0.5756 … to about 0.67":** today plus the gain is 0.67115, which equals `everyone_fit['ey1']` (0.6711 in the sensitivity output). Correct.

**Also verified as correct**
- **At-a-glance direct-effect sentence:** the interval 0.0586 to 0.1720 and the ATE comparison are both right.
- **`supported` wording:** estimates-reading and method-evidence now agree with each other and with the study pages.
- **Refutation runs on the ATE fit:** `refute(gain_fit, …)` raises "estimand 'ate' was not requested in this fit".
- **Tilt and sensitivity numbers:** 1.950, 7.03, 0.016 and 0.047 match the callback.
- **Failure-mode identity and the OR-versus-RR claim:** both correct.
- **Ledger:** no ledger claim is lost without a reason, and no dropdown holds main-path content apart from the F3 note.

### Quiz grades (persona-3)

| Q | grade | notes |
| --- | --- | --- |
| Q1 | Correct | Gain, what current practice achieves, and the visit question; the answer counts non-responders. |
| Q2 | Partial (core correct) | Gain 0.096 (0.074 to 0.117), 58%→67%, about 10 per 100, current practice +9 per 100, ATE is the wrong number. Misses the direct effect 0.1153 (0.0586 to 0.1720) and the large-sample, reasonably-accurate-models condition. |
| Q3 | Partial | The respondent comparison, the risk imbalance and the overstated respondent rate are all correct. The ATE split 0.0872 + 0.0956 and the reason the not-offered gain less (0.1412 against 0.1957) are absent here; the ATE point appears only in Q2 and Q6. |
| Q4 | Correct | The conditions, the checkable column and the direct-effect additions are right. Misses "today's rate needs only the survey conditions" and the sensitivity numbers (0.016, 7.03). "Most fragile: hidden confounding" matches the page. |
| Q5 | Correct | Every key line is named. The truth-line gap it reports is fixed at HEAD. |
| Q6 | Correct (minor omissions) | Misses that refutation and generated-outcome checks give no pass or fail, and that the CDE−ATE difference has no interval; the second is close to the "gap is not a share explained" item. |
| Q7 | Correct | Its correction is right: the visit stays in the data and is left out of the adjustment list; the key's question wording is loose. Misses the "no adjusted column affected by the offer" condition and the direct effect's added conditions. |

### Triage of persona-3's blocking flags

| # | cell | flag | resolved at HEAD? | class |
| --- | --- | --- | --- | --- |
| 1 | title | 0.1153 has no interval and is compared with the wrong baseline | **Yes**: interval added, compared with the ATE | n/a |
| 2 | plan | sign flip and the two meanings of `reference` | No; identify-heading, estimate-reading and the `line(sign=-1)` call do mitigate it | (b) the sign is fixed by the library's `PopulationAttributableRisk` definition (E[Y] − E[Y^ref]); a one-line "report −par" tip would be (a) |
| 3 | protocol-heading | why write the description; `navigation_protocol()` and tuple slices | No | (a): say it is optional (`CausalStudy(protocol=None)` is allowed, study.py:3927) and that the slices keep the program's reasons; the code comment already shows a from-scratch `StudyProtocol` |
| 4 | protocol output | "Time zero", "composite strategy", "consistency" not defined | No | Mixed. "composite strategy" is in the page's own code, so (a). "consistency" comes from `navigation_protocol` text in `src/cleverly/datasets` and "Time zero" from `StudyProtocol.summary_lines()`, so (b); identify-reading could tie "consistency" to "well-defined treatment" in a few words (a) |
| 5 | protocol-reading | deaths need "another design" | No | (c) genuine scope limit, stated honestly; no shipped configuration models death separately |
| 6 | identify output | two rows both named "overlap for recorded outcomes" | No | (b) `src/cleverly/_summary/vocabulary.py:1780–1795` gives response positivity and product positivity the same label; the page's reading separates them (fix its wording per F2) |
| 7 | identify output and reading | note [1] and how to see the full summary | No | (b) the note text (vocabulary.py:1451) does not say how; the condition text itself is library assumption text. (a) the page could show `summary(detail="full")`. The page's gloss of the condition is accurate |
| 8 | identify-reading | must leave the page for the shared study design | No | (c) acceptable: both conditions are glossed in parentheses and the argument (the last two reasons) is named |
| 9 | estimates-reading against method-evidence | conflicting signals on `supported` | **Yes**: both now say the estimator is checked, not this exact setup | n/a |
| 10 | sensitivity-heading | cannot picture `cf_d` 0.016 or 0.047 | Partly: Details restored | (c) the yardstick comparison with `discharge_risk` is how the method is meant to be read, and the page says plainly that staff must judge |
| 11 | sensitivity output | age reads 0.000 | **Yes** (Details); verified, see F3 | n/a |
| 12 | generated-outcomes | source of 0.2040; scale for "far"; dummy result borderline | Partly: the defaults sentence was added | (a): the dummy reading is wrong (F1); naming `effect=1.0` would trace 0.2040 (F5) |
| 13 | generated-outcomes code | `check.rung`, "level L1" | No | (b) `rung` is the library's attribute name on the refute test result; L1 is explained adequately |
| 14 | data, failure-mode, ratios, direct-effect code | truth lines | **Yes**: failure-mode has a drop comment, and ratios and direct-effect are covered by the data cell's "pass float("nan") … to `line`" | n/a |

### Verdict

**APPROVE WITH CHANGES.** Two fixes are needed. F1 is a false sentence about the dummy-outcome interval, plus the callback check that let it through. F2 is a narrowed overlap condition. F3 to F5 and the (a) items in the triage are optional polish. The page is at 2,596 of 2,600 words, so any words a fix adds need a trim somewhere else.


## Fates (author)

- F1 fixed: the bias bounds print to three decimals, the reading says the `dummy_outcome` interval
  only just excludes 0 with a mean 0.0081 from the truth, and the callback asserts
  `0.0 < dummy.lower < 0.01`.
- F2 fixed: identify-reading reads "a real chance of answering, with or without the offer".
- F3 fixed: "without it the outcome fits no worse and the weights vary no less". The note stays in
  the dropdown: it explains an output that looks wrong, which is Details material, not main path.
- F4 not changed: the sentence before it states the offer link; the word budget is at 2,596 of 2,600.
- F5 fixed: the heading names the default `effect=1.0` on the log-odds scale.
- Triage items (b) are library output: the duplicate "overlap for recorded outcomes" label
  (`src/cleverly/_summary/vocabulary.py`), note [1], `rung`, "Time zero" and "consistency". They
  are proposed as a library follow-up, not page edits.
