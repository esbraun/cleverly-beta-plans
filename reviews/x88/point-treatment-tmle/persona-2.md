# Reader review: point-treatment-tmle.ipynb

Persona: a data scientist with five years of Python, pandas and scikit-learn, no causal-inference training, no cleverly. I have to explain the answer to a manager tomorrow.

## 1. Flags

### Blocking (9)

| # | cell | quoted text | why |
| --- | --- | --- | --- |
| B1 | protocol-heading / estimate-heading | "it gives the score's range, which the fit uses" vs "`Targeting(q_bounds=(0.0, 1.0))`: the score's known range. Give your outcome's range." | The page says two different objects supply the outcome range. For my own data I don't know whether to set it in the protocol, in `q_bounds`, or both, or what happens if they disagree. |
| B2 | protocol-heading | "call `StudyProtocol(...)` with the ten fields that the output lists after its first line" | The output gives display labels ("time zero", "intercurrent-event handling"), not keyword names or types (string? list?). I can't write the call from this. It's the one step I can't copy for my own data. |
| B3 | protocol (output) | "intercurrent-event handling", "interference unit", "assumption rationale", "schema 1; 623fc2c240615d26" | The reading explains three fields (time zero, treatment, outcome). The other labels are jargon I would have to fill in for my own study, and the hash line has no reading at all. |
| B4 | estimate (code), estimate (output), assessment (code) | "A shallow, regularized boosted propensity learner"; "propensity truncated to [0.0114, 0.9886]"; `model.name == "propensity"` | The prose never says "propensity" means the predicted probability of getting the offer. I can guess, but the page leans on the word without defining it. |
| B7 | assessment-reading | "it puts 0.0027 of patients below 0.1, while a simulation for this page (`truth.py`) finds about 1.9% truly that low" | No reading. Is the fitted model hiding overlap problems? Should I trust the overlap check less? Would I see this on real data, where there is no `truth.py`? I don't know what to take from it. |
| B8 | sensitivity-reading | "The robustness value is 0.445 (0.425 for the interval's lower limit)." | There's no plain reading of whether 0.445 is reassuring or worrying. The next paragraph's "eight times `discharge_risk`" is the usable statement, but it comes from a different number (the bisection), so the robustness value is left hanging. |
| B9 | sensitivity (output) | "nu^2, an input to the bound: 4.418"; "largest shift at rho = 1"; "(gain 1.3360)" | Printed in the main output and explained only inside the collapsed Details. In the main text I can't tell what rho is or why I'm shown nu^2. |
| B10 | sensitivity (output) / sensitivity-reading | "score-side strength, cf_y 1.0000"; "Leaving `discharge_risk` out moves the estimate to 0.2198." | A confounder "as strong as discharge_risk" explains *all* the remaining score variation? Only the Details say this is a clip. Why I'm told the estimate without discharge_risk (0.2198) is never said. |
| B12 | simulated-confounding-heading / -reading | "So take the surface as a picture of how the estimate reacts, and report the bound of 'What if a confounder is missing?'" | The step's purpose is unclear, and its own reading undercuts it: the treatment axis "mislabels who was treated", the hidden variable is "almost unrelated to the offer", and the calibration scales "do not match the grid's". The table shows the estimate going to zero, which would alarm a manager. I can't tell why I ran it or what to say about it. |

(Numbers B5, B6, B11 were downgraded to minor and are listed below.)

### Tells (10)

