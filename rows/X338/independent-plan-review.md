# X338 independent challenge of plan rev 9

**Verdict: amend, then implement.** One round of amendment is needed. The rule itself stands, and so does the choice of the joint rule alone.

Plan read at `50240ca3`. Library `fcae02df`, which was cleverly-tmle main on 2026-12-30.
Counts: 1 blocker, 1 major, 6 minors. The blocker includes one question for the owner.

Scripts are in [review/](review/). Run them with `review/` and the library root on `PYTHONPATH` and one numerical thread. `lib.py` holds my own reading of the ratio, the omitted curve and the reach. Three scripts read the row's own law files. Paths inside them (`/tmp/rv`, `/home/user`) are of the review session. Runs were short, so the frequencies are exploratory.

## The rule

I derived the ratio and the reach of a working-model coefficient before reading section 2, and they agree. The blip's prefix mass also holds:

- With b_s = max(p_s, b_min), b_s ≥ f_s b_(s−1) and b_(s−1) ≥ p_(s−1).
- So k_(s−1) − f_s/b_s lies between 0 and k_(s−1)(1 − p_s/b_s), for any number of steps.

The inner coefficient's restored curve solves with J_r, as the plan says. As the plan also says, none of this bounds a bias.

Own inputs (`own.py`):

| input | result |
| --- | --- |
| outcome times 1,000 and shifted | R and H equal to 1e-14 |
| reference plan recoded from never to always | the same contrast has the same R and H (.635107, 2.07391) |
| contrast of two plans, both read by the rule | its own reading, R .664, H 1.92, withheld |
| 12 clusters, unequal weights, every ninth weight 0 | finite, two terms withheld |
| the same with the weight-0 rows deleted | R moves by up to .015, H by up to .044 (minor 5) |
| one outcome value | the fit is refused, as today |

## The dropped trigger: the choice stands

"Second trigger" is the automatic-bound check for sparse weights that the plan contrasts use. Four-plan law of `evidence/plans.py`, `always` coefficient, default bound, 500 draws a row, fresh seeds (`rare.py`):

| treatment intercept, rows | withheld by the joint rule | also withheld by the second trigger | coverage of that second group | small bound, same draws |
| --- | ---: | ---: | ---: | ---: |
| −1.7, 4,000 | 148 of 500 | 339 | .909 | .923 |
| −2.2, 4,000 | 492 of 497 fits | 4 | 1 of 4 | 1 of 4 |
| −1.7, 1,000 | 15 of 476 fits | 0 | - | - |
| −2.2, 1,000 | 171 of 322 fits | 0 | - | - |

- What it would catch covers nearly what the small bound covers, so the misses are not the bound's.
- At 1,000 rows it cannot fire, because the automatic bound is then .01.
- In the registered cell `loss_confounded` it is on for 96% of the fits.
- The hard case that remains is a thin cell, not clipping. At −2.2 and 1,000 rows the intervals that the joint rule shows cover .722 (109 of 151). Most of those have R = 1. They read `experimental` and `sparse_arm_plugin` today. No form of this row's rule repairs that, and the page should say so.

## Findings

### 1. Blocker: the rule turns a registered gate red and meets the plan's own stop

The plan stops above 1% lost intervals on "registered ordinary designs at their declared settings". It lists `loss_confounded` of `working-model-few-events` only as a cell to replay. That cell uses the default bound, and its gate allows at most 1% withheld.

`lossc.py`, first 700 draws of the cell's property stream, truth 0 for both terms:

| term | withheld | they cover | small bound, same draws | shown cover | small bound |
| --- | ---: | ---: | ---: | ---: | ---: |
| `d` | 219 (31%) | .913 | .973 | .904 | .938 |
| `V` | 220 (31%) | .991 | .995 | .954 | .971 |

All 700 intervals of each term are public on main. `before()` in `tests/studies/working_model_few_events.py:323` sets the status back to `influence_curve`, so the study would count these as losses of its own rule: 31% against a limit of 1%. In 150 of these fits none clips over 5% of a node, and none warns.

A second design shows that this is not one odd cell. `three.py`: three visits, all eight plans, persistent treatment, dose and `W` slope, 4,000 rows, default bound, 410 draws. The `W` slope loses 86 (21%) and the dose 12 (3%). The withheld `W` intervals cover 78 of 86, against 79 of 86 at the small bound, so nothing is gained there. In a sample of 150, 148 of these fits already warn about clipping.

