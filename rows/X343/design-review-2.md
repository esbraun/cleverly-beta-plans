# X343 repeat design review: `working-model-few-events` and the rerun of two `projection-thin-cells` cells

**Verdict: queue after fixes.** Read at cleverly-tmle `859a661a`, plan rev 11. One blocker, in the merge of study 2. It must be fixed before the shards start, because a merge accepts only shards of its own commit. Study 1 can run once the sentence or the gate of S1 is corrected. No law, seed, size or limit has to change.

Counts: 1 blocker, 1 should-fix, 3 nits.

## Gated cells whose law, size or gate changed

Misses are averaged over the pilot's error (Jeffreys) with my own code, from the pickles.

| cell | what changed | pilot | predicted miss |
| --- | --- | --- | --- |
| `blip_group` | law (cost .9 to 1.1) | silent 2,001 of 2,001 withheld, coverage .996, control .921 | 1e-7 |
| `loss_confounded` | law (confounding doubled) | 0 and 0 of 2,000 | 5e-4, both coefficients |
| `hazard_causes` | pilot read again | 2,521 of 2,589 silent withheld, 0 of 2,182 varying | 2e-5 |
| `loss_terms` | pilot read again | 103 (`d`) and 162 (`B1`) of 2,000, limit 12% | .013, all from `B1` |
| `loss_nodes` | pilot read again | 1 and 89 of 2,000, limit 10% | 3e-7 |
| `hazard_140` | 60,000 kept fits | coverage .9498, .9532; SE ratio 1.005, 1.004; 12 of 20,012 attempts lost | 5e-5 |
| `competing_200` | 60,000 kept fits | coverage .9529, .9497, .9532, .9519; SE ratio .990 to 1.006; 6 of 10,006 lost | .0018, nearly all coverage of `a_V_1` |
| the 18 other gated cells | the intercept gate, where there is one | no intercept withheld | at most 3e-5 each |

**Sum of misses: .0153, so all gates pass together with probability at least .985** (rule: .90). It includes the chance that a decision sample is not filled (at most 2e-13). It leaves out the width gates of the two hazard cells (pilot ratio at most 1.0005 against 1.005) and their primary gates (largest pilot bias .04 SD against a margin of .25), whose misses are negligible.

## Blocker

### B1. The merge of study 2 still accepts any wrong primary row, and a wrong value in a moved property row

`tests/canonical/projection_thin_cells/rerun.py`, `replay` (moved = every primary row that differs) and `rule_off`. The new step fits the moved key again **with the rule off** and compares that refit with the **committed** row. The row from the shard, which is the row that gets published, enters neither side. So the step proves that the code without the rule gives the old row, and says nothing about the new one.

I ran `Rerun().draw_and_fit` on 12 replicates of each cell, and the property replay with `rule_off` on 24 replicates of `rows_hazard`:

| input | result |
| --- | --- |
| honest shard rows | accepted; 4 of 24 primary fits moved |
| 1 added to the estimate of **all 24** primary fits | **accepted**, recorded as 24 moved and 24 "equal with the rule off" |
| 1 added to an unmoved primary fit | **accepted** |
| 1 added to a really moved primary fit, `covered` set to 0 | **accepted** |
| 1 added to a moved property fit, `covered` set to 0 | **accepted** |
| 1 added to an unmoved property fit | refused |

- The two new tests do not see this. `test_a_moved_primary_fit_is_held_to_its_committed_rows` and `test_a_moved_fit_equals_its_committed_rows_with_the_rule_off` raise the **committed** rows by 1, not the shard's. The remediation text ("Tests refuse a primary row raised by 1") therefore does not describe the shard's rows.
- Consequence: the published primary rows of both cells, and the moved property rows, are checked by nothing. In a first 60 keys a cell, 9 (`rows_hazard`) and 19 (`rows_competing`) were moved, which projects to very roughly 24,000 and 19,000 property fits.

