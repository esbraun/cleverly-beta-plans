# Persona review: cross-fitting.ipynb (reader's view)

Reviewer: data scientist, five years of Python/pandas/scikit-learn, no formal causal inference,
first time using cleverly. Read only the packet and the page.

## 1. Flags

### Blocking

| # | cell | where | quoted text | why it stops me |
| --- | --- | --- | --- | --- |
| B1 | assessment / assessment-reading | output (last two lines), reading silent | `in-sample fit, effective sample size, treated: 1235 of 1379 (0.90)` / `control: 1491 of 1621 (0.92)` | The code goes out of its way to print the in-sample fit's effective sample sizes, and they look *better* than the out-of-fold ones (0.90/0.92 against 0.83/0.90). The reading never mentions them. The only comment is in the collapsed Details ("higher than the out-of-fold one on all 200 draws"), and even that does not say what to make of it. I am left wondering whether this argues for the in-sample fit the page just told me not to report. Either say in the main reading why the in-sample number looks rosier and why it should not reassure me, or drop the lines. |

### Tell

None that I would count. The page avoids boilerplate openers, bold lead-ins, em dashes, digit-by-digit
restating, and checklists of non-conclusions. "In this sample" appears twice (failure-mode-reading,
repeated-folds-reading), which is within reason. The forward pointer at the end of estimate-reading
("The team section below shows what changes when patients share teams.") carries content, because the
sentence before it names independence as a condition.

### Minor

