# Persona review, round 1: survey-nonresponse.ipynb

Reader: the data-scientist card (five years of Python, pandas, and scikit-learn; regression, CV,
CIs, p-values; no formal causal inference; never used `cleverly`; must explain the result to a
manager tomorrow). I skimmed, read the code, and read the first lines after each output.

## 1. Flags

### Blocking

| cell | quoted text | why it stops me |
| --- | --- | --- |
| assessment-reading | "the chance of a given option and answering falls to 0.0081 for some patient, a value that also counts each patient's other option" | I cannot parse "also counts each patient's other option". I also cannot tell whether 0.038, 0.0081, or a weight of 81.8 is fine, borderline, or bad. "The response model is the thinner part" suggests worry, but the paragraph never says whether to act on it or what I would do on my own data if it were worse. |
| assessment (code) and sensitivity (code) | `"gamma": (0.0, 1.0, 2.0, 4.0, 8.0)`, `"arm_gamma": {0: 0.0, 1: -1.0}` | These lines decide which departure is tested, but nothing says whether I keep them for my data. The `-1.0` that, combined with a positive `gamma`, *lowers* scores is explained only in a collapsed Details block. On my own data I would not know whether to flip the arm, change the multiplier, or widen the grid. Every other code cell gives a "for your own data" hint. These two don't. |
| bound-heading | "on the weight side (`cf_d`), the share of the variation in the patients' weights that only it adds. Here the weights cover both the offer and answering." | I need this term to read "weight-side strength of 0.17" in the conclusion, and I can't map "share of the variation in the weights" onto anything I could put in front of program staff. The output also prints `gain 1.272`, and only the Details block explains "gain" and why `cf_y` reads exactly 1.000. |

### Tell

| cell | quoted text | tells-table row |
| --- | --- | --- |
| assessment-reading | "The offer model's probability closest to 0 or 1 is 0.166. ... 0.038 ... 0.0081 ... 81.8 ... The calibration slopes are 0.99 and 1.00, and the outcome model explains 0.74" | output restated number by number. Give the conclusion and the one number that carries it (probably the 81.8 weight). |
| refutation-reading | "The noise column moves the estimate by 0.0453 standard errors, and the 70% refits spread by 0.0034 against 0.003417 predicted (a ratio of 0.9994)" | output restated digit by digit |
| generated-outcomes-reading | "0.0014 against 0, and 0.1035 and 0.1028 against 0.1029" | output restated (milder, but it is the pattern again) |
| identify-reading, assessment-reading, refutation-heading, interpret, at-a-glance | "The data cannot check missing at random" / "they say nothing about missing at random or a missing confounder" / "None can detect a missing confounder or a survey that is not missing at random" / "nothing here shows that the survey is missing at random" | repeated defensive caveat. It is said five times. Twice (at a glance, conclusion) is enough. |
| method-evidence, refutation-reading, generated-outcomes-reading, evalue-reading, bound Details | "descriptive", "gives no pass or fail", "`[experimental]` means that no validation study covers" | repeated caveat, the "no pass/fail here" point. Say it once in "How we know the method works" and stop repeating it. |
| plan | "Two missing arrows carry the analysis" | abstract vocabulary. Write "The analysis rests on two arrows that are not drawn". |
| failure-mode (code) | `law = missing_outcome_bounded_dgp()` | abstract vocabulary ("law") shown to the reader. `simulation = ...` would read plainly. |

### Minor

| cell | quoted text | why it slows me down |
| --- | --- | --- |
| at-a-glance | "scored, on average, 0.688 below that prediction" | "that prediction" points back to "score like respondents with the same offer and recorded characteristics". It took a reread to connect them. |
| data (code comment) | "with a missing value (NaN) wherever the outcome was not recorded" | It doesn't say that I also need a 0/1 response column, or whether `responded` must equal `outcome.notna()`. The identify cell later says "change ... the response column", so I learn it two sections later. |
| association-reading | "Navigation helps lower-risk patients more" | Stated as a fact at this point, with no evidence on the page yet (the failure section supports it indirectly). On real data I would not know this, so I'd like a word on how I would find out. |
| protocol-reading | "A real analysis would also adjust for medication burden and site, which the program's description names as common causes" | The printed protocol doesn't show these. It also leaves me unsure whether this page's fit is knowingly incomplete. |
| identify (code) | `effect.summary(protocol="fingerprint")` | What "fingerprint" means is never said. I can guess it is the ID line. |
| identify-reading | "the positivity conditions, which this page calls overlap" | The word "overlap" never appears again. The check section says "smallest chances" instead. |
| estimate (output) | "outcome family: gaussian; fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy)", "ATT/ATC to [0.025, 0.975]" | The reading points me to the bottom table, which helps. But "gaussian" for a 0-to-1 score made me wonder whether something was misconfigured. |
| assessment-heading / assessment-reading | "no patient reached the cap" | "Cap" is defined only inside the collapsed Details under the estimate. |
| assessment (code comment) | "The arguments set up the survey check of 'What if non-responders differ in ways we can't see?'" | The section that explains them comes after this cell. For one cell I am configuring something I haven't been told about. |
| failure-mode (code) | `respondent_effect = ... law.outcome_mean(...)` | Nothing says this block only works on simulated data (the data cell's "drop every line that uses `truth`" doesn't catch it). On my own data it would fail. |
| failure-reading vs failure Details vs at-a-glance | 0.1711, 0.173, 0.172 | Three nearby numbers for "the respondents' answer". The difference between this sample's target and the population target is only in Details. |
| failure-reading | "Dropping the non-responders also does not avoid the survey assumption: the shortcut still needs missing at random." | The reason is only in Details. One clause in the main text would do ("because answering depends on the offer"). |
| sensitivity-heading | "`gamma` sets how far, on the log-odds scale" | The log-odds of a 0-to-1 score is not obvious. The `mean drop` column rescues it, so this is minor. |
| sensitivity (code) | `full.nuisance.bounded_missingness(0.01)[:, full.nuisance.arms.index(1)]` | Opaque. The comment helps, but I'd copy it blind. |

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
Should the sponsor offer transition navigation to every eligible patient? Specifically, how much
would the average 30-day transition score (0 to 1) change if everyone got the offer versus no one,
counting the patients who never answered the survey. (at-a-glance, plan)

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering navigation to everyone would raise the average score by about 0.15 on the 0-to-1 scale,
and the 95% interval is 0.138 to 0.158. That interval covers sampling noise only. It assumes that
non-responders would have scored like similar respondents and that no unrecorded factor drove both
the offer and the score. (at-a-glance, estimate-reading, interpret)

