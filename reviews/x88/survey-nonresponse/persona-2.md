# Persona review, round 2: survey-nonresponse.ipynb

Reader: the data-scientist card (five years of Python, pandas, scikit-learn, regression, CIs; no
formal causal inference; never used `cleverly`; must brief a manager tomorrow). Inputs read: the
persona packet and `round2.reader.md` only.

Overall: I could brief my manager from this page. The answer is up front, the respondents-only
trap is explained in plain words, and the non-response sensitivity lands on a concrete statement
("the missing navigation scores would have to sit near the bottom of the scale"). The places that
stopped me are the headline sensitivity sentence in "At a glance", the summary's silence on the
confounding caveat that the page itself shows is serious, and "positivity" being used before it
is explained.

## 1. Flags

### Blocking

| cell | quoted text | why it stops me |
| --- | --- | --- |
| `title` | "If the missing usual-support scores match that assumption, the interval reaches zero only when the navigation patients who did not answer scored, on average, 0.688 below it, near the bottom of the scale." | "below it": grammatically "it" is "that assumption", which makes no sense; I have to reach the sensitivity section (`sensitivity-reading`) to learn it means 0.688 below their predicted mean of 0.727. "usual-support" is also not yet defined (it first appears as a treatment strategy in the `protocol` output). This is the sentence I would repeat to my manager and I cannot say it correctly from this cell alone. |
| `title` (with `bound-reading`, `interpret`) | "The main caveat is that non-responders are assumed to score like respondents ..." | The summary names only the survey assumption. The confounder section finds that a hidden factor with weight-side strength 0.17, "about half that of `discharge_risk`", pulls the lower limit to zero, and `interpret` says "A hidden factor weaker than discharge risk could overturn it." A manager briefed only from "At a glance" would not hear the second, arguably larger, caveat. |
| `identify-reading` | "The data cannot check missing at random or "no unmeasured confounding"; the overlap check below partly checks positivity." | "Positivity" is a term I need here and it is given only as `P(transition_navigation = a \| W) > 0 almost surely ...` in the output. "Response positivity" gets a plain meaning one sentence earlier, plain positivity does not. The idea arrives two sections later in `assessment-heading` ("every kind of patient needs a real chance of each option"), but under the name "overlap", so I have to connect the two myself. |

### Tell

| cell | quoted text | tells row |
| --- | --- | --- |
| `data-reading` | "The response rate is 0.763, so 949 scores are missing (`NaN`). The true average effect is 0.1466." | output restated digit by digit; all three numbers are printed directly above |
| `estimate-reading` | "The answer is in the bottom table: 0.1478, with a standard error of 0.0052 and a 95% interval of 0.1376 to 0.1581, which contains the true 0.1466." | output restated: the output already prints these four numbers twice (table and the `estimate:` lines). The pointer to the bottom table is useful; the digits are not |
| `assessment-reading` | "some patients had only a 0.038 chance of answering, and the smallest chance of an option and answering together is 0.0081. The largest weight on a respondent is 41.2 ... The calibration slopes are 0.99 and 1.00, the outcome model explains 0.74 of the score's variation" | output restated: nearly every printed number is read back, and the one judgment I need (is 41 a worrying weight?) is missing |
| `protocol-reading` | "The program counts a death before day 30 as the worst score. These simulated data have no deaths." | run of one-idea sentences, followed by a single stacked sentence ("... which this fit's response model, seeing only the offer and the baseline characteristics, does not account for") |
| `sensitivity-reading`, `estimate-heading`, `generated-outcomes-reading` | `` `gamma` = 0 ``, `` `gamma` = 4.921 ``, `` `mean drop` ``, `` `L1` ``, `` `descriptive` `` | backticks on output tokens (mild); in prose "gamma" and "level L1" would read fine |

No em dashes, bold lead-ins, boilerplate openers, or "does not conclude" checklists. The "X, not Y"
contrasts I saw (`interpret`: "This is not the effect among respondents"; `generated-outcomes-reading`)
are ones where the contrast is the point.

### Minor