| # | cell | quoted text | tell row |
| --- | --- | --- | --- |
| T1 | title | "\"What if a confounder is missing?\" measures how strong a missing factor would have to be to erase the effect." | Narration and signpost. It names a section instead of giving its finding ("it would need to be about eight times as strong as discharge_risk"). |
| T2 | refutation, Details | "The placebo t statistic is 0.3074 on 99 degrees of freedom, the noise column moves the estimate by 0.0740 standard errors, and the scatter ratio is 1.1121, from a spread of 0.0039922." | Output restated digit by digit. |
| T3 | generated-outcomes, Details | "with a bias of 0.0879 in (-0.0101, 0.1859) ... a standard-error ratio of 1.0349 in (0.9660, 1.1088) ... a coverage of 0.9450 in (0.9179, 0.9652)" | Output restated digit by digit. |
| T4 | sensitivity-reading | "shifts the estimate by at most 0.0474, to between 0.1191 and 0.2140 ... 0.2198 ... 0.0233 ... (0.1099 and 0.1342)" | Output restated. Six numbers copied from the cell above. |
| T5 | refutation-reading | "The shuffled offer averages 0.0000, against the original 0.1666. The noise moves it by -0.02 standard errors, and the 70% refits spread by 0.0037 against 0.0036 predicted" | Output restated (milder: the conclusion is given first). |
| T6 | estimate Details, failure Details, interpret, method-evidence | "This checks the page, and it is not a validation study of the method."; "Other simulated data, another sample size, or other learners can change this pattern."; "which does not show how the method performs in general."; "No study checks the estimate with this page's boosted models and five folds." | Repeated defensive caveats. The "one sample isn't a method check" point is made four times. |
| T7 | generated-outcomes (code comment) | "# A declared law, not a claim about the data." | Abstract vocabulary ("law") plus a reflexive "X, not Y". |
| T8 | association-heading, failure-heading, sensitivity-heading, truncation-heading | "The code also names the four characteristics..."; "The code fits the same quantity..."; "The code also bounds the effect..."; "The code recomputes the estimate..." | Narration of the page or code, used as a habit. |
| T9 | identify-reading, 2nd paragraph | "\"No unmeasured confounding\" is the missing U, and the data cannot check it. A real study should also consider ... \"Positivity\", which this page calls overlap, means ... \"Check the fit\" checks it in part." | Run of one-idea sentences. Three unrelated points sit in one choppy paragraph. |
| T10 | failure-reading, 2nd paragraph | "Flexible models make a right model more likely without guaranteeing it, a real analysis cannot tell which model is right, and when only one is right the interval may not keep its 95% coverage." | Stacked qualifiers in one comma-spliced sentence. |

### Minor (16)

| # | cell | quoted text | why |
| --- | --- | --- | --- |
| M1 | setup-heading | "Every fit sets its models and seeds, so a rerun prints the same numbers." | Under the heading "The data", but it's about reproducibility. |
| M2 | association-reading | "Patients like the offered ones would have scored higher even without navigation" | It's counterintuitive that *higher discharge risk* goes with a *higher* score. A clause saying why (or that the simulation is built that way) would help. |
| M3 | association-reading | "A fair comparison matches patients with the same characteristics." | The method doesn't match patients. It models and weights them, so "matches" sets the wrong expectation. |
| M4 | identify-heading / identify | `study.identify(...)`, `effect.summary(protocol="fingerprint")` | "identify" is library vocabulary (glossed as "lists what must be true"). The `protocol="fingerprint"` argument has no explanation. |
| M5 | identify (output) | "E[Y^a]", "Y^a is independent of A given W", "almost surely", "potential outcome" | The reading paraphrases this in plain words, but Y^a and "potential outcome" are never defined. |
| M6 | identify-reading | "need judgment, which the [shared study design](index.md#the-shared-study-design) supports" | It doesn't say here whether they hold, or what the judgment is. I have to leave the page. |
| M7 | estimate (output) | "outcome family: gaussian; fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy)", "targeting: pooled" | Header lines with no reading. The reading does say to look at the bottom table, so this is minor. "gaussian" for a 0-to-1 score is puzzling. |
| M8 | estimate (output) | "p_value <1e-4" | It never says this tests "effect = 0". |
| M9 | estimate-heading | "Below about 10,000 rows ... so this treatment model is shallow and regularized." | What should I do above 10,000 rows, and why not tune the outcome model too? This is a hint for my own data, but only half of one. |
| M10 | estimate-heading | `Targeting(q_bounds=...)` | The class name "Targeting" doesn't suggest "outcome range". |
| M11 | failure-mode | `dr_points = {}`; `with thread_limit():` | `dr` is never expanded. Why one thread matters for a plain sklearn fit is unclear. |
| M12 | sensitivity-heading | "how much the confounder would change the patients' weights" | Which weights? It's traceable to the "one over their predicted probability" line in estimate-heading only if I remember it. |
| M13 | interpret | "a missing confounder would have to change the weights far more than any recorded characteristic" | Only two of the four characteristics were benchmarked. "any" is not shown. |
| M14 | interpret / estimate-reading | "raise the average 30-day score by about 0.17 on its 0-to-1 scale" | My manager will ask "is that a lot?". The score's SD (0.2324) appears only in the E-value cell. One clause on practical size would help. |
| M15 | generated-outcomes-reading | "so the point values of 0.229 and 0.194 say little" | So the section's own run is inconclusive. Why show it in the page at 20 refits? The takeaway is only in Details. |
| M16 | where-next | "The [cross-fitting example](cross-fitting.ipynb) asks the same question when patients share navigator teams." | The link name doesn't predict the topic (shared teams). "Collaborative TMLE" is unexplained jargon. |