**Smallest fix.** Fit the same moved keys again also with the rule **on**, and hold the shard's rows to that refit (`replay(refit, new rows, moves=False)`), beside the present step. That covers every primary row that differs and the first 2,000 moved property fits of each cell. Record both counts, and say in the module that the later moved property fits are checked by their attempt counts alone. Add a test that raises the *new* row by 1, for a moved primary, an unmoved primary and a moved property fit. Cost: about 1,000 primary and 4,000 property fits, near one CPU-hour more in the merge.

**Changes the declaration:** yes, the merge conditions.

## Should-fix

### S1. The gates of `hazard_140` and `competing_200` pass on a sample that is not full

`tests/studies/working_model_few_events.py:52-53` declares that "a sample that the run did not fill passes no gate". That holds for `_share_gate`, and not for the two cells of T, whose table comes from `projection_thin_cells.gate_table`, which has no size check (`working_model_few_events.py:527`). With 30,000 of the 60,000 fits of each cell and calibrated values, all 21 gates of these cells passed. The design test does not see it, because it empties `THIN_CELLS` first (`test_a_gate_whose_sample_is_not_full_does_not_pass`).

The study's verdict has two other guards: a merge needs every key, and a gated row that lost a fit reads "failures not accountable", which is red. I read that rule and did not run it. So the exposure is `gates.csv` and a false sentence, not a false green study.

**Smallest fix.** After line 527, set `passed` to false for a cell whose rows are fewer than its `kept`, and test it. Or limit the sentence to the gates of the rule and name the accounting for T. **Changes the declaration:** yes, a stricter gate or its text.

## Nits

- **N1.** The audit of silent samples reads the property rows only, but `replicates.parquet` also carries primary rows of `rows_binary` and `packed_ratio`. I checked them: 7 of 2,000 first attempts of `rows_binary` have a silent set and none of `packed_ratio`, and the 7 fits equal their committed rows today. The carried primary rows stand. Say in the text that the audit covers property samples, or add this check. Text only.
- **N2.** Plan 5.1 (lines 339 and 347) still gives the first laws of `blip_group` and `loss_confounded`. The module is right. Update the plan. No change.
- **N3.** `loss_confounded` has practical positivity trouble: for each regimen 9.5% of the rows follow with probability below .01 and 2.2% below .001. That is harmless for a loss gate and explains the .914 for `d`. The page should say so, so that nobody reads that coverage as evidence. No change.

## The checks

1. **Laws.** No finding. `blip_group`: (.9 - .5) - (.1 - .3) = .6, and .604 (error .002) from the arm means of 4,000 samples. `loss_confounded`: nothing has an effect, so `d` and `V` are 0, and the mean risk is .0233824 by quadrature, as declared. Declared treatments are fair coins; see N3 for the confounded law.
2. **Controls.** No finding. With the weights left in the loading, `loss_confounded` withholds 40 (`d`) and 33 (`V`) of 200 new samples, against 0 and 0 as shipped; the gate allows 9 of 2,000. All 18 controls miss their limit with a pilot coverage of at most .924.
3. **Sizes.** No finding. The constants of the design test match the pickles. 112 pilot fits, 4 in each of the 28 cells, replay at `859a661a` with a difference of 0. Stopping the pilot of `competing_200` at 10,000 does not matter: the pilot's error is in the .0018.
4. **Vacuous gates.** S1. The intercept gate now reads one fixed fit for each replicate, and `_share_gate` refuses a short sample.
5. **Study 2.** B1. Accepted: honest primary rows, and honest property rows of 60 keys in each cell. Refused: a wrong carried witness (1e-4) and a carried row changed in the join (1e-6). The bytes of the committed files are hashed before the run.
6. **Red reading and policy.** No finding. Both stand in the modules before the run, with the diagnosis first. The saved draws put the chance of a red primary bias gate in study 2 at .023 or less for each coefficient, so it needs no line of its own.

