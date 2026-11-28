# X54 PR D, S-a `few-cluster-floor-tmle` and S-b `few-cluster-floor-cross-fitted-ltmle`: post-pilot redeclaration

Branch `claude/x54-part-d`. Pilot commits: `a1d08d08` (S-a) and `03ba966a` (S-b), 400 draws per
cell on the `"pilot"` stream. Redeclaration commit: `c141ba8f`. The design test
(`tests/unit/test_few_cluster_floor_design.py`) recomputes every number below from the committed
`pilot-summary.csv`, and it also rebuilds `pilot-sizing.csv` from that summary. Narrow checks
passed: `test_few_cluster_floor_design`, `test_few_cluster_control` and `test_study_provenance`
(228 passed), plus ruff on the changed files.

## Readings

### Family sizing (M5)

M5 sets R per family. Starting from the expected floor, the plug-in probability that every cell
passes must reach 0.95. R rises in steps of 400 from 4,000 up to a cap of 6,000.

| study | family | expected floor | R | plug-in | predictive (reported) | target met |
| --- | --- | --- | --- | --- | --- | --- |
| S-a | tmle_in_sample | 10 | 6,000 | 0.0047 | 0.048 | no |
| S-a | tmle_stacked (d5 reads this R) | 10 | 6,000 | 0.966 | 0.274 | yes |
| S-a | tmle_fold_evaluated | 10 | 6,000 | 1.8e-12 | 0.263 | no |
| S-a | drtmle_known | 10 | 6,000 | 0.920 | 0.567 | no |
| S-a | ltmle_in_sample | 20 | 4,000 | 0.999 | 0.633 | yes |
| S-b | ltmle_cross_fitted | 19 | 4,000 | 1.000 | 0.814 | yes |

### What drives each shortfall (cells at or above the expected floor)

- **tmle_in_sample**: `tmle_in_sample_known` `equal10` J10, the anchor. Its pilot coverage is
  0.900, so G1 passes with probability 0.005 at 6,000. Every other cell at or above 10 has a
  pass probability of at least 0.998. For context, the committed `clustered-few-cluster-tmle`
  cell `tmle_in_sample__equal10__j10` (oracle learner) reads 0.930 at 4,000 draws. The pilot
  figure is about 2 SD below that and is probably noise, but the declaration cannot assume so.
- **tmle_fold_evaluated**: the J10 controls in both configurations. Their paired IID/cluster
  ratio is 0.804 (known) and 0.808 (estimated), so clause 1's 99% upper end cannot fall below
  0.80. Its power is 0.000. `tmle_fold_evaluated_known` J10 also covers 0.9125, with G1 at 0.762.
- **drtmle_known**: `equal10` J30 covers 0.915, with G1 at 0.920. No single cell falls below
  0.90, so the shortfall comes from the product across cells.
- **tmle_stacked**: met (J10 and J30 known `equal10` sit at 0.983 each).

### Part (c), (C) admissibility (`pilot-candidates.csv`)

| family | cells | discordance | P(clause (i) in every cell), (C) as good as (A) |
| --- | --- | --- | --- |
| tmle_in_sample | 44 | 4.7% | 0.993 |
| tmle_stacked | 30 | 1.0% | 1.000 |
| ltmle_in_sample | 38 | 1.7% | 1.000 |
| ltmle_cross_fitted | 26 | 1.5% | 1.000 |

`JACKKNIFE_SHORTFALLS` is empty in both studies.

### Losses

S-a lost 105 keys, all `DataError`, all at 4 to 7 clusters. The progress note called them
"all training support", but only 31 are. By cause:

- 58 singular GLM solves (`glm:_solve`). Of these, 43 are the d5 estimated treatment GLM at
  J4, which loses 47 of its 400 keys there (11.8%).
- 31 training-support refusals: fold-evaluated at J4, J5 and J7; DR-TMLE and stacked at J4.
- 10 GLM separations.
- 6 DR-TMLE foldwise leave-two-out refusals (`drtmle_known` at J4).

S-b lost no key.

