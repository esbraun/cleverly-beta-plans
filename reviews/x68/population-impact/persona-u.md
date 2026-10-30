# Persona review U: population-impact

Persona: a data scientist with five years of Python, pandas and scikit-learn, who knows regression,
cross-validation, intervals and p-values, has no formal causal-inference training, has never used
`cleverly`, and has to explain whether a program worked to a manager by tomorrow. I read only the
rendered page and the tells table.

## 1. Flags

### Blocking (4)

| cell | quoted text | why it blocks |
| --- | --- | --- |
| protocol (code comment) | "build the description with cleverly.StudyProtocol(target_population=..., eligibility=..., time_zero=..., treatment_strategies=..., treatment_versions=..., outcome=..., horizon=..., intercurrent_event_handling=..., interference_unit=..., assumption_rationale=...)" | I would have to fill these in for my own program. "In the order the output prints them" lets me pair `time_zero` with "Follow-up starts", but this cell never says in plain words what `treatment_versions`, `interference_unit` or `intercurrent_event_handling` should hold. "No interference" is defined only two cells later, and "intercurrent event" gets a half-definition in protocol-heading. "Composite strategy" in the code is not explained anywhere. |
| protocol-reading | "data with deaths need the death rows handled by another design before this analysis" | My real data will have deaths. The page tells me this analysis breaks, then gives no design name, link or next step. I cannot tell what to do. |
| assessment-reading | "The direct-effect fit is thinner: one patient's chance of their offer, an answer, and a visit together is 0.0045 ... so a few respondents carry large weights, which widens its interval." | This reading does not tell me whether 0.0045 is acceptable or whether I should do something about it. The previous sentence says an attention flag or a FAIL means "fixing the models or the data", and neither one fired. So is "thinner" a warning or not? I would not know what to tell the manager about the 0.1153. |
| sensitivity / sensitivity-reading | "on the weight side (`cf_d`), how much it changes the correction weights, roughly how strongly it tracks who gets the offer beyond the recorded characteristics" ... "would erase the gain with a weight-side strength of only 0.016" | `cf_y` reads like a partial R², so I can follow it. `cf_d` gets no plain scale: I cannot say what 0.016 or 0.047 means in words, so I cannot repeat the page's main robustness claim to a manager. The Details block defines it via "the second moment of the Riesz representer", which does not help me. |

### Tell

