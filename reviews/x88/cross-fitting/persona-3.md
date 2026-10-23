# Persona 3 review: cross-fitting.ipynb

Reader: a data scientist with five years of experience, new to causal inference and to `cleverly`, who has to explain the result to a manager tomorrow.

## 1. Flags

### Blocking

| cell id | where | quoted text | why it stops me |
| --- | --- | --- | --- |
| estimate-heading, estimate | prose and code comment | "`Targeting(q_bounds=(0.0, 1.0))` states the score's known range. If the code instead took the data's own minimum and maximum, held-out patients would help set the range..."; code comment: "A continuous outcome with no known range cannot use out-of-fold predictions in cleverly, so fit it in sample with CrossFitting(enabled=False)" | The page explains why the range should not come from the data, but never why the method needs a range in the first place. Nothing on the main path says the correction step works on a bounded 0-to-1 scale. My own outcome might be cost or length of stay, which has no natural bound. The comment then tells me to fall back to the in-sample fit, which the page spends a whole section warning against, and it does not say why that is acceptable or what it costs. This is a line I would change for my own data, and I cannot judge the choice. One sentence on why the range is needed, and what an unbounded outcome loses, would fix it. |

### Tell

| cell id | where | quoted text | tells-table row | note |
| --- | --- | --- | --- | --- |
| refutation-reading | prose | "The noise shifts the estimate by -0.165 standard errors on average, less than a new split alone moves it (0.2008). The shift is steady across the five refits (their spread is 0.0950 standard errors)... The 70% refits spread by 0.0035 against 0.0036 predicted, a ratio (printed as `rho`) near 1" | output restated digit by digit | The paragraph repeats five printed numbers. The conclusion needs two: "the noise moves the estimate less than a new fold split does" and "the 70% refits spread about as the standard error predicts (ratio 0.99)". Easy to trim. |
| assessment-reading | prose | "Nothing needs attention. The smallest probability is 0.0239 and no patient reached the cap. After weighting, ... The calibration slope is near 1." | runs of one-idea sentences (mild) | These are short sentences that each read one output line. They could be joined into one sentence on overlap and one on calibration. |

### Minor

| cell id | where | quoted text | why it slows me |
| --- | --- | --- | --- |
| at-a-glance | prose | "a standard error 0.73 times the out-of-fold one" | "Out-of-fold" is used before estimate-heading defines it. I know the term from cross-validation, so I can guess it, but I cannot yet tell that it is the fix being recommended. |
| assessment, assessment-reading | output | "share of score variation the outcome model explains (R^2): 0.67" | Printed, but the reading never mentions it. I can't tell whether 0.67 is good enough for "both models reasonably accurate" (estimate-reading). The VERDICT line partly covers it. |
| sensitivity-heading | prose | "On the weight side (`cf_d`), it is how much the confounder would change the patients' weights, as a share of their variation." | It is hard to picture what this strength means. I can only use it through the benchmark comparison, which does work. A one-line intuition for the manager would help ("how much better it would predict who got the offer"). |
| sensitivity | code and output | "nu^2, the average squared weight: 4.5363" | Printed on the main path. The reading does not use it, and only the Details block explains why it matters. I would delete the line or move it into Details. |
| interpret | prose | "at least about twice the weight-side strength of any recorded characteristic" | "Weight-side strength" is page vocabulary that my manager won't know. The plain meaning needs restating at this point. |
| team-clusters-reading | prose | (no mention of truth 0.104 vs estimates 0.124 and 0.126) | Both estimates sit about 0.02 above the truth. The reading only says both intervals cover it, so I wonder whether 0.02 matters. |
| team-clusters, fold-check, bounded-truth | output | `estimand` column, "level L1", "level L2, a level that gives a verdict" | "Estimand" is never defined in plain words. The levels are explained only one at a time, and I never learn how many there are or what earns one. |
| repeated-bounds-reading | output | "bias-adjusted bounds: [0.14773, 0.16557]", "Riesz representer" | The reading says the default strengths of 0.03 are kept, but not what the printed bounds mean at those strengths. The Riesz term in the output is defined only in a Details block. |
| surface-reading | prose | "This grid therefore says little about confounding" | The section runs a test and then says the test is uninformative at these strengths. I'm left asking why it is on the page. |
| plasmode-heading | prose | "though here only for teammates whose outcomes are independent" | It seems odd to check the team interval on data with no team effect. The reading explains why, but only at the end. |

Location summary: the one blocking flag sits in prose and a code comment (estimate-heading, estimate). The tells are in prose (refutation-reading, assessment-reading). The minor flags are spread across prose (6) and printed output (4).

