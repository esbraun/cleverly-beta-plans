# X329 plan: count the followers of a learned rule as one block

Rev 7, 2026-12-24

Code is cited at cleverly-tmle `946392b3`.

## 1. Triage

**What moved the label.** cleverly-tmle PR 1257 (merge `4940e26b`, 2026-12-22) added `TMLE._composition_labelled` (`estimators/tmle.py`) and `composition_count` (`estimators/_arm_leverage.py`). They give a composition `sparse_arm_plugin`, hence `experimental`, when the smallest arm count is under the floor of 20 (cross-fitted). `learned-rule-ovb-limits` ran on 2026-12-18.

**What it reads on S5.** The rows at level `z` that follow the rule, split by arm; the count is the smaller arm's $(\sum h^2)^2/\sum h^4$, $h = w/(\hat g\hat q_z)$. At `z = 1` the optimal rule treats 25%, and on some draws the learned rule treats few rows.

| all 4,000 property draws of S5 | z = 0 | z = 1 |
| --- | --- | --- |
| labelled `experimental` | 2 | 80 |
| count that fired, median (labelled draws) | 12 | 11 |
| count of all followers as one block, smallest over all draws | 82.7 | 206 |
| share of $\sum h^2$ on the rule's treated rows, mean over labelled draws | 0.94 | 0.029 |

At z = 0 the scarce arm of the two labelled draws is the control arm (8 and 17 rows, 6% of $\sum h^2$).

**The label is wrong, not the harness.**

1. The value of a deterministic rule has one clever covariate, $1\{A=d(W)\}h$. The variance sits on the rows that carry $h^2$, whichever arm they took. `regime_counts` already reads a known regime that way ("`ey_regime[r]` reads one arm, the followers of `r`"). The same rule, learned instead of declared, or read at a level of an intermediate, is counted by arm. Two fits with the same weights on the same rows get different labels.
2. The rule is discontinuous. `composition_count` skips an arm with no row in scope, so a rule that treats 0 rows reads `supported` and one that treats 1 row reads `experimental`. Twelve S5 draws at z = 1 have none and read `supported`.
3. The reason it prints does not hold. Freezing the fold rules of the 80 labelled draws and refitting them as known rules on 30 fresh samples each gives 2,400 fits at n = 2,000. The 896 fits with 1 to 20 treated followers cover 0.959 (normal reference), with SE/SD 1.029. With comparable residual variances in the arms, few followers in one arm do not make the interval short.
4. A harsher pilot, a known rule treating 2% or 4% with a treated residual SD 1, 3 or 10 times the control's (n = 1,000, 500 draws a cell), covers 0.932 to 0.964, SE/SD 0.950 to 1.038, at arm counts of 11 and 23 and one-block counts near 487. The count reads $h^2$ and not the residuals, so this has a limit: at a ratio of 20 the plan review found 0.848 on the 92 fits with an arm count of at most 10. The known-regime count has the same limit. The review found no cross-fitted fit that a support row covers and that turns `supported` with a short interval.

**What the labelled draws do show.** On their own samples the 80 labelled z = 1 draws cover 0.850 (99% interval 0.721 to 0.936), with SE/SD 1.02 and a bias of +0.85 SD. The lowest tenth of draws by treated followers (at most 59) covers 0.90, and 328 of those 408 carry no label. This is selection, not a short variance: the sample that makes the rule treat few rows also makes the control mean look high. On the same draws the value of `Static(0)`, which reads no treated row, is off by the same amount (mean z 1.12, coverage 0.81 on the 80). Over all draws z = 1 covers 0.953. The interval is a marginal one, and no count of rows measures this. The larger sibling study agrees: in the S5 z = 1 cell of `ovb-limit-default-level`, 461 labelled draws report a limit, whose one-sided 95% lower limit covers 0.79 and upper limit 0.996, so the value is overstated there. The next paragraph measures what the label was worth as a warning.

**Did the old label warn of something true?** Yes in S5, for a reason it does not state. `evidence/marked_draws.py` refits draws of `ovb-limit-default-level` (n = 2,000): in S5 at z = 1 all 476 marked draws, 1,500 random unmarked ones and the 1,200 unmarked ones whose rule gains least; in S4 stratum 2 all 27 marked, 600 random and 300 low-gain ones. The limit study adds its own 80 and 11 marked draws. Intervals are 99% Clopper-Pearson.

