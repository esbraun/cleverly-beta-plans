# Review: audit batch B plan (X302/plan.md, Rev 1)

Code read at cleverly-tmle `6afacaede`. Read-only. Probes: `/tmp/planrev/probe*.py`, `rowless_plugin.py`.

## Verdict

**Revise, then implement.** The scope, the rows' order and the X225 design are sound, and no step
needs a study rerun. But as written four rows would ship a new false sentence: X214 (wrong run),
X227/X305 (the formatter can still print a false or identical comparison), X284 (`reference_df` is
not the df the interval uses), and X302 (`leverage is None` does not separate the cases). No blocker.

| row | meets its criteria as planned? |
| --- | --- |
| X214 | no: misattributes the old numbers (R1), leaves the same stale text in the roadmap (R2) |
| X215 | nearly: wrong for a declared floor above 60 (R7) |
| X225 | yes for the label; the reason text and the test need care (R8, R9) |
| X227, X305 | no: R3 |
| X233 | yes, with R10 |
| X284 | no: R4, R5 |
| X302 | no: R6, R11, R12 |

## Findings

### R1 (major, X214): 3,350 to 650 is not the first registered run

The plan has the page say that "the first registered run ... split that cell 3,350 to 650". The
history of `tests/canonical/dose_response/pair-support.csv` has three runs:

| commit | run | tail above / below | coverage | default floor |
| --- | --- | --- | --- | --- |
| `4edc3ab6c` | first, `dfd56920` | 3,179 / 821 | 0.929 / 0.944 | 50 |
| `465bea196` | second, `58538bfa` (Fix-9) | 3,350 / 650 | 0.922 / 0.948 | 50 |
| `14ca3dc2d` | current, `d04af48c` | 2,354 / 1,646 | 0.937 / 0.933 | 60 |

`tests/canonical/dose_response/regenerate.py:72-82` tells the same history.
**Fix:** "the previous registered run, at `58538bfa`, before X158-F6 changed the score weights, the
label's Kish size and the floor (50 to 60)". The current numbers in the plan are all correct
(4,000 of 4,000, 0.92725, 138.9, SE ratio 0.961; 0.9367 and 0.9332).

### R2 (major, X214): the roadmap carries the same stale numbers in the present tense

`docs/roadmap.md`, X95 (section at line 1943), says "The registered X93 run repeats both readings
(`pair-support.csv`): at the tail pair the unlabelled fits covered 0.922 and the labelled fits 0.948,
and the stratified pair ... 0.921 at a mean Kish size of 136". It cites the current CSV, which no longer
says this. X215's new text sends every reader to that item ("X95 holds the measurements").
**Fix:** correct it in the X214 commit and run the CSV test over both pages.

### R3 (major, X227/X305): `distinct_text` as specified can still print a false comparison

It formats one value; the limit beside it stays in `.4g`. Three failures, all reproduced:

1. *Identical text survives.* `mediation_support` at n = 1,000: auto is 0.0228893290 (shown 0.02289),
   and `bound=0.0228896645` first differs from it at five digits, where it reads `0.02289`. The reason
   prints "g_bounds=0.02289, above the lower bound 0.02289".
2. *Reversed order.* At n = 800, auto 0.0264453 is shown as 0.02645, and `bound=0.0264477` reads
   0.026448: "0.026448, above the lower bound 0.02645" is false as displayed.
   Both arise because auto is an arbitrary real that rounds up. They cannot arise against 60, 0.01 or 0.025.
3. *Precision can fall.* "The shortest `g` precision at which it differs" may be below four digits:
   0.25001 against 0.25 gives `0.3` (Python rounds the exact tie 0.25 to `0.2`).

**Fix:** return all the texts at one common precision: the smallest p >= the spec's at which every
unequal pair differs. Rounding both sides to the same p keeps their order, so the printed
comparison is true. Callers then print the returned limit too. Add tests: n = 800 and 1,000 for
mediation, 0.25001 against 0.25, and a property check that parsed text keeps the order of the values.
State how the integer sparse-arm spec (`.0f`) maps to p; `19.6` against floor 20 should read `19.6`.
Nothing in the code has a "floor 30": the arm floors are 20, 160 and 24
(`_inference_status.py:275,285,296`), so the plan's example "about 30 effective rows (floor 30)"
cannot be a test case.

### R4 (major, X284): `reference_df` is not the df of the interval