### Timing (`pilot-timing.csv`)

| study | projected at declared R | at R = 6,000 everywhere | declared | 1.25 limit |
| --- | --- | --- | --- | --- |
| S-a | 42.9 CPU-h | 43.2 | 60 | 75 |
| S-b | 13.3 CPU-h | 14.9 | 22 | 27.5 |

Both are within budget. The budgets stand.

## Decisions, with reasons

1. **R.** S-a: `PROPERTY_REPLICATES` is 6,000 for `tmle_in_sample`, `tmle_stacked`,
   `tmle_fold_evaluated` and `drtmle_known`, and 4,000 for `ltmle_in_sample`. S-b: 4,000. Both
   follow mechanically from M5.
2. **Shortfalls are declared, not rescued.** `PILOT_SHORTFALLS` = {tmle_in_sample,
   tmle_fold_evaluated, drtmle_known} in S-a and empty in S-b. M5 says that when 6,000 does not
   reach the target, R stays at 6,000 and the shortfall is recorded. No floor, threshold, margin,
   law or ladder moves.
3. **The declared route at the cap.** Every shortfall is driven by a cell at or above the anchor
   (10). If such a cell is red in the run, `declared_route` reads it as `defect suspect:
   {counts}`, and `family_floor` keeps the floor at the anchor. The family is diagnosed first. The
   red is held by `X54-cluster-floor` under `finite-sample (plug-in sizing)` only after a
   no-defect diagnosis is recorded in `NO_DEFECT_DIAGNOSES`. That dict is empty at the
   declaration, and the design test asserts so.
   - For `tmle_fold_evaluated`, this means the floor will almost surely stay at 10. The J10
     control has no power, and a count below 10 can pass only if 10 passes. A diagnosis would
     find control power, not an estimator defect.
   - For `tmle_in_sample`, the floor stays at 10 unless the anchor cell recovers toward its
     committed 0.930.
   - For `drtmle_known`, a red at J30 alone would also keep the floor at 10. Counts above the
     anchor never raise a floor.
4. **Control predicted reds now read both clauses** (`few_cluster_floor_pilot.control_power`).
   Before, the pilot tested only clause 1 when deciding whether a control is a predicted red.
   Clause 2 is the positive arm's shown-only SE-ratio upper end at most 1.20. The plan's general
   rule is "a cell whose predicted pass probability under the declared reading is below 0.90".
   The control's declared reading has both clauses, and you asked for the controls that turn red
   jointly with a positive.
   - This adds one red: `tmle_stacked_estimated__unequal_informative__j7__iid_t_control`
     (clause 2 at 0.503). The positive's shown-only SE ratio is 1.153 on the corrected shown
     set (rev 3.7, B1); the 1.134 first quoted here was the all-row ratio.
   - The other controls that also fail clause 2 were already listed through clause 1:
     `drtmle_known` `equal10` J8 and `unequal_informative` J4; fold-evaluated estimated J4 and J5
     (shown SE ratio 28 and 23); d5 estimated J4 to J9; stacked estimated `unequal_informative`
     J4.
5. **Sizing reads the shown-only SE ratio** (`floor.sizing_inputs`), corrected after the
   confirmation (B1). As committed in `c141ba8f` the gate's "shown" set was the finite-SE set,
   which kept withheld rows that carry an SE, while `shown_se_ratio` reads `withheld == 0`; the
   sizing paired the second's point with the first's SD (for example `drtmle_known` `equal10`
   J5: 1.088 gate-centred against 1.182). The gate now reads `withheld == 0` with a finite
   positive SE, so the gate, the sizing point and the SD read one set. No R or family figure
   changes, because no cell at or above an expected floor has a withheld draw.
6. **`--resize`.** The pilot can now rewrite `pilot-sizing.csv` from the committed
   `pilot-summary.csv` without refitting. That was how the committed file was regenerated. The
   diff is the one added row, and every figure is byte-identical.
7. **m-c5** was already closed in `efb652fa`. The post-run test reads the committed
   `properties.csv` and no longer re-summarizes the rows. The other confirmation minors m-c1 to
   m-c4 were closed there too.
