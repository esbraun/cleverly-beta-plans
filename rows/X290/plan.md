# X290 Address supported dose interval undercoverage

Rev 3.1, 2026-12-23: ready to implement. Rev 3.1 folds in the three small findings of [review 3](plan-review-3.md).

Code anchors are at cleverly-tmle `ba22c730a`. `dose` is `src/cleverly/estimators/dose_response.py`, `infl` is
`src/cleverly/inference/influence.py`.

## 0. Sources read

| source | what it gives |
| --- | --- |
| EFA-107, `external-review/external-follow-up-audit/R-dose-F6-results.md`, `reviews/X158-final-challenge.md` | the finding: 93.281% and 94.006% coverage at two supported pairs, 16,000 fresh fits, misses mostly below the truth |
| X158-F6 `acceptance/declaration.md`, `results.md`, `results-reading.txt` | the floor's evidence: 60,000 fits, pooled node Kish [60, 120) coverage 0.9363, one-sided misses |
| `docs/technical-reference/inference.md`, "Small-sample scale" | the shipped skew-widened t: definition, containment of the t interval, evidence and its limits |
| `docs/technical-reference/dose-response.md`, `tests/studies/dose_response.py`, `dose_response_properties.py` | estimand, signed boundary weights, label rule, registered cells and gates |
| [pilots](pilot/README.md) | the comparison of interval rules below |

No new paper claim. The rule and its references (Fay and Graubard; DiCiccio and Efron) are already in the library's docs,
and this plan cites them only through that page.

## 1. Finding on current main

Confirmed by code trace. `dose:1352` returns the configuration's `supported` unchanged at or above the floor, and
`dose:2059` calls `make_estimate` with no `outcome_family` and no `bounds`. `infl:2284-2309` and `infl:2221-2247` then
select neither the skew-widened t nor the range-logit interval, so every pair, binary or continuous, gets the normal Wald
interval. The rest of the library stopped using that interval for unclustered means. So the shortfall has a known cause
within the library: the curve was left out of the small-sample rule.

The shared limit "Sample sizes 1,000 to 8,000" (`dose:1294`) also merges scenarios. `binary` ran at n = 4,000 over 15 pairs,
`tail` at n = 1,000 for one pair, `strata` at 8,000 and `gaussian` at 4,000. Neither audited pair is one of those cells.

## 2. Scope

Ships:

1. Every pair's interval and test, binary and continuous, uses the skew-widened t from the pair's own influence curve.
2. Labels name the scenario, size, pairs and learners that were measured. A supported pair whose interval rests on few
   rows says so wherever it is reported.
3. The result says when a pair's own interval reaches past its band slice, and the roadmap gains an item for the band.
4. A new registered record, `dose-response-near-floor`, that measures the new interval near the floor.

Unchanged: point estimates, influence curves, standard errors, targeting, the floor of 60, the below-floor status and
label, refusals, and the band's construction, critical value and label rule.

Out of scope: X95 (a) to (e), a new floor, and a corrected band. No nuisance learner is added or read.

## 3. Choice of interval

Coverage from `sim8000.txt` (8,000 draws a cell, MCSE about 0.0025, n = 2,000 except `tail`, 1,000):

| cell (h, dose) | Kish | Wald | skew-t | logit, target's range | logit with t |
| --- | ---: | ---: | ---: | ---: | ---: |
| contrast (1, 0.1), audited | 74 | 0.935 | 0.949 | 0.944 | 0.958 |
| contrast (0.5, 0.25), audited | 73 | 0.939 | 0.954 | 0.953 | 0.962 |
| contrast (1, 4.9) | 74 | 0.934 | 0.948 | 0.942 | 0.953 |
| contrast (0.5, 4.75) | 73 | 0.937 | 0.948 | 0.946 | 0.953 |
| heavy-tailed (1.2, 3.8) | 63 | 0.930 | 0.947 | 0.939 | 0.949 |
| tail (0.5, 0.4) | 62 | 0.943 | 0.952 | 0.954 | 0.963 |
| Gaussian (1, 0.1) | 74 | 0.942 | 0.956 | n/a | n/a |
| contrast (1, 2.5), interior | 802 | 0.948 | 0.950 | 0.950 | 0.950 |