The plan names `reference_df` as "the estimate's own degrees of freedom" and says that the leverage cap
changes that number later. It does not. `apply_leverage` leaves `reference_df` as it is
(`inference/influence.py:3374-3376`), and the interval, the test and the df column read
`_capped_reference()`, `min(reference_df, leverage.df)` (`influence.py:2182-2194, 2727`;
`_summary/_estimates.py:225`). Probe, J = 25, cross-fitted TMLE, post-fit arm contrast:

    contrast  unmeasured_estimand_plugin  derived after the fit  reference_df 23  effective_df 8.50

The exported frame holds `reference_df` 23 and `leverage_df` 8.5. So the new sentence would
repeat EFA-101's defect: a reader who rebuilds the interval from the named field gets the wrong one.
The three audited survival paths carry no leverage record, so the planned tests would not see this.
**Fix:** "a Student t reference with the degrees of freedom in the summary's df column
(`effective_df`), at most J - 2". `plain_reason` already says "in the df column". In the frame
the value is the smaller of `reference_df` and `leverage_df`. Keep "at most J - 2": it holds
for the fold-evaluated J - V too. Add a leverage-capped point contrast to the tests.

### R5 (major, X284): `few_cluster_estimand_plugin` needs its own sentence, and has its own false denial

The plan gives one "new text" for both records. "No registered study sets an interval floor for
this estimate below 40 clusters" is false for this record: it is stamped exactly when a study
did set one, such as 15 for an in-sample arm mean (`_inference_status.py:589ff`). The one exception is a fit
outside every floor family, which takes the default floor of its kind with this status
(lines 922-928); there "the registered study of this estimate" does not exist either.
Its current text is also wrong, and the plan does not list it: "the registered study of this estimate
measured it only from its own floor" (`shown_reason`), and "measured this estimate ... only from
more clusters than the fit has" (`plain_reason`). The floor is the smallest count from which every
measured count passes. The study ran the ladders 6 to 39 and 8 to 39
(`tests/studies/few_cluster_point_estimands.py:77-82`), so counts below the floor were measured:
most floors sit where a measured count failed, and some were raised to the family's floor. The clearest case is fold-evaluated `paf`, floor 40, measured only below it.
**Fix:** "no registered study supports this estimate's interval below its floor, and the fit has
fewer clusters", in both fields; it holds in both situations. Assert the two records' sentences separately.

### R6 (major, X302): `leverage is None` does not separate the three cases

| case | count | `leverage` | variance widened |
| --- | --- | --- | --- |
| arm estimate, IID or clustered | measured | set | yes |
| replicate weights or cluster jackknife | measured | set, `scales_variance=False` | **no**, df cap only (`influence.py:3414-3415`) |
| composition, shared-row regimes, LTMLE/SDR/IPSI, below the floor | **measured** | **None** (`label_sparse_arms`) | no |
| direct Riesz, or a `nan` count | none | None | no |

- With replicate weights the plan still prints "widens its interval for the leverage". Probe
  (BRR, 32 PSUs): every labelled estimate has `leverage_multiplier` 1.0; `ey0`, in sample, reads
  df 16, its design df, so nothing at all was widened.
- For compositions, a sentence that "claims neither" drops a true, measured shortfall. The
  outputs of `msm-projections.ipynb` and `schedules-and-intensity.ipynb` are this case, and their
  prose explains the note by "few effective rows". The semantic check quotes it
  (`tests/unit/tutorial_semantics/schedules_and_intensity.py:149`).
- Repeated splits are safe: any draw without a count labels the whole report (`with_arm_leverage`),
  and otherwise the record is taken over all the draws. Derived contrasts are safe too: `shared_leverage`
  returns a record when any input has one, and a fit without counts has none. But a derived
  estimate has no other marker, so an explicit flag must be carried through `smooth_contrast`,
  `ratio_contrast` and `transform_estimate`.

**Fix:** choose among three plain sentences: widened (record set and `scales_variance`);
few rows, not widened (a measured count without that); no count. For the last two, `leverage` alone is
not enough: read the presence of `ARM_COUNT_UNAVAILABLE_REASON` in `support.reason`, or
better, carry a small explicit marker. Also change the `shown_reason` for measured compositions: it
says no study measures "the leverage-corrected interval" beside a note that no correction applies.
Test a composition below its floor and a replicate-weight fit; the planned tests hold neither.

