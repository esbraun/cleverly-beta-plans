# X343 plan review 5 (rev 9: the two new lines of 2.4, and 5.2)

**Verdict: amend then implement.** Keep the rule. Do not swap the laws of the two registered cells: publish them red, and add the larger laws as new cells. The stated reason for the withheld intervals is wrong for these cells and has to be rewritten.

Read at plans main `b39c113eb`, code at cleverly-tmle `1c9bb800`. Findings: **1 blocker, 4 majors, 4 minors, 1 nit.** Unchanged sections were not reviewed.

My scripts and draws are in `/tmp/x343rev` (`a.py` saved draws, `b.py` new draws, `c.py` tables, `e.py` census). They are scratch and not committed.

## Answers

1. **Rule or cells?** Keeping the rule is justified, by the other laws and not by these cells. On the laws with the defect the withheld fits have a standard error .44 to .83 of the kept ones, and a cut or a rate that spares the registered cells shows bad intervals there. None of my four alternatives brings `rows_hazard` under 1% (table below). Changing the cells as rev 9 does it is moving the goalposts (finding 1).
2. **Numbers.** All of section 10 that the saved draws hold is reproduced. Two sentences mislead: "about a tenth" (finding 3) and "that is the defect of 2.1" (finding 2).
3. **Sizes and pilot.** 140 and 200 are fair sizes. The pilot has no pass rule and no reading of a red final run (finding 5). "Invalidated" is the right reason for the cells at 60 rows. A targeted rerun is not allowed once their laws change (finding 4).
4. **The user's loss** is understated, and section 7 does not name where the docs state it (finding 3).

## Verified claims

| claim | check | result |
| --- | --- | --- |
| section 10, coverage by cut, 9 laws at 4 cuts | recomputed from `d4_*.pkl`, `cut5.pkl` | all equal |
| `rows_hazard`: .951, .868 (243), .958 (2,757); $s$ .10 to .30 .969 (159), above .30 .679 (84) | the same | equal |
| `rows_competing` a_V_2: .939, .807 (119), .959; shares 8.9%, 5.8%, 3.8%, 13% | the same | equal |
| 2.4: 299 of 300 at .913 with a cut of .50, 268 at .951 with .10 | the same | equal |
| 2.4: five larger $D$ withhold 218 to 227 of 3,000; the one that helps `late24` most shows all of `surv-early40`, .910 | `parts.py`, rules K1, K2, K3, K8, R2 | equal: 227, 226, 223, 218, 218; R2 withholds 71 on `late24` and 0 on `early40` |
| .17% and .08% of attempts at 140 and 200 | `size2.log`; own seeds: 4 of 1,200 and 0 of 500 | holds |
| about 45 CPU-hours | .37 s and .97 s, pilots and reported cells included | 44.6 |
| `rows_binary`, `packed_ratio`: no new withholding in 400 | attempts 400 to 1,999 and 400 to 999 | 0 of 1,600 and 0 of 600 |

No finding on the arithmetic of the two new lines of 2.4.

## Alternatives tried

I tried four. **1/m** and **1.5/m** put the expected rate or a middling one in place of the upper limit 3/m. **Inflate** shows every interval, with the standard error times $1/\sqrt{1-s}$ where $s>.10$. **Hybrid** does so for $s$ from .10 to .30 and withholds above. Each entry is the withheld share, then the coverage of what is shown. Draws are my own (`b.py`).

| law (fits) | today | rev 9 | 1/m | 1.5/m | inflate | hybrid |
| --- | --- | --- | --- | --- | --- | --- |
| `rows_hazard` a_V (1,300) | .943 | 6.8%, .950 | 4.3%, .951 | 5.5%, .950 | 0, .951 | 2.6%, .950 |
| `surv-early40` (500) | .922 | 12%, .959 | 4.8%, .952 | 12%, .959 | 0, .938 | 4.2%, .958 |
| `surv-early60` (500) | .938 | 7.4%, .955 | .2%, .940 | 5.4%, .951 | 0, .938 | .2%, .940 |
| `surv-late24` (500) | .896 | 57%, .991 | 56%, .991 | 57%, .991 | 0, .996 | 48%, .992 |
| `haz-late24` (500) | .912 | 58%, .990 | 57%, .991 | 58%, .990 | 0, .996 | 48%, .992 |
| new: thin group of 24, node risks .1 and .2 against .05 and .2 (400) | .882 | 9.8%, .953 | 9.3%, .948 | 9.8%, .953 | 0, .912 | 8.0%, .940 |