**Use the skew-widened t.** Reasons:

- It has the smallest worst-case error over the cells, 0.947 to 0.957, for both outcome types.
- It contains the t interval, and so the Wald interval, on every sample. Coverage cannot fall on any law, sample size or
  learner, so nothing the registered study established from below is lost.
- It needs no parameter range. At a boundary pair the kernel weight is signed, so a (0, 1) logit is invalid: the target
  lies in $[-W^-, 1 + W^-]$, with $W^-$ the weight's negative mass (0.16 at the audited (1, 0.1)). The logit on that known
  range is valid but covers less there.
- It is the rule the library already applies to skewed unclustered means, with its test, summary note, df column and
  sensitivity reading.

Rejected: raising the floor (X95 (a) shows that Kish does not separate good intervals from bad, and Eric's audit row asks
for no new floor), a label or caution alone (leaves a fixable interval wrong), and the one-step (changes the estimator).

These cells pool draws below the floor and use the exact density. The pilots selected the rule, so they are not evidence for
it. Section 7 tests it on fresh seeds. In the strata pair with the registered study's lowest coverage (V=1, dose 0.25,
n = 8,000) the same pilot with true nuisances moves 0.942 to 0.949 (`strataV1.txt`, 10,000 draws).

## 4. Theory

Estimand, identification and influence curve are unchanged: $\theta_h(a_0)=\int_D w\theta$, with curve
$H\{Y-\bar Q\}+\int_D w\bar Q_\varepsilon-\psi$. With $\nu$ the curve's moment df, $t=t_{1-\alpha/2,\max(\nu,5)}$, $a$ its
acceleration and $K=2z^2+1$, the interval is $[\hat\psi-\widehat{se}\max(t,t-aK),\ \hat\psi+\widehat{se}\max(t,t+aK)]$.
For fixed $h$ and overlap bounded away from zero, $\nu\to\infty$ and $a=O_p(n^{-1/2})$, so it is first-order equivalent to
the Wald interval. The remainder conditions are those of the Wald interval.

**Linear remainder:** not of that form. The estimator fits no regression or mechanism on an estimated index, and this row
changes only the critical values.

**What it does not repair:** a standard error that is too small (strata $V=1$, dose 0.25, SE ratio 0.96), learner bias, or
overlap failure. The docs must say so. $\nu$ and $a$ are read from the same sample, so rows that a sample lacks stay unseen.

## 5. Code

1. **The rule.** `ParameterEstimate` and `make_estimate` gain `skew_interval: bool = False`, beside `curve_t_reference`: "an
   unclustered estimate takes the skew-widened t whatever its outcome family". Passing `outcome_family="gaussian"` for a
   binary outcome would be false.
   - `_skew_reference` (`infl:2299`): the family test becomes `outcome_family != "gaussian" and not skew_interval`. The other
     exclusions stay, so a clustered, transformed, ratio, range-logit or `reference_df` estimate ignores the flag.
   - `effective_df` (`infl:2155`) and `_skew_reference` read one new predicate that holds those exclusions and reads no df, because
     `_skew_reference` itself reads `effective_df` and a direct call would recurse. A flagged estimate returns the df only where the
     predicate holds, so the frame never prints a df that its interval does not use. Continuous outcomes keep today's behavior.
   - **Copies.** Same-estimate copies keep the flag. A median or a smooth identity-scale contrast keeps it only when every input
     has it. A ratio or a transform drops it. The sites that copy `curve_t_reference` are `infl:4146, 4455`,
     `inference/results.py:917, 1094, 1726` and `survival/result.py:2066`.
   - **Strip.** `sensitivity/_limits.py:34-41` returns a withheld estimate to the identity scale by clearing its outcome family. It
     must clear `skew_interval` too.
   - **Structural test.** Walk the syntax tree of `src/` for each `make_estimate(`, `ParameterEstimate(` and `replace(` call that
     passes `outcome_family=` read from another estimate, or `None`. Each must pass `skew_interval` or stand in an exemption
     list with its reason. Today that also covers `sensitivity/_tilt_targeting.py:757, 775`, `estimators/tmle.py:11061, 11863`,
     `iptw.py:2042`, `_strata.py:943`, `two_phase.py:1431` and `survival/result.py:1332`.