**Tests run.** All 61 of the design test of study 1, and the 6 rerun tests of study 2, pass.

**Limits.** I did not review the rule again, and did not run a whole shard and merge. The projected numbers of moved property fits come from 60 keys a cell.

## Third look, at `41f64336`

**Verdict: queue after one more fix.** B1 is closed. The fix of S1 adds a new blocker: the declared run of study 1 would be red for certain.

### B2 (new blocker). The three width gates of the larger hazard cells fail on a complete run

`tests/studies/working_model_few_events.py:528-532` requires `held[name] == cell.replicates(target)`. For an ungated target `thin.Cell.replicates` is `min(kept, 10,000)` (`projection_thin_cells.py:224-227`), so it is 10,000 for `one`, `one_1` and `one_2`. This study writes every reading for every key (`_thin_fit` loops over `cell.pairs`; the study's own fit of `hazard_140` replicate 15,000 has both `one` rows), so those cells hold 60,000 rows.

With complete, calibrated synthetic rows (60,000 a cell):

| rows | gates of `hazard_140` that pass | of `competing_200` |
| --- | --- | --- |
| complete | 6 of 7 | 12 of 14 |
| 30,000 a cell | 0 of 7 | 0 of 14 |
| one fit of `hazard_140` missing | 0 of 7 | 12 of 14 |

The failing gates are the widths of the intercepts. The new design test passes because it reads `V` and `a_V` only, with a stub for the gate table.

**Smallest fix.** Compare with `cell.kept`, which every reading of this study must have. Extend the test to every gated and width reading of both cells on complete rows, with the real `thin.gate_table`. **Changes the declaration:** yes, the code of a gate. No size changes.

### B1: closed

Same probes as before, 12 primary replicates a cell and 24 property replicates of `rows_hazard`. Honest rows are accepted (4 moved primary fits and 2 moved property fits confirmed). Refused: 1 added to all primary rows, to an unmoved one, to a moved one; `covered` flipped in a moved one; 1e-6 added to a standard error; 1 added to a moved and to an unmoved property fit; and an unmoved property fit whose attempt counts were forged to look moved.

Two ways around remain:

- **N4 (nit).** Shard rows on which the rule never acted equal the committed ones, so nothing moves and the merge accepts them with `moved: 0`. The resume key makes this unlikely, and the `withheld` gate would then be green against its declared reading. Refuse a declared merge in which a selected cell has no moved fit.
- **N5 (nit).** A wrong value in a moved property fit after the first 2,000 of its cell passes. The module gives the limit of 2,000 but does not say that the later ones are held to their attempt counts alone. One sentence.

The 40 tests of the two design modules that touch gates, tables or the rerun pass at this commit, so no test sees B2.

## Fourth look, at `363cc3d8`

**Verdict: queue as is.** B2, N4 and N5 are closed, and this diff adds no finding.

- **B2.** The count is compared with `cell.kept`. On my synthetic rows, with the real gate table:

| rows | gates of `hazard_140` that pass | of `competing_200` |
| --- | --- | --- |
| complete, 60,000 a cell | 7 of 7 | 14 of 14 |
| 30,000 a cell | 0 of 7 | 0 of 14 |
| one fit of `hazard_140` missing | 0 of 7 | 14 of 14 |
| one fit of `competing_200` missing | 7 of 7 | 0 of 14 |

- The new test uses the real gate table and every reading, so it would have caught B2.
- **N4.** `_acted` refuses a selected cell of 1,000 keys or more with no moved fit, in both phases. It cannot plausibly refuse an honest run: 4 of 24 primary fits and 28 of 120 property fits were moved in my samples, and each phase has at least 2,000 keys a cell.
- **N5.** The module now says that moved property fits after the first 2,000 are not fitted again.

The 40 gate, table and rerun tests of the two design modules pass. I did not run a whole shard and merge.