8. **Primary `failure_bound`** is `{"cleverly": 0.01}` in both records (`PRIMARY_FAILURE_BOUND`),
   and `test_declared_record` asserts it.
9. **The `shown_only` declaration text.** It is now stated in both `regenerate.py` docstrings and
   both property-module docstrings:
   - the SE ratios read the shown draws, meaning those with a finite positive SE;
   - the paired ratio reads the draws both arms show;
   - coverage still counts every withheld draw as a miss;
   - a cell with fewer than two shown draws publishes no SE ratio, and its control fails.

   Before this commit, the "What is gated" paragraphs did not mention it.

## Predicted reds and owners

Every predicted red is a published `few_cluster_reference` row, keyed as
`RedKey(slug, "property", "few_cluster_reference/<cell>")` with slug `few-cluster-floor-tmle` or
`few-cluster-floor-cross-fitted-ltmle`. Every one names the owner `X54-cluster-floor`, which is in
`owner_ids()`. The new design test `test_every_predicted_red_has_a_reading_and_an_owner` checks
four things:

- the key is published;
- the reading matches the cell's position (below the anchor, a control reads `control power`
  and a positive reads availability or finite-sample; at or above the anchor, the reading is
  `finite-sample (plug-in sizing)`);
- `NO_DEFECT_DIAGNOSES` is empty;
- the joint clause-2 control is listed beside its positive.

The `red_cells.CLAIMS` entries are written after the run, from the actual reds, because the
ledger requires every claimed row to be red.

**S-a, 65 rows (55 for the floor families, 10 for the reported d5 reading).**

| family | reading | cells (fit, law, J, arm) |
| --- | --- | --- |
| tmle_in_sample | below floor (finite-sample) | estimated: equal10 J4, J5; unequal J4, J7. known: equal10 J4, J5, J8 (t_reference) |
| tmle_in_sample | finite-sample (plug-in sizing), anchor; no owner until diagnosed | known equal10 J10 t_reference |
| tmle_stacked | below floor (availability) | estimated equal10 J4, J5 t_reference |
| tmle_stacked | below floor (finite-sample) | estimated unequal J4, J5, J7; known equal10 J4, J5 (t_reference) |
| tmle_stacked | control power | estimated equal10 J4, J5, J6; estimated unequal J4, **J7 (joint, clause 2)**; known equal10 J4 (iid_t_control) |
| tmle_fold_evaluated | below floor (finite-sample) | estimated J4, J5, J6, J8; known J4, J5, J6, J8 (t_reference, equal10) |
| tmle_fold_evaluated | control power | estimated J4, J5, J6, J7, J8; known J4, J5, J6, J7 (iid_t_control, equal10) |
| tmle_fold_evaluated | finite-sample (plug-in sizing), anchor; no owner until diagnosed | estimated J10 control; known J10 positive and control |
| drtmle_known | control power | equal10 J4, J5, J6, J8; unequal J4, J5 (iid_t_control) |
| ltmle_in_sample | below floor (finite-sample) | equal10 J4, J5, J6, J8, J10, J19; unequal J4, J7 (t_reference) |
| tmle_stacked_d5 (reported) | below floor (finite-sample) | estimated J4, J5, J6, J7; known J4 (t_reference, unequal) |
| tmle_stacked_d5 (reported) | control power | estimated J4, J5, J6, J7, J9 (iid_t_control, unequal) |

**S-b, 2 rows**, both `below floor (finite-sample)`: `ltmle_cross_fitted__unequal40__j7__t_reference`
(pilot coverage 0.900) and `__j8__t_reference` (0.9125).

## R and projected CPU-h per study

| study | R | projected | declared |
| --- | --- | --- | --- |
| S-a `few-cluster-floor-tmle` | 6,000 (point families and d5), 4,000 (in-sample LTMLE); (C) on the first 2,000 draws | 42.9 CPU-h | 60 |
| S-b `few-cluster-floor-cross-fitted-ltmle` | 4,000; (C) on the first 2,000 draws at J of 10 or more | 13.3 CPU-h | 22 |