- 1/m is the closest rival. It still fails the gate of 1%, and it shows again 37 fits of `early40` that cover .865 and 36 of `early60` that cover .750.
- Inflating repairs the late laws and not the early ones: the withheld set covers .787, .730 and .538 on `early40`, `early60` and the new law. This supports the plan's sentence that no factor repairs the defect.
- The hybrid gives up the least where the band .10 to .30 is good. That band covers .963 to 1.00 in `rows_hazard` and the late laws, and .29 to .78 in the early ones. The data do not tell the two apart, so no cut does.

On single-node laws $s$ is far above any cut in nearly every silent fit (saved draws: no fit between .10 and .30 on `plain@24`, `k40`, `big@60`, `heavyr`, `low5@24`). So they do not decide between the cuts.

## Findings

### 1. Blocker: the registered gates would pass because the law was made easier

**Evidence.** 5.2, decision items 1 and 2, gives the names `rows_hazard` and `rows_competing` to laws with 140 and 200 thin rows, and turns the present laws into cells without a gate. Three declared texts forbid it:

- The study's own red reading: "A red `withheld` points at the rules that withhold an interval ... No red gate moves a band, a size, a law or a seed" (`tests/studies/projection_thin_cells.py`, "Red reading").
- `docs/development/method-benchmarking.md`, "Red cells": a change that makes a test easier to pass is refused "before or after a verdict", with "weakening the law, dropping or relabelling a cell" among the examples.
- The same section gives the route for this case: "no defect, such as a finite-sample limit: publish the cell red under `reporting`, with an owner row."

Disclosure on the study page does not change what the gate table would show: a pass under the old name. The new pass also depends on the law. With a lower event risk in the thin group (finding 3), 140 rows withhold 18 of 700 intervals of a_V, 2.6%, which fails the 1% as well.

**Remediation.**

1. Keep `rows_hazard` and `rows_competing` as they are: names, seed codes, 60 rows, sizes and gates. Rerun them with the new rule and publish the red gates under `reporting`. Declare that route before the run, with an owner row that says the rule withholds by design.
2. Add the laws of 140 and 200 rows as new cells with new names and new seed codes, such as `rows_hazard_140` and `rows_competing_200`, under all the same gates. Put them in the new study `working-model-few-events`, which is not declared yet.
3. State which gates are expected red at 60 rows. `withheld` is certain. It counts attempts, so it turns the rows of V, V_1 and V_2 red too. The SE ratio of a_V_2 may follow: its root-mean-square SE over SD is 1.10 in the 779 kept draws, against a limit of 1.07.
4. Budget: about 80 CPU-hours in place of 45. If the owner of the study wants fewer fits at 60 rows, that is a new design and has to be declared as one.

### 2. Major: the low coverage of the withheld set is no evidence for the rule in these cells

**Evidence.** 5.2 says "That is the defect of 2.1, inside a registered cell. The cells pass today because the bad fits are few". The defect of 2.1 is a standard error that is too short. It is not too short here. The rule selects samples with few events, whose estimates are low, and an interval of the correct width misses in them just as often. I replaced the reported SE by the true one, the SD of the estimate over all draws:

| law | SE of the withheld fits over the kept | withheld set, reported SE | withheld set, true SD |
| --- | --- | --- | --- |
| `rows_hazard` a_V, saved draws, $s>.10$ (243) | 1.01 | .868 | .860 |
| the same, $s>.30$ (84) | 1.00 | .679 | .679 |
| `rows_competing` a_V_2, saved draws (119) | 1.13 | .807 | .782 |
| `rows_competing` a_V_1, saved draws (79) | 1.07 | .886 | .797 |
| `surv-early40` (61) | .73 | .656 | .918 |
| `haz-late24` (291) | .66 | .856 | .990 |
| `surv-dose40` (142) | .60 | .648 | .993 |
| 30 thin rows, node risks .05 and .1, a law not in the plan (95) | .44 | .453 | 1.000 |

