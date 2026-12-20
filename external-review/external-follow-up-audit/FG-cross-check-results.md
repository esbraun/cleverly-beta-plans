# F and G supplemental fixed checks

**No new finding.** Every traced continuous-time nuisance predicted only held-out units, including when the walk rebuilt blocks. Both confidence-limit searches agreed with separate bisections of the public tilt table, and an interior null returned zero.

The [brief](briefs/FG-cross-check.md) used one fixed sample per check. The [environment record](runs/wave-fg-cross-check.txt) identifies library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and plans `939a3b141bea0f24e3ff88d8a1b735065f4e264b`. Both packets landed at `fa52ab456de`. Both processes exited zero with empty stderr, no captured warnings and the expected 33 F and 7 G records. [F](runs/F/fold-replay.time) took 10.06 seconds and [G](runs/G/tilt-root.time) took 7.08 seconds. Neither check estimates repeated-sample performance.

## F · Training and prediction membership

The [trace](probes/F/fold_replay.py) distinguished all 1,200 units by their unchanged continuous covariate. Data and fit seeds were 85361 and 85362. [One byte](runs/F/fold-replay.jsonl#L2) raised `ContinuousSurvivalMemoryError` before any model fit. Using the reported minimum changed how many blocks the walk retained. Both fits converged in four steps with identical outer assignments and eight fitted models each.

| Budget | Blocks retained | Block constructions | Rebuilds after an accepted step | Block steps replayed |
| --- | ---: | ---: | ---: | ---: |
| [Default](runs/F/fold-replay.jsonl#L3) | 7 of 7 | 7 | 0 | 0 |
| [208,972,312 bytes](runs/F/fold-replay.jsonl#L18) | 1 of 7 | 37 | 24 | 60 |

All 28 comparisons had **zero training overlap, zero missing units and zero extra units**. The models predicting folds 0 and 1 trained on exactly the complementary 599 and 601 rows, respectively, without duplicates. Positive examples in those training sets numbered 317/287 for treatment, 178/199 and 102/98 for the two causes, and 79/86 for censoring. All predictions were finite. Each model and applicable arm showed within-call variation above 1e−8.

The propensity predicted once per fold. Both causes and censoring predicted the exact ordered held-out slice for each arm on each block construction. The limited walk rebuilt predictions for all 509 and 515 nonresident units in the two folds. Substituting the opposite fitted model’s training IDs exposed overlap on all 601 and 599 predicted units in every comparison and all 509 and 515 replayed units separately for each applicable hazard and arm. This control tests the membership comparison on recorded calls.

This extends the [earlier budget comparison](F-public-memory-results.md) to observed row membership on one two-fold logistic and Cox configuration. The tracing subclass invokes the model during reconstruction. Exact built-in Cox models use cached factors (`src/cleverly/survival/_chunked.py:1322–1371,1395–1411`). The trace leaves that optimization and inner model selection untested. The budget changes retention here. The process peak includes both fits and instrumentation, so it cannot establish a per-fit memory bound.

## G · Confidence-limit tipping values

The [probe](probes/G/tilt_root.py) used one 4,000-row fit with seeds 57381 and 57382. Outcomes were missing for 594 controls and 333 treated units. At γ = 0 the [public table](runs/G/tilt-root.jsonl#L3) exactly matched the parent ATE of .12944734, SE .01419531 and 95% limits [.10122641, .15699806] at full recorded precision. Each limit rose across the 17 sampled points in [−2, 2] and through 21 bisection refinements of its bracket. All 65 directly evaluated rows had finite values, positive SEs and limits enclosing the estimate.

| Limit | Null | Reported γ | Bisection midpoint | Absolute γ difference | Limit minus null at γ − .01, γ, γ + .01 |
| --- | ---: | ---: | ---: | ---: | --- |
| [Lower](runs/G/tilt-root.jsonl#L4) | .09622641 | −.18638833 | −.18638754 | 7.95e−7 | −.00025849, −1.58e−8, +.00025947 |
| [Upper](runs/G/tilt-root.jsonl#L5) | .16199806 | .16223903 | .16223955 | 5.20e−7 | −.00031547, −1.75e−8, +.00031636 |

Both reported values fell slightly below the final, finer bisection brackets. Both met the declared 1.01e−4 γ tolerance, 1e−5 limit tolerance and signed margins on either side. At each root, substituting the point or opposite limit failed the comparison with absolute residual above .001. Shifting γ by +.01 also failed both the location and residual criteria. The [interior null](runs/G/tilt-root.jsonl#L6) of .14322270 was .01377536 above the point and returned exactly zero.

The parent was experimental and the [treated-only direction](G-tilt-scope-results.md) is descriptive. The bisections independently checked the **search** using the same library limits. This leaves their calibration, behavior between sampled points and searches with multiple crossings unresolved. The earlier evidence-scope assessment stands.
