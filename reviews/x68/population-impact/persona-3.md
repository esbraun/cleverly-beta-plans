# X68 N1 persona review, round 3

Reviewer: fresh Opus 5.5 medium agent with only the reader's view after round-2 fixes, the data-scientist card, the tells table and the persona prompt. No repository access.

# Reader review: population-impact.ipynb (persona: data scientist, five years, new to causal inference)

I read only page.md and tells.md.

## 1. Flags

### Blocking

| cell | quoted text | why |
| --- | --- | --- |
| title (At a glance) | "If every patient were guaranteed a primary-care visit within 7 days, offering everyone instead of no one would still raise the share by 0.1153." | It sits next to the gain of 0.0956, so I read 0.1153 as "the offer helps *more* when visits are guaranteed." It actually has to be compared with the ATE of 0.1828, and that only becomes clear in direct-reading. There is also no interval here, though the gain gets one, and this interval (0.0586 to 0.1720) is much wider. |
| plan | "The gain is minus the PAR with `reference=1`, and what current practice achieves is the PAR with `reference=0`." | I get the definition, but the sign flip together with two meanings of `reference` is the step I'd most likely get wrong on my own data. I'd also mislabel the number in a slide. Nothing tells me which sign to report or which `reference` matches which question beyond this one sentence. |
| protocol-heading / protocol-reading | "The description does not change the estimate; it records what the estimate means" | I can't tell why I must write it, or whether I can skip it for my own data. The `replace(program, …)` code starts from `navigation_protocol()`, which I won't have, and slices tuples (`[:2]`, `[1:]`) that I can't see inside. |
| protocol (output) | "Time zero", "composite strategy", "consistency" | None of these is defined in plain words. "Consistency" appears in the rationale and is never linked to "well-defined treatment". |
| protocol-reading | "data with deaths need the death rows handled by another design before this analysis" | My real data will have deaths. "Another design" doesn't tell me what to do next. |
| identify (output) | two rows both named "overlap for recorded outcomes" with different text | Two conditions share one name. I can't tell which one the reading means, or whether this is a bug. |
| identify (output) / identify-reading | "[1] The full summary states 1 further condition…"; "a property of the method rather than an assumption about the program" | I'm not shown how to see the full summary, and the reading stays vague about what the condition actually is. |
| identify-reading | "rest on the [shared study design](index.md#the-shared-study-design)" | I have to leave the page to learn what the two assumptions demand of my own program. |
| estimates-reading vs method-evidence | "`supported` means a simulation study checks this estimator…" vs. "No study checks these fits with this page's logistic models on continuous characteristics." | The first sentence made me trust the label. The second takes much of that back, and neither says what `supported` earns me for my own fit. |
| sensitivity-heading | "`cf_d`, how much it changes the correction weights, roughly how strongly it tracks who gets the offer" | I can't picture a weight-side strength of 0.016 or 0.047, so I can't judge whether one exists in my program. The conclusion for the manager depends on exactly this judgment. |
| sensitivity (output) | age: "cf_y 0.000, cf_d 0.000, range [0.0956, 0.0956]" | The page doesn't explain why age is exactly zero on both sides. I'd wonder whether something broke. |
| generated-outcomes / reading | "true value 0.2040"; `BernoulliAdjustmentOutcome()` | Where 0.2040 comes from (the default effect?) isn't stated. "A mean far from its true value would be a warning" gives no scale for "far". dummy_outcome's bias 0.624 with interval (0.00, 1.24) looks borderline, and "cannot tell its bias from none" doesn't tell me whether to worry. |
| generated-outcomes (code) | `check.rung`, "level L1" | "rung" is library vocabulary. The reading explains L1 but not what other levels exist or what they mean. |
| data / failure-mode / ratios / direct-effect (code) | `truth[...]` used in many cells | data's comment says to pass `float("nan")` to `line`. But failure-mode prints `truth['att']` and `truth['atc']` directly, and no comment in that cell says to drop those lines. |

### Tell