| cell | quoted text | what slows me |
| --- | --- | --- |
| `association-reading` | "Navigation helps lower-risk patients more" | Asserted, not shown. Fine in a simulation, but I would want one sentence saying how I would know this with real data (or that I could not). Q7 leans on it. |
| `protocol-reading` | "so whether a score is recorded would also depend on survival, which this fit's response model ... does not account for" | Long; I had to read it twice to see that it is a caveat for real data, not a problem with this fit. |
| `identify` output | "identified by explicit-adjustment: E_W[E(...)] ..." | "explicit-adjustment" is never explained; the reading translates the formula, so this is small. |
| `estimate` output | "outcome family: gaussian; fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy)", "propensity truncated to ...; ATT/ATC to [0.025, 0.975]" | The reading says where to look but not that these header lines can be skipped. "propensity", "ATT/ATC" appear nowhere else in the main text. |
| `failure-reading` | "The shortcut also still needs missing at random, because answering depends on the offer." | I do not see why answering depending on the offer forces this; the reason is only in the Details block. |
| `failure-reading` vs its Details | "is 0.1711" (main) and "In the simulated population that target is 0.173" (Details) | Two values for "its own target" with no word on why they differ (these 3,051 respondents vs the population of respondents). |
| `assessment` code | top comment: "The arguments set up the check of "What if non-responders differ ..."" | A setting for the next section lives in this section's code; I paused to work out why. The weight block (`bounded_propensity`, `arms.index`, `frame["transition_navigation"]`, `frame["responded"]`) uses column names I would change, without a hint. |
| `assessment` output / reading | "of an option and answering, both: 0.0081" next to "caps them at 0.0095 for the offer and 0.01 for answering" and "no patient reached a cap" | 0.0081 is below both caps, so "no patient reached a cap" looks contradictory until I realise the caps apply to each chance separately. One clause would fix it. |
| `assessment` output | "PASS: the targeting step solved the estimated efficient score equation." | Unexplained; "targeting step" and "efficient score equation" are not said in plain words. |
| `bound` output / `bound-reading` | "score-side strength, cf_y    1.000" for `discharge_risk` | A strength of exactly 1 looks like a bug; the reason (clipping) is only in Details. |
| `bound-heading` | "the share of the weights' variation that only it adds" | Hard to picture; I accepted it and moved on. |
| `generated-outcomes-reading` | "The band is set for at least 400 refits, so with 10 every line prints level `L1`" | Then why run 10? The takeaway (mean estimates near truth) is there, but the step's purpose would be clearer if the page said the 10-refit run is a quick look and the 400-refit result is in Details. "bias 0.260" for a mean estimate of 0.0014 also looks alarming until the units sink in. |
| `skipped-checks` | "(declared with `observation_reads=`). Roadmap item F12 would lift that limit." | Library and contributor vocabulary on a data-scientist page; I do not know what a roadmap item is for me. |
| `evalue` output | "Chinn's log(OR) / 1.81 step ...", "Row T26.continuous licenses no derived estimate for this estimate." | Internal vocabulary in the printed output; the reading explains `[experimental]`, which is enough, but the "Row T26" line is noise. |
| `evalue-reading` | "it cannot say whether 2.80 is large for this program, and the E-value is not a bound on the bias" | After this I do not know what to do with the number. A sentence on when I would report it (only if a reviewer asks for it) would help. |

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
Whether the sponsor should offer transition navigation to every eligible patient: how much the
average 30-day transition score (0 to 1) would change if every eligible patient got the offer
versus no one, counting patients who never answer the survey (the ATE over all eligible patients).
Cells: `title`, `plan`.

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
Offering navigation to everyone would raise the average score by about 0.15 on the 0-to-1 scale,
with a 95% interval of 0.138 to 0.158, counting non-responders. The interval reflects sampling
variation only, not doubts about the assumptions. Cells: `title`, `estimate-reading`, `interpret`.