## 2. Quiz

**Q1. What decision or question?** Whether offering the navigation program to every eligible patient going home from hospital would raise the average 30-day transition score, compared with offering it to no one (the ATE). Cells: at-a-glance, plan.

**Q2. The answer with its uncertainty, for a manager.** Offering navigation to everyone would raise the average score by about 0.16, or 16 points on a 100-point scale. The 95% interval runs from 0.147 to 0.168. That interval covers sampling noise only, and the answer is causal only if the four recorded characteristics capture everything that drove both the offer and the score. Cells: at-a-glance, estimate-reading, interpret.

**Q3. Why the simple comparison is wrong.** Staff offered navigation more often to patients with higher `discharge_risk`, and those patients score higher anyway. The raw gap of 0.185 therefore overstates the true 0.163. Cells: data-reading, plan.

**Q4. What must hold, and what can't be checked.** Four conditions: consistency (an offer means one thing), no interference (one patient's offer does not change another's score), no unmeasured confounding, and positivity (every kind of patient had a real chance of either option). The interval also needs both models to be reasonably accurate and patients' results to be independent, or teams to be declared. Only positivity can be partly checked in the data. Consistency, no interference, and no unmeasured confounding cannot. Cells: identify-reading, estimate-reading, interpret, plan.

**Q5. Lines to change for my own data.** These lines change:

- the `navigation_data(...)` line, replaced with `pd.read_csv`, and every line that uses `truth` deleted;
- the `covariates` list;
- the outcome and treatment names in `PointTreatment`;
- the protocol, built from the ten listed fields with `cleverly.StudyProtocol(...)`;
- the learners in `ModelSpec`, and `q_bounds` set to my outcome's known range;
- `cluster=` with my group column, if rows share groups;
- the benchmark list, the `simulated_outcome` effect, and the adjustment scale, if I run those checks.

Cells: data, protocol, identify, estimate, team-clusters, sensitivity-benchmarks, bounded-truth. Why `q_bounds` is needed stays unclear (blocking flag).

**Q6. What not to conclude.** Do not treat the interval as covering anything beyond sampling variation. Do not read the result as proof of no unrecorded confounding: the sensitivity analysis and the E-value say how strong such a confounder would have to be, not whether one exists. Do not assume every group gains: an average can hide groups that lose, as the 46% of teams in the team data show. Do not report the patients-as-independent interval when patients share teams. The refutation checks cannot detect a missing confounder. Cells: interpret, sensitivity-reading, evalue-reading, refutation-reading, team-clusters-reading.

**Q7. The colleague's tighter in-sample interval, and teams.** A boosted model fits its training rows closely, so its errors look small there and TMLE builds a standard error that is too small. Here it was 0.73 times the out-of-fold one, and over 200 simulated repeats that interval missed the truth 47 times against about 10 expected (out-of-fold missed 12). Report the out-of-fold interval even when the in-sample one is tighter. When patients share navigator teams, declare the team column (`cluster="navigator_team"`). That keeps each team in one fold, so a patient's predictions never come from models trained on teammates, and it computes the standard error from team totals. In the example this made the standard error 1.54 times larger. With fewer than 40 teams the fit reports a wider t-based interval, or a point estimate only below 3 teams. Cells: failure-mode-heading, failure-mode-reading, team-clusters-heading, team-clusters-reading.

## 3. Structure

From the headings alone, the page runs: the answer up front, then the question, the data, recording the study's decisions, the assumptions, the main estimate, the in-sample failure, the team problem, model checks, sensitivity to a missing confounder, and the conclusions. A "Go deeper" block follows with evidence, refutation checks, fold-split stability, a known-effect test, a team interval check, the E-value, and a team-level hidden-factor test, and then pointers to other pages.

Headings that did not predict their content:

- "Check the team interval when teammates are independent" reads as self-contradictory until the reading explains it.
- "Check the fit" and "What if a confounder is missing?" come after the team section but return to the first dataset's fit. The headings don't signal the switch back, so I briefly thought they checked the team fit.
- "Simulate a hidden factor at the team level" promises a confounding test, and the section ends by saying it tells little about confounding.

"At a glance" gives the answer before any code: the estimate, the interval, the true value, both pitfalls with their key numbers, and the main caveat. It worked.

## Counts and verdict

- Blocking: 1
- Tell: 2
- Minor: 10

Verdict: **REVISE**. One blocking flag remains: the page never says why the method needs the outcome's range (`q_bounds`), or what an unbounded outcome loses. The refutation-reading paragraph also restates five printed digits, which is easy to trim.