| cell | quoted text | tells row |
| --- | --- | --- |
| failure-reading | "The ATE, 0.1828, splits into … (0.0872) and … (0.0956), which add up to 0.1828. Its interval, 0.1452 to 0.2203, misses the true gain of 0.0799. Only the 0.563 … (true effects 0.1412 against 0.1957)" | output restated digit by digit |
| ratios-reading | "1.3742 times as likely … (interval 1.2846 to 1.4700). The odds ratio, 2.1379" | output restated digit by digit |
| direct-reading, generated-outcomes-reading | "0.1153 (interval 0.0586 to 0.1720), which contains the true 0.1160"; "0.0081 against 0 … close to 0.2040" | output restated digit by digit |
| title (At a glance) | "0.5756 … 0.0956 (95% confidence interval 0.0739 to 0.1173)" | four decimal places for a manager; output digits in the summary |
| association-reading | "It compares offered with not offered, not everyone with today" | "X, not Y" contrast (mild) |
| identify-reading | "a property of the method rather than an assumption about the program" | "X, not Y" contrast plus abstract vocabulary |
| data, failure-mode code; title | "known only because the data are simulated" (printed twice), "The data are simulated, so we know…", "Real data have no `truth`" | repeated caveats (mild) |
| method-evidence | "They all have outcomes missing at random and one characteristic with three levels, and they fit decision trees or give the method the true model predictions" | stacked qualifiers |
| protocol-reading, skipped-checks | "These simulated data have no deaths."; "These data have none." | runs of one-idea sentences (mild) |

No em dashes, bold lead-ins, or boilerplate openers.

### Minor

- association-reading: "because high-risk patients answer less often". No output on the page shows this.
- association-reading: the reading doesn't say which way the naive 0.1241 is biased. It's too small for the everyone-against-no-one effect (0.1828), and only the direction of the risk imbalance hints at that.
- identify (output): "adaptive_iptw" and "9 other methods cannot estimate this question". This is noise I can't act on, and I don't know when I'd pick the second method.
- estimate (output) vs assessment-heading: "Probability limits: [0.009532, 0.9905]" vs. "0.01 for answering". The output never shows where 0.01 comes from.
- tilt-heading: "The code calls each option … an arm." This definition comes after "arm" already appeared in the protocol output.
- assessment-reading: calibration slopes "sit near 1", but the page gives no threshold for "too far".
- assessment (code): string keys like `"P(A=a,Delta=1|W)"`. I couldn't guess these for another fit.
- sensitivity (code): a hand-written bisection loop. I'd expect a function, and I wonder whether I'm supposed to copy it.
- sensitivity-reading: "This range ignores sampling error." The page doesn't say what to do about that.
- direct-heading: `CrossFitting(enabled=False)`, because "cleverly does not cross-fit this fit with missing outcomes". I don't know what it costs me.
- skipped-checks: "roadmap item F12". Contributor vocabulary.
- refutation-heading: the checks run on the ATE fit, not on the gain I'm reporting. That's said once and easy to miss.
- title: I only learn in the last line of "At a glance" that the data are simulated.
- The page never says whether my outcome must be binary for this analysis.

## 2. Quiz

**Q1. What decision does this answer?** Whether to extend the navigation offer to every eligible patient. The quantity is the top-box rate if everyone were offered minus the rate under current practice, over all eligible patients, including those who never answer the survey. A second question is what current practice already achieves over offering no one. A third, side question is whether the offer still helps if every patient got a 7-day primary-care visit. *(title, plan)*

**Q2. The answer, in manager terms.** Offering everyone would raise the top-box share from about 58% today to about 67%. That is about 10 more top-box patients per 100, with a plausible range of about 7 to 12 per 100 (95% CI 0.074 to 0.117). Current practice already adds about 9 per 100 over offering no one. The 18-per-100 "everyone vs. no one" figure is the wrong number for this decision. *(title, estimate-reading, estimates, interpret)*

**Q3. Why the simple comparison is wrong.** There are three reasons. It compares offered with not-offered respondents, not everyone with today. Offered patients had higher discharge risk (mean 0.302 vs. −0.233), which lowers the chance of a top box, so the groups aren't comparable. And it uses only respondents: the respondent rate (0.5869) overstates today's true rate (0.5641) because high-risk patients answer less often. *(association-reading, plan)*

**Q4. What must be true, and what can't the data check?**
- **Conditions:** well-defined treatment, no interference, no hidden confounding, overlap (a real chance of the offer and of answering under it, alone and together), outcome missing at random, and models that are reasonably accurate in a large sample.
- **For the direct effect, in addition:** every kind of patient had a real chance of a visit, no unrecorded factor drives both the visit and the outcome, and answering doesn't depend on the visit.
- **Also:** no deaths, or deaths handled separately.
- **Not checkable from the data:** well-defined treatment, no interference, no hidden confounding, and missing at random. Overlap is only "partly" checkable.
- **Most fragile:** hidden confounding. A strong unrecorded cause of the outcome, such as support at home, could erase the gain.

