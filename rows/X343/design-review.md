# X343 design review: `working-model-few-events` and the targeted rerun of `projection-thin-cells`

**Verdict: queue after fixes.** Read at cleverly-tmle `6ed8d443`, plan rev 10. Neither design has to be redone. The merge of study 2 has one check that cannot fail, and it must be fixed before the shards run, because a merge accepts only shards of its own commit. Study 1 needs one stronger loss law and four additions to its declaration.

Two cells cannot be judged yet: `hazard_140` and `competing_200` had no pilot rows at the time of this review.

Counts: 1 blocker, 7 should-fix, 5 nits.

## Gated cells of study 1

The pass probability is one minus the sum of the misses of all gates of the cell, from `pilot_size.py` on the pilot. Control power is the chance that the old intervals fail as declared. "Smallest set" is the smallest of the sets of deciding rows in a sample: its mean and its minimum over 400 smoke draws. The silent share is that of the pilot's decided fits.

| cell | pass probability | control power | old and kept coverage in the pilot | smallest set, mean (minimum) | silent share |
| --- | --- | --- | --- | --- | --- |
| `ltmle_group` | above .9999 | above .9999 | .924, .979 | 20 (10) | .36 |
| `ltmle_dose` | above .9999 | above .9999 | .829, .997 | 20 (8) | .29 |
| `ltmle_large_dose` | above .9999 | above .9999 | .911, .989 | 30 (20) | .25 |
| `sdr_dose` | above .9999 | above .9999 | .828, .992 | 20 (10) | .29 |
| `ipsi_dose` | above .9999 | above .9999 | .807, .997 | 24 (24) | .22 |
| `survival_dose` | above .9999 | above .9999 | .883, .993 | 19 (8) | .38 |
| `survival_late` | above .9999 | above .9999 | .908, .988 | 10 (3) | .58 |
| `survival_early` | above .9999 | none declared | .935, .977 | 16 (7) | .20 |
| `hazard_dose` | above .9999 | above .9999 | .889, .993 | 19 (9) | .39 |
| `hazard_causes` | above .9999 | none declared | .960, .968 | 14 (7) | .54 |
| `blip_group`, new law | above .9999 | above .9999 | .921, .996 | 12 (12) | .29 |
| `point_group` | above .9999 | above .9999 | .823, .997 | 24 (24) | .29 |
| `point_dose` | above .9999 | above .9999 | .805, .996 | 24 (24) | .22 |
| `projection_group` | above .9999 | above .9999 | .905, .993 | 12 (12) | .49 |
| `continuous_dose` | above .9999 | above .9999 | .795, .997 | 19 (14) | .37 |
| `score_slope` | above .9999 | above .9999 | .814, .999 | 12 (12) | .83 |
| `score_spread` | above .9999 | above .9999 | .849, .999 | 12 (12) | .83 |
| `dose_spread` | above .9999 | above .9999 | .894, .989 | 24 (14) | .12 |
| `clustered_dose` | above .9999 | above .9999 | .793, .998 | 24 (24) | .26 |
| `weighted_dose` | above .9999 | above .9999 | .822, .978 | 24 (24) | .20 |
| `loss_confounded` | .9995 | .55 against its named defect (finding S1) | .943 and .960 (`d`, `V`) | none | none |
| `loss_terms` | .9995 | not measured on the named defect; the plan puts it near 46% withheld against 12% | .947 and .957 | none | none |
| `loss_nodes` | above .9999 | without netting `V` loses 30 of 40, against 10% | .958 and .980 | none | none |
| `hazard_140`, `competing_200` | no pilot rows yet | no control | | 140 and 200 rows | |

**Sum of misses: .001** over the 23 cells with a pilot. The two hazard cells may each miss by up to .05 under the size rule, so the total could reach .101. The size rule should therefore also ask that the sum stays at or below .10 (nit N1).

## Blocker

### B1. The replay of the primary rows of study 2 cannot fail, and moved property rows are not checked

`tests/canonical/projection_thin_cells/rerun.py`, `replay`, the branch `if "fit_attempts" not in new`. Primary rows carry no attempt count, so every row that differs is counted as moved by the rule and nothing is refused.

- **Shown.** I refitted 60 primary keys of `rows_hazard` and 25 of `rows_competing`, and added 1 to every estimate. The replay accepted the result: 120 of 120 rows "moved", and 100 of 100.
- The module text says that "each fit that the rule does not withhold equals its committed rows". For primary rows this is not checked.
- Property rows have the same gap in part. A row with more attempts passes when the added ones were withheld for any reason, so a withholding by another change since the baseline would pass as the work of this rule.

