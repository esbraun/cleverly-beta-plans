# X290 plan review 1

**Verdict: amend then implement.**

- Plan read: `rows/X290/plan.md` rev 1, plans commit `eeb7f9657`. Code: cleverly-tmle `ba22c730a`.
- Counts: 1 blocker, 6 major, 6 minor, 1 nit.
- The interval choice, the containment claim and the code route hold. The findings concern what the near-floor text claims,
  which pairs it reaches, the band, and the study's reading, size and rerun reason.
- `dose`, `infl` and `results` are the plan's module short names. Checks ran from scratch scripts, since deleted; each number
  below names its method.

## Verified plan claims

| plan claim | verdict |
| --- | --- |
| `dose:1352` returns the configuration's label above the floor | true |
| `dose:2055-2071` passes no `outcome_family` and no `bounds`, so pairs get the normal Wald interval | true (`make_estimate` at `dose:2059`) |
| `infl:2284-2309`, `2221-2247`, `2155`, `2299` are the selecting conditions | true |
| shared limit "Sample sizes 1,000 to 8,000" at `dose:1290` | true, the line is `dose:1294` |
| builders that copy `curve_t_reference`: `infl:4146`, `4455`, `results.py:917, 1094, 1726`, `survival/result.py:2066` | true |
| `two_phase.py:1432` copies `curve_t_reference` | false: that line copies `range_interval`, and `_rebuilt` drops `curve_t_reference` |
| `interval_reference` reads the rule through `_skew_reference` | true (`infl:3752-3785`, through `interval_scale` and `_interval_limits`) |
| interval formula, K = 2z² + 1, df floor of 5 | matches `docs/technical-reference/inference.md` and `infl:_grid_limits` |
| containment of the t and Wald intervals on every sample | true (question a) |
| linear remainder: not of that form | true. No nuisance is fitted on an estimated index; the remainder is the product form tested in `test_dose_response.py` |
| density at least φ(2.4)/1.5 on D | true (`dose_response_law.py`: 3.6/σ, σ = 1.5) |
| audit counts and coverages | true against `R-dose-F6-results.md` |
| acceptance pooled [60, 120) coverage 0.9363 | true (`results.md`) |
| [60, 120) is "the range where the shortfall was measured" | false (finding 2) |
| on a declaration "of very few pairs" the pointwise interval can pass its band slice | understated (finding 3) |
| `pointwise_joint_control` will score the wider intervals | true: `simultaneous.py:318` reads `plugin_interval`, and `skew_t` passes through `_normal_equivalent` |
| stored replicates cannot give the new limits | true: they hold no curve |
| the registered run took 56 core-hours | true: `run.log` wall 50,809.9 s on 4 jobs |
| "about 3 s a fit in the acceptance smoke" | false: the declaration gives 6.1 s for `contrast` (finding 11) |
| `learner_assessment_dose` reads dose pair intervals | false: no file of that study names `DoseResponseTMLE`; it reads a point-TMLE `estimate.ci` |
| the four near-floor cells miss with total probability below 0.001 | false once pilot noise counts (finding 4) |

## Findings

### 1. Blocker: the near-floor text would state things that are false for supported fits

Section 5 item 5 puts one limit on every `near_floor` pair. It says that misses fall mostly with the interval below the
truth, and it quotes the registered near-floor coverage.

- **The direction is not general.** It follows the sign of the curve's skewness. The plan's own pilot has symmetric misses on
  the Gaussian outcome (`sim8000.txt`, gauss (1, 0.1): Wald 0.029 / 0.029, skew-t 0.022 / 0.021). A binary pair whose mean
  is above one half skews the other way: `read2.txt`, strata (0.5, 2.5) V=1 with truth 0.72, misses 0.022 below and 0.034
  above. All four new cells have truths of 0.25 to 0.37, so the study sees one direction only.
- **The coverage is not general.** It comes from one binary law at n = 2,000 with the **true** outcome regression and a
  near-oracle density. Section 5 item 4 lists those cells beside the registered ones, under the limit "with declared sieve
  learners" (`dose:1290-1293`), which is false for them. A Gaussian or stratified pair would quote a cell of another scenario.