As a benchmark, the 243 fits of `rows_hazard` with the lowest estimates cover .708 today.

So in the two registered cells the rule removes intervals of about the right width. On the other laws it removes intervals that are truly too short. The evidence for the rule is the lower half of the table.

**What the user gains and loses, over all fits.** In `rows_hazard` 4.9% of all fits show an interval that misses today, and 3.9% with the rule. For that the user loses 211 covering intervals and 32 misses in 3,000 fits. The kept intervals miss less evenly: 1.5% and 2.8% on the two sides, against 2.4% and 2.6% for all. On `haz-late24` the misses fall from 8.8% to .4% of all fits, and on `surv-dose40` from 14% to 1.5%.

**Remediation.** Replace the "Why" and "What it costs" paragraphs. Say that the rule is conservative in these cells, that their intervals are calibrated over all fits today, that the low coverage of the withheld set comes from the selection, and that the rule stays because the data cannot tell these fits from those of the early laws. Put the table of SE ratios and true-SD coverage in results, section 10. Do not cite .868 or .807 as proof of a defect on the study page.

### 3. Major: the cost at 60 thin rows is understated, and the docs have no place for it

**Evidence.**

- "About a tenth of the intervals for A V" holds for one coefficient at a time. An attempt of `rows_competing` loses at least one gated interval in 198 of 900 saved draws, 22%. The study publishes attempts, so its table will read about 22% beside a page that says a tenth.
- The registered law gives the thin group the same risk as everyone else. I ran the same hazard law with a log odds of -.8 for V at every visit (60 thin rows, 1,300 fits, V in the outcome model, exact truth by integration). The rule withholds **41%** of the intervals of a_V (536) and 8.7% of V (113). All intervals of a_V cover .955 today, the withheld ones .933. For the user who has a real protective effect in the group the loss is four times the stated one.
- The loss table in section 1 has no line for this case. Its lines on four nodes are for 24 and 80 rows and the coefficient of the group. Section 7 lists `inference.md` and one sentence in the user guide, with no text on this cost.

**Remediation.**

1. In section 1 and on the study page, state: with 60 thin rows, 40% of them treated, and four visits, a hazard fit loses about 8% of the intervals of A V, and with two causes about 22% of the fits lose at least one interval. With half the risk in the group the loss of A V is about 40%. These intervals cover about .95 over all fits, so good ones are lost. About 140 rows (one cause) or 200 (two causes) bring the loss under 1% when the risk is the same, and 140 are not enough when it is lower.
2. Name the places: the rule's section of `docs/technical-reference/inference.md`, the hazard part of `msm-projections.md`, `docs/user-guide/longitudinal-plans.md` with what to do (fewer visits or wider grid intervals, a coarser group, or read the point estimate), `scope-and-refusals.md`, and the study page.
3. Add the law with the lower risk as a reported cell of the new study.

### 4. Major: a targeted rerun does not fit two changed laws

**Evidence.** `method-benchmarking.md`, "Targeted regeneration record": a targeted rerun combines rows "under one unchanged study design", and its record must show an "unchanged design" in the combined analysis. The same document lists laws and cells as result-determining. Decision item 4 of rev 9 changes two laws, adds two cells, drops gates and may change the kept counts, and still claims this record.

The reason is right: "invalidated" includes "a probe that projects a failed verdict", and the census is one, for the unchanged cells.

**Remediation.** With finding 1 fixed, the rerun of the two cells at 60 rows is a targeted rerun in the declared sense: same design, reason "invalidated", complete keys of both cells, the rest inherited. The larger laws belong to the new study and need no such record. If the laws are changed inside `projection-thin-cells` after all, that is a new design: it needs a design review, a declaration and a complete regeneration.

### 5. Major: the pilot has no pass rule, and a red final run has no reading

**Evidence.** 5.2 item 3 says "a cell whose pilot does not predict a pass", with no probability. Section 5.1 has one (.95 for each cell, .10 for the sum of the misses), and 5.2 does not refer to it. Nothing says what follows when the declared run is red at 140 or 200 rows, or when the pilot asks for more fits than the budget holds.