2. **Dose pairs.** `dose:2059` passes `skew_interval=True` on every pair. Below the floor the status and label stay.
3. **Measured scope** (`dose:1290-1294`). Each configuration's limits are separate sentences, each with its own learners, built from
   constants that the study modules also read:
   - binary: 15 pairs at n = 4,000 and one pair near the floor at n = 1,000, with declared sieve learners, under the Wald
     interval that the current one contains; four near-floor pairs at n = 2,000, "with the true outcome regression and a
     near-exact dose density", under the current interval.
   - strata: three doses at one bandwidth in each of two strata at n = 8,000, sieve learners, the contained Wald interval. "No
     registered cell measures a stratified pair near the floor."
   - continuous: five doses at one bandwidth at n = 4,000, sieve learners, the contained Wald interval, and the four near-floor
     Gaussian pairs of the new record.
   - all: "Another size or pair extrapolates from those cells." The label's reason names the cells, not only the configuration.
4. **Few carrying rows.** No Kish window and no new threshold. A supported pair whose `effective_df` is below
   `DF_SHOWN_BELOW` (250, `_summary/_estimates.py:252`), the value under which the summary already prints the df, gets one
   more limit. This is a display rule, and the docs say so. The text: "A few rows carry most of this interval's uncertainty
   (df {df}), because of a large dose weight or an uncommon or extreme outcome. Coverage can then stay below the nominal level, and
   when the curve is skewed the misses fall mostly on one side. More rows near this dose help. A wider bandwidth can also
   help, but it estimates a more smoothed mean." It names no side, floor or coverage number. The measured numbers live in the
   binary and continuous limits of item 3, tied to their cells, and a test compares them with the artifact. On the registered
   laws the rule reaches every boundary pair, among them the registered study's lowest supported pair (strata V=1, dose 0.25,
   Kish 139, median df 64), and no interior pair. It also fires in the centre of the range when the outcome is rare or
   heavy-tailed, as it should.
   **Order:** `_fit_prepared` combines the pairs' records for the band's label (`dose:1795`) **before** this limit is attached.
   `combine_support` calls records with different limits two support rows, so the other order would turn a measured band
   `experimental` for a false reason.
5. **Pair against band.** `DoseResponseResult` gains `band_shortfalls`: the names, in report order and below-floor pairs included,
   of the pairs with `ci[0] < band_lower` or `ci[1] > band_upper`. The review measured this in 46% of fits on the audited
   18-pair grid and in every fit with one pair. The band's `limits` always gain: "The band carries no small-sample correction."
   When a pair is listed they also gain: "At {names} the pair's own interval reaches past this band on at least one side. For a
   statement about all pairs, take the further limit on each side there. For one pair chosen before the fit, read its own
   interval." The envelope contains the band, so its joint coverage is no lower than the band's; the text does not call it nominal.
6. **Point of use.**
   - `to_frame()`: `effective_df` and `support_limits` already flow from `to_dict`. Add a boolean `past_band`.
   - `summary()`, short form too: the df column appears by itself. The skew note says "a skewed outcome"; for dose pairs it must
     give both causes, a large dose weight or an uncommon or extreme outcome. One note names the pairs of item 4 and one those
     of item 5. With one pair the summary prints no band note, and the shortfall note follows that rule; the field and the column
     stay exact.
   - `cleverly.plotting.curve`: the same two notes, for the pairs of the drawn stratum only, and the shortfall note only when the
     band is drawn. Its existing sentence (`plotting/_curves.py`, about line 2114) says to read the band "and not a pointwise
     interval". When a drawn pair is listed, reword it to include the further-limit rule, so that one figure gives one advice.
   - `diagnostics.support()`: `effective_df` per pair; its status does not change.
   - The `DataWarning` stays for below-floor pairs only.

