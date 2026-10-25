# X68 N1 persona review, round 2

Reviewer: fresh Opus 5.5 medium agent with only the reader's view after round-1 fixes, the data-scientist card, the tells table and the persona prompt. No repository access.

# Blind reader review: population-impact.ipynb (data-scientist persona)

## 1. Flags

### Blocking

| cell | quoted text | why |
| --- | --- | --- |
| title (At a glance) | "If every patient were guaranteed a primary-care visit within 7 days, the offer would still raise the share by 0.1153." | Raise it compared with what? The sentence before gives the gain over current practice (0.0956). I'd read 0.1153 as a bigger gain over current practice. The direct-effect cell shows it is offer-everyone against offer-no-one with every visit set to yes, but the summary never says so. A manager would compare it with 0.0956, which is the wrong comparison. |
| title | "an unrecorded factor that strongly predicts the outcome could erase the gain even if it tracked the offer less closely than discharge risk does" | I can't turn this into a sentence for my manager. It leaves open how worried we should be. The sensitivity cell doesn't answer that either (see below). |
| data (comment) + estimates/failure/ratios/direct (`line(...)` calls) | "Real data have no `truth`, so drop every line that uses it." | Every results printout goes through `line(label, estimate, true, ...)`, and its third argument is a truth value. If I drop every line that uses `truth`, I lose all the results. I would have to rewrite the helper, and the page doesn't say so. |
| protocol (comment) | "build the description with cleverly.StudyProtocol(...), whose ten fields the output prints in order" | The page only shows `replace(...)` on a built-in `navigation_protocol()`, and the `[:2]` / `[1:]` slicing only fits that object. I have no template for my own ten fields. This is the one setup step I would have to write from scratch. |
| protocol-reading | "Data with deaths need that design question settled before this analysis." | It doesn't tell me what to do if my data have deaths, and real hospital data will. This is a dead end. |
| identify / identify-reading | Note [1] "1 further condition"; reading: "is technical and adds nothing to defend" | I'm asked to trust a condition the page never names. |
| sensitivity-reading | "A confounder that explains all the remaining variation would need a weight-side strength of only 0.016 … Only the program staff can judge whether such a factor exists." | The page gives two pictures: a confounder as strong as discharge_risk keeps the gain positive (0.0623 to 0.1289), but a much smaller weight-side strength erases it at cf_y = 1. It never says in plain words how fragile the result is overall, or what question to put to program staff. "remaining variation" also leaves out what it remains after. |
| assessment-reading | "`PASS` means the correction step did its job." | It doesn't say what that job is, so I can't explain PASS to anyone. |
| tilt | `arm_gamma`, "each option's direction" | "Arm" is never defined. It also appears in the protocol rationale ("Given the arm…"). I can work out that it means the offered or not-offered group, but the page doesn't say so. |
| estimate (output) | "Probability limits: [0.009532, 0.9905]" and "p-value <0.0001" | Neither is read at this point. The limits are explained only three sections later in "Check the overlap", and the p-value is never explained (which null does it test?). |

### Tell

| cell | quoted text | tells-table row |
| --- | --- | --- |
| estimate-heading bullets; refutation bullets | "- `outcome_learner`: …", "- `placebo` shuffles…" | bold-lead-in labels (code-formatted lead-ins at the head of each bullet) |
| estimates-reading | "means a simulation study checks this kind of estimator with missing outcomes and cross-fitting, though with other models" | stacked qualifiers / abstract vocabulary ("this kind of estimator") |
| evalue-reading | "would need a risk ratio of 2.09 with both … 1.374 away, and 1.89 to move its interval to 1" | output restated: the E-value summary already prints this sentence almost word for word |
| assessment-reading; generated-outcomes-reading | "the smallest chances are 0.025 for the offer and 0.268 for answering"; "0.0081 against 0 for `dummy_outcome`" | output restated digit by digit (mild) |
| assessment-reading, refutation-reading, interpret, sensitivity-reading | "None of these checks shows that the models or the estimates are right." / "These checks test the method, so they cannot detect…" / "does not show how the methods perform in general" / "This range ignores sampling error." / "known only because the data are simulated" (printed twice, plus in At a glance) | repeated defensive caveats. Each is fair on its own, but together they pile up. |
| identify-reading | "The conditions table is the list to defend." | narration of the page (mild) |
| tilt, sensitivity, assessment | `gamma`, `exp(gamma)`, `cf_y`, `cf_d`, `supported`, `PASS`, `descriptive`, `L1` | backticks on output tokens (moderate, not extreme) |
| headings overall | At a glance / The question / The data / Why a simple comparison misleads / What we can and can't conclude / Go deeper / Where to go next | possibly the same template on every page. I can't confirm this from one page, but the headings read like a fixed mold. |