| # | cell | where | quoted text | why it slows me |
| --- | --- | --- | --- | --- |
| M1 | sensitivity / sensitivity-reading | output, reading silent | `nu^2, which scales the bound: 4.5363` | Printed on the main path with only the label to go on; the reading never uses it. Its meaning (expected squared weight) and why it reads low live only in Details. Either one plain sentence in the reading or drop the print. |
| M2 | estimate | output, no reading | `outcome family: gaussian; fluctuation: logistic (iterative)`, `stacked CV-TMLE (Levy)`, `ATT/ATC to [0.025, 0.975]` | The code comment covers the setup lines in general, but "ATT/ATC", "fluctuation" and "(Levy)" are undefined. I can skip them, but I don't know that I may. A half-sentence ("the rest of the header records settings you need not change") would do. |
| M3 | estimate-heading | prose | "The correction step rescales the score to that range; a range read from the data would let held-out patients help set it, and so shape their own predictions." | I had to read it three times. The practical point (state the range you know, don't let the code take min/max from the data) is clearer than the mechanism. |
| M4 | assessment | output | `outcome model R^2: 0.67` | Printed, never read. Is 0.67 fine for a score model? One clause would settle it. |
| M5 | team-clusters-reading | prose | "Without the declaration a team lands in all 5 folds, so a patient's predictions can come from models trained on teammates." | The page doesn't say why that is bad. With "teammates' results move together" from earlier I can infer that a teammate leaks into the held-out prediction, but this is the second half of Q7 and should be said outright. |
| M6 | team-clusters-reading | prose | "In a simulation study with teams of 10, the interval ... contained the truth 84% of the time" | I can't tell which study until "How we know the method works" much later. A link here would help. |
| M7 | repeated-bounds / repeated-bounds-reading | output | `bias-adjusted bounds: [0.14773, 0.16557]`, `Riesz representer's second moment` | The reading explains why the defaults of 0.03 are kept, but not what the printed bounds at 0.03 mean. "Riesz representer" is library and theory vocabulary on the main path (defined only in an earlier Details). |
| M8 | fold-check / refutation-reading | output | `spread of the paired differences (SE units): 0.0950` | The reading's "the shift is steady across the five refits" seems to rest on this number but doesn't name it. |
| M9 | surface-reading | prose | "This grid therefore says little about confounding." | The section promises an answer to "what if team practice swayed the offer?" and ends saying it barely answers it. The purpose is stated, but I'd wonder why it's on the page, or want one line on when this test *would* be informative. |
| M10 | At a glance | prose | "give a standard error 0.73 of its proper size" | Reads oddly. "about three quarters of its proper size" or "27% too small" would be easier to repeat to a manager. |
| M11 | bounded-reading | prose | "The simulated effect differs from patient to patient, and the refits keep the same patients, so their spread leaves out the part of the standard error that comes from drawing new patients." | Dense. It's correct and explained, but slow for me to follow. |

Grouping by location: B1, M1, M2, M4, M7, M8 are output with no or partial reading. M3, M5, M6, M9,
M10, M11 are prose. No code flags: the "For your own data" comments mark every line I would change.

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
Would offering the navigation program to every eligible patient going home from hospital raise the
average 30-day transition score (0 to 1), compared with offering it to no one (the ATE)? Cells: title
(At a glance), plan.

**Q2. The answer, with uncertainty, for a manager.**
Offering navigation to everyone would raise the average score by about 0.16, roughly 16 points on a
100-point scale, with a 95% interval of 0.147 to 0.168. Patients who were not offered averaged 0.39. The
interval covers sampling noise only, and the result is causal only if the four recorded
characteristics capture everything that drove both the offer and the score. Cells: title,
estimate-reading, interpret.

**Q3. Why is the simple comparison wrong here?**
Staff offered navigation more often to patients with higher `discharge_risk` (mean 0.198 against
-0.231), and those patients score higher anyway. The raw gap of 0.185 overstates the true 0.163.
Cells: data, data-reading, plan (confounder definition).

**Q4. What must be true, and what can't the data check?**
Consistency (an offer means one thing), no interference (one patient's offer doesn't change another's
score), no unmeasured confounding (among similar patients the offer is as good as random), and
positivity (every kind of patient had a real chance of either option). For the interval: both models
reasonably accurate, independent results (or teams declared). Only positivity can be partly checked
in the data. No unmeasured confounding, consistency, and no interference cannot be checked, though
sensitivity analysis says how strong a missing confounder would need to be. Cells: identify-reading,
estimate-reading, interpret, sensitivity-reading, assessment-reading.

**Q5. Which lines would I change for my own data?**
In `data`, the `navigation_data(...)` line becomes my `pd.read_csv`, I drop every `truth` line, and I set
`covariates`. In `protocol`, I fill in the ten `StudyProtocol` fields. In `identify`, I change the
outcome and treatment names. In `estimate`, I swap the learners and set `q_bounds` to my outcome's
range (none for binary; with no known range, use `CrossFitting(enabled=False)` with a model that cannot
memorize its rows). In `team-clusters`, I set `cluster=` to my group column. In
`sensitivity-benchmarks`, I benchmark against all of my confounders. In `bounded-truth`, I choose an
effect near the size I expect. Cells: data, protocol, identify, estimate, team-clusters,
sensitivity-benchmarks, bounded-truth.

**Q6. What should I not conclude?**
That the effect is proven causal (it rests on unchecked assumptions). That the interval covers
anything beyond sampling noise. That every patient or group benefits (an average can hide groups who
lose; in the team data about 46% of teams lose). That the robustness value, the E-value, or the
refutation checks show no confounder exists. Cells: interpret, evalue-reading, refutation-reading,
surface-reading.

**Q7. Why not report the colleague's tighter in-sample interval, and what changes with teams?**
A boosted model fits its training rows closely, so its errors there look small and the standard error
comes out too small (0.73 times the out-of-fold one). Over 200 repeats the in-sample interval missed
the truth 47 times against 12 out of fold, where about 10 is expected. Report out-of-fold even when
the in-sample interval is tighter. With teams, declare the team column (`cluster=`). That keeps each
team in one fold, so a patient isn't predicted by models trained on teammates, and computes the
standard error from team totals. Here it was 1.54 times larger. With fewer teams the fit switches to
a t-based interval, then to an experimental one, then to a point estimate only. Cells: failure-mode-heading,
failure-mode-reading, team-clusters-heading, team-clusters-reading, interpret. (The "why the leakage
matters" part is inferred; see M5.)

## 3. Structure

From the headings alone: the answer up front (At a glance), then the question and the causal diagram,
the data, the study description, the assumptions, the main estimate, why in-sample fitting misleads,
what changes with teams, model checks, sensitivity to a missing confounder, conclusions, and a "Go
deeper" block (evidence, refutation checks, repeated fold splits, known-effect tests, a team
simulation, the E-value, a team-level hidden-factor test), then next steps. That is a sensible order,
and the main path ends at "What we can and can't conclude" before the optional depth.

Headings that did not quite predict their content:
- "Test the team interval on simulated outcomes" (plasmode). It tests the team fit only for teammates
  whose outcomes are independent, so it does not test the team dependence the heading suggests. The
  prose admits this in its first sentence, but the heading overpromises.
- "Simulate a hidden factor at the team level". It ends by saying the grid says little about
  confounding (M9).
- The others ("The question", "The data", "Describe the study", "What must hold for a causal answer",
  "Estimate the effect with out-of-fold predictions", "Why predicting on the training rows misleads",
  "Patients who share a navigator team", "Check the fit", "What if a confounder is missing?") predicted
  their content well.

At a glance: yes. It gave the answer (0.157, 95% CI 0.147 to 0.168, about 16 points), both pitfalls
with one number each, and the main caveat, all before any code.

## Counts and verdict

- Blocking: 1
- Tell: 0
- Minor: 11

**Verdict: REVISE.** One blocking flag: the in-sample effective sample sizes printed in `assessment`
have no reading on the main path and look better than the recommended fit.