The evidence of 0 lost in 600 comes from one law, where only 23 of 600 ratios are below .95. It cannot carry the claim for ordinary fits.

For the rule: it agrees with what a user of plan contrasts gets now (`parity.py`).

| design | coefficient | fits | plan contrast withheld today by the joint rule |
| --- | --- | ---: | ---: |
| `loss_confounded` | `d` withheld | 58 | 58 |
| `loss_confounded` | `d` shown | 92 | 2 (86 by either trigger) |
| three visits | `W` withheld | 20 | at least one contrast in all 20 |
| three visits | `W` shown | 70 | at least one contrast in 23 |

**Smallest fix.**

1. Name both designs and their losses in sections 2a and 5, and on the method page.
2. Define the 1% stop so that it can be read. Count a loss when a coefficient is withheld while no contrast or mean of the plans it reads is withheld by the joint rule on the same draw. Report all other losses by design. By that count both designs above lose 0 of the withheld fits checked (0 of 58, 0 of 20).
3. In `before()`, treat a truncation status as an interval that was not shown before. The gate then reads the rule it was written for, which withheld 0 of 2,000 in the committed run. Publish the truncation share beside it. Do not move the 1% limit.
4. The owner accepts the loss, or the row closes with a stated limit. The question is with him.

### 2. Major: the replay can be bounded, and the plan prices it as if it could not

If the bound clips no scored row of a cell or a prefix, then O is absent, R is 1, and neither a coefficient nor a derived contrast can change. That needs the fitted mechanism only. The plan instead replays all requested IDs on two builds wherever the 20-ID check is not a structural proof: 3,421 to 8,632 CPU-hours.

The 18 CPU-hour check does not limit that cost by itself, because no result of it ends the replay. The condition above does. What I found, with the smallest scored cumulative probability (`margin.py`, `margin2.py`, `m3.py`):

| family | bound | smallest seen | fits | reading |
| --- | --- | ---: | ---: | --- |
| `ltmle_msm`, `lmtp_ltmle_msm`, `default_bands` | 1e-8 | - | - | cleared by the bound, after a check for raw zeros |
| `long_horizon_ltmle` | 1e-8 | - | - | its design declares a support floor of 1e-6 (`tests/long_horizon_design.py`), 100 times the bound. Saves the 525 CPU-hours a build |
| `hazard_multinode` | .001 | .0088 | 35,200 | cleared for the pilot draws by the committed `pilot.csv.gz` |
| `longitudinal_sdr`, `stochastic_categorical_ltmle` | 1e-8 | .035, .0625 | 3 | far from the bound |
| `longitudinal_mtp`, `in_sample_design_width_longitudinal` | .001, default | 1.0, .24 | 2 | far from the bound |
| `replicate_thin_projections` | default | .25 by design | - | known halves |
| `projection_thin_cells` | default | .147 | 14 | includes `blip_censored`, prefix .48 |
| `hazard_msm` | default | .028 | 72 | no clipped row |
| `blip_projection` | default | .025 | 100 | no clipped row, prefix from .38 |
| `blip_projection_ladder` | default | .023 | 8 | no clipped row at 2,000 rows, 1,000 not run |
| `longitudinal_repeated_crossfit` | .01 | .025 | 61 | no clipped row |
| `working_model_few_events` | default | .00023 | 40 a cell | only `loss_confounded` clips (39 of 40). `loss_nodes`, `hazard_dose`, `hazard_causes`, `loss_terms`, `hazard_60_low` stay at .16 or more |
| `few_cluster_longitudinal_msm` | default, estimated | - | - | not cleared, belongs to X54's run |

So one family outside X54 is known to move, in one cell. The others are likely to be clear, and the screen below proves it draw by draw.

**Smallest fix.** Replace steps 3 and 4 of "Registered studies" by:

