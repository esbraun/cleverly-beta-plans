Verdict: fix then merge

Read: cleverly-tmle 5b9c12e28f against base 4b1b2f40b, five commits, 25 files. Plan rev 2.
Counts: blocker 0, major 1, minor 6, nit 2.

The code is correct in every path checked. The one major is a false statement in a reference page.

## Acceptance

| row | criterion | result | shown by |
| --- | --- | --- | --- |
| X206 | names the law, size and pairs of the joint cell | met | `test_the_band_evidence_is_the_joint_cell_alone` |
| X206 | in-study and smaller-sample witnesses; extrapolation disclosed; pointwise citation kept | met in part: fits at n = 600 are checked, the study size only through the support function and the declaration, not a fit. The record does not read n, so no finding | same test |
| X206 | attribution pinned to the joint property; `tail` cannot supply it | met | same test: reads `properties.csv`, captures the scenario `band_fit` fits |
| X206 | technical and user guidance reconciled, artifacts unchanged | met, except finding 4 | read by hand; the diff touches nothing under `tests/canonical` |
| X204 | supported and experimental points and bands apart | met | `test_the_curve_notes_state_the_band_and_the_points_apart`, three combinations |
| X204 | hidden band, render, persistence | met | same test, after `canvas.draw()` and after load |
| X272 | row label kept, band label exported, matched by name, absent band | met | `test_the_point_frame_...`, `test_the_band_columns_follow_the_name_...`, `test_no_band_gives_no_band_column` |
| X272 | excluded rows distinguished | met by the shared helper; **no test on a point frame** (finding 5) | longitudinal test only |
| X272 | default, identity, Rademacher, truncated; restored and standalone; endpoints | met | `test_the_point_frame_...`; see nit 9 on "truncated" |
| X205 | mixed and concordant labels, summary, CSV, draw-count caveat, limits, schema docs | met | `test_the_dose_frame_carries_the_label_of_its_band` |
| X205 | absent band | not reachable: the dose result always holds one. Tested on the point and longitudinal frames | as the plan says |
| X270 | ordered, reordered, absent, partly eligible, restored; pointwise values unchanged | met | `test_the_longitudinal_frames_leave_out_what_the_band_leaves_out` |
| X270 | band label apart from the row's; export contract documented | met, except finding 1 | `inference.md`, docstrings |

## Mutations

Each ran against `test_band_exports.py`, with `test_dose_response.py` or
`test_continuous_survival_functionals.py` where relevant. 15 of 19 are caught.

| # | mutation | caught by |
| --- | --- | --- |
| 1 | discrete `curve("survival")`: level limits unswapped | `test_the_survival_view_mirrors_...` |
| 2 | same: contrast not negated | same |
| 3 | `band_columns` matches by position | order test, left-out test, survival view, sweep (2) |
| 4 | the band's label replaced by `supported` | 19 tests |
| 5 | merged limits restored after `combine_support` | `test_the_band_evidence_...` |
| 6 | hidden-band branch dropped | curve-notes test (3) |
| 7 | band reason credits `binary, tail` | `test_the_band_evidence_...` |
| 8 | label printed on left-out rows | left-out test, sweep (2) |
| 9 | hidden-band note drops "experimental" | curve-notes test (2) |
| 10 | too-few-draws dose band takes the pairs' limits | **survives** |
| 11 | in-sample dose band takes the pairs' limits | `test_the_band_evidence_...` |
| 12 | continuous-time frame drops the band | sweep (2) |
| 13 | JSON band record swaps lower and upper | **survives** |
| 14 | continuous-time survival view: level limits unswapped | `test_single_event_adjacent_times_keep_survival_limits` (existing) |
| 15 | shown experimental dose band loses its note | curve-notes test (2) |
| 16 | unmeasured-configuration dose band takes the pairs' limits | **survives** |
| 17 | other-multiplier dose band takes the pairs' limits | **survives** |
| 18 | blip frame drops the band | sweep |
| 19 | repeated-mean view mirrored | `test_the_repeated_outcome_curve_...` |

## Major

1. **`technical-reference/inference.md` states a rule the package does not keep.** The new text says
   "Every table that prints a band's limits prints the band's own label beside them".
   `TargetingCurve.to_frame()` prints `band_lower` and `band_upper` (`targeting_curves.py:946-947`,
   `:1645`) with a per-row `status` and no band label. X311 exists because of that. A reader who
   trusts the sentence reads a `supported` row as a supported band, which is the defect of X272.
   Fix: "The estimate tables of these results print the band's own label beside its limits", then
   the list, then one sentence: "The targeting-curve table prints band limits without a band label;
   its `status` describes the row only." Change the first line of the docstring of
   `tests/unit/test_band_exports.py` to match.

## Minor

2. **The same section overstates its test.** It says `test_band_exports.py` checks "each table ... on
   the fit, after a save and load, and after a round trip through CSV". Only the point, longitudinal
   and dose frames get all three. The Riesz, blip, structural and both continuous-time frames are
   checked on the fit alone, no `curve()` table goes through CSV, and `SimultaneousBands.to_frame()`
   goes through CSV but not a load.
   Fix: add the save, load and CSV steps to `test_every_result_frame_carries_its_band`, or say which
   tables get them.
3. **Three branches of `dose_response_support` can regain the 1,000 to 8,000 range unseen**
   (mutations 10, 16, 17: too few draws, unmeasured configuration, other multiplier or reference).
   The code is right today. The frame test compares with `result.band.support`, so it cannot see it.
   Fix: in the X206 test, call the function for `n_replicates=1_000`, `outcome="continuous"` with
   the linear fluctuation, `strata=True` and `multiplier_kind="rademacher"`, and require
   `band.limits` to equal the measured cell's.
