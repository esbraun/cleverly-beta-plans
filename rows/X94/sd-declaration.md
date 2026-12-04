# X94 S-d: the primary's declaration (after the D2 screen)

Rev 1, 2026-12-04. On 2026-12-04, after the D2 screen found no candidate, Eric chose "Run primary,
bias as a limit" on a decision card. This file fixes the declared run before any primary draw is
fitted. Evidence: the 1,597-draw pilot (`sd-pilot-1600-report.json`, `sd-pilot-reading.md`) and
the stage A screen (`screen-d2/stageA-reading.md`).

## 1. What changes from plan-d section 5

Nothing about the law, arms, learners, seeds, margins or gates in plan-d section 5 changes. What
this declaration adds:

1. The replicate count.
2. The gated controls the pilot selected.
3. How each red row the pilot predicts is read. The arm roles stay as declared (JS and KS gated),
   and no cell is relabelled.

## 2. Size

- `DECLARED_REPLICATES = 3,600` property draws. This is the pilot's at-target R.
  - The calibration family of the 12 gated rows at SE ratio 1 passes with probability 0.966.
  - Each row passes with probability 0.997.
- The table phase holds `PRIMARY_REPLICATES = 1,000` JS fits on its own stream (record rule:
  primaries of 1,000 or more).
- Cost, at 640 CPU-s per draw (the ensemble network dominates; J is not in the run):
  - property phase: 3,600 × 640 s ≈ 640 CPU-h;
  - table phase: 1,000 × 640 s ≈ 178 CPU-h;
  - total about 820 CPU-h.
- Placement: cloud runners, sharded, 4 cores each, checkpoint per draw (section 6).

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
- The pilot puts KS at SE ratio 0.989 to 1.003 and bias within 0.022 SD, so the family passes with
  probability about 0.98.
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
- `finite_sample`: the guide's finite-sample red, owner X94.
- `defect_suspect`: diagnosed before anything registers.
- How often R = 3,600 reads a true ratio of 1.10 as conservative: 0.58.

Bias. A red JS bias row is read as a learner-remainder limit only when both of these hold:
- KS's bias row at the same target passes;
- the paired `JS − KS` mean agrees with JS's bias within 3 paired MCSE.

The pilot predicts:
- ate_t5 red with probability 0.80 (bias 0.221 SD);
- risk_always_t5 red with probability 0.05 (0.180 SD);
- the other four pass.

The limit is published with the measured bias and its 99% interval, owner X94, naming the learner
(the stacked initial with the harness library on this law). Under the guide's nuisance rule (a
study validates an estimator, not a nuisance learner), JS − KS is a learner miss. A JS bias row
red without both conditions is a defect suspect.

## 5. Readings (reported, no verdict)

- JI, JS0, JSm, JSn: bias, SE ratio, coverage and Q error.
- The selection readings: paired `JS / min(JI, JS0)` Q error and `JS − JI`.
- The remainder `JS − KS`.
- Each fit's warnings by kind.

## 6. Running it

- Code: `tests/studies/deep_ltmle_stack_properties.py` and
  `tests/canonical/deep_ltmle_stack/regenerate.py`, modelled on S-c's.
- The run is sharded (`--shard i/k`, contiguous blocks of property draws and table replicates),
  checkpointed per draw and arm, and resumable after a VM restart. `--merge` joins the shards at
  one commit.
- Streams: `property_sample` and `property_fit` for the property draws, `SeedSequence((SEED, 1, r))`
  for the table phase. Both are distinct from the pilot's `pilot` streams and the screen's.
- No margin, replicate count, law, learner, fold count or seed moves after a verdict is seen.