The gates have a fair chance, but not a safe one. The exact 99% interval needs a share of .9425 at 60,000 fits and .9415 at 160,000:

| true coverage | pass at 60,000 | at 160,000 |
| --- | --- | --- |
| .942 | .30 | .79 |
| .943 | .71 | .99 |
| .944 | .95 | 1.00 |

| cell | author | mine | pooled |
| --- | --- | --- | --- |
| hazard 140, V and a_V | .953, .948 (2,400) | .963, .944 (1,200) | .956, .947 |
| competing 200, V_1, a_V_1, V_2, a_V_2 | .941, .939, .947, .947 (1,200) | .962, .952, .956, .956 (500) | .947, .943, .950, .950 |

The pooled a_V_1 of .943 has a Monte Carlo error of .006, so the pilot is needed. The other gates look safe in my draws: SE ratios are .99 to 1.07 with a Monte Carlo error of .02 to .03, and 4 of 1,200 and 0 of 500 attempts lose an interval. The width gate was measured by nobody. It reads the intercept, passed with 1.0005 at 60 rows, and is not at risk.

**Remediation.** Declare in 5.2: the pilot is 20,000 fits on seeds outside every published stream; the kept count is the smallest of a fixed list that gives each cell a predicted pass probability of at least .95, averaged over the pilot's error, over all its gates; the largest count is fixed now (200,000 is the study's largest today). A cell that misses it is published as `reporting`. A red cell in the declared run is published red with an owner row, and nothing is moved.

### 6. Minor: the inherited cells "stand" on 400 fits

0 of 400 leaves up to 1.1% new withholdings at 99%, and `rows_binary` already loses .46% of a gate of 1%. My 1,600 further attempts found none, so the upper limit is .23% and the judgement holds. **Remediation:** record 0 of 2,000 for `rows_binary` and 0 of 1,000 for `packed_ratio` in results, section 10, and give these cells the `recorded-before` row.

### 7. Minor: the evidence rows for V, V_1 and V_2 are not mentioned

`tests/studies/evidence/support_dispositions.py:154-155` names `rows_hazard` V and `rows_competing` V_1 and V_2. The interval of V is hardly touched at 60 rows (2 of 3,000 withheld, .955 covered). Under rev 9 its passing evidence at 60 rows would lose its gate, and under finding 1 it turns red through the attempt count. **Remediation:** add to 5.2 which rows change there, and what the label of a hazard projection at fewer than 140 thin rows rests on.

### 8. Minor: the coverage of the reported cells is conditional

A kept fit shows every interval, so 60-row coverage will be that of the 78% to 92% of attempts that lose nothing. **Remediation:** publish beside it the coverage over all fits with main's rule and the withheld set's size.

### 9. Minor: the stop rule has been used up

The table in 2a, question 4 sends the row back to section 2 on 5 new withholdings in 400. Rev 9 did so and kept the rule. **Remediation:** add one line to that table: the stop was met on 2026-12-28, the rule was kept on the evidence of the other laws, and the two cells are published red.

### 10. Nit

2.4 says "none of them passes there and holds elsewhere". Name the laws that decide it: `surv-early40` and `surv-early60`. On `late24` the cuts of .20 and .30 show the same coverage as .10.

## What I did not check

The code of the rule, the replicate and score census cells, and the sections that rev 9 does not change. My law with the lower risk and the one with node risks .1 and .2 ran on one seed stream each, so their shares carry a Monte Carlo error of about 1.5 points.

## Remediation (the row's session, plan rev 10)

| finding | answer |
| --- | --- |
| 1 | accepted. Both cells stay as declared and are published red under `reporting`; `hazard_140` and `competing_200` are new cells of the new study |
| 2 | accepted after a recomputation from the saved draws (`probes/v.py`). The true-SD coverage of a_V_1 and a_V_2 comes out at .835 and .790, not .797 and .782: the script uses each fit's own critical value, the review 1.96, which gives its figures again. The reading is the same |
| 3 | accepted: section 1, section 7, and the reported cell `hazard_60_low` |
| 4 | accepted: the targeted rerun covers the two unchanged cells only |
| 5 | accepted: pass rule, largest size and red reading in 5.1 |
| 6 to 10 | accepted |
