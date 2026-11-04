# X11 PR J study design: `learned-rule-intermediate`

Declared on the cleverly-tmle worktree `/home/user/x11-pr-j`, branch `x11-pr-j`, in commit
b2d7b977 "Declare the learned-rule-intermediate study (X11 PR J)", on top of c44b067 ("Refuse the
learned-rule placebo of a level with an intermediate (X11 (j) review)"). No declared run was
made. The sections "Sizing rules" and "Probe rule" at the end were written before the pilot
readings they apply to, with their times.

Modules:
- `tests/studies/_learned_rule_intermediate_law.py`: the law (RM30's draw order, then `Z`, then
  `Y`), the learners (`declared`, `drop_w1`, the intermediate learner), the known rule
  `1{W1 > 0}`, the estimator, the grid quadrature (`rule_value` with the variance of `D*`,
  `optimal_rule`, `level_limit`, `drop_w1_limit`, `smallest_weight_product`), and the harness:
  fold refit with rule L4 at each level, the stored fold rules and realized rule checked per
  level, the truth and oracle SE by quadrature, the exactness gate (longhand variance with the
  `1{Z = z}/q` factor against the reported one, relative tolerance `1e-8`, raising
  `HarnessMismatch`), and the dropped-factor SE.
- `tests/studies/learned_rule_intermediate.py`: the record, `SUPPORT_ROWS`, the primary runner
  (one fit writes both levels' rows; `scenario_seed_owners = {"cde_z1": "cde_z0"}`).
- `tests/studies/learned_rule_intermediate_properties.py`: `PROPERTY_DRAWS`, the cells, the
  `term_dropped_control` rows, the necessity arms, `summarize_properties` and `PROPERTY_RULES`.
- `tests/canonical/learned_rule_intermediate/{__init__,regenerate}.py` and its README.

`tests/canonical/learned_rule_run.py` unions this study's seeds into `declared_sample_seeds()`
and names it in the docstring (result-neutral; new hash `09871e6c...` in the
`provenance-revisions.md` row, with a sentence naming PR J). The other X11 design tests and
`test_learned_rule_study_harness` add this study to their seed unions (+32,400; +42,400 as first declared) and to the smoke
loop.

Unit tests:
- `tests/unit/test_learned_rule_intermediate_design.py` (28 after the design review): the limits by quadrature, level 0
  equal to RM30's `non_exceptional` value, the known rule's gap at each level, positivity, the
  drop_w1 biases, the cells, manifest, module list, support rows, gates read, docstring numbers,
  the seeds (record, streams, rule-L3 suffixes, no overlap with RM30 or any X11 study, smoke,
  pilot labels) and the sizing from pinned pilot readings.
- `tests/unit/test_learned_rule_intermediate_harness.py` (31): the draw (RM30's first draws, the
  level-0 regression, cell means with a mutation, a Monte Carlo value and variance), learners,
  fits and support keys, the truth, a rule-L4 mutation, the exactness gate and its mutation,
  primary rows, the property path on the smoke record, and lost-fit accounting.

## Subject

`TMLE(learned_rule=LearnedRule(), n_folds=10, cv_evaluation=True, targeting_scheme="pooled",
g_bounds="auto", treatment_learner=..., intermediate_learner=...)` fitted with
`intermediate="Z"`, one result per level, each `ey_learned_rule[learned rule]`. The truth of a
row is the level value of its own fold rules, so `truth_varies_by_replicate=True`. The known
cell passes `interventions=[Rule(1{W1 > 0}, rule_kind="known")]` to the same fold-evaluated CDE
path (`ey_regime[w1>0]`). Support keys: learned P11, known P5, both splitting
`("fold_evaluated",)`, missing `("intermediate",)`; both read experimental now. `g` and `q` are
estimated in every cell, by correct logistic models.

## Law

RM30's covariates, `W1 ~ U(-1, 1)`, `W2 ~ Bern(0.5)`, `logit g0 = 0.3 W1 - 0.2 W2`;
`logit P(Z = 1 | A, W) = 0.2 + 0.6 A - 1.2 W1`;
`logit Qbar0(a, z, W) = 0.2 + 0.5 W1 - 0.3 W2 + 0.3 z + a (0.1 + W1 - 0.6 z)`.
At `z = 0` this is RM30 `non_exceptional`. The `Z` coefficient on `W1` (-1.2) was set before the
pilot so that the drop_w1 plug-in's bias is material at both levels (with -0.4 it was small at
`z = 1`); fixed by quadrature, not by a pilot.

| level | optimal rule | treated | value | bound | known-rule value | known bound | drop_w1 plug-in bias (SEs at n = 2,000) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `z = 0` | `1{W1 > -0.1}` | 0.55 | 0.577115 | 1.120917 | 0.576491 | 1.105274 | +0.098305 (3.27 by the trapezoid bound, which the design test pins; 3.26 by `quad`); its rule treats everyone |
| `z = 1` | `1{W1 > 0.5}` | 0.25 | 0.597071 | 0.882374 | 0.581904 | 0.855360 | -0.025308 (-1.17); its rule treats nobody |

The rules differ on 0.30025 of the population; the smallest `g0 q0` is 0.0450 (`a = 1`,
`z = 0`, `W1 = -1`). Trapezoid rule on 4,001 points of `W1` for each `W2`. The level-0 value
equals RM30's `non_exceptional` truth.

## Cells

| family | cell | law | n | R | role |
| --- | --- | --- | --- | --- | --- |
| primary | `cde_z0`, `cde_z1` (one fit) | intermediate | 2,000 | 1,200 | gated: bias leg, coverage floor, SE sanity per level |
| `interval_calibration` | `learned_z0`, `learned_z1` | intermediate | 2,000 | 20,000 | positive + shrunken (x0.80) + noise (one bound unit) + `term_dropped_control` (curve without `1{Z = z}/q`) |
| `interval_calibration` | `known_z0`, `known_z1` | intermediate | 2,000 | 10,000 | positive + shrunken + noise + `term_dropped_control` |
| `targeting_necessity` | `drop_w1_z0`, `drop_w1_z1` | intermediate | 2,000 | 1,200 | targeted positive against the untargeted fold-average plug-in; displacement >= 0.5 |

20 property cells (16 calibration, 4 necessity). One n, 2,000, in every cell. Total 32,400
draws and sample seeds (42,400 as first declared; see "Design review changes"). The verdicts
are `calibration_rule(efficiency_band=None)` (so the noise
control answers to the SE-ratio rule) and `necessity_rules`.

## Pilot (label 20270811, 4,000 draws per cell, n = 2,000, 4 jobs on shared cores)

No failed fit, no solver warning, rule L4 and the exactness gate on every row, in every cell.
Core-seconds per fit: learned 0.393, known 0.207, drop_w1 0.485.

| cell | SE ratio | std. bias | coverage [99% CI] | oracle/SD |
| --- | --- | --- | --- | --- |
| learned `z = 0` | 0.9778 | -0.0159 | 0.9463 [0.9364, 0.9550] | 0.966 |
| learned `z = 1` | 0.9589 | -0.0047 | 0.9360 [0.9254, 0.9456] | 0.952 |
| known `z = 0` | 1.0224 | +0.0054 | 0.9520 [0.9426, 0.9603] | 1.010 |
| known `z = 1` | 1.0075 | -0.0072 | 0.9478 [0.9380, 0.9564] | 1.001 |
| drop_w1 `z = 0` (targeted) | 0.9692 | +0.0356 | 0.9395 | 0.922 |
| drop_w1 `z = 1` (targeted) | 1.0181 | +0.0253 | 0.9493 | 1.004 |

Controls, (SE ratio, coverage): learned `z = 0` shrunken (0.782, 0.871), noise (0.707, 0.835),
term dropped (0.579, 0.741); learned `z = 1` shrunken (0.767, 0.866), noise (0.694, 0.826), term
dropped (0.712, 0.837); known `z = 0` shrunken (0.818, 0.892), noise (0.721, 0.844); known
`z = 1` shrunken (0.806, 0.883), noise (0.713, 0.837); known term dropped, read from the same
rows by the pilot summary (0.616, 0.779) and (0.778, 0.869). Necessity: the untargeted control's
standardized bias in its own SD is +3.91 at `z = 0` and -1.22 at `z = 1`; the displacement is
+3.04 and -1.16 positive-arm SDs (the verdict reads its absolute value). The known cell's
untargeted plug-in is centred (displacement -0.006, +0.013), as a correct outcome model implies.

Probe (label 20270823, learned cell, 4,000 draws, 0.450 core-s per fit): `z = 0` (0.9851,
-0.0216, 0.9490), `z = 1` (1.0035, -0.0088, 0.9525). Pooled 8,000: `z = 0` (0.9815, -0.0188,
0.9476), `z = 1` (0.9805, -0.0067, 0.9443); controls pooled: shrunken (0.785, 0.875) and
(0.784, 0.873), noise (0.704, 0.831) and (0.702, 0.830), term dropped (0.581, 0.740) and
(0.728, 0.844). The two `z = 1` SE ratios differ by 0.045, 2.6 SDs of the difference
(`sigma_P = 1.0692 / sqrt(8,000)` each); the diagnosis in "Probe rule" found no defect and the
probe reads as the first pilot's low draw.

## Sizing

The plan's rule (wave-2 plan, shared study rules) is the per-arm (per-cell) predictive rule; the
two levels are different settings, the case `per_arm_replicates` is for. Recomputed in
`test_learned_rule_intermediate_design`.

- Primary: pilot 1,200 (0.957; 800 gives 0.824); pooled 1,200 (0.999). Declared 1,200.
- Learned calibration: 20,000. The per-cell rule (product over the two levels >= 0.975) gives no
  count up to 40,000 on the first pilot (`z = 1` reaches 0.936 per cell at 40,000), which
  triggers the probe rule. The probe rule's fallback, fixed before the pooled reading it applies
  to, sets the count at the run-time budget. The per-cell rule alone gives 7,200 on the pooled
  8,000 draws. The budget figure (14,400 core-s), the equal split between the two calibration
  draws and the 2,000 grid were chosen after the readings (on the project's 400 grid the budget
  would give 21,200); none moves the learned count in a way that matters.
- Known calibration: 10,000, the per-cell rule on the 4,000-draw pilot (0.976). The fallback
  names the learned levels only (see "Design review changes").
- The arm-pooled rule (`replicates_from_pilot` over the two levels) was declared beside the
  per-cell rule. With two arms its 80% `tau` bound is 2.467 `sigma_P`, and on a 4,000-draw pilot
  it returns no count even at a mean ratio of exactly 1.000 (0.900 at 40,000). It is withdrawn
  as a sizing rule on that condition, which holds before any draw, not on a reading.
- Controls: each lies wholly below the SE-ratio band (0.93) at its count with probability
  above 0.999 (`control_pass`); every control's coverage is also below 0.92.
- Necessity: 1,200, the floor (0.99999; 400 gives 0.913).

Predicted pass of the learned draw (product over the two levels, SE leg times coverage band,
pilot error counted once; the review's table, pinned in the design test where marked):

| predictive reading | 7,200 | 20,000 |
| --- | --- | --- |
| declared per-cell rule, pooled 8,000 (the governing number; pinned) | 0.978 | **0.9998** |
| probe alone (pinned) | 0.982 | 0.9992 |
| first pilot alone, with its pilot error (pinned) | 0.592 | 0.868 |
| first pilot's readings as known (stress test, no pilot error; pinned) | 0.744 | 0.998 |
| `z = 1` SE leg with SD = half the pilot split (0.0223, 2.6 x the model's) | 0.87 | 0.945 |
| arm-pooled model (not a prediction for these cells) | | 0.907 |

The honest figure is 0.9998 under the declared model. If the 2.6 SD split between the two
`z = 1` pilots is read as real heterogeneity rather than chance, the floor is about 0.94; the
cell can fail only if its true ratio is below about 0.95. Known draw at 10,000: 0.9756
(0.9999 with the readings as known).

## Seeds

Record `SEED = 20271311`, `RESAMPLING_SEED = 20271312`. Rule-L3 suffixes: none for the two
calibration draws, `("retry", 1)` for the necessity draw. The first candidate, 20270151/52 (used
for the pilot sizing, no draw), had 3 of its 42,400 sample seeds equal to another X11 or RM30
study's. Candidates stepping by 10 were checked on seeds alone, in order: every one from 20270161
to 20271301 met 1 to 9 other seeds, except 20270811, which met none but is the pilot label and
meets one pilot seed; 20271311 meets none, and no pilot seed. At 32 bits, 42,400 seeds against
about 393,000 others expect about 3.9 meetings, so a clean candidate is a few-percent event.
The search ran on the 42,400 seeds first declared; the 32,400 now declared are a subset (the
known stream's first 10,000 instead of its first 20,000), so the result holds. Result-blind.
The design test pins it (`own & others == set()`), the pilot labels, the smoke
record and the harness count.

## Runtime and run

32,400 fits: primary 1,200 x 0.42, learned 20,000 x 0.42, known 10,000 x 0.207, necessity
1,200 x 0.485, about 11,600 core-s, roughly 48 min of fitting at 4 jobs; with the summary
bootstraps allow 60 to 70 min (42,400 fits, about 57 min, as first declared). Timed locally on
shared cores
(Python 3.13.17, numpy 2.5.4), not in the rule-L7 environment.

```bash
python -u -m tests.canonical.learned_rule_intermediate.regenerate --jobs 4 --output <empty scratch directory>
```

Smoke (`--replicates 4 --jobs 2 --allow-failures --property-harness-check 3`): exit 0 in 26 s,
ten artefacts and a manifest; the harness check fitted every one of the 18 property cells with
rule agreement 1 and no solver warning.

## Support rows (declared before the run)

- Learned, P11, splitting `fold_evaluated`, missing `intermediate`: added iff both primary
  levels (bias leg, coverage floor, SE sanity), every `learned_z0`/`learned_z1` calibration
  verdict (positive and three controls) and the `targeting_necessity` verdict pass.
- Known rule, P5, splitting `fold_evaluated`, missing `intermediate`: added iff every
  `known_z0`/`known_z1` calibration verdict (positive and three controls) passes. W-j1 then
  reduces the learned fit to a measured path. The P5 key does not tell a value from a contrast
  or a static regime from a dynamic one: once added, it also covers static regimes, contrasts
  between known regimes and any deterministic rule with a binary intermediate on the
  fold-evaluated path, none of them measured (T19's precedent: one dynamic-rule cell backs P5).

A red cell is diagnosed first; with no defect found it publishes red under `reporting` with an
owner row, and its row is not added. No row covers stacked or fold-targeted reports, contrasts,
strata, rule learners, weights, clusters, repeats or more than two arms; a non-binary
intermediate is refused at fit (DataError, X63).

## What registration must state

- Each level's interval targets the value of that level's own learned fold rules, not the
  optimal value at that level; one law, correct outcome, treatment and intermediate models.
- Quote the published SE ratio of each learned level with its 99% interval. The design record,
  not the page, carries the pilot readings and the split.
- The `term_dropped_control` cells, learned and known, show that the `1{Z = z}/q` factor is
  needed for valid intervals;
  `targeting_necessity` shows that targeting removes the plug-in's bias when the outcome model
  leaves out a confounder of both `A` and `Z`.
- The known-rule cell is the first evidence for the known-rule fold-evaluated CDE path; T30 is a
  different configuration.

## Deviations and choices

- Pilot-driven: the probe (its rule was fixed after reading the learned cell and before the
  others finished); every count; for the learned draw, the budget figure, its equal split and
  the 2,000 grid of the fallback.
- The arm-pooled rule is withdrawn as a sizing rule on the condition that it returns no count
  for two arms on a 4,000-draw pilot at any mean (see "Sizing").
- The pilot script's seed check first read all three cells for the probe label and refused it;
  it now reads the drawn cells only (see the note below). No draw had been made.
- Not pilot-driven: the law, learners, n = 2,000, the x0.80 factor, the noise unit, the 0.5
  displacement, the record seed (chosen on seed overlap only).

## Open questions

1. Resolved by the design review: the known draw is cut to 10,000 (2,070 core-s, about 9 min
   at 4 jobs).
2. The run is about 57 min on pilot timings on shared cores; on an unloaded machine it should be
   shorter.
3. Registration chores outside this PR: `descriptions.py`, clause bindings, the method-evidence
   page, `_support_rows.py`, `index.md` row 27, the ledger.
4. `test_method_evidence.py::test_every_verdict_writer_is_read_by_a_property_module` and similar
   registration-coupled checks are expected to fail until registration, as for G, H and I (see
   the commit's check list).

## Declared rules


## Sizing rules (fixed before the pilot, 2026-11-01 22:58)

Every count is the smallest multiple of 400, at least 1,200 (the floor of 1,000 as a multiple of
400), whose predictive probability that every verdict leg of its family that can fail passes is
at least 0.95. The predictive law of each reading adds the pilot's own error once (pilot SD) and
the run's error once; no second pilot error is added (the conditional stress test reads the
readings as known at one adverse pilot SE).

- **Primary** (scenarios `cde_z0` and `cde_z1`, one draw writes both): for each level, the bias
  leg (99% interval of the standardized bias inside ±0.25, the F2 `bias_pass` rule) times the
  coverage floor (exact 99% lower bound at or above 0.90). The family-wise probability is the
  product over the two levels and the two legs.
- **`interval_calibration`** positives: the learned draw writes `learned_z0` and `learned_z1`,
  the known-rule draw writes `known_z0` and `known_z1`. A positive passes with the SE-ratio leg
  (the per-arm model, `per_arm_pass`, one cell at a time, since the two levels are different
  settings) times the coverage leg (exact interval inside [0.92, 0.98]). Each draw's count is the
  smallest at which the product over its two levels is at least 0.975, so the product over the
  four positives is at least 0.95. The arm-pooled rule (`replicates_from_pilot` over the two
  levels of a draw) is computed as well, and the declared count of each draw is the larger of
  the two rules' counts.
- The derived and direct controls (`shrunken_se_control` x0.80, `noise_control` one bound unit,
  `term_dropped_control`, the curve without `1{Z = z}/q`) must each lie wholly below the band at
  the declared count with probability at least 0.999 on the pilot; a control that does not is a
  design defect to diagnose, not a reason to raise a count.
- **`targeting_necessity`** (drop_w1): for each level, the targeted positive's bias leg (inside
  ±0.25), the untargeted control's discrimination leg (`necessity_power`, outside ±0.25), and the
  displacement (the smaller of the two levels') at least 0.5 positive SDs, read as normal with
  the pilot's SE; the product over every leg.

## Probe rule (fixed 2026-11-01 23:15, after reading the learned cell of the first pilot and before the known and drop_w1 cells finished, before the probe ran)

The learned cell of the first pilot (label 20270811, 4,000 draws) reads an SE ratio of 0.9778 at
`z = 0` and 0.9589 at `z = 1`. At `z = 1` the per-arm rule gives no count up to 40,000 (the
pilot error leaves about a 6% chance that the true ratio is below 0.93), and the reading sits
just outside the per-arm screen band (|0.9589 - 1| = 0.0411 against 0.0408), which the tools'
rule says to diagnose before a count is set.

Diagnosis before any further draw: the mean reported SE at `z = 1` (0.02003) equals the mean
oracle SE at the fold rules (0.01989) to 0.7%. The gap is the spread of the estimate itself
(SD 0.02058, 3.4% above the oracle) and of the data-adaptive truth (SD 0.00241, correlated
-0.07 with the estimate), which together give the error SD 0.02089. No skew (0.01), no excess
kurtosis (-0.02), no correlation of the SE with the absolute error (0.02). No defect found: the
reading is the estimator's finite-sample spread at n = 2,000, not a variance-estimator error.

Rule for the probe: a second throwaway-seed pilot of the learned cell alone (label 20270823,
4,000 draws, same script). Every learned count (primary and `interval_calibration`) is then the
larger of the declared rules' counts on the first pilot and on the pooled 8,000 draws, where a
rule that gives no count on the first pilot is read on the pooled draws alone. If the pooled
reading at a level still gives no count up to 40,000, that level's calibration cell is declared
at the run-time budget and published as a known risk, not resized. The known and drop_w1
counts read the first pilot only.

## Probe launch note (2026-11-01, before any probe draw)

The pilot script's seed check first read all three cells of label 20270823 and refused the label:
the known cell's and the drop_w1 cell's draw sets each meet one declared sample seed, which is
chance at 32 bits (12,000 draws against 403,352 declared seeds expect about 1.1 meetings). The
probe draws the learned cell only, and that cell's 4,000 sample seeds meet none. The check now
reads the cells a run draws, and the probe runs with the declared label unchanged. No draw had
been made.

## Design review changes

The design review (`X11-J-study-design-review.md`, APPROVE WITH CHANGES) required findings 1, 2,
4, 5, 6, 7 and 8 before the run. Each change and its condition:

1. **Sizing rule and reason (review finding 1; commit 7878be57 for all seven).** The per-arm (per-cell) rule is the plan's
   rule, since the two levels are different settings. The arm-pooled rule is withdrawn as a
   sizing rule on the condition that, with two arms, it returns no count on a 4,000-draw pilot
   at any mean (none even at 1.000); that holds before any draw, so the withdrawal reads no
   result. The learned count stays at 20,000: it is the probe rule's fallback, fixed before the
   pooled reading it applies to, and it only raises a count; the budget figure, split and grid
   were chosen after the readings, and the record says so. The "known risk" wording and the
   0.907/0.646 figures are replaced by the predicted-pass table in "Sizing". The design test
   pins the structural result (`smallest_replicates(1.0, 4_000, 2)[0] is None`), and
   `test_the_budget_holds_the_run` is replaced by a test that 20,000 is at least the per-cell
   count on every reading that gives one, plus the pinned predicted-pass table. README and the
   `LEARNED_REPLICATES` comment carry the same reason.
2. **Known count 20,000 to 10,000 (review finding 2).** The fallback's text names the learned
   levels only, and its trigger (the arm-pooled rule) reads nothing about the known cells under
   the condition above. The only declared rule that reads them, the per-cell rule fixed before
   the pilot, gives 10,000 (0.9756). The seed unions go from +42,400 to +32,400 in
   `test_learned_rule_study_harness.py` (the other X11 design tests compute the union from the
   modules); the new seeds are a subset of the old, and `learned_rule_run.py`'s hash does not
   move. Runtime 13,626 to 11,556 core-s, about 48 min of fitting at 4 jobs.
3. **The pilot rows (review finding 4).** The rows are lost. The pilot wrote
   `learned.parquet`, `known.parquet` and `drop_w1.parquet` to the session scratchpad directory
   `.../scratchpad/pilotJ/`, and the probe wrote `learned.parquet` to `.../scratchpad/probeJ/`.
   I deleted both directories after pinning the readings in the design test, following the
   brief's instruction to delete pilot scratch output, and before this review; no sha256 of any
   file was recorded, and the scratchpad itself has since been cleared. So no location or hash
   can be given, the probe cannot be diagnosed row by row as the first pilot was, and no
   bootstrap SD of the `z = 1` SE ratio can be computed. The counts rest on the pinned readings,
   and no third pilot is drawn. What survives of the probe is the summary the sizing script
   printed (SE ratio, standardized bias and coverage per level, the controls), pinned as
   `PROBE` and `POOLED`. The law module was uncommitted until b2d7b977 and was not hashed at
   either pilot. As far as this session's edits show, its bytes did not change between the
   pilot and the probe: its two later edits (the treated shares quoted as 55% and 25% in the
   docstring, and `known_grid` written with `dict.fromkeys`, the same values) were made after
   the probe finished. That is an account, not a proof. The review's four independent checks
   (finding 3) stand in for the probe diagnosis: positivity, `q` and the `1{Z = z}/q` variance,
   the rule, and the method's known learned-rule shortfall each rule out a defect without the
   pilot rows.
4. **Known-cell `term_dropped_control` (review finding 5).** The known P5 row is a calibration
   claim of its own and needs a deliberately invalid inference control; `1{Z = z}/q` is what the
   CDE path adds to T19's regime path. The harness already computed `dropped_std_error` for
   known fits, so the control costs no fit. `known_z0__term_dropped_control` and
   `known_z1__term_dropped_control` are added to `PROPERTY_CELLS`, `draw_cells`, `draw_rows`,
   the known row's registration condition, and the cell-count and lost-fit tests (20 property
   cells; a lost known draw costs 8 cells). The pilot readings (0.616, 0.779) and (0.778, 0.869)
   come from the first pilot's summary, printed before the rows were deleted, and are pinned
   in `PILOT_CONTROLS`; `control_pass` is above 0.999 at 10,000.
5. **P5 key text (review finding 6).** The `SUPPORT_ROWS` comment, the README and this record
   now say that the known row's key also covers static regimes, contrasts between known regimes
   and any deterministic rule with a binary intermediate on the fold-evaluated path, none of
   them measured, and that a non-binary intermediate is refused at fit (X63).
6. **Hashed text (review finding 7).** `CONFIGURATION["variance"]` now reads "of the raw fold
   curves, uncentred within each fold (JCI App B)" (the I-review wording); nothing numerical
   changes at equal folds. The ledger sentence gains its full stop before "X11 PR J adds";
   `learned_rule_run.py` did not change, so the ledger's `current` hash stays `09871e6c...`.
   The drop_w1 figure quoted is 3.27, the trapezoid bound's, which the design test pins.
7. **No pilot numbers on the page (review finding 8).** The README and "What registration must
   state" no longer ask the page to quote the pilots; the page quotes the published SE ratio of
   each learned level with its 99% interval, and this record carries the pilot readings and the
   split.

Not changed: the law, every threshold and gate, the learned and primary counts, the necessity
count, the record seeds. Findings 9 (the L7 inverse-beta scan) and 15 (the run form) are for the
run, not the declaration.

