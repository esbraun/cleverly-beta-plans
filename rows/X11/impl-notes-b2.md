# X11 (b2)(1) implementation notes: the three-node study

The study is `learned-regimen-ltmle-three-node`. It is specified by plan section 5 at rev 8, and its code is on cleverly-tmle `claude/project-thread-kw0z0u`.

## Where the code departs from the plan's wording

- **The misspecified cell's label is `squared_w1_three_node`.** Its learner key is `squared_w1`. `tests/studies/evidence/descriptions.py` keys cell labels across studies, and `learned-regimen-ltmle` already describes `squared_w1`. Plan rev 8 says so.
- **The node-3 learner is `OutcomeLogistic`.** This is `LogisticRegression(C=1e6, max_iter=1000)`, except that a fit which sees one class predicts that class's share. With both classes present it is the parent class exactly. Draw 28 of label 20271961 reproduces its declared fit to the last bit.
  - Only the `fold_locality` control meets a one-class fit. It learns each fold's rules on about 320 validation rows, and there a node-3 stratum can hold about 40 rows whose outcomes are all 1.
  - Under plain `LogisticRegression`, 9 of the pilot's 400 control fits raised "needs samples of at least 2 classes". That is 2.2%, above the 1% failure bound. `refit_failed.py` refit those 9 under `OutcomeLogistic`, and the fit and the longhand both use it.
- **The limit's node-3 learner is `MeanLogistic`** (plan rev 7, review 6).

## Pilot

Scripts are in `rows/X11/scripts/b2-pilot/`. Every fit is at n = 3,200 with ten folds.

| label | draws | arms |
| --- | --- | --- |
| 20271961 | 400 | `three_node` (declared) and its `fold_locality` control on the same sample and fold seed |
| 20271962 | 400 | `squared_w1_three_node` |
| 20271963 | 1,600 | `three_node`, the extension (guide/studies.md, Sizing: the declared arm's plug-in pass at its at-target count was 0.893, under 0.90) |

Draw i's sample seed and fold seed are the two words of `SeedSequence([label, i])`.

On the first 400 draws of each arm:

- No fit failed and no solver warned (after the 9 refits). Rule L4 held on all 3,200 rows of every fit.
- `three_node`: SE ratio 1.015, standardized bias -0.011, coverage 0.9625. The untargeted control's bias is 1.06 in its own SD, and its displacement is 0.90 positive-arm SDs.
- `squared_w1_three_node`: SE ratio 0.981, bias -0.045, coverage 0.9525, with the SE x 0.80 control's coverage at 0.89. The untargeted control's bias is 4.65, and its displacement is 3.20.
- `fold_locality` control: bias 4.84 in its own SD, displacement 6.28.
- Mean seconds per fit, harness included, at 5 processes on 4 cores: 6.2.

On the 2,000 pooled `three_node` draws: SE ratio 1.015, bias 0.004, coverage 0.949. The SE x 0.80 control reads a ratio of 0.812 and coverage of 0.885. The one-unit noise control reads 0.751 and 0.856. The untargeted control's bias is 1.06, and its displacement is 0.90. `readings.py` gives every pinned reading.

The SparseInfluenceWarning reads a Kish size of about 30 to 60 at n = 3,200 for every fit, whatever g1's W1 coefficient. The design review reads that next to the SE-ratio dispersion.

## Sizing

The rules are those of guide/studies.md (Sizing), and `test_learned_regimen_three_node_design` recomputes each one.

| cell | draws | rule |
| --- | --- | --- |
| primary | 1,200 | the floor; its predictive pass is above 0.999 |
| `interval_calibration` | 7,200 | the predictive per-cell rule on the 2,000 pooled draws (0.951; 0.9998 with the readings as known); both controls fall below the band with probability above 0.999 |
| `conservative_coverage` | 2,000 | the at-target count (0.975); the plug-in pass is 0.976, at least 0.90. The 400-draw pilot leaves the predictive rule unable to size the cell (0.74 at 2,000) |
| `targeting_necessity` | 1,200 per label | the floor; the predictive pass is 0.997 for `three_node` and 0.988 for `squared_w1_three_node` |
| `fold_locality` | 1,200 (2,400 fits) | the floor; the predictive pass is 0.997 |

The run is 15,200 fits, about 24 CPU-hours at the pilot's 5.6 s per fit.

## Positivity check (review 6 m2)

`positivity.py` (label 20271965) fits 100 draws at n = 3,200 with each learner. No fit truncates a weight at any node; the support diagnostic's `share_truncated` is 0 everywhere. The largest weight is 43.8 for the declared learner and 77.0 for `squared_w1`, against a bound of 100.

## Smoke

`regenerate --replicates 2 --jobs 4 --allow-failures --property-harness-check 2 --output $HOME/b2smoke` exited 0 on cleverly-tmle a663c2e3. It wrote 7 artefacts and a manifest. The property harness check covered 22 rows in 16.8 s wall, with rule agreement 1 on every row and no solver warning in any cell.