4. **`user-guide/policies.md`: "`band_support` says whether a simulation study measured a band like
   this one".** The label reads `supported` at any sample size and any pairs, while the study
   measured 15 pairs at 4,000 rows. A fit of 600 rows with other pairs reads `supported`.
   Fix: say the label covers the kind of fit and the band's settings, and that the study checked one
   sample size and one set of doses, which `band_support_limits` states.
5. **No test of an excluded row on a point frame, or of the stacked intermediate-level frame.** The
   plan lists the first, and says the stacked frame inherits the helper. I checked the stacked frame
   by hand in pandas and polars: 14 rows, each level's limits equal to its own band. The class is
   outside the sweep, which looks for an `estimates` field.
   Fix: drop one member from the band with `dataclasses.replace` and run `_check` on the point
   frame; add one `intermediate=` fit, compared level by level.
6. **The JSON records' limits are never compared** (mutation 13). The test compares only the keys of
   `bands`, and `simultaneous` is a new record.
   Fix: `assert {k: tuple(v) for k, v in shown["bands"].items()} == held.bands`, with floats cast.
7. **`tests.docs_impact` fails on five routed pages** without waivers: `docs/api/plotting.md`,
   `docs/user-guide/plots.md`, `longitudinal.md`, `longitudinal-estimators.md` and
   `longitudinal-plans.md`. I searched them for band, `curve()` and frame statements and found
   nothing stale.
   Fix: put a `Docs-waiver` line for each in the pull request body.

## Nit

8. Every dose band now carries "its limits can leave [0, 1]", also with a continuous outcome, where
   [0, 1] means nothing. Limit the sentence to a binary outcome, or write "can leave the outcome's
   range".
9. The "truncated" point case is in-sample, so its band is experimental with or without `g_bounds`,
   and its expected label is `None`. Assert the label, on a cross-fitted fit.

## Checks that pass

- Match by name, left-out rows, no band: no finding. A polars survival fit gives nulls, not NaN.
- Discrete survival view: no finding. Restricted means in the band do not reach the curve.
- Consumers: no finding. The notebooks that call `to_frame()` or `curve()` select their columns, and
  plot notes are not drawn into stored figures.
- The dose notebook's text cell: no finding. `properties.csv` has one joint row, n = 4,000, 8,000
  replicates, passed; the declaration has 15 pairs.
- `tests/e2e/test_ltmle.py`: the edit is needed, and the assertion is still an exact set. No finding.
- Tiers: `test_dose_response.py` already imported study code and stays listed. No finding.
- Ruff check and format pass on the changed files. Targeted tests pass: 137 (bands, dose), 247
  (continuous-time functionals, cluster status, curve plots), 9 (LTMLE frame and curve), 231 (study
  provenance), and the band defaults, event-free nodes, prose, links, docs map and tiers modules.
- Not run: the whole suite, mypy, `nox -s docs`, the slow notebook tests.

## Remediation, at cleverly-tmle c20466779d

Findings 1 to 9 adopted. 1, 2 and 4 reword the claims. 3, 5, 6 and 9 add the missing assertions
(`test_the_band_evidence_is_the_joint_cell_alone`,
`test_the_point_frame_leaves_out_what_the_band_leaves_out`,
`test_the_stacked_frame_keeps_each_level_with_its_own_band`,
`test_the_continuous_time_records_carry_the_band`). 7 goes in the PR body. 8 says "the outcome's
range" in place of [0, 1].

## Repeat review, at cleverly-tmle c20466779d

Verdict: fix then merge (one sentence). Counts: blocker 0, major 0, minor 1, nit 1.

**Minor 1. `user-guide/policies.md:346` is still not true (old finding 4).** "`band_support` says
whether a simulation study measured a band for this kind of fit". With `n_replicates=1_000`, or
another multiplier or reference, the study did measure a band for that kind of fit, and
`dose_response_support` still returns `experimental`. The second half of the old fix is also absent:
the page does not say that the study checked one sample size and one set of doses.
Fix: "`band_support` says whether a simulation study measured a band for this kind of fit with these
band settings. The study checked one sample size and one set of doses, which
`band_support_limits` states. The label can read `experimental` where ..."

**Nit 2. `inference.md:1356`: "`test_band_exports.py` checks each table against its band".** For the
two continuous-time `curve()` tables it checks the label columns and not the limits: printing the
upper limit as `band_lower` in `survival/result.py` passes the file's record, sweep and left-out
tests. `test_continuous_survival_functionals.py` catches it, so coverage is not missing.
Fix: name that module for the limits of the continuous-time curves.

Old findings: 1, 2, 3, 5, 6, 8 and 9 fixed; 4 in part; 7 is a pull request body item, not checked.

Mutations, each alone: the pairs' limits in each experimental branch of `dose_response_support` that
follows the fit-level reasons (other multiplier or reference, too few draws, unmeasured
configuration) fail `test_the_band_evidence_is_the_joint_cell_alone`; the same change in the
supported branch fails it too. Swapped limits in `_band_dict` fail
`test_the_continuous_time_records_carry_the_band` on both result classes. Matching by position fails
the new point left-out test. Dropping the structural band columns fails the sweep.

Merge: against main, `structural.py` differs only by the `band_columns` import, the docstring and
the `payload.update` line. Main's changes there do not touch `to_frame`. The structural frame test
passes. Tests: 140 passed (`test_band_exports.py`, `test_dose_response.py`). Ruff passes on the
changed files. Not run: the whole suite, mypy, `nox -s docs`.