## For the design-review confirmation

1. **Decision 4 (both clauses in the control predicted red).** It changes the pilot's red list
   by one row. Plan 5.1's sentence says "a cell where clause 1 cannot reach 0.90 power is a
   predicted red". Confirm that the general rule, read on both clauses, governs.
2. **Decision 5 (the shown-only SE-ratio point in the sizing).** It changes no figure. Confirm.
3. **The `control power` reading now covers clause 2 and cells with fewer than two shown
   draws** (the `CONTROL_READING` comment). `declared_route` already assigned that reading to
   every red control below the floor. However, the roadmap's `X54-cluster-floor` paragraph
   describes it as clause 1 only ("the paired IID-to-cluster SE ratio cannot be shown below
   0.80"). That sentence needs a clause-2 half before registration, and the edit goes through
   the prose procedure. I did not change it, to keep this commit to narrow checks.

## Open questions

- **Anchor reds with no owner.** Four predicted reds sit at the anchor (J10): `tmle_in_sample`
  known `equal10`, and three fold-evaluated rows. By rule, each is a defect suspect that no
  owner holds until someone records a diagnosis. For fold-evaluated, the cause is already
  visible in the pilot: the control has no power at a paired ratio of 0.80. Do we accept that a
  diagnosis will be written after the run, as declared? Or should the confirmation reviewer say
  now that `tmle_fold_evaluated` cannot lower its floor in this design? Either way, no rule
  changes.
- **The `tmle_in_sample_known` `equal10` J10 pilot coverage of 0.900**, against the committed
  0.930 at 4,000 draws, is probably pilot noise. If the run confirms it near 0.90, the shipped
  floor of 10 for in-sample TMLE is itself in question. That is a defect-suspect diagnosis, not
  a sizing matter.
- **Merging main.** The confirmation asked for `origin/main` (the #679 test-only change) to be
  merged once the redeclaration is committed. That is not done in `c141ba8f`. It goes before
  the runner brief.

## Next

1. Design-review confirmation of the three items above.
2. Merge main.
3. Runner brief for the two declared runs on the local queue. S-a takes about 43 CPU-h, about
   3 h of wall time at 16 cores; S-b takes about 13 CPU-h.
4. After the runs: the runs, registration, `red_cells.CLAIMS`, implementation review and the PR.

## Fixes after the confirmation

The review is "Confirmation (post-pilot, c141ba8f)" in `design-review-d.md`. The commits on
`claude/x54-part-d` are `9739a674` (B1 to B3), `07cdc073` (merge of `origin/main`, B4, and the
roadmap paragraph), `1f905f13` (declaration text, m1, m2, m4, m5) and `5d9688b3` (the plot-matrix
expectation the merge moved). Plan rev 3.7 records them.

| finding | fix | evidence |
| --- | --- | --- |
| B1 | The shown set is now `withheld == 0` plus a finite positive SE (`property_failures.shown_mask`), read by the verdict. Both pilot summaries were rebuilt with `--from-raw`, then `--resize` | `TestShownOnly` gains a witness where withheld rows keep an inflated SE; the SE-only selection moves the paired ratio by more than 0.01. The rebuilt summaries change only the SE-ratio columns and S-a's control verdicts. In the predicted reds, four positives at J4 and J5 move from `below floor (finite-sample)` to `below floor (availability)`: `tmle_stacked_known` and `tmle_fold_evaluated_known`, both `equal10`. The list still holds 65 + 2 rows. R and every family figure are unchanged |
| B2 | Both floor modules declare `few_cluster_rule(shown_only=True)` in `PROPERTY_RULES`. Its S9m and S5 worst cases take the lost count from the unfiltered cell, then drop withheld rows | `TestShownOnlyAccounting` uses one lost replicate, one withheld NaN-SE row and 20 withheld finite-SE rows. The all-row form raises. The shown form equals a hand computation. Keeping the withheld rows (mutation) moves the bound. Filtering before counting (mutation) changes the S4 set size |
| B3 | `declared_route` holds an anchor red as chance only with a diagnosis **and** agreement with the committed cell (`COMMITTED_CELLS`, `anchor_counterparts`, `agrees_with_committed`). A 5.8 row covers a disagreeing anchor red | Tests cover an agreeing red (held), a disagreeing red and one with no counterpart (defect suspects), and the skip mutation. The pilot's fold-evaluated J10 control (0.804) disagrees with the committed 0.758. `COMMITTED_CELLS` is checked against both committed `properties.csv` files |
| B4 | `origin/main` (`5d34744c`) is merged. The status text keeps `floor_table()` with `MINIMUM_FOLD_TRAINING_CLUSTERS`. The differential keeps both floor modules as synthetic modules | The smoke refits 2 pilot-stream draws of every key at J >= 10 after the merge. S-a: 344 keys, 1,548 rows. S-b: 104 keys, 468 rows. Both reproduce the committed pilot raw rows exactly (estimate, SE, withheld, trigger, reference df: 0 differ). The J4 to J7 loss and withheld shares predate the merge and stay records |
| m1 | `control_pass_probability` and the declaration say the two clauses are negatively dependent, so the product overstates joint power. It feeds only the predicted reds and the M5 plug-in | |
| m2 | `tmle_fold_evaluated` is declared F = 10 (`defect suspect: 10` until diagnosed). The first item of its diagnosis is the 0.804 against 0.758 comparison | Not done: the shared-seed comparison of about 400 draws before S-a, which the review called better |
| m3 | Plan 5.1 now reads "both clauses, at the R the family's sizing picks" | |
| m4 | The `--resize` docstring and `--help` send a verdict-code change to `--from-raw` | |
| m5 | The four S-a anchor reds share one set of 400 `equal10` draws: in-sample known 0.900, stacked known 0.918, fold-evaluated known 0.913, in-sample estimated 0.920. They are one event, not four, and the run's `property` stream draws new samples | |
| item 6 | The roadmap `X54-cluster-floor` paragraph and row now state four things: `control power` covers clause 1, the clause-2 joint red and fewer than two shown draws; shown-only means `withheld == 0`; the chance reading needs the committed-anchor agreement; fold-evaluated keeps F = 10. The d5 lost share is quoted as the pilot's 11.8%, to be replaced by the run's figure | `python -m tests.prose` shows no roadmap finding; `--update` left the ledger unchanged (22 findings, 0 undecided) |

Checks:

- Narrow: `test_few_cluster_floor_design`, `test_few_cluster_control`, `test_study_provenance`,
  `test_cluster_interval_floors` and `test_inference_status_registry` all pass.
- The merge touched floor and status code, so these ran too: `test_cluster_status`,
  `test_fold_training_floor`, `test_few_cluster_reference` and
  `test_longitudinal_cluster_status` (561 passed with the narrow set).
- Sweep and plot matrix: `test_sweep_coverage` and `test_capability_row_predicates` pass
  (437). `test_capability_row_sweep` and `test_plotting_result_matrix` were run on the subset
  `-k "cluster or fold or jackknife or few"` after a whole-file run hit its 40-minute limit.
  Two cases failed: `ltmle_jackknife` balance still expected the X103 placeholder, which main
  has now shipped. Fixed in `5d9688b3` (expect `draws`). The full files have not been run.

After the re-confirmation (`bdb5155`), two items landed before the run:

- `8799b746`, item 1. A shown-only clause on a cell with fewer than two shown draws and a
  lost draw now returns the complete-case reading. That reading fails, as the verdict does;
  before, the clause filled with NaN and raised.
- `8799b746` and `a28732b7`, item 2. A red at or above the anchor that has no committed
  counterpart sends its family to a redeclaration, and its floor stays at the anchor. Those
  counts are J15 and J39 of the point families, J39 of LTMLE, and any d5 cell. The rule is in
  code and in both declarations, and it is in the roadmap after the prose procedure: no gated
  finding, ledger unchanged.