### R7 (minor, X215): the declared floor need not be the study's floor

The status compares with `curve.support_floor`, which a user may raise and which keeps the label
(`docs/technical-reference/dose-response.md`, Support label). With `support_floor=200`, a pair at Kish
120 is labelled though the study did cover it, so "the registered study reports coverage below its
floor only descriptively, so no study establishes the interval's coverage there" is false for it.
**Fix:** name the study's floor: "below the declared floor. Below 60, the default, the
registered study reports coverage only for the fits that happened to fall there, which establishes no
coverage." Say "the default floor of 60" in `reason`. Also use "not validated below 60" in
`plain_reason`, or drop the claim there. Test a raised floor.

### R8 (minor, X225): the rowless rule is safe, but its sentence must not deny evidence

I instrumented `combine_support` (recording the calls, not applying the new rule) over the
mediation result, mediation refusal and support-key test modules. Every call with a `kind` and a
rowless supported input came from mediation: the static effects, the incremental effects,
`result.ratio` and `result.contrast`. Explicit effect supports plus `derives` cover all the
measured ones. Assert the label of every fit-reported effect: static difference, static ratio,
continuous, incremental. Other rowless producers, by reading only: continuous-time results replace the support
(`survival/result.py:1454, 1565`), dose response calls without a kind, and exposure ranking and effect
curves do not call these helpers. Adaptive TMLE is always experimental.