No migration code. `test_the_band_is_not_range_bounded` stays, because the pairs still carry no range.
`test_every_pair_solves_its_score_and_reports_a_band` (`test_dose_response.py:338`) asserts that each band contains its
interval, which no longer holds in general; it is replaced by a test of `band_shortfalls`.

## 6. Tests

| claim | test |
| --- | --- |
| the interval is the skew-t of the pair's curve | recompute limits by hand on a binary and a Gaussian fit, with positive **and** negative acceleration and nonzero widening on the correct side |
| the side follows the skew | fit $Y$ and $1-Y$ with complementary learners: limits reflect about one half and the wider side swaps |
| containment | the limits contain the Wald and t limits, strictly on the skewed side |
| mutations fail | flipped acceleration sign, $a=0$, normal quantile for $t$, df floor removed; each breaks a named assertion |
| nothing else moved | estimate, SE, influence curve, band limits and critical value equal those with the flag off, bit for bit |
| only opted-in estimates change | a binary mean without the flag keeps range-logit; clustered, ratio and transformed estimates ignore the flag and print no unused df |
| copies and strip | the structural test, and a flagged withheld estimate through `bound_limits` |
| test inverts interval | p is at most alpha exactly when the null is outside, on both sides |
| few-rows limit | df just below and at 250; a below-floor pair keeps its own reason; an interior pair with a rare outcome gets it; the text names no side or floor |
| the band's label | a fit with few-rows pairs above the floor keeps the band's label, reason and evidence; one below-floor pair still makes it experimental |
| the audited pairs | contrast seeds 60000, 62000 and 63999: estimates and SEs match values copied from the audit's replay, with a tolerance and the oracle learners in the test; both target pairs are `supported`, carry the limit and are wider than Wald; indices 0, 5, 6 and 11 stay experimental |
| other points do not matter | each target pair alone and inside the 18-pair grid gives the same label, limits and interval to quadrature tolerance; only the band differs |
| band shortfall | a one-pair fit lists its pair; an interior grid lists none; a pair that passes on one side only, with a slice wider overall, is listed; frame, notes and band limits agree |
| surfaces agree | frame, short and full summary, support report and a saved and loaded result name the same pairs; the plot names those of its drawn stratum, and gives no shortfall note without a band |
| study route equals direct fit | extend `test_dose_response_study.py` to the new fields |

Update `tests/unit/summary_fixtures/dose_response.py`, the frame-column tests and the size-limit assertions
(`test_dose_response.py:475, 498`). Line 483 compares a band's limits with the configuration's: compare the fixed
limits there and test the shortfall sentence on its own. Line 373 asserts that a
pair's evidence is `dose-response` alone and changes. Line 388 asserts the same of the **band** and must stay: it guards the rule that
the band never cites the new record. These shared edits go in the PR body.

## 7. Studies

**The registered `dose-response` study stands.** Its 27 primary rows and 7 property cells passed. The new interval contains the
one it scored on every sample, so each coverage floor still holds, and `method-benchmarking.md` names skew-t in place of Wald as
no reason to rerun. It gets a row in `tests/canonical/recorded-before.md` and a **Recorded before** note. Its
`pointwise_joint_control` scored the narrower interval and shows only that the band differs from pointwise limits, so it stands too.
`dose_response_npcausal`: *stands*, for the same reason, with its own row and note. `learner_assessment_dose`: *unaffected*; it
never fits this estimator. The implementer greps for any other study that fits `DoseResponseTMLE` and adds it here.