**Q3. Why is the simple comparison wrong here?**
Two reasons. Discharge teams chose who got the offer based on discharge risk and age, so offered
and non-offered patients differ before the offer (`plan`). And a quarter of scores are missing,
mostly among high-risk patients (`association`, `association-reading`); analyzing only respondents
gives 0.172, whose interval misses the true 0.147, because it averages over lower-risk patients who
gain more (`failure-reading`). The page never shows a raw offered-vs-not difference in means, so
the first reason rests on `plan` alone.

**Q4. What must be true for the answer to be trusted, and which can the data not check?**
Non-responders would have scored like respondents with the same offer and recorded characteristics
(missing at random); no unrecorded factor drives both the offer and the score (no unmeasured
confounding); every kind of patient had a real chance of each option and of answering under it
(positivity, response positivity); an offer means the same for everyone (consistency); one
patient's offer does not change another's score (no interference); and, for the interval, the
models are reasonably accurate. The data cannot check missing at random or no unmeasured
confounding; positivity is only partly checked by the overlap check. Cells: `plan`,
`identify-reading`, `estimate-reading`, `assessment-heading`, `interpret`.

**Q5. Which lines would you change to run this on your own data?**
In `data`: replace `make_missing_outcome_bounded(...)` with `pd.read_csv(...)` (NaN where the score
is missing plus a 0/1 response column), adjust `program_names`, and drop every line using `truth`.
`covariates` in `association`. In `protocol`: build `cleverly.StudyProtocol(...)` with the ten
fields, saying in `target_population` that non-responders belong and giving the MAR reason in
`assumption_rationale`. In `identify`: the column names, `covariates`, and `missingness=`. In
`estimate`: the learners and `q_bounds` to the outcome's range. In `assessment`: `gamma` and
`arm_gamma`. In `bound`: benchmark every recorded confounder. In `generated-outcomes`: `effect` and
`adjustment_scale`. Drop the simulation block in `failure-mode`. The `assessment` weight block also
hardcodes column names, without a comment saying so.

**Q6. What should you not conclude from this page?**
That the effect among respondents (0.172) is the answer; that the survey is missing at random
(nothing here shows it); that the result holds if patients can die before day 30 or if answering
depends on something recorded after the offer (e.g., contact attempts); that one simulated sample
shows how the method performs in general; that the refutation checks prove there is no bias; and
that the E-value bounds the bias. Cells: `interpret`, `refutation-reading`, `evalue-reading`.

**Q7. Why does the estimate on respondents only differ from the answer the sponsor wants, and when would the two agree?**
The respondents-only fit answers a different question: the average effect among patients like
those who answered (0.1711 here, and the fit's 0.1722 is only 0.2 standard errors from it). The
sponsor wants the average over every eligible patient (0.1466). Respondents are lower-risk patients,
and navigation helps lower-risk patients more, so averaging over them overstates the effect for
everyone. The two agree when the characteristics that predict answering do not also change the
size of the effect; here discharge risk does both. Cells: `association-reading`, `failure-mode`
output, `failure-reading`.

## 3. Structure

From the headings alone: the question at a glance → what is being asked → the data → who answers
the survey → set up the analysis → estimate the effect → what you get if you use respondents only →
check the fit → what if non-responders differ in unseen ways → what if a confounder is missing →
what we can and cannot conclude → go deeper (how we know the method works; try to break the result;
test on a score with a known effect; two checks this page cannot run; confounder strength as a
risk ratio) → where to go next. That is a sensible order for this reader.

Headings that did not predict their content:

- `method-evidence` "How we know the method works": the section mostly says that no study checks
  this configuration and that the later checks are descriptive. "How far the method's evidence
  reaches" would match what is there.
- `assessment-heading` "Check the fit": predicts the overlap and model checks, but the code also
  configures the non-response sensitivity analysis for the next section.
- `setup-heading` "The data": opens with seeds and a version print before any data; minor.

"At a glance" gave the answer before any code: yes. The effect, its interval, the respondents-only
contrast, the main caveat, and the sensitivity threshold all appear in `title` before the first
code cell. Its gaps are the unclear "0.688 below it" sentence and the missing confounding caveat
(both flagged blocking above).