| value of the learned rule | draws | coverage of the 95% interval | mean z |
| --- | --- | --- | --- |
| S5 z = 1, marked, larger study | 476 | 0.876 (0.832 to 0.912) | +0.96 |
| S5 z = 1, marked, limit study | 80 | 0.850 (0.721 to 0.936) | +0.85 |
| S5 z = 1, unmarked, larger study | 1,500 | 0.947 (0.930 to 0.961) | -0.01 |
| S5 z = 1, unmarked, limit study | 3,920 | 0.955 (0.946 to 0.963) | |
| S4 stratum 2, marked, larger study | 27 | 0.852 (0.603 to 0.974) | -0.92 |
| S4 stratum 2, marked, limit study | 11 | 1.000 (0.618 to 1.000) | -0.46 |
| S4 stratum 2, unmarked, larger study | 600 | 0.955 (0.929 to 0.974) | +0.07 |

S4 has too few marked draws to decide: 34 of 38 covered. In S5 the under-coverage is real. Selection of a one-sided rule explains it; an added effect of the small arm is not excluded:

- **Small arm without selection covers.** The frozen rules on fresh samples cover 0.959 with 1 to 20 treated followers (point 3).
- **Selection without the small arm does not.** The always-control value reads no treated row. On the same 476 draws it covers 0.805 (0.754 to 0.849), mean z +1.22; on the 1,500 random unmarked ones 0.951.
- **With no treated follower at all it is worst, and the old label was silent.** 34 of the refitted unmarked draws have a rule that treats no one: coverage 0.588 (0.357 to 0.794), mean z +1.83.
- **It fades with the treated share, across the floor.** Coverage by the share the rule treats: marked at most 1%, 0.764 (72 draws); marked 1% to 2%, 0.812 (101); unmarked 4% to 6%, 0.890 (173); unmarked 6% to 10%, 0.938 (550). The unmarked rows of this list include the low-gain draws, so they describe such draws and not a random sample.
- **The standard error is not short.** SE/SD on the marked draws is 1.08. Nearly all misses are values that are too high (12.2% against 0.2%).

So the old label is a real but partial warning with a false reason. A one-sided rule is not in itself a sign of trouble: in S4 stratum 2 most learned rules treat everyone, which is right there, and those draws cover 0.951.

**Scope item 2** (does the S5 row still match what it licenses): yes. After the fix all 8,000 estimates read `supported`, which is the population the registered numbers were computed on.
**Scope item 3** (count and gate the share instead of stopping): not needed. `check_support` did its job: it caught a wrong label. It stays unchanged.

**Decided (Eric, 2026-12-24, card): (a).** The choice was: What a user sees on these fits: (a) `supported`, with a caution on the estimate that states the true reason, on the draws the old label marked; (b) `experimental` kept, with the true reason, so the study counts and gates its share of such draws; (c) `supported`, and the fact in the docs only (the branch today). Recommended: (a). The method's coverage is validated on average over samples, these draws included, which is what the status certifies, and the reader still learns that this sample is one where the value tends to be off. Section 3 changes with the choice.

**What (a) does.** Two conditions on a learned rule's value, on a cross-fitted fit. Neither sets the label. They read the weighted share of rows that the rule gives another treatment than its most common one, in the value's stratum: the warning `one_sided_rule` where it is above 0 and at most 5%, the note `one_treatment_rule` where it is 0. With repeated splits any draw at or under 5% counts.

| S5 at z = 1, the two studies | draws | covered |
| --- | --- | --- |
| no one treated | 47 | 0.70 (0.51 to 0.86) |
| above 0, at most 5% | 647 | 0.867 (0.829 to 0.899) |
| 5% to 10%, limit study only | 171 | 0.930 |
| over 10%, limit study only | 3,723 | 0.957 |

These read the library's own interval and the share of the sample's rows; the earlier tables of this section read estimate ± 1.96 SE and move by at most 1.3 points ([second check](independent-review-2-check.md)). The larger study's draws are the refitted ones whose rule treats at most 7% in the population. None of the 1,500 random draws has so small a share outside the low-gain group, so the first two rows should hold nearly all such draws of the 20,000. The 5% is provisional.

Two triggers were dropped. The old arm count of the followers warned on small balanced samples: 22 of 40 fits at n = 100 whose rule splits the rows about evenly (review of the draft). One warning for both cases fired on all 4,000 S4 draws, where giving everyone in a stratum the same treatment is right. In strata 0 and 2 of S4 the note now prints on 7,987 of 8,000 values, which cover 0.950, and the warning on 13, all covered. All 4,000 S4 draws read `supported` in every row.

