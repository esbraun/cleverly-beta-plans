# Independent review of part 2, with the design review of `caution_counts`

2027-01-01 · cleverly-tmle `codex/x413` at `be5b4277` against `ed1d27b3` · plan rev 3, [build report 2](build-report-2.md) · scripts and outputs in [evidence/build-review-2](evidence/build-review-2/)

**Verdict: back to the builder once. 1 blocker, 6 majors, 3 minors. The study is queued after the repair, with two changes to its declaration.** Part 3 can go on, because its texts do not depend on these numbers.

## 1. Answers to the four questions

1. **25 laws with F16.** R6491 and R8641 are one law, since every fit asks for both means and the difference. R8641 goes.
2. **X357's fits are right as written.** The other mean is level zero for everybody, all nuisances are cell means or cell shares, the limits are 0.0001 and 1, and each mean is read with its own curve. The control mean is then an ordinary one (0.3, covers .93 to .97 in the development draws) and the difference carries the mark of the policy.
3. **The trial and incremental mediation.**
   - *Adaptive trial.* It has no arm means, so each arm is read against the standard error of the reported difference. That is what the count asks: can one unseen follower's group move this estimate by more than its standard error. For `population="trial"` take h = 1 on the trial rows and n their number. For `population="pooled"` the target holds people outside the trial, so the sentence "not checked" stays. The chance is the trial's chance of treatment times the chance to be observed, before limits, as built. `limits_bind` is read the same way.
   - *Incremental mediation.* One cell per row and level of the exposure, as for a policy: h is the shifted chance of the level, g the fitted exposure chance before its limit, c = h over the limited chance, and the standard error is that of the block. The mediator ratio is not counted, and the note says that only the exposure model was read. Where the block keeps no raw exposure chance, print "not checked". Never take the outcome weight for a chance.
