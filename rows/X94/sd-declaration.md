# X94 S-d: the primary's declaration (after the D2 screen)

Rev 2, 2026-12-04 (design review findings 1 to 13 applied; `sd-declaration-review.md`). On 2026-12-04, after the D2 screen found no candidate, Eric chose "Run primary,
bias as a limit" on a decision card. This file fixes the declared run before any primary draw is
fitted. Evidence: the 1,597-draw pilot (`sd-pilot-1600-report.json`, `sd-pilot-reading.md`) and
the stage A screen (`screen-d2/stageA-reading.md`).

## 1. What changes from plan-d section 5

The law, the learners, the seeds and the margins do not change. The arm roles stay as declared
(JS and KS gated), and no cell is relabelled. This declaration:

1. sets the replicate count;
2. adopts the gated controls the pilot selected;
3. drops J from the run (plan-d: "J leaves the primary"), and a design test asserts it;
4. adds a bias family (JS and KS × six targets), which plan-d sized but S-c's machinery did not
   compute;
5. states how each red row the pilot predicts is read (section 4).

Two changes from plan-d went to Eric. He approved both on 2026-12-04: "Run primary, bias as a limit" (15:16Z) and "Yes, conservative reading" at about 950 CPU-h (18:59Z).
- The JS bias reading: the guide has no bias-limit reading, so its authority is Eric's
  "Run primary, bias as a limit" (2026-12-04).
- JS's conservative calibration reading. Plan-d's pre-stated trigger is false (JS risk_never_t5
  is 0.997, not above 1), so this reading departs from plan-d. It still meets the guide's own
  condition: the pilot diagnosis puts the departure on the conservative side with no defect
  found. JS0 (unbiased, same network g) shows the same excess, KS (true g) shows none, and the
  reading applies to all six JS rows alike. Without it, JS risk_always_t5 reads defect_suspect
  with probability about 0.99.

## 2. Size

- `DECLARED_REPLICATES = 3,600` property draws. This is the pilot's at-target R.
  - The calibration family of the 12 gated rows at SE ratio 1 passes with probability 0.966.
  - Each row passes with probability 0.997.
- The table phase holds `PRIMARY_REPLICATES = 1,000` JS fits on its own stream (record rule:
  primaries of 1,000 or more).
- Cost, at the pilot's loaded timing of about 741 CPU-s per draw (JI's ensemble network 738 s; J
  is not in the run):
  - property phase: 3,600 × 741 s ≈ 741 CPU-h;
  - table phase: 1,000 × 741 s ≈ 206 CPU-h;
  - total about 950 CPU-h.
- Placement: twelve 4-core cloud runners, about 79 CPU-h and 20 to 24 h of wall time each, with a
  checkpoint per draw and arm (section 6).

## 3. Gated controls (from the pilot's `select_gates`)