**Smallest fix.** Refit each moved key once more with the rule off, and require its committed rows. `_projection_leverage.WITHHELD_SHARE = inf` turns the rule off, as the design test of study 1 already does. I ran this: with the rule off nothing moved and every difference was 0, on 150 property keys of `rows_hazard` (900 rows, 102 moved with the rule on), 60 primary keys of `rows_hazard` (120 rows, 12 moved) and 25 of `rows_competing` (100 rows, 24 moved). Do it for all moved primary keys, and for all moved property keys or a fixed first number of them. All of them are about 8% of 160,000 keys and 22% of 60,000, near 5 CPU-hours. Add a test in which a corrupted primary row is refused.

**Changes the declaration:** yes, the conditions of the merge. No law, seed, size or gate changes.

## Should-fix

### S1. `loss_confounded` does not reliably see the defect it is there for

The red reading (`working_model_few_events.py`, "Red reading") says that this cell points at a weight left in the loading. I put the weights back into the loading (`OutcomeRows.scale` set to 1) on 600 draws of the law. The rule then withheld 0 of 600 intervals of `d` and 3 of 600 of `V`. The gate allows 9 of 2,000. At a rate of .005 it turns red with probability .54, and averaged over the 3 in 600 with .55.

**Smallest fix.** Strengthen the confounding coefficient from 1 to 2 in both treatment models. On 250 draws the shipped rule withheld 0 of either coefficient, and the version with the weights withheld 43 of `d` and 34 of `V`. At 1.5 it withheld only 3 and 6. The truth does not change, because nothing has an effect. The new law needs its pilot of 2,000 fits, a few CPU-minutes. If the law stays, the red reading must not name this defect.

**Changes the declaration:** yes, one law.

### S2. The red reading of study 1 is incomplete, and for the two hazard cells it skips the diagnosis

- "A red gate of `hazard_140` or `competing_200` is published red with an owner row" has no condition. `method-benchmarking.md`, "Red cells", asks for a diagnosis first, and `guide/studies.md` says that an unfixed defect never ends as an owner row.
- The gates `bystander`, `classes`, `se_ratio`, `width` and `withheld`, and a sample that is not filled, have no reading.
- Plan 2a (4) says that a red decision or loss gate stops the row and sends it back to section 2. The module does not say so.
- The record is `gated`. The text does not say that a red cell moves the study to `reporting` only after a diagnosis that finds no defect.

**Smallest fix.** Four sentences in the module text. **Changes the declaration:** yes, its text only.

### S3. The red reading of study 2 expects too little

`rerun.py` expects only `withheld` to be red and calls any other new red gate a finding. Plan 5.2 already says that the SE ratio of `a_V_2` may follow. I took the row's saved draws of these cells and kept the fits in which every gated coefficient is shown:

| coefficient | fits kept | SE ratio, before and after | coverage after |
| --- | --- | --- | --- |
| `rows_hazard`, `a_V` | 2,755 of 3,000 | .979, 1.022 (error .014) | .958 |
| `rows_competing`, `a_V_1` | 700 of 898 | .977, 1.073 (.027) | .966 |
| `rows_competing`, `a_V_2` | 700 of 898 | .937, 1.116 (.029) | .964 |

With a band that ends at 1.07, `a_V_2` is expected red and `a_V_1` is about even. The upper end of the coverage band, .97, is also near for `rows_competing`.

**Smallest fix.** Name these gates as possible reds on the conservative side, caused by dropping the samples with few events. A red below the band, or in any other cell, stays a finding. **Changes the declaration:** yes, its text only.

### S4. The reason for the 1e-5 tolerance is wrong, and the selected cells do not need it

`rerun.py` says that a critical value comes from `beta_quantile` since the committed run. No interval of these cells reads that function: `src/cleverly/inference/delta.py` takes its values from `scipy.stats.t` and `scipy.stats.norm`, and `beta_quantile` is used only under `src/cleverly/validation/`.

