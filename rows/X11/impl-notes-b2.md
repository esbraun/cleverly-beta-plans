# X11 (b2)(1) implementation notes: the three-node study

The study is `learned-regimen-ltmle-three-node`. It is specified by plan section 5 at rev 8, and its code is on cleverly-tmle `claude/project-thread-kw0z0u`.

## Where the code departs from the plan's wording

- **The misspecified cell's label is `squared_w1_three_node`.** Its learner key is `squared_w1`. `tests/studies/evidence/descriptions.py` keys cell labels across studies, and `learned-regimen-ltmle` already describes `squared_w1`. Plan rev 8 says so.
- **The node-3 learner is `OutcomeLogistic`.** This is `LogisticRegression(C=1e6, max_iter=1000)`, except that a fit which sees one class predicts that class's share. With both classes present it is the parent class exactly. Draw 28 of label 20271961 reproduces its declared fit to the last bit.
  - Only the `fold_locality` control meets a one-class fit. It learns each fold's rules on about 320 validation rows, and there a node-3 stratum can hold about 40 rows whose outcomes are all 1.
  - Under plain `LogisticRegression`, 9 of the pilot's 400 control fits raised "needs samples of at least 2 classes". That is 2.2%, above the 1% failure bound. `refit_failed.py` refit those 9 under `OutcomeLogistic`, and the fit and the longhand both use it.
- **The limit's node-3 learner is `MeanLogistic`** (plan rev 7, review 6).

## Pilot

Scripts are in `rows/X11/scripts/b2-pilot/`. Every fit is at n = 3,200 with ten folds. Labels
20271961 to 20271963 ran on cleverly-tmle `aee21388`, before `OutcomeLogistic`; the 9 refits and
label 20271966 ran on `a663c2e3`, the latter with uncommitted edits to two test files only
(committed as `e2d3d54c`).

| label | draws | arms |
| --- | --- | --- |
| 20271961 | 400 | `three_node` (declared) and its `fold_locality` control on the same sample and fold seed |
| 20271962 | 400 | `squared_w1_three_node` |
| 20271963 | 1,600 | `three_node`, the extension (guide/studies.md, Sizing: the declared arm's plug-in pass at its at-target count was 0.893, under 0.90) |
| 20271966 | 1,600 | `squared_w1_three_node`, the extension (study design review S1: the first 400 left the coverage cell a predictive pass of 0.67) |

Draw i's sample seed and fold seed are the two words of `SeedSequence([label, i])`. Rows of label
20271966 also record the reported interval, which the range-logit formula of `readings.py`
reproduces to 2e-16.

On all 4,400 fits no fit failed and no solver warned (after the 9 refits), and rule L4 held on all
3,200 rows of every fit. Coverage of a positive reads the reported range-logit interval; a
control's reads the symmetric Wald interval at SE x 0.80, as the study builds it.

| arm | draws | SE ratio | bias (own SD) | coverage | miss below / above (range-logit) | miss below / above (Wald) |
| --- | --- | --- | --- | --- | --- | --- |
| `three_node` | 2,000 | 1.015 | 0.004 | 0.9605 | 1.95% / 2.00% | 1.05% / 4.05% |
| `squared_w1_three_node` | 2,000 | 0.982 | -0.044 | 0.941 | 2.95% / 2.95% | 2.45% / 3.70% |

- SE x 0.80 controls: `three_node` ratio 0.812, coverage 0.8845; `squared_w1_three_node` coverage
  0.8725 (0.873 on the range-logit interval at SE x 0.80).
- One-unit noise control: ratio 0.751, coverage 0.856.
- Untargeted controls: `three_node` bias 1.06 in its own SD, displacement 0.90 positive-arm SDs;
  `squared_w1_three_node` bias 4.59, displacement 3.24.
- `fold_locality` control (400 paired draws): bias 4.84, displacement 6.28.
- Seconds per fit, harness included (`readings.py`, `seconds_by_label`): 4.27 for label 20271966 (4 processes on 4 cores); the earlier
  labels ran 5 processes on 4 cores at 5.2 to 6.4.

`readings.py` gives every pinned reading. The SparseInfluenceWarning reads a Kish size of about 25
to 60 at n = 3,200 for every fit, whatever g1's W1 coefficient.

## Sizing

The rules are those of guide/studies.md (Sizing), and `test_learned_regimen_three_node_design`
recomputes each one.

| cell | draws | rule |
| --- | --- | --- |
| primary | 1,200 | the floor; its predictive pass is above 0.999 |
| `interval_calibration` | 7,200 | the predictive per-cell rule on the 2,000 pooled draws (0.950; 0.9998 with the readings as known); both controls fall below the band with probability above 0.999 |
| `conservative_coverage` | 4,800 | the predictive per-cell rule on the 2,000 pooled draws (0.958); the binding leg is the positive's coverage floor |
| `targeting_necessity` | 1,200 per label | the floor; the predictive pass is above 0.999 for each label |
| `fold_locality` | 1,200 (2,400 fits) | the floor; the predictive pass is 0.997 |

The gated cells pass together with probability 0.907. The run is 18,000 fits, about 21 CPU-hours
at 4.27 s per fit.

**Record seeds.** At 4,800 coverage draws the first record pair, 20271971 and 20271972, drew 2
sample seeds of another X11 study. The record moved to 20271989 and 20271990, the first pair in
steps of two that draws none, and the design test pins the nine refused pairs with their clashes.

## Positivity check (review 6 m2)

`positivity.py` (label 20271965) fits 100 draws at n = 3,200 with each learner. No fit truncates a weight at any node; the support diagnostic's `share_truncated` is 0 everywhere. The largest weight is 43.8 for the declared learner and 77.0 for `squared_w1`, against a bound of 100.

## Smoke

`regenerate --replicates 2 --jobs 4 --allow-failures --property-harness-check 2 --output $HOME/b2smoke`
exited 0 on cleverly-tmle `e2d3d54c` with the new record seeds (uncommitted edits, since committed
as `8043c543`). It wrote 9 artefacts and a manifest in 36.9 s wall. The property harness check
covered 22 rows, with no solver warning in any cell.