*(identify output, identify-reading, estimate-reading, direct-heading, protocol-reading, sensitivity-reading, title, interpret)*

**Q5. Lines to change for my own data.**
- data: replace `make_population_impact(...)` with `pd.read_csv(...)`. Use NaN where the outcome is missing and a 0/1 response column. Drop the truth prints.
- association: the `covariates = [...]` list.
- protocol: build `cleverly.StudyProtocol(...)` with my own fields instead of `replace(navigation_protocol(), …)`.
- identify: the `PointTreatment(outcome=, treatment=, adjustment=, missingness=)` column names.
- estimate: the learners in `ModelSpec`. The page suggests `HistGradientBoostingClassifier`.
- estimates: pass `float("nan")` as the truth to `line`.
- direct-effect: `intermediate="pcp_visit_7d"` and `ControlledDirectEffect(intermediate=1.0)`.
- tilt: the `direction` dict.
- sensitivity: the benchmark loop over covariates.
- generated-outcomes: `BernoulliAdjustmentOutcome(effect=..., adjustment_scale=...)`.

Gaps: the page doesn't say to drop the `truth['att']`/`truth['atc']` lines in failure-mode, or the `truth[...]` arguments in ratios and direct-effect. *(data, association, protocol, identify, estimate, estimates, direct-heading, tilt, sensitivity, generated-outcomes)*

**Q6. What not to conclude.**
- Don't report the ATE (0.183) or the risk and odds ratios as the gain from extending the offer. *(failure-reading, ratios-reading)*
- Don't read the E-value as a bound on the gain. *(evalue-reading)*
- Don't read the gap between the direct effect and the ATE as how much the visit explains. *(direct-reading)*
- Don't take the refutation checks as evidence against hidden confounding or missing-not-at-random. *(refutation-reading)*
- Don't treat one simulated sample as proof of how the method performs in general. *(interpret)*
- Don't apply this analysis unchanged to data with deaths. *(protocol-reading)*

**Q7. Why the visit is left out, and how the direct-effect analysis uses it.** One correction to the question: the page keeps the visit column in the data. It leaves it out of the *adjustment* list. The reason is that the offer partly causes the visit, so adjusting for it would remove the part of the gain that runs through the visit. *(plan, identify code comment)* The direct-effect analysis names the visit as an intermediate (`replace(design, intermediate="pcp_visit_7d")`) and models it with `intermediate_learner`. It then sets every patient's visit to yes and compares offer with no offer, using no cross-fitting. The result is 0.1153 (0.0586 to 0.1720), so the offer does more than produce the visit. *(direct-heading, direct-effect, direct-reading)*

## 3. Structure from headings alone

From the headings, the page reads like this:
1. Answer up front.
2. Define the question.
3. Look at the data.
4. Show why the naive comparison fails.
5. Set up the analysis and estimate the gain.
6. Show why the ATE is the wrong number, and give the ratio version.
7. Ask whether the offer helps beyond the visit.
8. Check the models.
9. Run two sensitivity analyses (non-response, hidden confounding).
10. Conclusions.
11. Optional deeper checks, then where to go next.

The order makes sense.

**Headings that didn't predict their content:**
- **"Set up the analysis":** I expected configuration. I got a study description that "does not change the estimate", then the identification step and its assumption table. "What the answer assumes" is buried as a subsection here, though it's one of the most important parts.
- **"The data":** it opens with imports and a seeds note.
- **"Estimate current practice and the gain":** it also holds "what current practice achieves" and the share-of-rate versions.
- **"Check the overlap and the models":** "overlap" isn't a term I know from the headings. The section also checks the direct-effect fit.
- **"Try to break the result":** the checks run on the ATE fit, not on the gain result the page reports.
- **"How strong would a confounder be on a risk-ratio scale?":** it concerns the everyone-against-no-one ratio, not the gain. The reading admits this only in the last line.
- **"The everyone-against-no-one effect as a ratio":** accurate, but it doesn't signal that this isn't the decision number.

**At a glance:** yes, it gave me the answer before any code: the gain of 0.0956 with its 95% CI, "about 10 more top-box patients per 100", what current practice already achieves, why the ATE is bigger, and the key assumptions with the most fragile one. Weak points:
- four-decimal numbers for a manager;
- the 0.1153 direct-effect figure without an interval, placed so I'd compare it with the wrong baseline;
- the fact that the data are simulated comes only at the end.
