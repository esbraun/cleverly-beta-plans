# X385 build review

## Pair verdict and Part 1

**Stop the revised pair rule.** A group can include every affected row and carry arbitrarily little of its coefficient. This happens in a December-eligible difference between two known stochastic plans. The ruling makes one payment test common to differences, RR and OR. I stopped that extension as instructed. This example alone does not establish failure on every restricted ratio route.

**Original pair verdict — stop.** In `pair.py`, four followers at B=1 all show zero. Plan (X,S) diverges from (0,0) at A wherever S=1. The common prefix then has no mass at B. The earlier cuts mix outcomes. With the line disabled, the bounds for difference, log RR and log OR are all zero. Swapping visits gives 4.09054046e−6, .000423037795 and .000520339913 after credit. The original difference check can therefore accept an incomplete zero.

**Event verdict — proceed.** X353 assigns each zero-event cell a loading proportional to absolute weighted coefficients. It includes the capped binomial component and scales up to cover the maximum cut error. Visits enter as separate squared norms. Received prefixes at a fixed visit partition the rows. A nonzero final residual in a flat zero level needs its own mean's loading in its own horizon cell. Earlier held residuals enter separately. Another plan or visit cannot substitute.

In `event.py` both plans retained all 1,057 final carriers after censoring, down to coefficient 1.08e−16. Own node variance was 1.19e−19 in the small case. Visit 2 remained mixed. No omitted loading was found. Coverage at swapped 2 was 346/412 with payment and 469/582 without a hit. At unequal 3 it was 478/571 and 343/428. Paid first visits covered 203/203 and 265/265. Both weak visits remain findings for X387.

## Why the revision fails

Scripts and outputs are in `evidence/ratios-events-build/`. In `overlap.py`, X selects 1,200 of 2,400 balanced rows and S selects 16 inside X. The plans assign A with probabilities (1−ε)X and εX, then B with probabilities S and S/2. Both means read precisely the same eight B=1 followers, all zero. Neither has a whole-node supplement. Turning off the line gives a reported skew-t difference.

At ε=.001 the flat final group uses the common first-visit probability times the second-visit gap. With both observed probabilities .5 this gives 4ε/2=.002. The fitted net coefficients are 4(1−1.5ε) and 4(1.5ε−.5), four rows each. The earlier groups have zero reach. All eight rows belong to the flat group, so the ruling appends nothing for either mean.

    loss=False 0.001 rows=8 net=-1.994,3.994 group=0.002 before=1.5788985e-12 paid=1.5252328e-12 full=4.1853942e-06 residual=1.3421659e-07
    loss=True 0.001 rows=8 net=-1.46081,2.92601 group=0.0014652 before=7.0173269e-13 paid=6.7331154e-13 full=2.2463171e-06 residual=7.1017175e-08

The four largest absolute coefficients alone form a whole tie of one sign. Their cut is [4 × 3.994 × (1−.025^(1/4)) / (2400 × 1.959964)]². Even crediting every group's squared residual on those eight rows leaves over 4e−6. Opposite signs on different people cannot cancel that cut. Reducing ε to .00001 drives payment to 1.53e−16. Unequal weights and censoring reproduce the gap. Counting the overlapping level twice would also fail to measure the missing coefficient.

In `orders.py` the original balanced A,B example gives the same raw cut in both orders, respectively 4.19797873e−6, .000434148906 and .000534006670. Subtracting the same final residual credit once gives the three positive reversed amounts above. Adding the raw cut without credit gives different totals. General order invariance does not follow because the groups, prefix masses and cross-visit combination depend on order.

The neighbor in `pair.out` narrows from .01522295 to .01192269 with one extra responder, a 21.7% drop. At fixed initial variance a 30% increase in SE reverses to a 23.1% drop. Refitting changes the tails too. The accepted jump did not cause this stop.

## Screens and December readings

Commit fe9a421c7 fixed the four lines and single extra block before 28df634b7 recorded results. The pilot and first 100 registered readings predated the lines. Git cannot establish computation start times. `screens.py` recomputed the archived tables. Only single needed another block. SE/SD was .95009 ± .02078 and .95070 ± .02084, pooled .96902 and .96917. Ordinary coverage was .942–.959, thin proxy .941–.961, minimum return 101/102. The reader tabulates without enforcing stopping. Clean uses a proxy, event RR 703 remains unpaid, rule 546 had no fit, and the event reader compares counts. These screens did not test the revised group rule.

