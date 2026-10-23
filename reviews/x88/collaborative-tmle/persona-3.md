<!-- Round 3 persona review of collaborative-tmle.ipynb at cleverly-tmle 610fae1 -->

# Reader review: collaborative-tmle.ipynb (persona 3, a data scientist new to causal inference)

I read only the packet and the page.

## 1. Flags

### Blocking

| # | cell | where | quoted text | problem |
|---|---|---|---|---|
| B1 | assessment-heading, assessment-reading (with title, interpret) | prose | "## Check the fit" … "The collaborative treatment models separate offered from other patients poorly (AUC 0.52 and 0.58), since they never see staffing." | The page says more than once that collaborative TMLE "needs its success model to be right" (title, interpret). The section called "Check the fit" never tells me how to check that. It reports the outcome model's AUC (0.77) but does not say whether 0.77 means the model is right enough. It also does not say whether a treatment-model AUC of 0.52 is a problem or exactly what the method intends. I cannot tell my manager whether the key assumption looks OK. |
| B2 | collaborative-reading | prose | "so a large gap warns of a wrong one; then prefer standard TMLE with flexible models. … the gap stayed below 0.038 on 95% of draws. That cut-off holds only for this design" | The page gives the one practical test for a wrong outcome model, then says its cut-off does not carry over to other data. On my own data I would not know what counts as "large" or how to get my own cut-off. |
| B3 | collaborative-heading | prose | "When the outcome model is right, that prediction carries everything in the characteristics that matters for success." | This is the whole reason the method works, stated as a bare claim. I cannot explain in plain words why predicting the offer from predicted success removes confounding, or why it is safe to stop "seeing" staffing. |
| B4 | interpret (with sensitivity-heading, sensitivity-reading) | prose | "`cleverly` groups standard errors only for standard TMLE" / "`cleverly` computes this bound only for standard TMLE" / "it is a rough guide for the collaborative one" | The number for the sponsor is the collaborative estimate (9 to 20 points). Yet the page says that interval may be too narrow because of day clustering, which cleverly cannot fix for collaborative TMLE, and that the confounder bound covers only the standard estimate. I don't know which interval to give my manager, or how to defend reporting the method with fewer checks. |
| B5 | sensitivity code, sensitivity output, sensitivity-reading | code + output + prose | `staffing_share = staffing.cf_d / (1 + staffing.cf_d)` and "Staffing's row reads its weight-side gain of 0.93 as a share, giving -0.203. At its actual share, 0.48, the limit is 0.028" | The library prints a staffing row (limits [-0.2033, 0.5267]) that the page then says misreads its own input. The page fixes it with a hand conversion. I can't tell which staffing number is real, or whether I must apply this conversion to every benchmark on my own data (readiness's row was left unconverted). |
| B6 | sensitivity-heading | prose | "On the weight side (`cf_d`), it is the share of the weights' overall size (their mean square, `nu^2`) that only the confounder adds" | I cannot turn this into anything intuitive, and the reading leans on it ("weight-side strength of 0.058, about 1.3 times readiness's 0.045"). I can repeat the headline, that a factor a bit more tied to the offer than readiness erases the lower limit, but I could not explain what the strength means if asked. |
| B7 | stress-intro, stress-reading | prose + output | "The function is named for confounding, but with an offer given to about half the patients it can only mislabel" / "a scale that does not match the grid's. For how strong a missing confounder would need to be, read the bound" | The purpose of this step is unclear. The page runs a confounding stress test, says it doesn't test confounding here, prints a calibration table it says can't be compared with the grid, and sends me back to an earlier section. I don't know what conclusion to take from it, or whether to run it on my own data. |
| B8 | title ("At a glance") | prose | "A missing confounder as tied to success as patient readiness, and a little more to the offer, could pull the lower limit of a bound on the standard estimate to zero." | This is the caveat a manager hears first. It uses "confounder" (defined only in the next cell) and "lower limit of a bound" before either is explained, and it is about the *standard* estimate while the headline is the collaborative one. |

### Tells

