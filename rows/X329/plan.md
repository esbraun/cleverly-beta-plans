# X329 plan: count the followers of a learned rule as one block

Rev 1, 2026-12-24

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

At z = 0 the scarce arm of the two labelled draws is the control arm (12 to 17 rows, 6% of $\sum h^2$).

**The label is wrong, not the harness.**

1. The value of a deterministic rule has one clever covariate, $1\{A=d(W)\}h$. The variance sits on the rows that carry $h^2$, whichever arm they took. `regime_counts` already reads a known regime that way ("`ey_regime[r]` reads one arm, the followers of `r`"). The same rule, learned instead of declared, or read at a level of an intermediate, is counted by arm. Two fits with the same weights on the same rows get different labels.
2. The rule is discontinuous. `composition_count` skips an arm with no row in scope, so a rule that treats 0 rows reads `supported` and one that treats 1 row reads `experimental`. Twelve S5 draws at z = 1 have none and read `supported`.
3. The reason it prints does not hold. Freezing the fold rules of the 80 labelled draws and refitting them as known rules on 30 fresh samples each gives 2,400 fits at n = 2,000. The 896 fits with 1 to 20 treated followers cover 0.959 (normal reference); with SE/SD 1.025 on the overlapping 861 with 1 to 19. The interval is not short because an arm has few followers.
4. A harsher pilot, a known rule treating 2% or 4% with a treated residual SD 1, 3 or 10 times the control's (n = 1,000, 500 draws a cell), covers 0.932 to 0.964, SE/SD 0.950 to 1.038, at arm counts of 11 and 23 and one-block counts near 487.

**What the labelled draws do show.** On their own samples the 80 labelled z = 1 draws cover 0.850 (99% interval 0.721 to 0.936), with SE/SD 1.02 and a bias of +0.85 SD. The lowest tenth of draws by treated followers (at most 59) covers 0.90, and 328 of those 408 carry no label. This is selection, not a short variance: the sample that makes the rule treat few rows also makes the control mean look high. On the same draws the value of `Static(0)`, which reads no treated row, is off by the same amount (mean z 1.12, coverage 0.81 on the 80). Over all draws z = 1 covers 0.953. The interval is a marginal one, and no count of rows measures this. The label catches 80 of the 408 by accident and gives a false reason. The fact is worth telling a user, so section 3 documents it.

**Scope item 2** (does the S5 row still match what it licenses): yes. After the fix all 8,000 estimates read `supported`, which is the population the registered numbers were computed on.
**Scope item 3** (count and gate the share instead of stopping): not needed. `check_support` did its job: it caught a wrong label. It stays unchanged.

## 2. The change

In `_composition_labelled`, each estimate that is the value of one deterministic regime (`ey_learned_rule`, `ey_optimal_rule`, `ey_known_regime`, `ey_regime`, marginal or in a stratum) is counted on that regime's own followers, as one block. `composition_count` gains `one_block=False`; `_regime_rows` gains an optional regime column; `_own_regime` maps the name to its column. For a complete-data fit this equals `regime_counts(...).label_count` of the same rule declared as a known one.

- **Never tighter on the same rows.** For disjoint blocks with sums $S_a=\sum h^2$, $T_a=\sum h^4$ and counts at least $m$, $(\sum S_a)^2\ge\sum S_a^2\ge m\sum T_a$. So one block over the same rows counts at least the smallest arm.
- **Tighter where it was wrong.** Today a fit with `Static(0)` beside the rule reads the rows that follow *any* regime of the fit for every estimate. The value now reads its own followers only.
- **No follower.** A regime no row follows has count 0 and is labelled, as in `regime_counts`.
- **Unchanged:** the floors, the label's status and meaning, every contrast, stochastic regimes, policies, tilts, working models, effect modification, `treatment_observation` arm means, arm means at an intermediate level, and draws without a count.

Contrasts keep the by-arm count of today. A contrast of a rule with `Static(0)` cancels off the rows the rule treats, so its variance does sit on few rows when the rule treats few. A pilot (known rules treating 1% to 20%, n = 1,000, 600 draws a cell) found coverage 0.932 to 0.953 and SE/SD 0.98 to 1.08 with no trend in that count, so there is no evidence of a defect to fix there.

The label text of a one-block count says "rows ..., among those that follow the rule".

## 3. Documentation

- `docs/technical-reference/inference.md`, "Arm leverage correction": the value of a learned rule, or of a rule at an intermediate level, is counted on all the rows that follow it; contrasts and the rest by arm. No correction is claimed.
- `docs/technical-reference/method-evidence/learned-rule-ovb-limits.md`: the S5 conditional reading of section 1 (draws whose rule treats few rows cover less, because of selection; the numbers; the marginal coverage), as a diagnostic made after the run. The same sentence, without a gate, in the `limits` of T47.
- A row in `tests/canonical/recorded-before.md` only if its rule asks for one: no registered number moves.

## 4. Tests

| claim | test | fails when |
| --- | --- | --- |
| parity with a known rule | the one-block count of a learned rule equals `regime_counts` label count for the same column, and a hand count | arms are split |
| S5 replicate 1 reads `supported` at both levels, and `check_support` passes | `test_learned_rule_ovb_limits_design.py`, on the study's own property seed | the count goes back to the by-arm minimum (mutation in the test) |
| continuity | rules treating 0, 1 and 2 rows get the same label on a fit with many other followers | the empty-arm skip decides |
| the label still fires | the sparse learned-rule, stratum and intermediate witnesses of `test_arm_leverage_compositions.py` stay labelled; a rule whose followers' weight sits on few rows is labelled | the count is skipped |
| own followers | with `Static(0)` beside a rule with few followers, the rule's value is labelled and `Static(0)`'s is not | rows of any regime are read |
| unchanged | a contrast, a stochastic regime and an intermediate arm mean keep the by-arm count | the block rule leaks |

Then the unit files that read these functions, the label of every committed learned-rule study's first draws before and after (a table in `progress.md`; every move explained), and a 4,000-draw S5 label count after the change.

## 5. Studies

No study reruns. The change moves no estimate, standard error or interval, and no registered verdict reads this label except through `check_support`, whose demand is met again. The acceptance test of the row is a rerun of the S5 cell's label check on all 4,000 property draws.

## 6. Plots, refutations and sensitivity

No new estimator, target or option. The label reaches summaries, plots, sweeps (`_retarget_leverage` calls the same function) and the omitted-variable bounds through the estimate's `Support`, so no other route needs a change.

## 7. Other open work

X319 (`claude/project-thread-95tudv`) edits `label_sparse_arms`, `uncorrected_arm_note`, `_labelled` and the docstring of `_composition_labelled`; X313 (`claude/project-thread-751ciw`) edits `_with_leverage`, `regime_counts` and `arm_counts`. Both threads said they do not touch `composition_count` or `_regime_rows` and will take this change from main. So this change stays inside those functions.

## Evidence

[labels.py](evidence/labels.py) (labels and both counts per draw), [read_counts.py](evidence/read_counts.py), [coverage_by_label.py](evidence/coverage_by_label.py), [replay.py](evidence/replay.py), [contrast_pilot.py](evidence/contrast_pilot.py), [heteroscedastic_pilot.py](evidence/heteroscedastic_pilot.py). They write to `/tmp`; run them from a cleverly-tmle checkout.