Remediation:

- Say that misses can fall mostly on one side, the side set by the sign of the pair's `acceleration`. Name a side only from
  that sign, or name none.
- Quote the near-floor number only on the unstratified binary logistic configuration. Say "with the true outcome regression
  and a near-exact dose density". On `gaussian` and `strata`, say that no registered cell measures a near-floor pair.
- Give each limit its own learner statement.
- Add an exact test: fit Y and 1 − Y with complementary learners. The limits must reflect, and any named side must swap.

### 2. Major: `near_floor` misses the worst supported pair of the registered study

The flag stops at 120. The registered run (`tests/canonical/dose_response/pair-support.csv`) has its lowest coverage,
0.92725 (99% upper 0.9374), at strata dose 0.25, V=1, with mean Kish 139. Binary (1, 0.25) reads 0.93825 (upper 0.9477) at
Kish 188. The acceptance re-read (`read.txt`) gives Wald 0.941 for strata and 0.938 to 0.941 for the alarm laws in [120, 200).
The [60, 120) stratum was declared to pool the floor decision, not to bound where intervals under-cover, so 120 is a new
threshold without evidence. The row's acceptance asks for the remaining risk to be visible at the point of use.

Remediation: choose one.

- Drop the Kish window. Put the note on every supported pair whose own interval shows the risk, from quantities already
  computed: `effective_df` or the relative widening |a|K/t. Give the cut a stated basis, such as the existing
  `DF_SHOWN_BELOW`, and call it a display rule.
- Or keep a Kish window and extend it to 200, the acceptance study's next band edge, where coverage first reads near nominal
  on most laws. Say that it is a display range and list the bands' readings.

Either way, compute the skew-t coverage at the strata pair (V=1, dose 0.25, n = 8,000) in the pilot. The pilot never ran strata.

### 3. Major: the pointwise interval passes its band slice in common use

I fitted the audited contrast law (n = 2,000, oracle Q, near-oracle binned hazard, 120 fresh seeds from 9,900,000), formed
the skew-t from each shipped curve, and called `simultaneous_bands` on subsets at the default 10,000 draws.

| declaration | mean critical value | pairs past the band | above-floor pairs past the band | fits with any |
| --- | ---: | ---: | ---: | ---: |
| audited 18 pairs | 2.622 | 182 / 2,160 | 62 / 1,680 | 0.46 |
| 6 doses, h = 1 | 2.418 | 96 / 720 | 96 / 720 | 0.39 |
| doses 0.1, 0.5, 4.9, h = 1 | 2.315 | 92 / 360 | 92 / 360 | 0.60 |
| doses 0.1, 4.9, h = 1 | 2.211 | 139 / 240 | 139 / 240 | 0.82 |
| bandwidths 0.5 and 1 at 0.25 | 1.993 | 238 / 240 | 238 / 240 | 1.00 |
| one pair (1, 0.1) | 1.960 | 120 / 120 | 120 / 120 | 1.00 |

A reader then sees a "95% for all pairs" band narrower than one pair's own 95% interval. With one or two pairs the band is
the uncorrected Wald interval that this row exists to replace. The guides send readers to the band when they choose a
bandwidth (`policies.md`, `plotting/_curves.py`). A docs paragraph does not reach them.

Remediation, with the band's construction unchanged as the scope requires:

- Report it at the point of use: a frame column or band note, a summary note and a plot note, whenever a pair's interval passes
  its slice. Say that the band carries no small-sample correction and which limits to read.
- Add a limit on the band's label for this.
- Open a named roadmap item for the band's correction. The envelope of the band and the pointwise interval contains the band,
  so it cannot lower joint coverage. That is a cheap candidate for the item.
- `test_every_pair_solves_its_score_and_reports_a_band` (`test_dose_response.py:338`) asserts nesting. It still holds on its
  fixture (critical value 2.5, largest half-width 2.13 SE), but it states a property that no longer holds. Replace it.

