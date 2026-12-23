# X290 Address supported dose interval undercoverage

Rev 2, 2026-12-23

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
2. Labels name the scenario, size, pairs and learners that were measured. A supported pair whose interval rests on few effective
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
it. Section 7 tests it on fresh seeds.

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
   - `effective_df` (`infl:2155`): a flagged estimate returns the df only while `_skew_reference()` applies, so the frame never
     prints a df that a flagged interval does not use. Continuous outcomes keep today's behavior.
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
4. **Few effective rows.** No Kish window and no new threshold. A supported pair whose `effective_df` is below
   `DF_SHOWN_BELOW` (250, `_summary/_estimates.py:252`), the value under which the summary already prints the df, gets one
   more limit. This is a display rule, and the text says so. It reads: "This interval rests on few effective rows (df {df}).
   Near the support floor, coverage can stay below the nominal level, and the misses can fall mostly on one side. A wider bandwidth or
   more rows near this dose helps." It names no side and quotes no coverage number. The measured numbers live in the binary and
   continuous limits of item 3, tied to their cells, and a test compares them with the artifact. This rule reaches the registered
   study's lowest supported pair (strata V=1, dose 0.25, Kish 139, median df 63 in the pilot), which a [60, 120) window missed.
5. **Pair against band.** `DoseResponseResult` gains `band_shortfalls`: the names of the pairs whose interval passes its band slice on
   either side. The review measured this in 46% of fits on the audited 18-pair grid and in every fit with one pair. The band's
   `limits` gain: "The band carries no small-sample correction." When a pair is listed, the band also gets the sentence "It is
   narrower than the pair's own interval at {names}; read the wider limits there."
6. **Point of use.**
   - `to_frame()`: `effective_df` and `support_limits` already flow from `to_dict`. Add a boolean `past_band`.
   - `summary()`, short form too: the df column appears by itself. The skew note says "a skewed outcome"; for dose pairs it must
     say that a few heavily weighted rows skew the estimate. One note names the pairs of item 4 and one those of item 5.
   - `cleverly.plotting.curve`: the same two notes. `diagnostics.support()`: `effective_df` per pair; its status does not change.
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
| few-rows limit | df just below and at 250; a below-floor pair keeps its own reason; the text names no side |
| the audited pairs | contrast seeds 60000, 62000 and 63999: estimates and SEs match values copied from the audit's replay, with a tolerance and the oracle learners in the test; both target pairs are `supported`, carry the limit and are wider than Wald; indices 0, 5, 6 and 11 stay experimental |
| other points do not matter | each target pair alone and inside the 18-pair grid gives the same label, limits and interval to quadrature tolerance; only the band differs |
| band shortfall | a one-pair fit lists its pair, an interior grid lists none, and the frame, notes and band limits agree |
| surfaces agree | frame, short and full summary, plot notes, support report and a saved and loaded result name the same pairs |
| study route equals direct fit | extend `test_dose_response_study.py` to the new fields |

Update `tests/unit/summary_fixtures/dose_response.py`, the frame-column tests and the size-limit assertions
(`test_dose_response.py:475, 498`). These shared edits go in the PR body.

## 7. Studies

One declaration in the `dose-response` study, one run. **Reason for the rerun:** fix. The row changes the interval this
study scores in order to repair measured under-coverage, and the label must rest on the shipped interval. The stored
replicates hold no influence curves, so the new limits cannot be recomputed from them.

| part | change |
| --- | --- |
| primary cells | same laws, sizes, replicates (4,000), learners and gates; new intervals |
| `simultaneous_coverage` | band unchanged. `pointwise_joint_control` now scores wider intervals; recompute its power against the 0.95 bar in the design test |
| `interval_calibration` | same; interior pair, df in the thousands. The shrunken-SE and noise controls must apply the new rule |
| `double_robustness` | same |
| **new** `near_floor_coverage` | below |

**`near_floor_coverage`.** The registered binary law, n = 2,000, one fit of the four pairs (1, 0.1), (1, 4.9), (0.5, 0.25)
and (0.5, 4.75), expected Kish 73 to 74, on a new stream. The dose density is at least $\varphi(2.4)/1.5$ on $D$, so the
overlap condition holds. This arm uses the audit's oracle outcome regression and near-oracle binned hazard, which isolates
the interval.

- R = 32,000. **Gate per pair:** the lower end of the exact 99% interval is at least 0.940, stricter than the study's 0.90
  floor. A pair needs 30,190 hits (0.9434).
- **Pass probability** (`power.txt`): 0.979 at true coverage 0.946, 0.9977 at 0.947, 0.9999 at 0.948. At the pilot values
  (0.948 to 0.954) the four cells miss with total probability below 0.001.
- **Controls on the same draws:** the Wald interval at the two bandwidth-1 pairs must have its exact 99% upper end below
  0.945 (probability above 0.999 at the pilot's 0.934 and 0.935), which shows that the cell detects the audited defect. The
  quarter-width interval must fail the floor at all four pairs.
- **Reported, not gated:** both miss directions with exact limits, the mean df and acceleration, the distance to 0.95 under
  the audit's original rule (99% upper end below 0.948 is an alarm), and the Wald coverage at all four pairs.
- **Sieve arm, descriptive:** the study's declared learners on the first 4,000 draws, which reports what learned nuisances
  add. It cannot support a claim about them.
- **Heavy-tailed arm, descriptive:** the acceptance law `alarm-a-2000`, pairs (0.8, 3.8) and (1.2, 3.8), 8,000 draws. Its
  density has no uniform lower bound, so it lies outside the interval's conditions. It quotes the residual risk there.

**Red cells, declared now.** A near-floor positive that fails means that the new interval does not repair the pair. The
pairs with `near_floor` then read `experimental` and the row goes back to section 3. No threshold, pair or replicate count
moves. A Wald control that passes its floor means that the cell cannot see the defect, and its positives license nothing.

**Budget.** The registered run took 56 core-hours. Near-floor: about 3 s a fit for 18 to 24 pairs in the acceptance smoke, so
at most 27 core-hours for 32,000 fits, plus about 15 for the two descriptive arms. About 100 core-hours in all, or 25 hours on one
4-core session; four shards finish in about 7 hours. The driver needs a `--shard` option if it lacks one. Smoke first.
Placement: cloud sessions, because Google Cloud is at its cap.

**Other studies.** `dose_response_npcausal` and `learner_assessment_dose` also read pair intervals. The implementer classifies
each as *rerun*, *stands* or *unaffected* with a reason. Expected: *stands*, by containment, for any gate that is a coverage floor.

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

1. The field and its unit tests. 2. Dose wiring, near-floor flag, limits and surfaces. 3. Study declaration, design test and
smoke. 4. Implementation review. 5. Study design review. 6. Run-only runners. 7. Read, fill in the quoted numbers, register,
docs review, PR. X238 (#1269), X187 (#1272) and X239 (#1273) touch support text or clustered inference: merge main
before step 4.

## 11. Open questions

1. **Label while the rerun is pending?** Nothing ships before the run is registered, because the PR waits for it.
2. **Should the band use the same skew correction?** No. It has its own calibration and cell, and the row keeps it separate.
3. **Is 0.940 the right floor?** Yes. It is the highest value that a correct interval at 0.947 passes with high probability at
   an affordable size, and the Wald interval fails it at both bandwidth-1 pairs.