- **XS1** (node t+1's initial read at node t):
  - coverage-gated on all six targets (pilot coverage 0.000 to 0.011);
  - shift-gated in sign +1 on all six (shift/SD 13 to 24).
- **XS2** (weight forced to the worse candidate): shift-gated in sign +1 at risk_always_t3,
  risk_never_t3 and risk_never_t5 (power 1.0, 1.0, 0.9997). Not coverage-gated.
- **XS3** (weight chosen against the network's own one-step target): shift-gated on all six, in
  the pilot's signs (+, −, +, +, −, +; power 1.0). Not coverage-gated.

## 4. The gated rows, and how each is read

All margins are the record's defaults:
- SE ratio band [0.93, 1.07];
- coverage band [0.92, 0.98];
- standardized bias ±0.25 SD;
- 99% intervals.

**KS** (stacked initial, true g and retention):
- Six calibration rows, read on the band rule.
- Six bias rows, read on `standardized_bias_verdict`.
- At ratio 1 the KS calibration family passes with probability 0.98. At the pilot's plug-in
  ratios (0.989 to 1.003) it passes with probability 0.949. KS's bias is within 0.022 SD.
- KS has no mutation control of its own (S-c had XK1 and XK2). KS shares the stack construction
  with JS, and XS1 to XS3 witness that construction on JS. KS's rows are unwitnessed by design.
- A red KS row is a defect suspect in the construction: a stacked initial with a known mechanism
  must be calibrated and unbiased.

**JS** (the opt-in fit as shipped):
- Six calibration rows and six bias rows, read on the same band rules.
- The pilot predicts reds. The reading below is declared before the run (guide/studies.md,
  "Red rows").

Calibration. A red JS row is read by `calibration_reading` (the least favourable over the
lost-draw splits). The predicted readings at R = 3,600 from the pilot ratios:

| target | pilot ratio | P(calibrated) | P(conservative) |
| --- | --- | --- | --- |
| risk_always_t3 | 1.047 | 0.22 | 0.88 |
| risk_never_t3 | 1.007 | 0.99 | 0.02 |
| ate_t3 | 1.010 | 0.99 | 0.03 |
| risk_always_t5 | 1.065 | 0.015 | 0.993 |
| risk_never_t5 | 0.997 | 0.996 | 0.002 |
| ate_t5 | 1.032 | 0.68 | 0.48 |

(Calibrated and conservative overlap where the interval lies inside the band and above 1.) The
chance that some JS row reads `defect_suspect` is under 0.01 at these ratios.

Each row is registered as follows:
- `conservative`: a conservative-SE shortfall row, "conservative, by up to about 10%", owner X94.
  The pilot traced the excess to the estimated g: JS0, unbiased with the same network g, shows the
  same excess, and KS shows none. This is the g-projection term the IC omits.
- `finite_sample`: the guide's finite-sample red, owner X94. It registers only after a diagnosis
  on fresh seeds clears it. The diagnosis: JS0 against JS and KS against JS on the same draws
  (the remainder reading), and the network heads' g and Q errors.
- `defect_suspect`: diagnosed before anything registers.
- How often R = 3,600 reads a true ratio of 1.10 as conservative: 0.58.

Bias. Each JS bias row publishes a `bias_reading`:
- `within` when it passes.
- `remainder_limit` when it is red, KS's bias row at that target passes, and the paired `JS − KS`
  99% interval lies wholly on the side of JS's bias. JS and KS fit the same draw with the same
  network, and KS declares the true mechanism. So the paired difference is what estimating g
  adds.
- `defect_suspect` otherwise.

(Rev 1's "agrees within 3 paired MCSE" tested KS's bias against the paired MCSE, which is 3 to 5
times smaller than KS's own MCSE. It failed by chance about half the time; review finding 1.)

Designed chances at the pilot's values:
- JS ate_t5 is red with probability 0.80 (bias 0.221 SD), and risk_always_t5 with probability
  0.05 (0.180 SD). The other four pass.
- The paired interval excludes 0 at every target with probability about 1: the paired mean is 14
  to 29 paired MCSE at the pilot's R, and more at 3,600.
- KS's bias rows pass with probability about 1.

A JS bias row that stays red is published red. Its limit is stated with the measured bias and its
99% interval, owner X94, and names the learner: `TDTransformer.full_path_ensemble()` as selected
by the stack with the degree-2 quasibinomial `S`, at n = 2,000 on this law. The construction
under validation is the stacked initial. Its learner is the network the stack selects, and the
study validates the estimator, not the learner (guide, "Nuisances in estimator studies").

## 4a. What the outcome allows

The record publishes under `reporting`, declared before the run. The pilot predicts red JS rows
with no defect, and under the red-cell rule such a row stays red under `reporting`, at its
registered budget and margin, with an owner row (roadmap "Red-cell owners", owner X94). Under
`gated`, the merge would refuse to publish them. The table phase's JS rows, read on the record's
performance gates, follow the same reading.

- **Registers, and `joint_initial="stack"` leaves experimental**, when:
  - every KS row is green;
  - XS1 is gated on all six targets;
  - every shift in SHIFT_GATED holds (design test);
  - every JS calibration row reads `calibrated`, `conservative` or (after diagnosis)
    `finite_sample`;
  - every red JS bias row reads `remainder_limit`.

  The support row then states the conservative SE and the bias limit.
- **Blocks registration** until diagnosed: a red KS row, a JS calibration row reading
  `defect_suspect`, a JS bias row reading `defect_suspect`, XS1 covering, or a failed shift gate
  (XS2 and XS3 have no verdict row; a failing shift is a defect suspect).
- `bias_reading` is written before the failure accounting. If the failure accounting turns a row
  red, the published verdict wins, read this way: a JS bias row red with reading `within`, or a
  `remainder_limit` whose KS bias row ended red, is a defect suspect (re-review R2).

## 5. Readings (reported, no verdict)

- JI, JS0, JSm, JSn: bias, SE ratio, coverage and Q error.
- The selection readings: paired `JS / min(JI, JS0)` Q error and `JS − JI`.
- The remainder `JS − KS`.
- Each fit's warnings by kind.

## 6. Running it

- Design tests (`tests/unit/test_deep_ltmle_stack_design.py`):
  - recompute `DECLARED_REPLICATES`, `SHIFT_GATED` and `X_GATED` from the committed pilot rows
    (`sizing`, `select_gates(rows, 3600)`);
  - check the cells and roles, and that J is out;
  - check the shard partition, the per-arm failures and both readings on synthetic rows with
    controls;
  - check the shift gate on the run's rows once they exist.
- One environment for every shard: `uv sync --frozen --extra dev --extra torch` from the
  committed `uv.lock`, and no other install. The resume key holds the Python, NumPy, SciPy, pandas
  and scikit-learn versions, so a shard built differently cannot resume or merge (review
  finding 6).
- The table phase fits JS on draws `replicate_seed(STUDY, SCENARIO, r)`, with folds and network
  from `SeedSequence((SEED, 1, r))`. It gates nothing; the record rule requires it.

- Code: `tests/studies/deep_ltmle_stack_properties.py` and
  `tests/canonical/deep_ltmle_stack/regenerate.py`, modelled on S-c's.
- The run is sharded (`--shard i/k`, contiguous blocks of property draws and table replicates),
  checkpointed per draw and arm, and resumable after a VM restart. `--merge` joins the shards at
  one commit.
- Streams: `property_sample`, `property_fit` and `property_law` for the property draws. They are
  disjoint from the pilot's `pilot` streams, the table phase's and the screen's (design test).
- No margin, replicate count, law, learner, fold count or seed moves after a verdict is seen.