I found no em dashes or empty transitions. The "X, not Y" contrasts I found ("not everyone with today", "not a bound on the gain") carry the point, so I didn't flag them.

### Minor

- **plan:** "The gain is minus the PAR with `reference=1`". The sign flipping (PAR negative, gain positive, `sign=-1.0` in `line`) costs me a re-read every time.
- **plan (graph):** The ASCII arrows are hard to trace. I wasn't sure whether A → R is drawn until I read the prose.
- **protocol:** "composite strategy" and "consistency" (in the Rationale) are not explained.
- **protocol-heading:** "The description does not change the estimate." My first reaction was "then why write it?" The next sentence answers that, but only just.
- **identify (output):** "mean top_box as treated", "unit", and two rows both named "overlap for recorded outcomes" are confusing. Note [3], "9 other methods cannot estimate this question", is a distraction. The methods table lists `adaptive_iptw`, and the page never says why TMLE is the one used.
- **estimate-heading:** The page says HistGradientBoosting "is the safer default" for real data but uses logistic models. I'm unsure whether the fit, the run time, or the validation status changes if I switch. The evidence section later says no study covers logistic models on continuous characteristics, which makes the choice even less clear.
- **estimates-reading:** "without the offer today's rate would be 0.1515 lower, as a share" is awkward. I had to work out that it means current practice adds 15% of today's rate.
- **direct-heading:** "`cleverly` does not cross-fit this fit with missing outcomes" reads as a library limitation with no consequence stated for me.
- **assessment (code):** Keys like `"P(Delta=1|A,W)"` and `"P(A=a,Delta=1,Z=z|W)"` are dense. The comment helps only for Delta.
- **sensitivity (code):** The 40-step bisection is a lot of code for one number. I can't tell whether I'm meant to reuse it.
- **method-evidence:** "CV-TMLE" appears in the table before it is defined below it. The heading "How we know the method works" promises more than the text gives, since it says no study covers this page's models.
- **generated-outcomes:** "level L1" (`check.rung` in the code) is library vocabulary. The defaults of `BernoulliAdjustmentOutcome()` aren't given. If 400 refits are needed for a verdict, I'm unsure why it runs 10.
- **skipped-checks:** "roadmap item F12" is contributor material on a reader page.
- **Precision:** Four-decimal numbers throughout (0.0956, 0.1153). I'd round them for my manager, but the page only does that in the conclusion.

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
Whether to extend the navigation offer to every eligible patient. The main question is how much the top-box rate would rise if everyone got the offer compared with current practice. The secondary questions are what current practice already achieves over offering no one, and whether the offer still helps if every patient gets a 7-day primary-care visit. (title, plan, interpret)

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering everyone would raise the top-box rate from about 58% today to about 67%. That is about 10 more top-box patients per 100, with a 95% interval of about 7 to 12 per 100. This counts patients who never answered the survey. Current practice already adds about 9 per 100 over offering no one. Even with every patient guaranteed a 7-day visit, offering the navigation to everyone instead of no one raises the rate by about 12 per 100 (interval 6 to 17). (title, estimates, estimate-reading, direct-reading, interpret)

**Q3. Why is the simple comparison wrong here?**
It compares offered respondents with non-offered respondents, not "everyone offered" with today's practice. Offered patients had higher discharge risk (mean 0.302 against -0.233), and higher risk lowers the chance of a top box. The respondent-only rate also overstates today's rate, because high-risk patients answer less often. Separately, the ATE (everyone against no one, 0.1828) overstates the gain because it includes what current practice already delivers. (association-reading, failure-reading)

**Q4. What must be true for the answer to be trusted, and which conditions can the data not check?**
- **Well-defined treatment:** an offer always means the same plan. The data can't check this; it rests on the program design.
- **No interference:** one patient's offer doesn't change another's outcome. The data can't check this; it rests on the program design.
- **No hidden confounding:** no unrecorded factor drives both the offer and the outcome. The data can't check this.
- **Missing at random:** non-responders would have answered like comparable respondents with the same offer and characteristics. The data can't check this.
- **Overlap:** a real chance of the offer, and of answering under it. This is only partly checkable, in "Check the overlap", and a clean check doesn't prove it.
- **Direct effect only:** every kind of patient had a real chance of a visit, no unrecorded factor drives both the visit and the outcome, and answering doesn't depend on the visit.