### 4. Major: the pass probability ignores pilot noise and misses the 0.90 rule

Section 7 puts the total miss probability below 0.001 by treating 8,000-draw pilot readings as true values. Each reading has
an MCSE of about 0.0025, and the 0.9434 cut sits only 0.0046 below 0.948. With the pilot's binomial posterior
(Jeffreys prior, 400,000 draws) the predictive pass probabilities are:

| pair | pilot | plug-in | predictive |
| --- | ---: | ---: | ---: |
| (1, 0.1) | 0.949 | 1.0000 | 0.975 |
| (1, 4.9) | 0.948 | 0.9999 | 0.946 |
| (0.5, 0.25) | 0.954 | 1.0000 | 1.000 |
| (0.5, 4.75) | 0.948 | 0.9999 | 0.946 |

Their product is 0.872. `guide/studies.md`, "Sizing", asks for at least 0.90 over all gated cells together, and the new
family's declaration is later than 2026-12-22. The plan gives no whole-study figure. The pilot also uses the exact density
and the arm a binned one.

Remediation: pilot the four pairs through `DoseResponseTMLE` with the arm's own learners at 60,000 draws or more on a pilot
stream (a two-pair fit took 0.80 s and an 18-pair fit 1.6 s here, one core each). Then compute the joint predictive pass
probability of every gated cell in the design test and size R from it. Do not move 0.940.

### 5. Major: the gate and the audit's original rule can disagree, and no reading says what then

Scope criterion 3 says to retain the original acceptance criteria. The audit's rule alarms when the 99% upper end is below 0.948.
At R = 32,000 the gate passes from 30,190 hits (0.94344) and the alarm fires up to 30,232 hits (0.94475). Exact binomial
probability that a pair passes the gate **and** alarms:

| true coverage | 0.944 | 0.945 | 0.946 | 0.947 | 0.948 |
| --- | ---: | ---: | ---: | ---: | ---: |
| passes and alarms | 0.398 | 0.318 | 0.143 | 0.036 | 0.005 |

The plan calls the alarm "reported, not gated" and declares no consequence.

Remediation: declare it now. A pair that passes the gate and alarms is published as "improved, still below nominal", keeps
its point-of-use note with the measured number, and does not close EFA-107 as repaired at that pair. Compute the chance of
that reading in the design test, and publish both rules side by side.

### 6. Major: the rerun reason for the registered cells does not meet the rule

`docs/development/method-benchmarking.md`, "When a study reruns", lists what never reruns a study on its own: "an interval
shape asymptotically equivalent to the one measured, such as range-logit, MOVER or skew-t in place of Wald, on a verdict that
passed with margin". The registered run passed 27 of 27 primary rows and 7 of 7 property cells. "Fix" needs a red cell, an owner
row, a failed comparator or a withheld or experimental label, and none exists. By the plan's own containment argument every
coverage floor still passes. The same argument classifies `dose_response_npcausal` as *stands*, so the plan is inconsistent.
"The stored replicates hold no curves" is not a reason under the rule. It also costs most of the budget.

The plan also leaves the other classifications to the implementer, while the guide puts them in the plan.

Remediation:

- Classify `dose-response` as *stands*, with a row in `tests/canonical/recorded-before.md` and a **Recorded before** note.
- Run `near_floor_coverage` as new evidence under its own declaration and record, and cite both records in the label.
- If the implementer finds that the registry cannot hold it apart, bring that to the coordinator as an exception to the rule.
- Classify `dose_response_npcausal` here: *stands* (skew-t for Wald, reporting policy). Classify `learner_assessment_dose`
  as *unaffected*: it never fits this estimator.

### 7. Major: one strip site would keep the skew-t after the flag is added

`sensitivity/_limits.py:34-41` returns a withheld estimate to the identity scale by setting `outcome_family=None`. With
`skew_interval=True` the estimate would keep the skew-widened scale, against that function's documented contract. No dose
fit reaches it today (`refute` and the bounds refuse the curve), but the field is general and public on `ParameterEstimate`.