Counts: blocking 9, tell 10, minor 16.

## 2. Quiz

**Q1. What question does it answer?** Whether the sponsor should offer navigation to every eligible patient: how much would the average 30-day transition score change if every eligible patient got the offer, compared with no one (the ATE)? (title, plan)

**Q2. The answer, in manager words.** Offering navigation to everyone would raise the average 30-day score by about 0.17 on a 0-to-1 scale (roughly 17 points out of 100). The 95% interval is 0.156 to 0.177, so the true average gain is very likely between about 16 and 18 points. The interval reflects sampling noise only. It assumes the four recorded characteristics capture everything that drove both who got the offer and the score. (title, estimate, estimate-reading, interpret)

**Q3. Why is the simple comparison wrong?** Discharge teams offered navigation more often to patients with higher `discharge_risk` (mean 0.226 vs -0.219), and that characteristic also affects the score. Offered patients would have scored higher anyway, and they gain more, so the raw 0.198 gap overstates the 0.163 truth. (plan, association, association-reading)

**Q4. What must hold, and what can't the data check?** These conditions must hold:
- No unrecorded factor drives both the offer and the score. The data cannot check this.
- An offer means the same plan and calls for everyone (consistency). This needs judgment.
- One patient's offer doesn't change another's score (no interference). This also needs judgment.
- Every kind of patient had a real chance of either option (overlap). The checks support this in part.
- Both models are reasonably accurate, the sample is large, and rows are independent.

The data can't check the first three. Overlap is partly checked. (identify-reading, estimate-reading, assessment-reading, interpret)

**Q5. What would I change for my own data?** I would change these places:
- Load my frame in place of `navigation_data(...)`, and drop every line that uses `truth` (data-heading, data).
- Set the `covariates` list (association) and the `outcome=` / `treatment=` names in `PointTreatment` (identify-heading, identify).
- Build my own `StudyProtocol(...)` with its ten fields (protocol-heading), but the page doesn't give the argument names (B2).
- Choose `outcome_learner` / `treatment_learner` (estimate-heading).
- Set `q_bounds` to my outcome's range (estimate-heading).
- Optionally change the seeds.

**Q6. What should I not conclude?** Not:
- The effect of *completing* the calls (the page estimates the effect of the offer).
- The effect among offered patients only.
- The effect at other hospitals.
- That the method works in general (one simulated sample).
- That the placebo, noise and subset checks rule out a missing confounder.
- That the E-value is a bias bound.
- Anything from the simulated-confounder table's movement along the treatment axis.

(interpret, refutation-heading, evalue-reading, simulated-confounding-reading)

**Q7. Swap in linear or logistic models.** Replacing *one* model with a linear or logistic one kept the estimate near the truth: linear outcome model 0.164 (CI 0.150 to 0.179), logistic treatment model 0.167 (CI 0.157 to 0.177). Both intervals held the truth here. Over 200 repeats they covered 195 and 190 times, so the 95% interval may not keep full coverage. Making *both* models linear gave 0.144 with an interval (0.130, 0.158) that misses the truth (30/200 coverage), worse than plain regression's 0.148. On my own data I can't tell which model is right. So I should use flexible models for both, to raise the chance that at least one is good, knowing that this is not guaranteed. (failure-heading, failure-mode, failure-reading, failure Details)

## 3. Structure from the headings

The headings read as: the question → the data → why a naive comparison misleads → set up → estimate → what if a model is wrong → check the fit → stress tests → missing-confounder sensitivity → conclusions → go deeper (method evidence, known-effect test, capping, E-value, simulated confounder) → next steps. It's a sensible arc for someone who has to report a result.

Headings that did not predict their content:
- **The data**: opens with reproducibility and seeds and the import cell.
- **Set up the analysis**: also holds the list of assumptions the answer depends on, the most important content for Q4, under a bland setup heading.
- **Check the fit**: checks only the treatment model and overlap, not the outcome model's fit.
- **The same question on a risk-ratio scale**: "same question" as what? It means the missing-confounder question, but the main question of the page is the effect.
- **Simulate a hidden confounder**: the heading promises a usable check, and the reading says not to report it.
- **Where to go next**: the "cross-fitting example" link is about shared navigator teams.

**At a glance** gave the answer before any code: 0.167 (95% CI 0.156 to 0.177), the overstated simple difference of 0.198, and the main caveat in plain words. It names the sensitivity section instead of giving its result (T1). It also uses "confounder" before the page defines it, in the next section.
