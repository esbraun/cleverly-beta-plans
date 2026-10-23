# Persona 4 review: cross-fitting.ipynb

Reader: a data scientist with five years of Python, pandas and scikit-learn, who knows regression,
CV, CIs and p-values, but has no causal inference training and has never used cleverly. I read only
the packet and the page.

## 1. Flags

### Blocking

None. Each term I need on the main path gets a plain meaning where it first appears: confounder
(plan), potential outcome, helper models / nuisances, the four assumptions, overlap (identify-reading),
TMLE, the correction step, out-of-fold predictions (estimate-heading), calibration slope
(assessment-heading), effective sample size (assessment-reading), cf_y / cf_d / robustness value
(sensitivity-heading). Every output on the main path has a reading that says what to look at. Lines
to change for my own data are marked by comments in code.

### Tell

None that the page could easily remove. The readings quote numbers, but each number carries a
conclusion (for example "at most 0.0621 ... every lower 95% limit stays above zero"). No bold
lead-ins, no em dashes, no boilerplate openers, no not-concluded checklist, and the main text keeps
the plain condition ("valid in large samples when both models are reasonably accurate") with the
exact rate condition in Details.

### Minor

| # | cell | where | quoted text | why it slows me |
| --- | --- | --- | --- | --- |
| m1 | identify, estimate, team-clusters | code | `effect.summary(protocol="fingerprint")`, `cross_fitted.summary(protocol="fingerprint")` | The argument is never explained. I can guess from the output's ID line, but I would not know whether I need it. |
| m2 | team-clusters-heading | prose | "The outcome model is deliberately too simple, and the estimate stays right because the correction step leans on the treatment model" | On the main path I don't learn *why* the page makes the model wrong on purpose. Is it to show something, or just to make 400 refits fast? The fuller reason sits in Details. |
| m3 | assessment-reading | prose | "the in-sample fit's larger effective sample sizes come from overfit probabilities near each patient's actual offer" | I had just read that probabilities near 0 or 1 give huge weights, so this reads like a contradiction at first. Half a sentence saying a probability near the offer the patient *got* means a weight near 1 would fix it. |
| m4 | repeated-bounds, repeated-bounds-reading | output and prose | "bias-adjusted bounds: [0.14773, 0.16557]", "rho = 1", "Riesz representer's second moment" | The reading covers the robustness value only. The bounds line and `rho` show up in the output without a reading, and `rho` is defined only in a Details block. The refutation output also uses `rho` for a different quantity (scatter ratio). |
| m5 | bounded-reading, plasmode-reading | output and prose | "level L1", "level `L2`, a level that gives a verdict" | The page never says what the levels are. I can work out that L1 means no verdict and L2 means a verdict, but only by putting the two cells together. |
| m6 | bounded-reading | prose | "A check on an outcome the offer cannot affect needs such a second outcome, and these data hold only the score." | "such a second outcome" points back to nothing. Name it: an outcome the offer cannot change. |
| m7 | surface-reading | prose | "This grid therefore says little about confounding; about half the patients got the offer, so flipping offers in the hidden variable's top tail barely ties the two together at any strength." | The page runs a stress test and then says it is uninformative. The reasoning in the second clause is hard to follow, and I am left asking why the step is on the page. Either say what a reader should take from it, or drop it. (It is under Go deeper, so not blocking.) |
| m8 | at-a-glance, estimate-reading, team-clusters-heading, interpret | prose | "These score data record no teams" (and variants), four times | It is said once in each role (summary, reading, transition, conclusion), so it isn't a defensive caveat, but one of the middle two could go. |
| m9 | estimate-heading | prose | "A range taken from the data's minimum and maximum would let held-out patients help set it, and so shape their own predictions." | This is a correct reason, but it is abstract on first read. The code comment in `estimate` states the practical rule more clearly (known range: q_bounds; no known range: in-sample fit with a linear model). |

## 2. Quiz

**Q1. What decision or question?** Whether offering the navigation program to every eligible
discharged patient would raise the average 30-day transition score, compared with offering it to no
one (the ATE). Cells: title, plan.

**Q2. The answer with its uncertainty, for a manager.** Offering navigation to everyone would raise
the average score by about 0.16, roughly 16 points on a 100-point scale, with a 95% interval of 0.147
to 0.168. The interval covers sampling noise only, and the result is causal only if the four recorded
characteristics capture everything that drove both the offer and the score. Cells: title,
estimate-reading, interpret.

