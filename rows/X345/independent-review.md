# X345: independent review of the finished change

**Merge after fixes.** 0 blockers, 1 major, 2 minors. Reviewed: `git diff 3447345d...9318aa3d` against plan rev 8, on 2026-12-30.
The scripts are in [evidence-review/build](evidence-review/build). Run them from a checkout of cleverly-tmle with `PYTHONPATH=.`.

## Findings

### 1. Major: a group effect of a weighted targeting curve keeps its interval beside a constant arm

`src/cleverly/targeting_curves.py`, in `targeting_fit`: `constant(weights[("group_effect", edge)][layout.block_of_row] > 0)`.
A group's weight is the difference of two cumulative weights that are equal in theory above the group. In floating point they differ
by about 1e-16, and `> 0` takes that for membership. So rows above the group count as its rows, the arm seems to vary, and the interval is shown.

- [group_interval.py](evidence-review/build/group_interval.py): 600 weighted rows, the control arm costs 5 in every row of the group (.6, .8]. The interval is shown in 10 of 20 fits.
- [group_rows.py](evidence-review/build/group_rows.py): the set of rows is wrong for 578 of 2,298 groups, most of them weighted. Equal weights can fail too (777 rows, ten groups).
- Fix that was tried: take the rows whose share in the top `edge` minus their share in the top `previous` is above 0, from `_shares`. Those shares are cut to exactly 0 and 1. It is wrong in 0 of the 2,298.
- T20 has 600 equal weights and two groups, where the rounding does not occur. Add a weighted case with five groups.

### 2. Minor: the tolerance reads the stratum's largest value, not the fit's

Plan 2.2: `M` is the largest scored outcome of the fit, and every caller uses it. `constant_outcome_cells` takes it over the rows that it is given,
so a stratum has its own, in `_estimates_for`, `_modifier_cells`, `AdaptiveIPTW._targets` and `marginal.py`.
[stratum_scale.py](evidence-review/build/stratum_scale.py): a change score that is 0 or 5.6e-17 in one stratum and between 0 and 40 in the other.
`ate[V=1]` shows an interval with a standard error of 1e-11. Pass the fit's scale to the helper. The ATMLE's trial rows are all of its scored rows, so they stay.

### 3. Minor: five rules of the plan have no test that fails without them

The code is right in each case. These changes leave all 177 tests of the module green ([mutants.py](evidence-review/build/mutants.py)):

| rule | change that survives | test to add |
| --- | --- | --- |
| 2.4, a group other than `mean` counts whole while one member is shown | `any` in place of `all` over the members | [score_groups.py](evidence-review/build/score_groups.py), regimes |
| 2.4, it is left out when every member is withheld | never leave it out | the same script, `att` beside `ey1` |
| 2.4, a correction row goes by its arm | keep every correction row | the same script, DR-TMLE: arm 0 left out, arm 1 kept |
| 2.4 with a fixed intermediate level | read `data.observed` in `_score_equations` | the same script, `cde` |
| 2.2a, a working-model coefficient that does not read the constant regimen keeps its interval | flag every coefficient | [msm_coding.py](evidence-review/build/msm_coding.py): one indicator per regimen; `always` is shown |

Two more survive and need an answer in the report rather than a test when no input can separate them: `refit_trial_effect` without its own status
(a refit whose trial arm is constant although the original's is not, and the reverse), and the yes/no condition on the inherited range status
(section 3, line 1). Dropping `intermediate_value` in `CTMLE` also survives, but `CTMLE` refuses an intermediate, so nothing is missing there.

## The open points of the build

1. **T1, the diagnostic standard error (.19594 against .19661): keep the build.** The leverage correction skips every withheld status, for a yes/no outcome today as well.
   The correction repairs a variance that is biased low because an arm has few rows. It cannot supply the variance that a constant arm hides, so a corrected number would be no better. The number is labelled a
   diagnostic, and `inference.md` says that it is the one before the correction. Plan 4 T1 asked for equality with the check off; that holds for the curve and not for the corrected number.
2. **T18, simulated confounding: keep the build.** The surface reports point estimates and their displacement. It has no interval, test or label, and the point estimate of
   a withheld ATT is valid. A yes/no outcome with a constant arm gets the same surface (four cells, no failure, checked). A refusal would take away a valid result. The row of plan section 6 was wrong on this consumer.
3. **The split rank-zero test: sound.** The constant cost now meets the refusal of the arm first, which is what a user meets. The other case still reaches `has rank 0`:
   a tree predicts a varying cost exactly, so every curve is exactly 0. No assertion was weakened.
4. **The studies that were not counted: named, and no reason to rerun.** The three MTP studies have a continuous dose, so no arm exists and only the check at the last visit applies.
   It needs every follower to have one outcome. Their purchases and revenue vary among hundreds of rows, so no draw is expected to hit. The 13 with gaps are in [study-count.md](study-count.md).
   The old fit `working_model_few_events` (`ltmle_group__V__kept`, replicate 1) differs because of X337's outcome floor, which `tests/canonical/recorded-before.md` declares. Its outcome is a cost, so the new rule could reach it, but about half of its 560 rows outside the thin group have an event, so no regimen's followers can all hold one value.

## Verified, no finding

- An implementation of the rule of my own, on random laws with two or three arms, strata, weights, weights of 0, missing outcomes, a fixed intermediate level, yes/no and cost: the same
  answer on all 1,341 estimates of seeds 0 to 99, 248 of them withheld ([point_rule.py](evidence-review/build/point_rule.py)). `LTMLE`, `SDR` and `SequentialIPW` at two visits: the same on all 360 ([longitudinal_rule.py](evidence-review/build/longitudinal_rule.py)).
- Deliberate faults that the module catches: the rows below the cut, the group check, the arms of a stratum in `AdaptiveIPTW`, the warning's names.
- No threshold, seed, gate or registered artifact moved. The edits of three shared tests follow from the rule.
- Docs: the rule, its scale, the gap left to X385 and the advice for a cost fixed by design are stated with their conditions.

## Check of the repair

2026-12-30, at `904a210b` ([report](repair-report.md)). **All three findings are fixed, and nothing new was found.** The hold is cleared.

- Finding 1: `group_interval.py` shows the interval in 0 of 20 fits, and `group_rows.py`'s rule is the one in the code.
- Finding 2: all four places read the fit's scale, and `ate[V=1]` in `stratum_scale.py` is withheld.
- Finding 3: every change of the table, and both open survivors, now fail a test. So do putting the old group rule back, and the stratum's own scale at each of the four places: 12 of 12 caught.
- The rule of my own agrees again: 291 point estimates on fresh seeds and 360 longitudinal ones.
- 705 tests pass over the module, the targeting curves and the marginal bounds. No existing test was edited.