Remediation: reset `skew_interval` there, with a test on a flagged withheld estimate. Then settle the other sites by a
structural test rather than a list: walk every `make_estimate(` and `ParameterEstimate(` call that passes
`outcome_family=<another estimate's>`, and require it to pass `skew_interval` or appear in a reasoned exemption list. Today
those also include `sensitivity/_tilt_targeting.py:757, 775`, `estimators/tmle.py:11061`, `iptw.py:2042`,
`_strata.py:943` and `survival/result.py:1332`.

### 8. Minor: `effective_df` can report a df that the interval does not use

Section 5 gives `effective_df` "the same condition". On a flagged estimate that later takes a transform, the interval drops the
skew-t while `effective_df` still returns `max(df, 5)`, and `to_frame()` prints it. Continuous outcomes already do this. Say
which behavior is meant and test it.

### 9. Minor: the docs list omits pages that become false

- `docs/user-guide/inference.md`, "Which interval each estimate carries": ties the widened t to continuous outcomes and says the
  mean of a yes/no outcome stays in (0, 1). Its band paragraph calls the dose curve the exception.
- `docs/technical-reference/method-evidence/dose-response-npcausal.md:33, 308`: "Wald intervals".
- `docs/technical-reference/dose-response.md:9` and the Validation table, beside step 5.
- `tests/canonical/dose_response/regenerate.py`: red-cell text on the "boundary pairs' Wald claim".
- `docs/references.md:2614, 2645`: the skew-widened t "of a continuous outcome".
- `tests/unit/test_dose_response.py:475, 498` assert the old size limit.

### 10. Minor: archived values must be copied, not read

Section 6 matches `runs/R-dose/witness.jsonl`, which lives in the plans repo. The test must carry the few numbers and the
oracle learners itself, with a tolerance (`CLAUDE.md`: a test tolerates library rounding).

### 11. Minor: the time estimate has the wrong source

The acceptance declaration gives 6.1 s for a 24-pair `contrast` fit. My runs took a median of 1.6 s for 18 pairs and 0.80 s for
two pairs at n = 2,000, on one core each with three processes. Quote the smoke, and drop the 56 core-hours if finding 6 is taken.

### 12. Minor: the Gaussian change has no registered near-floor cell

The Gaussian pilot reads 0.956 to 0.957, and containment protects it from below. Say in the docs that its evidence near the
floor is containment only, or add a Gaussian arm, which is cheap.

### 13. Minor: descriptive arms need a stated population

The heavy-tailed pairs fall below the floor on many draws (pilot mean Kish 63 and 79). Report coverage among supported fits
and over all fits, as the audit does. The pilot pools both, so its `alarm` and `tail` rows are not coverage of supported intervals.

### 14. Nit

Correct `dose:1290` to `dose:1294` and the `two_phase.py:1432` description.

## Checks with no finding

- **Theory:** estimand, curve and remainder are unchanged and stated correctly. K comes from the studentized mean, which the
  docs already limit; keep that limit for dose pairs.
- **Interval choice:** no finding. The logit with t over-covers (up to 0.963) and the logit alone runs to 0.939. The skew-t
  needs no range, and its containment is exact. No choice trades quality for study time.
- **Nuisance standard:** met on all four points. No learner is added, tracked or gated. The oracle arm isolates the interval
  and the sieve arm is descriptive. Finding 1 fixes how the label describes those learners.
- **Plots and assessment:** `plotting.curve` draws `ci`. The df column keys on `interval_scale == "skew_t"`
  (`_summary/_estimates.py:279`), so it appears without change. `replayability`, the E-value and the refusals are unaffected.
- **Vanishing components:** the acceleration, the t, the floor and the sign each have a mutation. Finding 1 adds the reflection test.

## Open questions of the plan

1. **Label while the run is pending:** agreed, nothing merges before the near-floor record is registered.
2. **Band correction:** agreed that it stays out of this row, but it must be visible at the point of use (finding 3).
3. **0.940:** keep it. Its justification is question e, with findings 4 and 5.

