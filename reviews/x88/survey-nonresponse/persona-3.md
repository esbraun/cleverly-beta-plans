# Persona review, round 3: survey-nonresponse.ipynb

Reviewer: the data-scientist persona (five years of Python, pandas and scikit-learn; regression,
cross-validation, intervals; no formal causal inference; never used cleverly). Sources read: the
persona packet and `round3.reader.md` only.

## 1. Flags

### Blocking

| cell | quoted text | why it stops me |
| --- | --- | --- |
| assessment (output) / assessment-reading | "PASS: the targeting step solved the estimated efficient score equation." | The reading explains every other line of this output, including the VERDICT line, but says nothing about this one. "Targeting step" and "efficient score equation" are never defined in the main text. I can't tell whether this is a check I should care about or what a FAIL would mean for my manager's answer. |

I found nothing else that would actually stop me. The main path (question, answer, why the shortcut
is wrong, the two untestable assumptions, the two sensitivity checks) reads without the Details
blocks.

### Tell

| cell | quoted text | tells-table row |
| --- | --- | --- |
| refutation-reading | "the shuffled offer averages 0.0009, the noise column moves the estimate by 0.0453 standard errors, and the 70% refits spread about as much as the standard error predicts (0.0034 against 0.003417)" | output restated digit by digit; "all three behave as expected" plus one number would do |
| assessment-reading | "The calibration slopes are 0.99 and 1.00, the outcome model explains 0.74 of the score's variation, and ..." | output restated; the conclusion ("the models look well calibrated") would carry it |
| generated-outcomes, Details (400 refits) | "(-0.232, -0.03598) ... 0.00056 below the truth ... their spread, 0.004196" | output restated with mixed, over-precise digits |
| failure-reading, Details | "Its mean estimate lay 0.00043 above that target, with a Monte Carlo standard error of 0.00023." | output restated digit by digit |
| method-evidence, refutation-reading, generated-outcomes-reading, evalue-reading | "descriptive too, because their studies ... cover binary outcomes"; "None covers a fit with missing scores and a boosted outcome model, so you judge the numbers"; "every line prints level `L1`, the numbers without a pass or fail"; "no validation study covers this conversion for this kind of fit" | repeated defensive caveat: the same "no study covers this, so no verdict" point made four times; say it once (method-evidence does it best) |
| failure-heading, assessment-heading, bound-heading | "The code puts it beside the full fit"; "The code prints the smallest chances, the largest weight ..."; "The code compares a confounder as strong as each recorded characteristic" | narration of the page; the code and its print labels already say this |
| generated-outcomes-heading | "A missing score stays missing. `dummy_outcome` simulates ... `simulated_outcome` simulates ... `plasmode` also resamples ..." | run of one-idea sentences; the paragraph is eight sentences (the guide caps at six) |

### Minor

| cell | quoted text | what slows me down |
| --- | --- | --- |
| at-a-glance | "would have to score, on average, 0.688 below that prediction before the interval reaches zero, if the other non-responders score as predicted" | "that prediction" and "the other non-responders" make me reread; saying "below the 0.727 the model predicts for them" and "if the usual-support non-responders score as predicted" would land first time |
| association-reading | "Navigation helps lower-risk patients more" | Stated as a fact, and the whole respondents-vs-everyone argument (Q7) hangs on it, but the page never shows it. The only support is indirect (0.1711 vs 0.1466 in failure-mode). One sentence ("the simulation is built that way; in real data you'd check it by ...") would do. |
| estimate (output) | "fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy)", "propensity truncated to [0.009532, 0.9905]; ATT/ATC to [0.025, 0.975]", "P(Delta=1\|A,W) truncated" | The reading tells me the answer is in the bottom table, which helps, but it never says the header lines can be skipped. "Propensity" and "ATT/ATC" are never defined in the main text. |
| failure-mode (code, output) | "complete cases only", "complete-case target" | The heading and the reading say "respondents only"; the code and output say "complete case". Same thing, two names. |
| failure-reading | "The shortcut also still needs missing at random, because answering depends on the offer." | Why does that follow? The reason ("it conditions on answering") is only in Details. |
| failure-reading, Details | "In the simulated population that target is 0.173." | The main text gave 0.1711 as "its own target". Two numbers for "that target" with no word on why they differ (sample vs population). |
| assessment-heading | "This is the overlap check." | "Overlap" is not defined; the next sentences explain the idea, so lead with them. |
| assessment (code) | `include_retargets=True` | No hint what it does or whether I'd change it. The rest of the arguments are explained in the comment. |
| assessment (code) | the sensitivity `arguments={...}` block | It configures the *next* section's check inside "Check the fit"; the comment says so, but it is surprising there. |
| sensitivity (code) | `nonresponse = ...`, `ci_mean_shift = ci_move / nonresponse` | The arithmetic that turns gamma into "mean drop" is opaque in the main path; only the Details block explains the division. A one-line comment would do. |
| sensitivity-reading | whole paragraph | Seven sentences, over the six-sentence limit. |
| bound-heading | "the share of the variation in the correction weights that only it adds" | Defined, but hard to picture for `cf_d`; I'd accept it with the "joint strength over the offer and response models" phrase from Details pulled up. |
| interpret | "It also assumes an offer means the same for everyone" | "It" is ambiguous after a sentence about a hidden factor. |
| skipped-checks | "(declared with `observation_reads=`). Roadmap item [F12] ..." | Contributor-facing detail on a data-scientist page. |
| evalue (output) | "experimental: Row T26.continuous licenses no derived estimate for this estimate." | Library-internal vocabulary. The reading's explanation of `[experimental]` covers the gist, so not blocking. |
| method-evidence | "The checks of "Try to break the result" give no pass or fail" | Forward reference to a section I haven't read yet. |

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
Whether the sponsor should offer transition navigation to every eligible patient. More exactly: how
much the average 30-day transition score (0 to 1) would change if every eligible patient got the
offer compared with no one, counting the patients who never answer the survey (the ATE).
Cells: at-a-glance, plan.

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering navigation to everyone would raise the average transition score by about 0.15 on the 0-to-1
scale (95% interval 0.138 to 0.158). The interval reflects sampling variation only. It rests on two
assumptions the data can't check (see Q4). Cells: at-a-glance, estimate, interpret.