**Q3. Why is the simple comparison wrong here?**
Two reasons appear on the page. Discharge teams chose who got the offer based on discharge risk and
age, so the arms differ before the offer (plan). Dropping non-responders averages over the wrong
people: respondents are lower-risk patients who gain more, so the respondents-only fit gives 0.172,
and its interval misses the true 0.147 (association-reading, failure-reading). The page never runs
an unadjusted treated-versus-untreated comparison, so the first reason is asserted from the graph
rather than shown.

**Q4. What must be true for the answer to be trusted, and which can the data not check?**
- Missing at random: non-responders would score like respondents with the same offer and
  characteristics. Not checkable.
- No unrecorded factor drives both the offer and the score. Not checkable.
- Every kind of patient had a real chance of each offer and of answering (positivity / response
  positivity). Partly checkable.
- An offer means the same plan for everyone (consistency), and one patient's offer doesn't affect
  another's score (no interference). These rest on design.
- The models are reasonably accurate (for the interval).

(plan, identify-reading, estimate-reading, interpret)

**Q5. Which lines would you change to run this on your own data?**
- data: the `make_missing_outcome_bounded` line becomes `pd.read_csv`. Adjust `program_names`,
  and drop the `truth` lines.
- association: the `covariates` list.
- protocol: build `cleverly.StudyProtocol(...)` with the ten fields. Say that non-responders
  belong to the population, and give the missing-at-random rationale.
- identify: the outcome, treatment, and response column names.
- estimate: the learners and `q_bounds`.
- bound: benchmark against every recorded confounder.
- generated-outcomes: `effect` and `adjustment_scale`.
- Unclear: whether to change `gamma` and `arm_gamma` (assessment, sensitivity). Also, the
  simulation-only `law` block in failure-mode must go, but the page doesn't say so.

(data, association, protocol, identify, estimate, bound, generated-outcomes)

**Q6. What should you not conclude from this page?**
Don't conclude these things:
- That the effect among respondents (0.172) is the answer.
- That the survey is missing at random.
- That the method's interval performs well in general from one simulated sample.
- That the fit handles deaths before day 30, or answering that depends on something recorded
  after the offer.
- That the refutation, E-value, or confounding numbers pass or fail anything. They are
  descriptive.
- That an E-value of 2.80 is large or small for this program, or that it bounds the bias.

(interpret, refutation-reading, evalue-reading, method-evidence)

**Q7. Why does the estimate on respondents only differ from the answer the sponsor wants, and when would the two agree?**
It answers a different question: the average effect among patients like those who answered.
Answering depends on discharge risk, and so does the size of the benefit. Respondents are
lower-risk and gain more from navigation, so their average (0.171 target, 0.172 estimate) sits
above the all-patient effect (0.147). The two agree only when the characteristics that predict
answering do not also change the size of the effect. (association, association-reading,
failure-mode, failure-reading, at-a-glance)

## 3. Structure

From the headings alone:
1. Missing outcomes (title)
2. At a glance
3. The question
4. The data
5. Who answers the survey
6. Set up the analysis
7. Estimate the effect
8. What you get from respondents only
9. Check the fit
10. What if non-responders differ in ways we can't see?
11. What if a confounder is missing?
12. What we can and can't conclude
13. Go deeper, with five subsections: How we know the method works / Try to break the result /
    Test the method on a score with a known effect / Two checks this page cannot run / How strong
    would a confounder be on a risk-ratio scale?
14. Where to go next

The headings read as a sensible story: question, data, the non-response pattern, fit, the wrong
shortcut, checks, two sensitivity questions, conclusion, then optional depth.

Headings that did not fully predict their content:
- **The data**: its own text is only "Every fit sets its seeds". It covers the imports cell before
  the data appear. This is harmless.
- **Check the fit**: the cell also configures the non-response sensitivity analysis (`gamma`,
  `arm_gamma`) that belongs to the next section.
- **How we know the method works**: it mostly says what is *not* validated for this fit. "What the
  method's evidence covers" would predict it better.

**Did "At a glance" give the answer before any code?** Yes. It gives the question, the estimate
(0.148, 95% CI 0.138 to 0.158), why the respondents-only number (0.172) differs, the main untested
assumption, and how far that assumption would have to fail. I could brief my manager from that
section alone.