## 2. The change

On a cross-fitted fit, in `_composition_labelled`, each estimate that is the value of one deterministic regime (`ey_learned_rule`, `ey_optimal_rule`, `ey_known_regime`, `ey_regime`, marginal or in a stratum) is counted on that regime's own followers, as one block. `composition_count` gains `one_block=False`; `_regime_rows` gains an optional regime column; `_own_regime` maps the name to its column. For a complete-data fit this equals `regime_counts(...).label_count` of the same rule declared as a known one.

- **Weights of the reported estimate** (independent review, finding 1). A fold-evaluated value averages its folds equally, so a follower's weight also divides by the mass of its fold, and stratum. The count reads `_validation_weights`. On a clustered fit the count is over clusters (finding 3). Each draw divides by its own intermediate density (finding 2).
- **Never tighter on the same rows and weights.** The fold weights are an exception: a small stratum with unequal folds that read `supported` before can now be labelled. For disjoint blocks with sums $S_a=\sum h^2$, $T_a=\sum h^4$ and counts at least $m$, $(\sum S_a)^2\ge\sum S_a^2\ge m\sum T_a$. So one block over the same rows counts at least the smallest arm.
- **Tighter where it was wrong.** Today a fit with `Static(0)` beside the rule reads the rows that follow *any* regime of the fit for every estimate. The value now reads its own followers only.
- **In-sample fits keep today's by-arm count** and their floor of 160. That floor guards against nuisances that overfit a sparse arm, which a leverage count does not see, and the rule is learned on the same rows. The plan review measured 0.919 (0.877 to 0.950) on 406 in-sample fits that one block would have moved to `supported`.
- **No follower.** A regime no row follows has count 0 and is labelled, as in `regime_counts`.
- **Unchanged:** the floors, the label's status and meaning, every contrast, stochastic regimes (one whose density is 0 or 1 on every row of the sample is counted as the rule it equals there), policies, tilts, working models, effect modification, `treatment_observation` arm means, arm means at an intermediate level, and draws without a count.

Contrasts keep the by-arm count of today. A contrast of a rule with `Static(0)` cancels off the rows the rule treats, so its variance does sit on few rows when the rule treats few. A pilot (known rules treating 1% to 20%, n = 1,000, 600 draws a cell) found coverage 0.932 to 0.953 and SE/SD 0.98 to 1.08 with no trend in that count, so there is no evidence of a defect to fix there. A contrast of two *known* regimes that share rows is labelled at the smaller of their two one-block counts; the learned-rule contrast stays on the more cautious by-arm count.

Out of scope: an arm mean at an intermediate level (`ey1`) still takes the smaller of both arms, on the cautious side, while `ey_regime[Static(1)]` there takes its own followers. Roadmap F44(e), which this change edits, records it with the residual-weighted count.

The label text of a one-block count says "rows ..., among those that follow the rule".

## 3. Documentation

- `docs/technical-reference/inference.md`: "Arm leverage correction" and the `sparse_arm_plugin` row of the status table. A table says which rows each composition counts: a cross-fitted rule value all its followers, the same value in sample and every learned-rule contrast by arm. A plain fit of known regimes is not a composition: it keeps `regime_counts`, which counts followers as one block in sample too. The count ignores residual variances; no correction is claimed.
- `docs/user-guide/inference.md` ("Treatment groups with few effective rows") and `docs/roadmap.md` F44(e).
- `docs/technical-reference/method-evidence/learned-rule-ovb-limits.md`: the S5 conditional reading of section 1, both studies' numbers and its direction, as a diagnostic made after the run, saying that these draws now read `supported`. One sentence of it in the `limits` of T47.
- `docs/technical-reference/method-evidence/ovb-limit-default-level.md`: a Recorded before note (section 5).
- Text a user sees: a new sentence `SPARSE_RULE_UNCORRECTED` for the one-block case, chosen by the words "rows that follow the rule" in the note. The shared texts (`SPARSE_ARM_UNCORRECTED`, `shown_reason`) stay, so no committed notebook output goes stale. Docstrings of `_with_leverage`, `_composition_labelled`, `label_sparse_arms` and `composition_count`.

## 4. Tests