(identify output, identify-reading, title, direct-heading, assessment-reading, interpret)

**Q5. Which lines would you change to run this on your own data?**
- **Data:** replace the `make_population_impact` line with my own load, which needs NaN for missing outcomes and a 0/1 response column. Drop the `truth` prints. (data)
- **Covariates:** edit the `covariates` list. (association)
- **Protocol:** build my own `StudyProtocol(...)`, for which the page gives no template. (protocol)
- **Design:** change the column names in `PointTreatment(...)`: outcome, treatment, missingness. (identify)
- **Learners:** swap them in `ModelSpec`, ideally for something flexible. (estimate)
- **Visit:** change the `intermediate` column name. (direct-effect)
- **Tilt:** set `direction`. (tilt)
- **Simulated outcomes:** set effect and `adjustment_scale`. (generated-outcomes)

The page doesn't flag that the `line()` helper needs a true value, so I would also have to rewrite it.

**Q6. What should you not conclude from this page?**
- That the ATE (0.183) is the gain from extending the offer. (failure-reading, interpret)
- That the gap between the direct effect and the ATE measures how much of the effect runs through the visit. (direct-reading)
- That the checks prove the models or the estimates right. (assessment-reading)
- That the refutation checks rule out hidden confounding or non-random missingness. (refutation-reading)
- That the E-value bounds the gain over current practice. (evalue-reading)
- That one simulated sample shows how the method performs in general. (interpret)
- That the result holds for data with deaths, which break missing at random. (protocol-reading)

**Q7. Why does the page leave the 7-day visit out of the data for the gain, and how does the direct-effect analysis use it instead?**
The offer makes the visit more likely, so part of the offer's effect runs through the visit. Adjusting for the visit would remove that part of the gain, so the gain adjusts only for characteristics recorded before the offer. (plan, identify comment)

The direct-effect analysis names the visit as an intermediate (`replace(design, intermediate="pcp_visit_7d")`) and predicts it with `intermediate_learner`. `ControlledDirectEffect(intermediate=1.0, …)` sets every patient's visit to yes and compares offer with no offer. (direct-heading, direct-effect)

## 3. Structure from headings

My outline from the headings alone:
1. Title (the question)
2. At a glance
3. The question
4. The data
5. Why a simple comparison misleads
6. Set up the analysis, containing "What the answer assumes"
7. Estimate current practice and the gain
8. Why the average effect overstates the gain
9. The everyone-against-no-one effect as a ratio
10. Does the offer help beyond the 7-day visit?
11. Check the overlap
12. What if non-responders differ in ways we can't see?
13. What if an unrecorded factor drives both the offer and the outcome?
14. What we can and can't conclude
15. Go deeper, containing five subsections:
    - How we know the method works
    - Try to break the result
    - Test the method on an outcome with a known effect
    - How strong would a confounder be on a risk-ratio scale?
    - Two checks this page cannot run
16. Where to go next

The arc is clear: question, naive answer, proper answer, the pitfall, a secondary question, checks, sensitivity, conclusion, then extras.

Headings that didn't predict their content:
- **"Check the overlap"** also covers model calibration slopes and the score-equation PASS/FAIL. It is really "check the fits".
- **"How we know the method works"** mostly says which studies exist and that none covers this page's logistic models on continuous characteristics. The heading promises more confidence than the text gives.
- **"The everyone-against-no-one effect as a ratio"** only makes sense after the ATE section. It is a detour between the main result and the direct effect, and its purpose for the decision is unclear.
- **"Set up the analysis"** hides the important "what must be true" output inside a subsection. The protocol step reads as bureaucracy.
- **"The data"** opens with imports and seeds, which is minor.

**Did "At a glance" give me the answer before any code?** Yes. It states the gain (0.0956, CI 0.0739 to 0.1173, about 10 per 100), the baseline (0.5756), what current practice already adds (0.0872), why the ATE is wrong, and the two key assumptions. Two weaknesses:
- It slips the direct effect (0.1153) in without saying it is measured against offering no one, so a reader may treat it as a bigger gain than 0.0956.
- Its sentence on fragility to an unrecorded factor is too dense to repeat to a manager.