1. Clear a family by its bound or known design where the table allows, with the raw-zero check.
2. For the rest, fit only the mechanism on every requested ID and record whether a scored row clips, for every node of a blip. The first mechanism of a fit costs .07 to 1.6 s against .9 to 9.8 s for the fit (`mech.py`). My estimate is 30 to 60 CPU-hours for all remaining families. It is an estimate, since a blip fits a mechanism at each node.
3. Refit in pairs only the draws that clip. `loss_confounded` costs about .3 CPU-hours.
4. Set a ceiling of 100 CPU-hours for the whole step. Stop and report if the first 200 IDs of a family project past it.

Compare base and change on the same library and the same seeds only. Never compare a new fit with an old committed row, because X398 is still reading which studies X337 moved. "Reproduce committed verdicts first" in step 4 must therefore mean aggregation of the committed rows, not new fits.

### 3. Minor: the pass chance can be settled while the code is written

The new study's weakest gates look safe on fresh probes (`edge.py`, `i8.py`, `refs.py`). Predictive chance uses the plan's own Jeffreys rule.

| gate | plan's screen | now | predictive pass |
| --- | --- | --- | ---: |
| E1 shown | 49/54 (.466) | 667/712 | .996 |
| E1 reference | 50/54 (.398) | 676/712 | .966 |
| I8 reference | 92/100 (.324) | 364/380 | .986 |
| Mix added | 48/52 (.647) | 9,614 of 10,485 in X340's registered run of the same law | above .999 |
| C1 reference | 93/100 | 513/540 | .97 |
| C4 reference | 92/100 | 1,090/1,160 | about .88 |

C4 is the one to watch: its small-bound error is a little short (error over spread .971). Run 2,000 pairs each of C2, C3, C4, C9 and E2 with the probe scripts during the build. That is about 8 CPU-hours at the recorded pair times, against 80 for the pilot after it.

### 4. Minor: no gated stream has clusters or weights

The report that opened the row had 40 clusters. The study's streams are independent and unweighted, so clusters rest on tests T1 and T2 and on X54's run. Say so on the evidence page, or add one 40-cluster stream of the X54 law.

### 5. Minor: weight-0 rows

R moves by .015 when weight-0 rows are deleted. This comes from how the working-model fit reads those rows, which X382 found and left for a follow-up row. Name it as a known limit, and do not repair it here.

### 6. Minor: a coefficient keeps an interval that its plan contrast loses

This is real and frequent at the default bound. In `loss_confounded` 86 of the 92 fits that show `d` lose the contrast, 84 of them by the second trigger alone. The page should give this number beside the 118 of 120. The better way to agree is to look again at the second trigger for contrasts, since the table above finds no harm from the bound in what it adds. That changes a shipped rule and needs its own row.

### 7. Minor: the added group at E1 is too small to read

Only 5 of 712 shown dose intervals have a ratio below .95. E1 tests the ratio cut and not the reach. The reach rests on Mix alone. State that.

### 8. Minor: wording of the exclusion

"Including E used by derived contrasts" suggests that E alone can move a decision. It cannot: with no omitted curve R is 1.

## The studies that were not readable on the laptop

I had the full checkout. The stored rows hold no probabilities or clipping counts, except `hazard_multinode/pilot.csv.gz` (`smallest_cumulative`). So the files alone settle one family, and the table in finding 2 settles or narrows the rest from fits. `few-cluster-longitudinal-msm` stays open and goes with X54.

## Plan claims checked

| claim | verdict |
| --- | --- |
| coefficient has no truncation status today (`estimator.py`, `_msm_estimates`) | right |
| `_truncation_status` with `"fixed"` applies the joint rule alone | right |
| truncation wins over the sparse, few-deciding, constant-node and separated statuses | right, by `precedent_status` |
| E1, Mix and I8 screens cannot authorize a launch | right, and updated in finding 3 |
| every other `file:line` anchor | spot-checked only. The builder rechecks them after the rebase |

I did not rerun the C6 to C9 and K screens, and I did not test a prefix of more than one step numerically. T4 must do that.

## Order

1. Amend the plan. The build can start once the owner has answered and the amendment is read.
2. X380 lands first. It changes standard errors and not the first-order curve, so R and H do not depend on it, but both edit the status code of `_msm_estimates`.
3. X353 and X385 change floors and constant-node statuses in the same block. X338 rebases on whichever has merged and waits for neither.
4. X338 lands, and then X54's pending run is done once on the combined code. If X380 stops without a rule, X338 does not wait for it.