## Row questions

**a. Containment.** Yes, on every sample, with either sign and with the df floor. Each side is max(t, t ± aK) ≥ t, and
t with df max(ν, 5) is at least z at every level. Both limits widen monotonically as α falls, so the inverted p-value is never
below the Wald one. Check: 3,000 heavy-tailed and skewed curves (1,492 with negative acceleration, 645 with raw df below 5) at
α of 0.01, 0.05, 0.1 and 0.5. The smallest containment margin was −6e-16 SE, which is rounding. In 15,000 tests no skew-t
p-value was below the Wald one, and p ≤ α matched "null outside" every time. The p-value stops at 1e-15, still above Wald.

**b. Field coverage.** The named sites cover every path a dose pair takes today: the median, contrast, transform and ratio
builders, and `dataclasses.replace`, saving and the cache token, which carry fields by themselves. The list is not complete for
the field: `_limits.py:39` would keep the flag where it must drop it, and several `outcome_family` copies would drop it
silently (finding 7). `two_phase.py:1432` is not a `curve_t_reference` copy.

**c. Pointwise past the band.** Yes, often: in 46% of fits on the audited 18-pair grid and in every fit with one pair.
Documentation alone is not enough (finding 3).

**d. The pilot.** `sim.py` does what its README says. The truths match the audit's independent values (0.246 and 0.258), the
rules match the library's formula, the miss directions are labelled correctly (first `hi < T`, then `lo > T`), and the SE is
the shipped one (ddof 1, initial-regression residual, through `target_pair`). A 300-draw rerun on a new seed base ran and gave
consistent readings within its MCSE of 0.013. Two limits: it pools draws below the floor (finding 13), and it uses the exact density. The
binned arms of the audit and the acceptance study read the Wald interval at 0.933 and 0.935 at (1, 0.1) and 0.932 at (1, 4.9),
against the pilot's 0.935 and 0.934, so the difference looks small. It still matters next to a 0.0046 margin (finding 4).

**e. The gate and the control.** The 0.940 gate is meaningful as a repair test, not as proof of nominal coverage. Exact pass
probability is below 0.0001 at 0.937, 0.0004 at 0.939, 0.005 at 0.940, 0.14 at 0.942, 0.67 at 0.944 and 0.98 at 0.946. So it
rejects the Wald readings at all four pairs and cannot separate 0.944 from 0.950. Finding 5 covers that zone. The Wald control is
powered: 0.9997 at 0.937 and above 0.9999 at 0.934 and 0.935. The audit's 20,000 binned draws at (1, 0.1) pool to 0.934.

**f. The near-floor range.** Not justified as "the range where the shortfall was measured". The acceptance declaration defines
[60, 120) as a pooling stratum for the floor decision. The registered study's lowest supported coverage sits at Kish 139. It is
a new threshold and needs the change in finding 2.

## Remediation at rev 2

All 14 findings adopted, none rejected.

| Finding | Change |
| --- | --- |
| 1 | §5.3 and §5.4: the limit names no side and no number; measured numbers stay with their cells and learners. §6: the reflection test. |
| 2 | §5.4: the Kish window is gone. The cut is the summary's existing `DF_SHOWN_BELOW`, stated as a display rule. The strata pair is piloted (§3) and has a descriptive arm (§7). |
| 3 | §5.5, §5.6, §6, §9: `band_shortfalls`, notes, band limits, a replaced nesting test and a roadmap item. |
| 4 | §7: a 60,000-draw pilot checked against real fits; joint predictive pass probability 0.98 at 32,000 draws. |
| 5 | §7: the reading for "passes and alarms", with its probability. |
| 6 | §7: the registered study stands; the near-floor cells are a separate record; the other studies are classified. |
| 7 | §5.1: `_limits.py` clears the flag, and a structural test covers every copy. |
| 8 | §5.1: a flagged estimate reports a df only while its interval uses it. |
| 9 to 14 | §9, §6, §7 (budget, Gaussian arm, populations) and the corrected anchors. |