**Q3. Why is the simple comparison wrong?** Staff offered navigation more often to patients with
higher `discharge_risk`, who score higher anyway. So the raw gap (0.185) mixes the program's effect
with who was picked, and it overstates the true 0.163. Cells: data, data-reading.

**Q4. What must hold, and what can the data not check?** Consistency (an offer means one thing), no
interference (one patient's offer doesn't change another's score), no unmeasured confounding, and
positivity (every kind of patient had a real chance of either option). The interval also needs both
models to be reasonably accurate and the patients' results to be independent, or the teams to be
declared. Only positivity can be partly checked. The data cannot check no unrecorded common cause,
one meaning of an offer, or no spillover. Cells: identify-reading, estimate-reading, interpret,
assessment-reading (the fitted model can smooth over thin edges, so ask staff).

**Q5. Which lines to change for my own data?**
- `data`: replace `navigation_data(...)` with my frame, and drop every `truth` line.
- `data`: the `covariates` list.
- `protocol`: fill the ten `StudyProtocol` fields.
- `identify`: the outcome and treatment names.
- `estimate`: the learners, and `q_bounds` set to my outcome's known range. A binary outcome needs
  no `q_bounds`. With no known range, fit in sample with a linear model.
- `team-clusters`: `cluster=` naming my group column.
- `sensitivity-benchmarks`: benchmark every recorded confounder.
- `bounded-truth`: an effect size near the one I expect.

Cells: data, protocol, identify, estimate, team-clusters, sensitivity-benchmarks, bounded-truth.

**Q6. What not to conclude.**
- The interval does not cover the untestable assumptions.
- The average does not mean every patient or team gains: in the team data, about 46% of teams lose.
- Neither the robustness value nor the E-value shows whether a missing confounder exists.
- The noise and subset checks cannot detect a missing confounder.
- The team-level stress grid gives no bound.
- The plasmode pass shows only that the team standard error is not too wide when teammates are
  independent.

Cells: interpret, team-clusters-heading, sensitivity-reading, evalue-reading, refutation-reading,
surface-reading, plasmode-reading.

**Q7. The colleague's tighter in-sample interval, and teams.** Boosted models fit their training
rows closely, so their errors there look small and the standard error comes out too small (0.73 times
the out-of-fold one). In 200 simulated repeats that interval missed the truth 47 times against 12 for
out-of-fold, where about 10 is expected. Report out-of-fold even when the in-sample interval is
tighter. When patients share navigator teams, declare the team column (`cluster="navigator_team"`).
That keeps each team in one fold, so no patient is predicted by a model trained on teammates, and it
computes the standard error from team totals. The SE grew 1.54 times, and the undeclared interval's
coverage was 84% in the registered study. With fewer than 40 teams, the fit reports a wider
t-based interval. Cells: title, failure-mode-heading, failure-mode-reading, team-clusters-heading,
team-clusters-reading.

All seven are answerable from the page.

## 3. Structure

From the headings alone, the page reads like this:
1. At a glance
2. The question
3. The data
4. Describe the study
5. What must hold for a causal answer
6. Estimate the effect with out-of-fold predictions
7. Why predicting on the training rows misleads
8. Patients who share a navigator team
9. Check the fit
10. What if a confounder is missing?
11. What we can and can't conclude
12. Go deeper, with six subsections: how we know it works, try to break it, fold-split dependence,
    known-effect test, team-interval check, E-value, and hidden team factor
13. Where to go next

The order runs from question to data to assumptions to estimate, then the two failure modes, then
checks, sensitivity, and the conclusion. That predicts the content well.

Headings that did not fully predict their content:
- "Describe the study" is really "write down the study's decisions". It is clear once read.
- "Check the team interval when teammates are independent" sounds self-contradictory until the
  reading explains that it checks only the case without team dependence.
- "Simulate a hidden factor at the team level" promises a confounding check, but the reading
  concludes the grid says little about confounding (m7).

**At a glance** gave me the answer before any code: the question, the estimate with its interval,
the two mistakes with their numbers, and the main caveat. I could brief my manager from it alone.

**Location of flags:**
- Prose: m2, m3, m6, m7, m8, m9.
- Code: m1, in the identify, estimate, and team-clusters cells. That is one grouped flag.
- Output and prose: m4 (repeated-bounds) and m5 (bounded and plasmode, grouped).

## Counts and verdict

- Blocking: 0
- Tell: 0
- Minor: 9

**Verdict: PASS.** There are no blocking flags and no tells the page could easily remove. m4, m5, and
m7 are the minor flags most worth fixing.