**No direct difference bound changed from base.** The integrated transform fix affects derived results. No registered direct interval moves under a new pair bound. `december.py` read the archived blocks and committed gate statistics without drawing keys. Among 88,000 correlated readings the covered/paid counts were 767/770 low_correlation, 828/828 half_hidden, 279/290 two_ways, 21/26 subset_pair and 31/31 empty_side. Seven prior separations remain.

The only December gap was policy_pair 1955. Before December its interval was [0.028703165613673455, 0.05914590681555183], covering .031502614755172735. Base and joined public decisions both withhold it. The recorded factor is 1.234359. Reconstructed bare coverage is 3818/4000, 99% limits .945331–.962567, reported 3821/4000, unflagged 3792/3970, length upper 1.004030. Every affected gate still passes.

Among 45,600 hazard readings the sole candidate was root_n_and_efficiency-n_1000 draw 772, rule at visit 3. The archive gives eligibility but lacks endpoints. The runner compares both builds for 772 and 1955, including bands and the level-disabled control. No interval was imputed.

## Changes and verification

Base ed1d27b3, plans c666325e. The patch includes 68cb33549c8861bc1afd299e545c87963e4e5ef8 without a commit. Both changes appended tests at the old end of the same file. I retained both additions. Source paths below start at src/cleverly.

- longitudinal/sequential.py:5317 and longitudinal/estimator.py:6880,7274,12659,17177 retain exact scored masks and check each mean's gradient, horizon, loading, order and mass at fit and bound replay. Independent vetoes stay in force. The support label stays and the reason advises checking followers.
- inference/results.py:1440, smooth_contrast and nested level_difference still check a subtraction separately. The fetched change touches inference_status and transform_estimate at 289,1798, inference/influence.py:3003,6268 (_derived_inference and restamp_parameter_statuses), and estimators/tmle.py:12806 (embedded).
- tests/unit/test_constant_level.py:359,1603,2057–2238,2299–2425 covers row substitution, four followers, tiny coefficients, shared paths, independent vetoes, save/load, retargeting, transforms, products, further differences, split summaries, strata, bands and bootstrap. test_thin_node_supplement_design.py:88,434 checks misses and widths. Ten isolated mutations were caught, including wrong horizon, missing order, mass or loading, thresholding, ones, positive total alone and full unseen-history width.
- docs/technical-reference/inference.md:328, longitudinal-tmle.md:1739, method-evidence/correlated-contrast-interval.md:210 and thin-node-supplement.md:246, guides, scope, architecture, tests/docs_map.py:319,581, ledger, plan and release note updated. Existing tiers and 1,500-second cap retained.
- Before integration, compare.py matched 14 unaffected estimates byte for byte across four fixtures on point, curve, variance, diagnostic limits and SE, addition, status and support. Warning categories and text matched on three unaffected fits. Hazard warnings changed with the released means. No claim of a fresh complete comparison after integration.

## Commands, limits and open work

- Initial nearby pytest run gave 553 passed and three changed expectations. Those passed on base. Focused rerun 20 passed, ledger and controls 6 passed. Static tier gave 12,385 passed, one skip and five failures. Two lacked study artifacts. Three inventory checks passed on base and were updated. Inventories, docs map and tiers then passed 22/22.
- Joined pytest on test_constant_level.py with level_pair and event controls gave 34 passed, 157 deselected. Excluded level_pair_reader and level_pair_whole_family because they draw registered keys. Both docs map source and duplicate checks passed.
- Joined ruff check . passed and ruff format --check . reported 4,133 files formatted. Earlier mypy src found the same two errors at estimators/iptw.py:2025,2034 as base. The joined rerun hit its CPU cap before a result. git diff --check and git apply --check against base passed.
- No second full static run, site build, full suite, registered draws, study runs, commit or push. No pair implementation or pair mutation suite after the stop. How should a covered row's signed contribution be reconciled across groups without double credit?
- last.py and runner.md remain unexecuted. They schedule the two witnesses, 17,284 remaining ratio keys and all 24,400 gated event keys in shards. Ratios retain current losses and can fail. Any later change to payment requires revisiting the prefixes.