**New record `dose-response-near-floor`** (`tests/studies/dose_response_near_floor.py`, own seeds, artifacts and page). Each arm
makes one fit per draw of the pairs (1, 0.1), (1, 4.9), (0.5, 0.25) and (0.5, 4.75), written (bandwidth, dose), at n = 2,000 on the
registered law. The expected Kish is 73 to 74 and the density is at least $\varphi(2.4)/1.5$ on $D$. The learners are the true
outcome regression and the true hazard on the fit's bins, which isolates the interval.

**Shape.** `StudyRecord.replicates` is one number for all primary scenarios, so the arms are property cells. The gated arms form a
family `near_floor_coverage` with its own rule at 0.940; the descriptive arms are reported cells. The registry needs a primary:
the binary arm at 4,000 draws on its own seeds, under the framework's default gates (coverage floor 0.90, bias, SE ratio). Its
pass probability joins the joint figure in the design test; at the pilot's coverages and SE ratios (0.98 to 0.99) it is near
one. The slug joins `EXEMPT_STUDIES` (`src/cleverly/_support_rows.py`, dose entry at line 9340; read by `test_support_rows.py:258`). It is cited by the unstratified binary and the continuous pair
labels only, never by strata or the band.

| arm | draws | role |
| --- | ---: | --- |
| binary, logistic fluctuation | 32,000 | gated |
| Gaussian, linear fluctuation, `q_bounds=(-15, 15)` | 8,000 | gated |
| binary, the registered study's sieve learners | 4,000 | descriptive: what learned nuisances add |
| strata V=1, h = 1, dose 0.25, n = 8,000, sieve learners | 4,000 | descriptive: the registered study's lowest supported pair |
| heavy-tailed law `alarm-a-2000`, (0.8, 3.8) and (1.2, 3.8), true nuisances | 8,000 | descriptive: outside the overlap condition |

- **Gate per pair:** the lower end of the exact 99% interval is at least 0.940, against the 0.90 floor elsewhere. It tests the
  repair, not exact nominal coverage: it rejects every binary Wald reading and cannot tell 0.945 from 0.950.
- **Pilot** (`pilot/blk`, `size.txt`): 60,000 binary and 30,000 Gaussian draws. It uses the exact density. On four real fits with the
  arm's learners it matched the estimates to 2e-4 and the SEs to 0.07%, because the library's reading of the near-oracle hazard
  stays within 0.3% of the true density on $D$.

| pair | Wald | skew-t | predictive pass | passes and alarms |
| --- | ---: | ---: | ---: | ---: |
| binary (1, 0.1) | 0.9340 | 0.9502 | 1.0000 | 0.0002 |
| binary (1, 4.9) | 0.9352 | 0.9468 | 0.9848 | 0.078 |
| binary (0.5, 0.25) | 0.9381 | 0.9518 | 1.0000 | 0.0000 |
| binary (0.5, 4.75) | 0.9387 | 0.9494 | 0.9999 | 0.0012 |
| Gaussian, four pairs | 0.942 to 0.946 | 0.957 to 0.958 | above 0.999 at 8,000 | about 0 |

- **Size:** the predictive probabilities integrate over the pilot's own error. All gated positives pass together with probability at
  least 0.98, by the sum of the misses, since pairs share draws. The design test recomputes this with the controls and must stay
  at or above 0.90. At 24,000 draws the joint figure is 0.95, and the larger size is kept for the margin.
- **Controls, binary arm, same draws:** the Wald interval at both bandwidth-1 pairs has its exact 99% upper end below 0.945
  (predictive probability 0.9999 or more). The quarter-width interval fails the floor at all eight gated pairs.
- **Stored per row:** `REPLICATE_COLUMNS` holds only truth, estimate, SE, covered and rejected. Each row also carries df, acceleration, a
  below-floor flag and a past-band flag, in extra columns as `small_sample_columns` does, or in a file declared in
  `property_artifacts`. The smoke checks that every reported number is recomputed from the committed files.