| claim | test | fails when |
| --- | --- | --- |
| parity with a known rule | the one-block count of a learned rule equals `regime_counts` label count for the same column, and a hand count | arms are split |
| S5 replicate 1 reads `supported` at both levels, and `check_support` passes | `test_learned_rule_ovb_limits_design.py`, on the study's own property seed | the count goes back to the by-arm minimum (mutation in the test) |
| continuity | rules treating 0, 1 and 2 rows get the same label on a fit with many other followers | the empty-arm skip decides |
| the label still fires | the sparse learned-rule, stratum and intermediate witnesses of `test_arm_leverage_compositions.py` stay labelled; a rule whose followers' weight sits on few rows is labelled | the count is skipped |
| own followers | with `Static(0)` beside a rule with few followers, the rule's value is labelled and `Static(0)`'s is not | rows of any regime are read |
| in-sample unchanged | an in-sample learned-rule fit with an arm count under 160 and a block count above it stays labelled | the `cross_fit` condition is dropped |
| every factor of the block | the parity and hand count with weights, an intermediate density, three arms, strata, the optimal-rule name, and a retarget at the fit's own bounds | a factor is dropped |
| (a missing outcome) | none: a cross-fitted rule value refuses `delta=` | |
| repeats | the smallest count over draws, and `nan` in one draw labels | `min` drops the `nan` |
| unchanged | a contrast, a stochastic regime and an intermediate arm mean keep the by-arm count | the block rule leaks |

`test_a_draw_without_a_count_labels_the_report` and `test_a_policy_reads_only_the_arms_it_assigns` stub the old signatures; their stubs change and their mutations stay.

Then the unit files that read these functions, the label of every committed learned-rule study's first draws before and after (a table in `progress.md`; every move explained), and a 4,000-draw S5 label count after the change.

## 5. Studies

No study reruns. The change moves no estimate, standard error or interval.

| study | class | why |
| --- | --- | --- |
| `learned-rule-ovb-limits` | stands | it stores no label; `check_support` gates S1 to S7. On main it stops on S5 and on a few S4 draws (stratum `s2`, whose rule treats few rows). The row's acceptance test is that every estimate of all 4,000 S4 and all 4,000 S5 property draws reads `supported` ([label_acceptance.py](evidence/label_acceptance.py)); S1, S2, S3, S6 and S7 hold no labelled draw among the 20,000 of the sibling study |
| `ovb-limit-default-level` | stands, with a `recorded-before.md` row and page note | it stores the status and gates an in-scope share of at least 0.90. Every draw with a labelled learned-rule value was refitted under the change ([default_level_shares.py](evidence/default_level_shares.py)): 489 of S5 and 27 of S4 (`S4_s2`). None stays labelled, and no estimate or standard error moves. Of the reported draws the share in scope rises from 0.970 to 0.993 at S5 z = 1, 0.9934 to 0.9936 at z = 0, and 0.9986 to 1 at `S4_s2`. In-scope coverage moves by at most 0.004, to 0.942 to 0.952 at S5 z = 1, inside 0.92 to 0.98. The labelled O cells are in-sample arm contrasts, which the change does not reach. No verdict flips |
| other learned-rule, optimal-rule and regime studies | unaffected | they gate on no label of a cross-fitted rule value. `in-sample-design-width` stores `label_supported` for a learned rule, but its fits are in-sample, which the change does not reach |

## 6. Plots, refutations and sensitivity

No new estimator, target or option. The label reaches summaries, plots, sweeps (`_retarget_leverage` calls the same function) and the omitted-variable bounds through the estimate's `Support`, so no other route needs a change.

## 7. Other open work

X319 (`claude/project-thread-95tudv`) edits `label_sparse_arms`, `uncorrected_arm_note`, `_labelled` and the docstring of `_composition_labelled`; X313 (`claude/project-thread-751ciw`) edits `_with_leverage`, `regime_counts` and `arm_counts`. Both threads said they do not touch `composition_count` or `_regime_rows` and will take this change from main. So this change stays inside those functions.

## Evidence

[labels.py](evidence/labels.py) (labels and both counts per draw), [read_counts.py](evidence/read_counts.py), [coverage_by_label.py](evidence/coverage_by_label.py), [replay.py](evidence/replay.py), [contrast_pilot.py](evidence/contrast_pilot.py), [heteroscedastic_pilot.py](evidence/heteroscedastic_pilot.py), [coverage_by_share.py](evidence/coverage_by_share.py), [marked_draws.py](evidence/marked_draws.py) (`S5 476 1200 1500` and `S4 27 300 600`) with its reader [marked_draws_read.py](evidence/marked_draws_read.py). They write to `/tmp`; run them from a cleverly-tmle checkout.