- The drift is real. Among the 5 witnesses of each of the 39 carried cells, the largest shift was 2.2e-6 for a width and 2.4e-6 for a p-value. It appears only in the well-supported coefficients of continuous outcomes, whose interval is the skew-widened t. Its degrees of freedom moved, from 1,258.7 to 1,271.1 in the first sample of `rows_ltmle`. The source at the baseline commit, run on this machine, gives the committed numbers exactly, so the cause is code and not the runtime.
- `tests/canonical/recorded-before.md` already names the cause: X327, a count of the rows behind a Student t that skips curve values of rounding size, at most 1e-5.
- The selected cells use the plain interval, and their rows replay with a difference of 0.

`testing-strategy.md` says that passing a tolerance does not explain a difference, so the text matters.

**Smallest fix.** Cite X327 and the ledger row. Keep 1e-5 for the witnesses of the carried cells alone, and hold the selected cells to 1e-9 in every column. **Changes the declaration:** yes, the reason and a stricter tolerance.

### S5. The record of the targeted rerun misses required items

Compared with "Targeted regeneration record" and "Targeted reruns":

| required | in the record |
| --- | --- |
| baseline runtime and clean-state flag | missing |
| baseline module hashes, kept beside the new ones | missing. The new manifest writes the current hashes in `study_module_sha256`, also for the carried rows |
| every inherited artifact verified against its hash | missing. The hashes are copied from the manifest, and the bytes of the row files are never hashed |
| carried rows equal to the committed ones after the join | not checked or recorded |
| key counts of the selection, by phase | missing; only cell names |

**Smallest fix.** Copy `generated_with` and `study_module_sha256` of the baseline manifest into `targeted_rerun.baseline`. Hash the files before they are read and refuse a mismatch. Record the key counts, and a digest of the carried rows before and after the join. **Changes the declaration:** no, the record only.

### S6. The claim that no other cell loses an interval rests on a census of 400 to 2,000 fits

`rerun.py` states it as a fact, and five witnesses a cell cannot see a loss of one fit in a thousand. The documents ask for an audit that finds every affected key. It is cheap, so I ran it, and **the claim holds**:

- I drew again the committed kept sample of every key of the six other cells with a yes/no or event outcome: `rows_binary` and `packed_ratio` (60,000 each), `rows_ratio_32`, `rows_ratio_60` and `rows_logit` (10,000 each) and `dense_hazard` (20,000). In none of the 170,000 samples does a deciding cell show one outcome value. All other carried cells have a normal outcome, where the rule has nothing to read.
- I also refitted 929 carried keys that had lost at least one attempt. All reproduced their committed rows, attempts included.

**Smallest fix.** Put the audit in the rerun module or in its test, and write its counts into the record. It takes three minutes on one core. **Changes the declaration:** no.

### S7. The pass probabilities are not in the design test, and the blip law needs its history

- `guide/studies.md`, "Sizing", and plan 5.1 say that the design test computes each pass probability and their sum. `test_working_model_few_events_design.py` computes none. They exist only in `pilot_size.py` in the plans repository. Fix: put the pilot counts and the calculation in the test, as `test_projection_thin_cells_design.py` does for its sizes.
- The declaration should say that `blip_group` first had a cost uniform on .5 to 1.5, and why it was changed. On that law the old intervals covered .955 of 5,000 pilot fits. The defect was there (.878 among the silent samples), and wide intervals in the other samples (.987) hid it. A reader of the new cell alone would think that the old rule fails at every cost. Fix: one sentence in the module and one on the study's page.

**Changes the declaration:** yes, its text and the recorded probabilities.

## Nits

- **N1.** `THIN_KEPT` is one number for both hazard cells, and the size rule chooses for each cell. Use two numbers, and ask that the total of the misses stays at or below .10. Changes the declaration.
- **N2.** If a hazard cell becomes reported, change only its `kind` to `"reported"` and leave `gated` as it is. An empty `gated` would take its scenario out of the primary phase. `test_the_limits_and_samples_are_the_declared_ones` then needs the same change. Changes the declaration only in that case.
- **N3.** "Every limit is an exact 99% one" is not true of the `bystander` gate. It reads all decided fits, and their number is random. Its count also takes in attempts that are not in its denominator, which can only make the gate stricter. The pilot has no withheld intercept in any cell, so nothing depends on it. Correct the sentence. Text only.
- **N4.** A quarter of the decided fits of `ipsi_dose` go either way and are in no decision gate. The pilot shows 0 of 2,601 withheld. Report the number on the page. No change.
- **N5.** The rerun gives `projection_thin_cells` a new manifest, so its row in `recorded-before.md` will fail its test. The row is still true for the carried cells. Pin it again at registration and do not drop it. No change.