4. **Ratios with a constant level.** [X385's review](https://github.com/esbraun/cleverly-beta-plans/blob/8b4b913bf86e798d9122b8eaa03c108be2819f0e/rows/X385/evidence-review/ratios-events/README.md) now pays every positive amount, in differences and ratios alike. So there is one rule and one text for both: `few_events` with count 0 and the arm as its place, "Nobody among the N treated had the outcome. The interval allows for that, and it can still be too narrow." (or "everybody"). Set it from X385's own record of the pair once its build is merged. Write nothing ratio-specific before.

## 2. Findings

One data set with a group of 4% that is treated with chance 0.01, limit 0.05 ([route.py](evidence/build-review-2/route.py)). The plan's script reads a shift of 1.48 for E[Y(1)], which fires.

| route | half | shift | limit bias | left on the estimate |
| --- | ---: | ---: | ---: | --- |
| `TMLE` | 880 | 0.47 | 0.14 | nothing |
| `AdaptiveIPTW`, default form | 1,033 | 0.11 | 0.00 | nothing |
| `AdaptiveIPTW(form="one_step")` | 1,275 | 1.85 | 4.55 | both cautions |
| `DRTMLE` | 1,275 | 1.59 | 3.60 | both cautions |
| `LTMLE`, one visit | 1,275 | 1.85 | 4.58 | both cautions |

### Blocker

**1. `TMLE` with a yes/no outcome and an estimated treatment model reads the calibrated chances.** `_point_findings` takes the stored policy record. For such a fit `_point_records` fills it from `variance.unbounded_mean` (`estimators/tmle.py`, the `else` branch after `if variance is None`). That mechanism merges level sets until each holds `k_min` followers, so a group without followers is merged into its neighbours and can no longer be seen. It serves the standard error only. On G1 and G2, the laws the caution exists for, whose intervals cover .33 and .72, the library fires in 0 of 100 samples and the plan's script in 96 and 95. `limits_bind` is silent for the same reason (0 against 100 of 100). Fits with a known score, a continuous outcome or several visits are right and equal the script.
Fix: counts always read `propensity.values` and the chances that targeting used, in a record of their own. The stored record stays as it is, because the hidden-variance rule reads it.

### Majors

**2. `remeasure` reads the stored record too, and does part of its work.** With finding 1 repaired in memory, E[Y(1)] of G1 still loses its mark and the difference keeps it. It also leaves without a note every continuous outcome, several visits, more than one arm and clusters without labels, although the plan counts after the last variance. And a contrast keeps the reading of a mean from before the correction: with weights, `ate` shows `limits_bind` 0.66 for arm 1 and `ey1` shows none.
Fix: keep for each place the numerators (share times error, and the bias in outcome units) in a private field, and divide once by the last standard error of that mean. A contrast takes the finished marks of its means. Then no record is read twice.

**3. `AdaptiveIPTW`, default form, starts from the limited chance.** `raw_tilt` tilts `g`, which was clipped to the limits before (`estimators/iptw.py`, `g = np.clip(...)`), and `mechanism_initial` is clipped as well. Fix: g is the fitted chance before limits, as in `one_step`, and c the weight that the final mechanism gives.

**4. Staying in the study is read at the treatment received.** The longitudinal record multiplies the chance of each level by `censoring_observed`, which is predicted at the person's own treatment. Everybody who took another level gets the wrong chance under the plan. With 10% treated and a group of 5% that stays with chance 0.3 when treated ([retention.py](evidence/build-review-2/retention.py)), `LTMLE` reads a shift of 0.41 and is silent, the plan's count is 1.65, and `TMLE` on the same rows reads 1.47 and fires. Fix: for a plan without a random choice use the ratios of `fit.cumulative_unbounded`. For one with a choice predict the chance to stay under each level, or print "not checked" where that is not kept.

**5. The chance to stay on a policy that gives several levels.** `stay_chance` runs over cells of row and level. For a policy that repeats the natural choice, everybody stays, and the library reads 0.50 per visit and 0.25 over two ([pol.py](evidence/build-review-2/pol.py)). Fix: one term per row, with its weight before the visit and the sum of its chances over the levels that the policy can give.

**6. Clusters: the order of the rows changes a mark.** `_cluster_cells` takes g from the first row of a cluster. With a chance that varies inside clusters, the same data in two orders give 1.54 and 1.85. The plan says that order changes nothing. Fix: the mean of g over the rows of the cell, weighted by h.

**7. The study's "off" control passes when one law of a kind fails.** `report` sets `off_failed` once. The plan names the laws that must fail, and with one enough, five of the six could be harmless. Fix: every listed law fails in at least one of its estimates. In the screen each does by a wide margin: the worst estimates cover .72 or less on G1 and G2, .75 to .80 on G3 to G5 and R6491, .75 on V5, .82 on N2 and .75 on the clustered law, where 1,766 of 2,000 need about .88.

### Minors

8. `_distance` orders `not_solved`, and the relative spread in continuous time, the wrong way round: of scores 0.02 and 0.5 over a line of 0.01, `merge` keeps 0.02. A record exists only past its line, so `min(r, 1/r)` with r = |count/line| orders all of them without a list of codes.
9. The counts run three times in a calibrated fit, twice for `_calibration_shifts`, which throws them away. Put those two under `variance_refit`. A fit with 10,000 rows takes 500 to 510 ms with the counts and 489 without, over the plan's 2%.
10. `not_solved` puts one record per score row on every estimate, so E[Y(0)] shows the row of E[Y(1)]. Keep the mark for the whole result, as today, and print the furthest row only.

### Missing tests

No test compares a fitted count of a point estimator with the plan's script, which is how findings 1 to 3 passed the new tests. Add:
- `route.py` as a test: five routes, one data set, both counts near the script and both cautions on E[Y(1)] and on the difference. Each of the mutations "calibrated chances" and "limited chances" must fail it.
- the two laws of findings 4 and 5, and a cluster-level treatment in two row orders.

The rest of the report's own list (one fit per mapping row, all options and refit paths) is part of plan section 4 and comes before the merge.

## 3. Verified, no finding

- Both counts and the limit bias equal the plan's scripts on the fits of the study, up to the factor √(n/(n−1)) of the two standard errors: known scores, continuous outcomes, all nine laws of several visits (360 means, no decision differs), X357's two laws and the three clustered designs.
- ATT and ATC of a continuous outcome equal the script in all four arms, with the standard error of the targeted predictions ([att.py](evidence/build-review-2/att.py)). Two standard deviations never exceed a declared range, so the missing argument changes nothing.
- The middle split, the union of a contrast, the exclusion from equality, cache and replay. The 39 new tests pass here.
- The truths of all laws but the clustered ones, against a second program or by hand.

## 4. Design of the study

**Queue after the repair of findings 1, 2, 7 and the changes below. No other change.** Unrepaired, the one-visit part would fail for certain, and the library would print the sentence in place of a caution that works.

Screen of the repaired counts: 15 laws, 400 development draws each ([output](evidence/build-review-2/out-screen.txt)).

| kind | lowest coverage where silent, on 250 draws or more | highest silent misses of a failing law | sound laws fire |
| --- | ---: | ---: | ---: |
| one visit | .942 | .028 | at most .015 |
| several visits | .937 | .005 | at most .002 |
| clustered | .928 | 0, never silent | 0 |

- **Pass probability.** A true .928 gives 1,766 of 2,000 with probability over .9999, and the line of 4% silent misses is far away. Firing of 10% cannot be reached. All gates together: over .99, which is more than the plan's .95.
- **Controls.** The weakest, N2, covers .82 when the count is off and passes its gate with probability under 1e-9 if .82 is its true value, and under 0.001 at .855, two Monte Carlo errors higher.
- **Cost.** At the measured speed about 6.7 CPU-hours, 4.8 of them on failing laws that go to 10,000 draws. The cap of 15 stands.
- **Few shown intervals.** The clustered law shows 45 to 54% of two estimates. Coverage and silence are read on shown intervals and the 4% on all draws, as declared.
- **Changes to the declaration:** R8641 goes, and every listed control law must fail (finding 7). Remove the development-only stop with them.

**Full replay.** Run it on Google once, at the end of part 3, on the revision that goes to the pull request. For this repair the compact local replay is enough, since the changes read arrays and return records. It must include fits with a calibrated mechanism.
