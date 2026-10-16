# X58b2 pilot record

Code commit `7880f787` (design-review remediation); the design test pins the figures at `3f3c86c6`.
Scripts: `x58b2_pilot.py` (run, resumable in chunks of 200) and `x58b2_pilot_report.py` (report).
Logs: `x58b2_step2_report.log`, `x58b2_declared_report.log` (step 4), `x58b2_primary_report.log`, run logs.
Parts (not committed): `/home/claude/x58b2_step2_parts`, `/home/claude/x58b2_step4_parts`, `/home/claude/x58b2_primary_parts`.

| step | seed | size | result |
| --- | --- | --- | --- |
| 2 | 9_258_000_058 | 5,000 per group | no failed replicate in 295,000 rows; every gated row passes the declared reading |
| primary | 9_458_000_058 | 1,600 per law | all 11 rows pass; bootstrap pass probability 1.0000 (200 resamples) |
| 4 | 9_558_000_058 | declared budgets (130,400 replicates) | no failed replicate in 1,072,400 rows; every gated row and control passes; about 3.3 CPU-h |

Steps 2 and 4 use different seeds, so step 4 is on fresh draws.

## Step 2: the budget rule has no answer for two groups

With `tau_80` = 0.0101 pooled over 45 positive rows (study-wise pooling, the plan's rule; target
0.99730, G = 19), the rule gives `three_arm` 64,400, `three_arm_shared` 28,000, `binary_population`
19,200, `weighted` 52,000, `weighted_crossfit` 21,200, `composition` 21,600, and no budget up to 80,000
for `three_arm_crossfit` and `three_arm_generated_design`. The predictive model carries the pilot's
own sampling error, so the pass probability stops rising with R. The predicted study-wise pass
probability at the declared budgets was 0.7675 (18 units). X58b1 step 2 showed the same shortfall (0.913).

## Step 4: the basis for keeping the plan budgets

Decision of the coordinator: follow the X58b1 precedent and keep the declared budgets. Step 4 reads
every positive row at its declared size inside the calibration band (SE ratio 0.988 to 1.036; the
largest upper 99% bound is 1.0531, `oracle_design__ate_2_vs_0`, 0.017 under the band edge), all nine
controls red on their side, both type I rates under the ceiling (0.0450, 0.0525), and `failing rows: []`
in the study's own summary. The predictive model still gives 0.7926 study-wise over 19 units, with
`three_arm_generated_design` at 0.809, `binary_population` at 0.989 and `composition` at 0.9965 below the
0.99730 target. The model is conservative by construction, and unlike X58b1 it does not reach 1.000 here.
The generated-design pair carries the weakest margin.

## Notes

- The `three_arm` band reads a joint coverage of 0.9402 at step 2 (0.9439 at step 4) against an exact
  0.9505. It lies inside the coverage band at both sizes.
- Design review m6 correction: 1,600 primary replicates hold the per-unit target down to a true
  coverage of 0.945 per row (0.99990), not 0.94. At 0.94 the figure is 0.99592, below 0.99730
  (1,200 gives 0.93764). The module comment, `budget_rule` and the design test state the corrected figures.
- Tau pooling: the review asked for pooling over the arms of each group, the plan and X58b1 pool over
  the study. The study-wise value was used. Group-only values are printed in the step 2 report.

## Budget revision from the pooled pilot (coordinator decision: never trade quality for study cost)

Input: step 2 (seed 9_258_000_058, 5,000 per group) and step 4 (seed 9_558_000_058, declared sizes)
pooled, 1,367,400 rows, no failed replicate (`x58b2_pooled_report.log`, `x58b2_pooled_declared_report.log`;
common random numbers across budgets). Pooled `tau_80` = 0.0106.

| group | before | after | predicted pass at the new budget |
| --- | --- | --- | --- |
| `binary_population` | 9,600 | 11,200 | 0.99738 |
| `three_arm_crossfit` | 17,600 | 18,800 | 0.99735 |
| `three_arm_generated_design` | 11,600 | 80,000 | 0.99321 (below 0.99730) |
| `composition` | 17,600 | 17,600 | 0.99825 |
| other groups | unchanged | unchanged | 0.99911 to 0.99996 |

The pooled rule alone would allow smaller budgets for the groups above target (for example
`three_arm` 10,400); they are not lowered. Study-wise predicted pass probability: 0.9844 over 19 units
(type I 0.99994, primary 1.0000, controls 1.000). Declared run: 201,600 + 3,200 replicates, about 6.6 CPU-h.

The generated-design pair plateaus: 0.9932 at 80,000, 0.9314 at 15,000, 0.9714 at 25,000, rising
about 0.0002 per 2,000 at the end. The pooled `tau_80` (0.0106) is applied to four rows whose ratios
sit at 1.013, 1.020 (estimated arm) and 1.027, 1.031 (oracle design), so the chance that a drawn
true ratio passes 1.07 stays near 0.7% whatever R is. The oracle ratio is reproducible, not noise: the
two independent seeds read 1.028/1.022 (step 2) and 1.026/1.036 (step 4), with coverage 0.952 to 0.958 and
rejection 0.042 to 0.048. The oracle fit pins `Qbar_0` and keeps the shipped curve, which has no
generated-design term to omit there, so the mild over-statement of the SE by about 3% is the shipped
curve's cross-fitted finite-sample conservativeness at about 400 training rows per arm (the stacked
cross-fitted rows read 1.01 to 1.03 too). All rows lie inside the band.
