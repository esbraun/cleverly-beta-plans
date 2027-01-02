# X431 stopped

Optional Google confirmation in runner-brief-confirm.md. No plan or library change.

## Rule

Keep the risk and withhold its interval when the existing level check fails. Count a held hazard residual once per prefix and visit, irrespective of how many received levels identify it. Do not restore an interval by adding a second allowance for the same full prefix.

## Why rare_mid fails

At 76cb648d2, tests/studies/thin_node_supplement.py:80,155,223,243,278,300 gives n=2000, treatment probability .003, switch .1, dropout .03 and plan mass .15 on always treated. Risk at h is .85(1-.9^h)+.15(1-.75^h), hence .31706875 at three. On a full treated prefix at h the fitted treated risk is one. Every earlier prefix had a survivor. The treated contribution therefore overshoots by .15(.75^h), exactly .06328125 at three. This persists even with correct variance.

Library anchors below start at src/cleverly/longitudinal. hazard.py:3143-3193,1060,1152,5927,6248 already holds and reports both extremes. Full means zero survival from then on (hazard.py:1328-1354,1357). sequential.py:5293-5349 reads final survivors even for earlier treatment labels. estimator.py:6881-6910,7313 only releases paid zeros. The premise about missing full-cell loadings in X385's reading and X387 review section 4 is false here.

For empirical follower hazards b_t, replace true hazards in chronological order. The successive treated risk changes are .15 prod_{j<t}(1-b_j)(b_t-.25).75^(h-t), by differencing survival products. This path through crude hazards ends at the same one, without assuming intermediate regressions equal crude rates.

For each treated follower the true hazard innovation Y_t-.25 changes future risk by .75^(h-t) per unit. Conditional variance is .1875 times that multiplier squared, times squared coefficient. The true coefficient is .15/(2000*.003*.97^t*.9^(t-1)) by cancelling the observed prefix probabilities. Conditional mean zero before outcome makes earlier increments orthogonal before selection. These are predictable variance terms evaluated on selected paths, not a conditional coverage theorem.

Of 3000 independent screen draws, 342 met the treated full-prefix prefilter at some visit, all fitted. At h=3, 217 (7.23%) qualified after unchanged safeguards. Mean error .062713, SD .009134. By visit 1/2/3, mean crude shifts .002146/.004469/.056666. Flat prefixes 51/80/217, full 0/0/217. In millionths of risk squared the mean paid variances were 603/780/1608, versus 85/167/664 for true innovations on flat rows using fitted coefficients, 36/63/302 using true coefficients. Including mixed rows the latter were 187/260/302. No missing earlier mirror.

Need 196/217 for even .90 observed. Private two-sided covered 154 (mean width .1901). Replacing flat payments with true innovation variance at fitted coefficients covered 77. Correcting the center by the known treated excess with ordinary SE covered 217. All use the same selected fits and range-logit geometry (../inference/influence.py:4508). The review's score allowance D from ../inference/_hidden.py:874 on the union, added as D/z to SE, covered 209 (width .2977) but charges the full residual again. Removing its final loading first gave 170. At visits 1 and 2 ordinary, stacked and replacement covered 6/30/1 of 30 and 33/81/31 of 95. Neither single payment clears the target. The stacked result improves on the review's 14/18 at three but fails at two.

Hardest examples, events/followers then SE, D and required SE. Draw 1512 had 4/6,1/2,1/1 and .01482,.01787,.03192. Draw 32 had 1/5,3/4,1/1 and .01753,.02721,.03906. Draw 343 at two had 5/6,1/1 and .01456,.01568,.04974. Even stacked SE falls short in each.

## Mirror and attack

For common unseen probability p the constant outcome has probability (1-p)^m for independent followers. With dependence inside independent clusters, unanimity requires agreement of one representative per cluster, giving the same upper bound. Complementing Y swaps the missing outcome and negates the centered residual. Invert at .025 to get H=1-.025^(1/m), maximize p(1-p) at min(H,.5) by differentiation. At m=2,3,4 this gives .25 in either direction. For absolute coefficients summed per unit into vector c, within-unit SD is at most .5 c by the triangle inequality. Independent units add squares. With normalized weights the loading is c times max(.5,nR/(z||c||)), z=1.959964, the smallest multiplier also spanning reach R. For each order cut take H times the larger of plan mass and absolute score sum divided by n, H(0)=1. Maximize across cuts and also cluster totals for repeated carriers. Mass uses survival before the node, unchanged by complementing that node. This derives the existing construction for these small cells, no simultaneous bound across cuts or heterogeneous risks. See hazard.py:1117, sequential.py:5488,5551-5613 and ../inference/node_variance.py:168,292. Shared clusters add loadings across visits before squaring.

Positive rows partition by observed prefix at a visit. Union repeated labels within it. A survivor at two visits contributes two distinct innovations. Empty cells have neither outcome. exact.py enumerated 336 and 7371 paired paths for equal arm sizes 2-4, one and two visits. It checks held masks and loading magnitudes per independent arm with unit or increasing weights, a zero weight, reversed rows and paired clusters. Pooled fold guard separately tested on six rows. Losing row 4 leaves level one absent in training fold 2 only, refused at first treatment and exempt at later binary mechanism checks (sequential.py:1524,1630). No claim about whole cross-fitted runs.

Routes inspected at estimator.py:7237-7251,7333,12708-12748,17200-17255. Direct and replay rebuild the screen. No change to convergence vetoes, bounded nodes, whole constants, clusters, replicates, repeats, isotonic fits, pooled hazards, other engines, differences or bands. Refit and bootstrap stay on their original assembly (13387,13470), saved draw 4 round-tripped. X385 b3db01331 owns the screen, X396 b825d47a0 concerns policy differences, X387's mean exception excludes survival. Meet X413 be5b42774 at _estimates with thin_data/few_events. No label work.

## Users and studies

Draw 4 gives .38359065, experimental, constant_node_plugin, private limits .28285-.49542. DataWarning names the level outside the study's warning filter (estimator.py:8329). Keep S3. X385 evidence-review/event-draws/table.out shows 446/5983 rare_mid, 167/2400 light, 707/3989 rare and 577/2389 rare_high hidden at three. These are thin designs, no population usage estimate. The ordinary interval covered 314/446 in rare_mid.

count.py found 27 risk_regimen summary matches in 253 records. Thin-node-supplement is directly exposed. Its existing gate pools flagged cases (tests/studies/thin_node_supplement.py:557), unlike this selected subset. Absent replicates.parquet, property-replicates.parquet and property-failure-witnesses.parquet prevent a full counterfactual count. Zero changes ship, so zero reruns under docs/development/method-benchmarking.md:680. No registered draws. No new formula to register. Optional diagnostic only, 1.91 CPU-hours projected. No outside source needed. No full route suite or Google run.

Owner choice. Keep withholding. Reopen only for a separately justified correction to the selected risk error and independent study review. No claim of confirmed conditional coverage from a small subset.