**Q3. Why is the simple comparison wrong here?**
There are two reasons. First, discharge teams chose who got the offer based on discharge risk and
age, so a raw comparison of offered and not-offered patients mixes the offer with those
characteristics. The fit adjusts for them. Second, the shortcut of analysing only respondents
answers a different question. Non-responders had much higher discharge risk, and navigation helps
lower-risk patients more, so the respondents-only fit (0.172) overstates the effect for all patients
and its interval misses the truth (0.147). Cells: plan, association-reading, failure-mode,
failure-reading.

**Q4. What must be true for the answer to be trusted, and which of those conditions can the data not check?**
- Missing at random: non-responders would have scored like respondents with the same offer and
  characteristics. Not checkable.
- No unmeasured confounding: nothing unrecorded drove both the offer and the score. Not checkable.
- Positivity, for both the offer and answering: every kind of patient had a real chance of each
  option and of answering under it. Partly checked in "Check the fit" (smallest chances 0.166 and
  0.038, no patient at a cap, largest weight 41.2).
- Consistency (an offer means the same plan) and no interference: these rest on the study design.
- The models must be reasonably accurate, and the sample large, for the interval to be valid.

Cells: at-a-glance, plan, identify-reading, estimate-reading, assessment-reading, interpret.

**Q5. Which lines would you change to run this on your own data?**
- data: replace `make_missing_outcome_bounded(...)` with my own load (NaN where the outcome is
  missing, plus a 0/1 response column), change `program_names`, and drop every `truth` line.
- association: the `covariates` list.
- protocol: build `cleverly.StudyProtocol(...)` with its ten fields instead of
  `navigation_protocol()`. Say in `target_population` that non-responders belong to it, and give
  the missing-at-random rationale.
- identify: the outcome, treatment and `missingness=` column names.
- estimate: the learners (a flexible treatment and response learner with real data) and `q_bounds`
  set to my outcome's range.
- failure-mode: drop the simulation-only block.
- assessment: `gamma` and `arm_gamma`.
- bound: benchmark every recorded confounder.
- generated-outcomes: `effect` and `adjustment_scale`.

Cells: data, association, protocol, identify, estimate, failure-mode, assessment, bound,
generated-outcomes.

**Q6. What should you not conclude from this page?**
- That 0.172 (the respondents-only figure) is the effect for the population.
- That the survey is missing at random. Nothing here shows it.
- That the fit handles deaths before day 30, or response that depends on something after the offer
  (such as contact attempts). The response model doesn't see these.
- That one simulated sample shows how the method performs in general.
- That the refutation checks rule out a hidden confounder or non-random missingness. They can't
  detect either.
- That the E-value is a bound on the bias, or that 2.80 is "large" for this program.
- That the model checks prove the models right.

Cells: interpret, protocol-reading, refutation-reading, evalue-reading, assessment-reading.

**Q7. Why does the estimate on respondents only differ from the answer the sponsor wants, and when would the two agree?**
The respondents-only fit estimates the average effect among patients like those who answered (its
own target, 0.1711, which it hits within 0.2 standard errors). The sponsor wants the average over
every eligible patient (0.1466). Respondents are lower-risk, and lower-risk patients gain more from
navigation, so the respondents' average effect is higher. The trouble is the target, not noise. The
two agree when the characteristics that predict answering do not also change the size of the
effect. Here discharge risk does both. Even then, the shortcut still needs missing at random,
because answering depends on the offer. Cells: at-a-glance, association-reading, failure-mode,
failure-reading (Details: failure-reading block for the formal targets).

## 3. Structure

From the headings alone, the page reads as follows. The title promises a question about missing
survey outcomes. "At a glance" gives the answer, then the page goes through the question, the data,
and who answers the survey. It sets up and runs the estimate, shows what the respondents-only
shortcut gets, and checks the fit. Two what-if sections cover non-responders who differ unseen and a
missing confounder, followed by what we can and can't conclude. A "Go deeper" block holds the
method's evidence, refutation checks, a known-effect test, two checks that can't run, and an
E-value, and the page ends with where to go next. That is a sensible order for my manager
deadline: the main path ends at "What we can and can't conclude", and everything after it is
optional.

Headings that did not predict their content:
- **How we know the method works** (method-evidence): it mostly says what is *not* validated for
  this fit (no study with this outcome model, refutation and bounds descriptive only). Something
  like "How much evidence backs this method" would predict it.
- **Check the fit** (assessment): partly. It also configures the arguments for the next section's
  non-response sensitivity check, which the heading does not suggest.
- **The data** (setup): minor. It opens on imports and a version print. The data arrive in the
  next cell, which has no heading of its own.

Did "At a glance" give the answer before any code? **Yes.** The second paragraph gives the effect
(0.148, 95% CI 0.138 to 0.158), the respondents-only contrast (0.172) and why it differs. The third
paragraph names both untestable assumptions with a sensitivity number for each. All of this comes
before the first code cell. My only complaint is the clumsy 0.688 sentence (see minor flags).