## The checks, one by one

1. **Laws.** No finding. I computed the truths of nine cells again. `blip_group`: (.9 - .5) - (.1 - .3) = .6. `survival_dose`, `survival_late`, `survival_early`, `hazard_dose`, `score_slope` and `score_spread` by adaptive quadrature, and `hazard_causes` (-.34) and `dose_spread` (.06) by hand: all agree to 14 digits or better. Positivity holds: every declared treatment is a fair coin. The new `blip_group` law is approved. It keeps the estimand and the probabilities. The old intervals of its silent samples cover .736 and the others .996, so the failure comes from the samples that the rule is about. Its trial draws and its pilot used different replicates.
2. **Controls.** All 18 controls fail with a pilot coverage of at most .924, against a limit of about .944 at 10,000 fits. The defects of `survival_early`, `score_spread`, `dose_spread` and `loss_nodes` also show: without the cap `survival_early` withholds 12 of 50 silent samples in place of 37, and without the separated top group the two spread laws withhold 0 of 53 and 0 of 28 in place of all. The exception is S1.
3. **Pass probabilities.** The arithmetic of `pilot_size.py` is right: the band of counts, the Jeffreys average, and the chance that a sample is filled. The claim on "the first k in stream order" is right for the silent, varying, coverage, control and loss samples. Attempts are independent, a replicate stops at its first shown fit, and the joined sequence is again an independent one, so a fixed first number of a class is binomial. The exception is N3. The script does not count the `classes` gate or the primary gates of the hazard cells; the `classes` shares in the pilot are at least .11 against .05. The pilot ran at an earlier commit, and 144 of its keys replayed at the current one with a largest difference of 1e-16.
4. **Something to measure.** The class of a sample is read from the sample and the design alone; `working_model_few_events_law.py` never imports the rule. The reading `before` is what the library reported: on 858 readings over all 26 cells it equals the library at the merge base `f51e492a` exactly, and the same 26 are without an interval.
5. **Resume and shards.** No finding. The five roots differ, the 4,000 primary seeds are distinct and meet no root, and the cell codes differ. The 43 design tests run here pass, the shard and merge test among them.
6. **Declaration.** The red reading and the `gated` policy stand in the module before the run. **The red reading of study 1 is approved with the changes of S1 and S2, and that of study 2 with the change of S3.**
7. **Reuse boundary.** The carried rows are true of the shipped code (S6). The replay catches a change that reaches every fit, and not a rare one, which is why the audit is needed. The join keeps the order and the types, and the gates, attempts, counts, summaries and verdicts are computed from the complete rows. I ran the joined path on six replicates a cell.
8. **Primary replay.** Not strong enough (B1).

## Limits of this review

The two larger hazard cells have no pilot, so their sizes, their pass probabilities and the final sum are open. The numbers of S3 come from saved draws of the row's own probes. The replay with the rule off covered the property keys of `rows_hazard` and the primary keys of both cells; the property keys of `rows_competing` were not run with the rule off. I did not run a whole shard and merge.

## Remediation, at `d2ae27d3`

| finding | done |
| --- | --- |
| B1 | every moved primary fit, and the first 2,000 moved property fits of each cell, are fitted again with the rule off and must equal their committed rows. Tests refuse a primary row raised by 1 and a moved property row raised by 1 |
| S1 | `loss_confounded` has `logit P(A1) = 2 X` and `logit P(A2) = 2 L + A1 - 0.5`. New pilot: 0 of 2,000 withheld for either coefficient. With the weights left in the loading, 44 and 36 of 200 |
| S2, S3 | both red readings are complete, with the diagnosis first and the stop of plan 2a |
| S4 | the text names X327. The 1e-5 applies to the limits of the carried witnesses alone, and the selected cells are held to 1e-9 |
| S5 | the record has the baseline's runtime, clean flag, module and file hashes, the key counts, and the digest of the carried rows before and after the join. The bytes of every committed file are hashed before the run |
| S6 | the audit of the six discrete carried cells runs in the merge, and its counts go into the record |
| S7 | the design test holds the pilot's counts and computes each pass probability and their sum. The module states the first law of `blip_group` |
| N1 | one kept count for each hazard cell. The sum of the misses enters the size rule |
| N2 to N5 | N3 corrected in the text. N2, N4 and N5 are kept for the size decision, the page and the registration |