| cell | quoted text | tells-table row |
| --- | --- | --- |
| at-a-glance (title cell) | "from 0.5756 under current practice to about 0.67, a gain of 0.0956 (95% confidence interval 0.0739 to 0.1173) ... 0.0872 ... 0.1828 ... 0.1153 (interval 0.0586 to 0.1720), against the ATE's 0.1828" | output restated digit by digit. For a manager summary, two-decimal rounding and one interval would carry it. |
| failure-reading | "The ATE, 0.1828, splits into ... (0.0872) and ... (0.0956), which add up to 0.1828. Its interval, 0.1452 to 0.2203, misses the true gain of 0.0799. Only the 0.563 ... (true effects 0.1412 against 0.1957)" | output restated digit by digit (ten numbers re-typed from the output just above) |
| ratios-reading | "1.3742 times as likely ... (interval 1.2846 to 1.4700). The odds ratio, 2.1379" | output restated digit by digit |
| data, failure-mode, data-heading, at-a-glance | "true values, known only because the data are simulated", "Real data have no truth: drop the lines...", "real data never give you", "The data are simulated, so we know the true gain" | repeated defensive caveats. The simulated-truth caveat comes four or five times. |
| plan | "The graph shows what we assume causes what." | narration of the page (mild, because it does define the graph's role for a newcomer) |
| association-reading, estimates-reading area, method-evidence, assessment-reading, evalue-reading | "It compares offered with not offered, not everyone with today"; "though not with these models"; "means the estimator is checked, not this exact setup"; "The caps apply to each model, not to this product"; "it is not a bound on the gain over current practice" | the "X, not Y" contrast as a habit. Each one is defensible on its own, but five on one page reads as a pattern. |
| tilt-heading, sensitivity-heading | "(`missingness_tilt`) ... `gamma` ... `exp(gamma)`"; "(`CounterfactualMean(treatment=1)`) ... (`cf_y`) ... (`cf_d`) ... (`benchmark`, `omitted_confounding`)" | backticks on every output token (these two paragraphs are dense with code spans) |
| assessment-reading | "The direct-effect fit is thinner" | abstract vocabulary ("thinner" stands in for "has some patients with very small chances") |

### Minor

| cell | quoted text | issue |
| --- | --- | --- |
| plan | "The gain is minus the PAR with `reference=1`, and what current practice achieves is the PAR with `reference=0`." | The sign flip is explained, but I had to read it three times. Every later `line(..., -1.0)` call depends on it. |
| at-a-glance | "would still raise the share by 0.1153 ... against the ATE's 0.1828 when the visit follows the offer" | Putting the two numbers side by side invites me to read the gap as "the share the visit explains". The direct-reading says not to do that, but the summary does not. |
| estimates | `PopulationAttributableFraction`, `paf` | "Attributable fraction" is never named in plain words. Only the print label "as a share of today's rate" tells me what it is. |
| identify-reading | "rest on the [shared study design](index.md#the-shared-study-design)" | The argument for two conditions lives on another page. |
| identify output | "9 other methods cannot estimate this question; the full summary says why." | I don't know whether I should care. |
| data (comment) | "pass float("nan") as the true value to the `line` helper defined below" | With my own data, about a dozen `line` calls across five cells reference `truth[...]`, plus the ATT/ATC prints. The hint sits in one place. |
| association | `rates[1.0]`, `rates[0.0]` | This assumes my treatment column is coded as floats 0.0/1.0. |
| direct-effect heading | "`cleverly` does not cross-fit this fit with missing outcomes" | This is a library limitation stated as a reason. I accept it but would want to know whether it matters for the interval. |
| direct-reading | "Holding the visit at no could give another answer" | It leaves me unsure whether I should also run that, and what I would tell the manager if it differed. |
| tilt-reading | "an odds factor of 7.03 in both directions" | "Both directions" at once is hard to picture. It took the heading's example sentence to decode it. |
| method-evidence | "CV-TMLE is the cross-fitted TMLE used here." | The table uses it before this sentence defines it. |
| generated-outcomes-reading | "The bias is printed in units of the spread of the refit estimates ... The `dummy_outcome` interval only just excludes 0 ... ten refits are too few to call that a bias." | Standardized bias 0.624 sounds large to me. The page asks me to ignore an interval that excludes zero, which feels like explaining away a result. |
| generated-outcomes (code) | `check.rung` | Library vocabulary ("rung") in the code, though the reading translates it as "level". |
| sensitivity (Details) | "second moment of the Riesz representer", "`rho = 1`" | Fine for a Details block, but nothing outside it replaces this. |
| protocol-heading | "an event after the offer that changes the outcome, which the output calls an intercurrent event" | "changes the outcome" is vague: does it change the value, or whether it is recorded? |

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
Should the hospital extend the navigation offer from the patients discharge teams choose today to
every eligible patient? What would that add to the 30-day top-box rate over current practice,
counting non-responders? Secondary questions: what current practice already achieves over offering
no one, and whether the offer still helps if every patient got a 7-day primary-care visit.
(title "At a glance", plan, interpret)

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering navigation to everyone would raise the top-box rate from about 58% to about 67%, roughly
10 more top-box patients per 100 (95% interval about 7 to 12 more per 100). Current practice
already captures about 9 per 100 over offering no one. (title, estimates, interpret)

**Q3. Why is the simple comparison wrong here?**
The raw offered-vs-not gap (0.124) among respondents answers neither question for three reasons:
- It compares offered with not-offered patients, not everyone-offered with today.
- Offered patients had a higher discharge risk, which lowers the top-box chance.
- It uses only respondents, and high-risk patients answer less often, so the respondent rate
  (0.5869) overstates today's rate.

The ATE (0.183) is also the wrong number, because it counts the gain current practice already
collects. (association-reading, failure-reading)

**Q4. What must be true for the answer to be trusted, and which conditions can the data not check?**
The identify output lists the conditions: well-defined treatment, no interference, no hidden
confounding, overlap, outcome missing at random, a chance of a recorded outcome, and a chance of the
offer and an answer together. The data cannot check well-defined treatment, no interference, no
hidden confounding, or missing at random. The two positivity-type conditions are only partly
checkable, through the "Check the overlap and the models" probes. The interval also needs large
samples and reasonably accurate models. The direct effect adds three conditions: a real chance of a
visit, no unrecorded visit-outcome confounder, and response not depending on the visit. The
untestable conditions are probed only by sensitivity analyses: it would take a missing-at-random
departure with odds factor 7.03, or a strong hidden outcome cause. (identify, identify-reading,
estimate-reading, direct-heading, tilt-reading, sensitivity-reading, interpret)

**Q5. Which lines would you change to run this on your own data?**
- data: replace `make_population_impact(...)` with loading my frame (NaN outcome where missing, a
  0/1 response column), and drop the truth prints.
- association: the `covariates` list.
- protocol: build my own `StudyProtocol(...)` in place of `navigation_protocol()`/`replace`.
- identify: the column names in `PointTreatment(...)`.
- estimate: the learners (a flexible classifier such as `HistGradientBoostingClassifier` for real
  data).
- `line(...)` calls: pass `float("nan")` as the truth.
- failure-mode: drop the truth lines.
- direct-effect: the intermediate column.
- tilt: `direction`/`arm_gamma`.
- sensitivity: benchmark against all my confounders.
- generated-outcomes: `effect` and `adjustment_scale`.

(data, association, protocol, identify, estimate, failure-mode, direct-effect, tilt, sensitivity,
generated-outcomes comments)

**Q6. What should you not conclude from this page?**
- Do not report the ATE (or the risk/odds ratios, or the E-value) as the gain from extending the
  offer: they compare everyone with no one.
- Do not read the ATE-minus-direct-effect gap as how much the visit explains.
- Do not treat the refutation and generated-outcome checks as evidence against hidden confounding
  or non-random missingness.
- Do not take "supported" as validation of this exact model setup.
- Do not take one simulated sample as showing how the method performs in general.
- Do not apply the analysis as is to data with deaths before day 30.

(failure-reading, ratios-reading, evalue-reading, direct-reading, refutation-reading,
method-evidence, interpret, protocol-reading)

**Q7. Why does the page leave the 7-day visit out of the data for the gain, and how does the direct-effect analysis use it instead?**
The visit stays in the data frame but is left out of the adjustment list for the gain. The offer
partly causes the visit, so adjusting for it would remove the part of the gain that runs through
the visit. The direct-effect analysis names the visit as an intermediate
(`replace(design, intermediate="pcp_visit_7d")`), models it with `intermediate_learner`, and uses
`ControlledDirectEffect(intermediate=1.0, ...)` to set every patient's visit to yes before
comparing offer with no offer. The result is 0.1153 (0.0586 to 0.1720). (plan, identify comment,
direct-heading, direct-effect, direct-reading)

## 3. Structure from the headings

From the headings alone, the page runs as follows:
1. Title: what offering everyone would add over current practice.
2. At a glance.
3. The question.
4. The data.
5. Why a simple comparison misleads.
6. Set up the analysis (with a subheading on what the answer assumes).
7. Estimate current practice and the gain.
8. Why the average effect overstates the gain.
9. The everyone-against-no-one effect as a ratio.
10. Does the offer help beyond the 7-day visit?
11. Check the overlap and the models.
12. What if non-responders differ in ways we can't see?
13. What if a confounder is missing?
14. What we can and can't conclude.
15. Go deeper, with five subheadings: how we know the method works, try to break the result, test
    on an outcome with a known effect, the E-value, and two checks this page cannot run.
16. Where to go next.

That is a clear story arc: the answer, the setup, the main estimate, the wrong number, the
secondary question, the checks, the conclusion, then extras.

Headings that did not predict their content:
- "The data" also holds the setup/imports cell and a version note before any data appears.
- "Set up the analysis" covers both the study description and the `identify` step that lists the
  assumptions. The second part has no heading of its own, only "What the answer assumes" after
  the output.
- "Check the overlap and the models" also checks the direct-effect fit. Its reading contains the
  unresolved 0.0045 concern, which the heading does not signal.

The other headings predicted their content.

"At a glance" did give me the answer before any code: a gain of about 0.096 (0.074 to 0.117), what
current practice achieves, why the ATE is wrong, the direct effect, and the key fragile assumption.
Its main weakness is that it restates many four-decimal numbers. It also sets the direct effect
beside the ATE without the caveat about reading the gap.