The direct helper will however downgrade quantities that a study does measure: `nde` rebuilt from two
blocks, and a continuous-time risk ratio or difference that the functionals or survival study covers.
That is the conservative fallback the row allows, but "its evidence licenses no derived estimate" is
then untrue.
**Fix:** "This estimate's inputs carry no support row, so their record does not show that a study
measured this derived quantity; the result object's own effect or method may." Extend the rule to
a row id that `registered_rows()` does not hold (`combine_support`'s `continue`), which passes unchallenged
in the same way.

### R9 (minor, X225): compare reasons as well as labels

The acceptance criterion says "compare numbers and reasons with result methods". The plan's test compares label
and numbers. Assert that the helper's reason states the missing evidence, and that the result method keeps its
specific reason once ("ratio calibration row", `tests/unit/test_mediation_result.py:147-176`). Say
also which roadmap evidence the helper carries; the methods carry `X5`.

### R10 (minor, X233): the diagnostics field needs two qualifications

- On a repeated fit, `learner_diagnostics` is the first draw's only
  (`longitudinal/structural.py:1095-1113`). Say so, or the user reads one split as the record of all.
- "Empty for a plain learner" is right (`structural.py:970-971`). The redirect's `n_constant_fits` counts
  classification regressions with a one-class fold. Say it is not a check of the outcome fits.

The deferred blip check passes: `nuisance_report()` holds each node's stage-A held-out report
(`longitudinal/blip.py:2612-2682`), so the general sentence can stay. Its stage-B regressions keep only
the Super Learner record, a limit worth one clause in the docs. The plan's change to `_combine` must cover both places that strip the sentence
(`_support.py:387, 390`), with a test on an SNMM point-only and interval pair, which would otherwise
read "two support rows". The LTMLE sentence printed in
`sequential-pricing.ipynb` is unchanged, so that tutorial needs no rerun.

### R11 (major, X302): the note after the reason is also false for direct Riesz

The plan replaces `shown_reason` only. `with_arm_leverage` then appends `UNCORRECTED_ARM_REASON`:
"The arm leverage correction is not derived for this estimand". For a direct Riesz ATE that is
wrong: the correction is derived for the ATE, and what is missing is the count. The sentence goes on
to mention "an inverse-propensity weight that sits on few rows". (The audit's older note, "The arm count
is not available for this estimator", no longer exists.) The result would hold the new and the old
explanation side by side.
**Fix:** for `None` draws use the new reason alone. For a `nan` composition keep the "not derived"
half and "No count of ... can be read". Update `docs/technical-reference/inference.md`, which says a
Riesz representer takes the label "with the reason that the correction is not derived for its
estimand". The pins on `UNCORRECTED_ARM_REASON` in `tests/unit/test_composite_missing_data.py:1394` and
`tests/unit/test_support_label.py:865` are compositions; check which of
them have a count before moving either.

### R12 (minor, X302): `shown=` on `support_for` misses one branch

`_sparse_support` appends `record.shown_reason` itself when another shown status outranks the sparse
one (`_arm_leverage.py`, `if status != SPARSE_ARM_STATUS`). A `shown=` argument alone leaves the
measured-shortfall claim there, and if it is passed unconditionally it would replace the
*other* status's reason. **Fix:** pass it only when the status is the sparse one, use the new
text in the append branch, and test a no-count estimate under an outranking shown status.

### R13 (minor): readers and pinned text the plan does not list

- `plain_reason` of `sparse_arm_plugin` is printed in `msm-projections`, `collaborative-tmle` and
  `schedules-and-intensity`. Name the three. The first two only change if their case's sentence changes.
- Readers of `plain_reason` without the estimate: `plotting/_curves.py`, `plotting/_core.py`,
  `plotting/_diagnostics.py`, `plotting/_sensitivity.py`, `sensitivity/_summaries.py`,
  `_assessment_summary.py`. The plan's "covers both cases" text must be true in all four cases of R6.
- `"no study"` is pinned in `tests/unit/test_estimand_floors.py:186, 456, 462`,
  `test_longitudinal_cluster_status.py:545`, `test_cluster_status.py:793` and the doctest at
  `_inference_status.py:920`. It is also the fallback literal at lines 930 and 942, which the plan omits;
  a missed one gives a reason outside `UNMEASURED_REASONS`.
- "No study measured" is also asserted in `docs/user-guide/inference.md:248`,
  `docs/user-guide/longitudinal.md:417`, `docs/technical-reference/inference.md:707, 1204, 1218`, and in the
  docstrings at `influence.py:1896` and `results.py:344`.
- `tests/unit/test_inference_status_registry.py:168` requires "F44/X54/X95 in docs/roadmap.md" in
  each record's `shown_reason`; the new texts must keep it.
- Committed artifacts that contain "J - 2 degrees" are study manifests and descriptions of the
  studies' own design. None quotes these records, so nothing needs regenerating.
  The golden file `tests/unit/golden/rm42b/origin_main.json`
  holds the old summary's general t-reference note, not these records.

### R14 (minor): planned tests that can pass vacuously

- X215: "no record text says provisional" and "the CSV has below-floor rows" do not test the returned
  sentence. Assert the scope clause in `_pair_support(..., True).reason`, and the old text as a control.
- X284: "`reference_df` is under 23" is a fact about the fit, true before the change. Tie the text to
  the displayed df (R4).
- X302: "variance unchanged" needs a stored or independently computed value, not a second call
  of the same function.
- X214: the page parser must fail when it finds no numbers; assert the number of parsed cells.

### R15 (nit): `_split_sentences` is the wrong function

The tilt-ratio and delta sentences are in `range_reason` (`_support.py:1202-1216`). `_split_sentences`
(1244) holds units, folds and repeats, which are integers. Both tilt sentences print the limit beside the
value, so they need R3's common precision.

## Checked and correct

- X225's diagnosis, and that the mediation builders use the same helpers (`estimators/mediation.py:1331,
  1338, 1382`). `Support.derives` leaves equality within a fit intact, because the difference- and
  ratio-scale supports of an interventional fit both set it.
- X302's three producers of the status, and that only `with_arm_leverage` (`None`) and
  `label_sparse_arms` (`nan`) lack a count.
- X305's `(0.025001, 0.975)` and `(0.025, 0.974999)` read distinctly at five and six digits.
- X227: the float below 60 reads `59.99999999999999` at 16 digits.
- No threshold, estimate or interval is touched by any row, and no study needs a rerun.

## Remediation (plan rev 2)

All findings adopted.

| finding | plan section changed |
| --- | --- |
| R1, R2 | X214: the previous run named by commit; the roadmap paragraph added |
| R3, R15 | Shared: one common precision for every side; X227 and X305: `range_reason`, mediation at n = 800 and 1,000 |
| R4, R5 | X284: `effective_df`; one sentence per record |
| R6, R11, R12 | X302: four cases, three plain sentences, the Riesz note, the outranked branch |
| R7 | X215: the declared floor and the study's floor named apart |
| R8, R9 | X225: reason wording, unknown row ids, reasons compared |
| R10 | X233: first split only, `n_constant_fits`, `_combine` in both places |
| R13 | X284 and X302: readers and pins; tutorials named |
| R14 | the tests of X214, X215, X284 and X302 |