| # | cell | where | quoted text | tells-table row |
|---|---|---|---|---|
| T1 | data-reading; sensitivity-reading; generated-reading; failure-reading | prose | "The true success rate would be 0.4407 with no offers (`ey0`) and 0.5593 … so the true effect is 0.1186"; sensitivity-reading gives about ten numbers in a row (0.122, 0.080, 0.092, 0.013, 0.058, 0.045, 0.93, -0.203, 0.48, 0.028, 0.0074); "(`se_ratio`, 0.9735 and 1.023) … (`coverage`, 0.94 and 0.95)" | output restated digit by digit |
| T2 | collaborative-heading, collaborative code comment, method-evidence | prose + code | "reports an interval for collaborative TMLE only with the pair `ParametricOutcome` and `ParametricMechanism`" / "# Keep this pair of models to get an interval." / "`cleverly` reports an estimate alone" | repeated defensive caveats (said three times) |
| T3 | sensitivity-heading, sensitivity-reading, interpret, title | prose | "only for standard TMLE" / "The thin margin covers only the standard estimate" / "On the bound for the standard estimate" / "a bound on the standard estimate" | repeated defensive caveats (four times) |
| T4 | stress-intro | prose | "as the reading below explains" | narration of the page |
| T5 | sensitivity-heading, evalue-intro | prose | "The code measures each recorded characteristic's strengths…" / "The code converts each fit's two success rates…" | narration of the page (mild) |
| T6 | evalue output; collaborative-reading | output + prose | "No calibration covers this configuration, so the numbers are descriptive" / "holds only for this design" | abstract vocabulary ("configuration", "calibration", "design") |
| T7 | generated-reading | prose | "This shows that each method recovers a known effect on these patients…" | summary closer (it partly restates the numbers just given) |

### Minor

| # | cell | where | quoted text | problem |
|---|---|---|---|---|
| M1 | identify output, identify-reading | output | "identified by explicit-adjustment", "almost surely", "required nuisances" | "explicit-adjustment" and "almost surely" get no plain meaning. "nuisances" is glossed only as "helper models". |
| M2 | tmle output, tmle-reading | output | "propensity truncated to [0.01765, 0.9823]"; "fluctuation: logistic (iterative)"; "folds e36af2092414a1d7" | The page doesn't say why the cap is 0.01765. "names the form of the correction step" tells me nothing I can use. The folds hash is never explained, even though cross-fitting is off. |
| M3 | protocol-reading | prose | "The changed fields are the outcome (a death before day 30 counts as unsuccessful)" | The death rule is set in `intercurrent_event_handling`, not `outcome`, so this conflates two fields. "composite strategy" in the code is never defined. |
| M4 | protocol | code | `program = navigation_protocol()` | For my own study I have no `navigation_protocol()`. The comment lists ten fields but gives no example of building one from scratch. |
| M5 | refutation Details, sensitivity Details, method-evidence | prose | "`reviews/notebook-review/probes/collaborative-tmle-refuters/probe.log`" (and two other probe paths) | Evidence points to internal paths I can't open or check. |
| M6 | generated output, generated-reading | output | "bias 0.0547 in (-0.0433, 0.1527), band (-0.2, 0.2)"; "level L2"; `test.rung` | The interval in parentheses is never explained. The page doesn't say what other levels exist. "rung" in the code is library vocabulary. |
| M7 | evalue output, evalue-reading | output + prose | "limit: No calibration covers…" (printed for collaborative only); "The E-value is not a bound on the bias" | It's unclear why only one fit prints the note. Saying what the E-value *is not* leaves me unsure what it is for. |
| M8 | method-evidence | prose | "(`greedy` and the selector strategies)" | Names that are never explained. |
| M9 | sensitivity output, sensitivity Details | output | "one-sided 95% limits [0.0130, 0.3120]" | Two "one-sided" limits shown as one bracket. The meaning appears only in the Details ("lower end of a one-sided 95% interval below and the upper end of one above"). |
| M10 | generated-reading | prose | "0.9735 and 1.023" | The rounding differs within one sentence. |
| M11 | sensitivity Details | prose | "second moment of the Riesz representer", "`rho = 1`" | Unexplained terms, though inside a Details block. |
| M12 | failure-reading | prose | "Its standard error is 0.815 times standard TMLE's." | The section ends without saying what this means for the decision. Is the standard estimate untrustworthy, or just noisier? |
| M13 | setup | code | `from numpy.polynomial.hermite_e import hermegauss` | It is unclear why this import is needed until the Details block in a later cell. |

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
How much the share of patients with a successful 30-day transition home would change if every eligible patient got the navigation offer, compared with no one: the ATE, a difference in success rates. (title, plan)

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering navigation to everyone would raise successful transitions by about 15 percentage points, with a 95% interval of 9 to 20 points (collaborative TMLE, 0.148, 0.093 to 0.204). Standard TMLE gives 0.163 (0.095 to 0.231). The interval covers sampling variation only. It may be too narrow, because patients discharged on the same day share staffing. The data are simulated, and the true effect is 0.119. (title, collaborative-reading, tmle-reading, interpret)

**Q3. Why is the simple comparison wrong here?**
Navigators offered the program more often to readier patients, who succeed more anyway (mean readiness 0.217 against -0.171). The raw 0.183 difference therefore mixes the offer's effect with readiness and overstates the true 0.119. (association-reading, plan)