- **Reported:** both miss directions with exact limits, coverage among supported fits and over all fits, df, acceleration, Wald
  coverage at every pair, and how often a pair passes its band slice.

**Readings, declared now.** The audit's original alarm (99% upper end below 0.948) is published beside the gate.

| gate | alarm | reading |
| --- | --- | --- |
| pass | no | binary: repaired at that pair. Gaussian: measured near the floor at or near the nominal level |
| pass | yes | improved, still below nominal. The label stays, its limit quotes the number, and EFA-107 closes at that pair as disclosed, not as repaired |
| fail | either | not repaired. Pairs with the few-rows limit read `experimental` in that configuration, and the row returns to section 3 |

The Gaussian gate shows adequate coverage, not a repair: the Wald interval can pass it too, so that arm has no Wald control.
A Wald control that does not fall short means that the arm cannot see the defect, and its positives license nothing. No
threshold, pair or size moves after the declaration.

**Budget.** The review timed 0.8 s for a two-pair fit and 1.6 s for 18 pairs at n = 2,000 on one core. At 1.2 s the two gated arms
take about 14 core-hours. The sieve and strata arms are not timed yet; the smoke sets the brief's budget. One 4-core cloud session,
or two shards. Google Cloud is at its cap.

## 8. Plots and assessment

No new estimator, engine or target, so no sweep kind. `cleverly.plotting.curve` draws the new limits and the notes. The zipper
and influence plots read `ci` and `interval_scale` and need a check on a dose pair. `validate()`, `assess()`, the refusals and
the E-value answer are unchanged. The `skew_interval` value joins the interval-rule cases in `test_rule_widened_interval.py`
and `test_interval_reference.py`.

## 9. Docs

- `docs/technical-reference/dose-response.md`: line 9, estimator step 5, "Support", "Support label", the band note and "Validation".
- `docs/technical-reference/inference.md`, "Small-sample scale": the rule covers dose pairs of either outcome type. $K$ is the
  polynomial of a studentized mean, a limit that applies here too.
- `docs/user-guide/inference.md`, "Which interval each estimate carries" and its band paragraph. `docs/user-guide/policies.md` and
  `reading-output.md`: the asymmetric interval, the few-rows limit, when to read the pair's limits over the band's, and that
  the target is the smoothed mean, not the response at that exact dose.
- `docs/references.md:2614, 2645`: the skew-widened t is not only for continuous outcomes.
- `docs/technical-reference/method-evidence/`: a page for the new record; **Recorded before** notes on `dose-response.md` and
  `dose-response-npcausal.md` (lines 33 and 308 say Wald); the grid and index rows; the residual risk under heavy tails.
- `tests/canonical/dose_response/regenerate.py`: its red-cell text about the boundary pairs' Wald claim.
- `docs/roadmap.md`: X95 loses what this row answers, and a new item covers the band's small-sample correction. Its first
  candidate is the envelope of the band and the pointwise intervals, which contains the band and so cannot lower joint coverage.
- `docs/examples/dose-response.ipynb`: rerun its cells. Release notes, and every page that `tests.docs_impact` lists.

## 10. Order of work

1. The field, its copies and their tests. 2. Dose wiring, limits, band shortfall and surfaces. 3. Declaration, design test and
smoke of the new record. 4. Implementation review. 5. Study design review. 6. A run-only runner. 7. Read, fill in the quoted
numbers, register, docs review, PR. X238 (#1269), X187 (#1272) and X239 (#1273) touch support text or clustered inference:
merge main before step 4.

## 11. Open questions

1. **Label while the run is pending?** Nothing ships before the record is registered, because the PR waits for it.
2. **Should the band take the correction here?** No. It needs its own calibration. This row shows where the band is too narrow and
   opens the roadmap item.
3. **Is 0.940 the right gate?** Yes. It rejects the audited defect and passes the new interval at an affordable size. The alarm covers
   the zone it cannot resolve.