**Q4. What must be true for the answer to be trusted, and which of those conditions can the data not check?**
- **No unmeasured confounding:** the recorded characteristics capture every common cause of the offer and success. The data cannot check this. (identify-reading, interpret, refutation-heading: "None can detect a missing confounder")
- **Consistency and no interference:** these rest on judgment, not data. (identify-reading)
- **Overlap (positivity):** the data can partly check it. (identify-reading)
- **A right outcome model** for collaborative TMLE. The page calls this untestable; the estimate gap is only a warning sign. (interpret, collaborative-reading)
- **Independent patients:** this is violated by same-day staffing, and there is no day column. (interpret)

**Q5. Which lines would you change to run this on your own data?**
- data cell: replace `frame = draw_discharges(...)` with my own load, and drop every line that uses `truth`, including the `truth` prints in the association and collaborative cells.
- association cell: the `covariates` list.
- identify cell: the `outcome=` and `treatment=` names.
- protocol cell: build my own `StudyProtocol` with the ten fields.
- tmle cell: choose `outcome_model`, and use `CrossFitting(n_folds=5)` with flexible learners.
- collaborative cell: keep the `ParametricOutcome`/`ParametricMechanism` pair to get an interval.
- sensitivity cell: set `readiness, staffing = records[...]` to my strongest outcome confounder and strongest treatment predictor.
- generated cell: set `intercept` and `effect`.
- If clustered, standard TMLE only: `PointTreatment(cluster=...)` (interpret).

The cells are data, association, identify, protocol, tmle, collaborative, sensitivity, generated and interpret. The page does not say whether the `staffing_share` conversion applies to my own benchmarks (B5).

**Q6. What should you not conclude from this page?**
- That the effect is causal no matter what was left unmeasured; the refutation checks cannot detect a missing confounder. (refutation-heading, interpret)
- That a small gap between the estimates proves the outcome model right. (collaborative-reading)
- That the interval accounts for same-day clustering. (interpret)
- That the confounder bound covers the collaborative estimate. (sensitivity-reading)
- That the stress grid measures confounding strength. (stress-reading)
- That an E-value of 2.14 is large for these data. (evalue-reading)

The page has no single "do not conclude" statement; I had to gather these from six cells.

**Q7. Why does the page keep navigator_staffing in the adjustment, what does keeping it do to standard TMLE, and when would you choose collaborative TMLE over standard TMLE on your own data?**
- **Why keep it:** low staffing can mean a rushed discharge, so a path from staffing to success cannot be ruled out. Adjusting is valid either way: without that path it only costs precision, and with it, dropping staffing would bias the estimate. (plan, protocol)
- **Effect on standard TMLE:** staffing strongly predicts the offer. In standard TMLE about 14% of predicted offer probabilities fall below 0.1 or above 0.9, the largest weight is 29.8, and the offered group's effective sample size share is 0.45. Its standard error is larger (collaborative is 0.815 of it), and in 2,000 simulated draws its interval covered the truth 93% of the time. (failure-mode output, failure-reading, method-evidence)
- **When to choose collaborative TMLE:** when a variable strongly predicts treatment but barely predicts the outcome, and I trust my outcome model (with the parametric pair, to get an interval). If the outcome model is what I trust least, or the two estimates differ a lot, use standard TMLE with flexible models. (collaborative-heading, collaborative-reading, where-next, title)

The page gives me no way to decide "trust" or "a lot" on my own data (B1, B2).

## 3. Structure from the headings

The page runs: Collaborative TMLE (title) → At a glance → The question → The data → Why a simple comparison misleads → Set up the analysis → Estimate with standard TMLE → Estimate with collaborative TMLE → What staffing does to each treatment model → Check the fit → Try to break the result → What if a confounder is missing? → What we can and can't conclude → Go deeper (How we know the method works; Test the method on an outcome with a known effect; How strong would a confounder be on a risk-ratio scale?; Mislabel offers and outcomes on purpose) → Where to go next.

From the headings alone I'd describe it as: question, data, naive answer, two estimates, why they differ, checks, sensitivity, conclusion, extras. That is a clear arc.

Headings that did not predict their content:
- **"Check the fit":** I expected a check that the outcome model is right. It reports automatic checks and AUCs and never says whether they pass the assumption that matters (B1).
- **"Set up the analysis":** it also contains the identification step (the list of assumptions), which has no heading of its own. That list is the key content of the step, and it is easy to skip.
- **"Mislabel offers and outcomes on purpose":** the heading is accurate, but the section never says why I would want to do this, and it then disowns its own output (B7).
- **"Go deeper":** too generic to tell which of the four subsections matter for my decision.

**Did "At a glance" give the answer before any code?** Yes. It gives the question, 0.148 (about 15 points, 0.093 to 0.204), the standard TMLE and naive comparisons, the simulated truth, and the main caveats. Its final sentence, on the missing-confounder bound, is the hardest in the section to follow (B8).
