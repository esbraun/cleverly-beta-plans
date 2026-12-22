# Audit batch A: dose and simultaneous bands (X204, X205, X206, X270, X272)

Rev 2, 2026-12-22

One plan for the batch, a section per row. Scopes: `rows/<ID>/scope.md`. Code cited at
cleverly-tmle main 4b1b2f40b; branch `claude/project-thread-3cds16`, one commit per row. Nothing
here changes an estimate, an interval, a band limit, a label rule or a study artifact. Every
finding is confirmed on that main by reading the cited code.

## Shared contract: how a table states a band (X205, X270, X272)

A band's label is a property of the band, not of a row, and differs from the row's `support`
(`_support.py:4915`, `band_support`: an unlisted multiplier triple or too few draws makes only the
band experimental). Each table that prints joint limits therefore prints the band's own record,
under one naming scheme, from one helper `band_columns(band, names, prefix)` in
`inference/multiplier.py`:

| column | value on a row the band covers | on a row the band leaves out |
| --- | --- | --- |
| `<prefix>_lower`, `<prefix>_upper` | the limits, matched by estimand name | null |
| `<prefix>_support` | `band.support.label` | null |
| `<prefix>_support_reason` | the full reason, also when supported, so a detached table says what was measured | null |
| `<prefix>_support_evidence`, `<prefix>_support_limits` | joined by `;`, as `to_dict` joins the row's | null |

With no band, none of the columns exists. So a null
`<prefix>_support` marks an excluded row (an empty evidence cell reads back from CSV as null, so
evidence does not), and an absent column an absent band. The existing prefixes stay: `simultaneous` on result frames, `band` on the dose frame
and the continuous-time curves. The row's own `support*` columns are untouched.

## X272: point-treatment frame

`estimators/base.py:1525-1532` writes the two limits only. Use the helper. `RieszResult` and the
stacked intermediate-level frame (`base.py:2147`) inherit it. `SimultaneousBands.to_frame()`
(`multiplier.py:492`) is itself a standalone table of limits with no label: add `support`,
`support_reason`, `support_evidence` and `support_limits`.

Tests: default logit Mammen band; identity scale; Rademacher; a truncated fit; a family with a row
outside the band; `simultaneous=False`. Each on the fit, after save and load, and after a CSV round
trip without the fit. Limits equal the band's by name with rows in reversed order.

## X270: longitudinal frame

`longitudinal/estimator.py:4041` never reads `self.simultaneous`. Use the helper with the prefix
`simultaneous`, so a point and a longitudinal frame share the names. Same omission, fixed in the
same commit under "Defects found along the way": `BlipProjectionResult.to_frame` (`blip.py:2852`),
`StructuralNestedMeanResult.to_frame` (`structural.py:4355`) and the continuous-time `_frame`
(`survival/result.py:1574`). The continuous-time `curve()` (`survival/result.py:1340`) prints
`band_lower` and `band_upper` beside the row label only: add the four support columns there, and
keep its survival-view mirroring of the limits. The discrete `LongitudinalResult.curve()`
(`estimator.py:3654`) drops the band altogether: add the limits, mapped to the view as the interval
is and matched by `parameter`, and the label, prefix `band`. The continuous-time `to_dict()`
records gain the multiplier band, and their bootstrap band gains its evidence and limits. The
frame's columns are the multiplier band. The
bootstrap band keeps its own object, and the docstring says so.

Tests: ordered and reordered estimates, no band, a member the band leaves out (the constant-node
fit of `test_event_free_node.py`), the restored result, pointwise columns unchanged, the risk,
survival and repeated-mean views, and one sweep whose list of result classes is derived from the
package. `tests/e2e/test_ltmle.py:547` pins the exact columns and gains the band's.

`targeting_curves.py` is out: its `status` is per row and says nothing of the band, and the curve
stores no band support, so a label there is a new label rule, which a batch cannot make. X311
holds it.

## X205: dose frame

`estimators/dose_response.py:701`: use the helper with the prefix `band`. Tests: a mixed fit
(supported pairs, experimental band through fewer draws, so the reason carries the draw-count
caveat), a concordant supported fit, a concordant experimental fit; each compared with
`result.band.support`, `summary()` and a CSV round trip. The limit text holds no `;`, so a reader can split the cell. The dose result always holds a band
(`simultaneous=False` is refused), so the absent-band case is tested on the point and
longitudinal frames.

## X204: dose plot notes

`plotting/_curves.py:2038` (`_dose_response`) never calls `_band_note`, and always closes with
"The band holds for every drawn point at once", also under `band="none"`. Split the closing note:
the kernel-window sentence always; with the band drawn, a sentence that the band is built to cover every declared pair (not that it holds) and
`_band_note(result.band.support, "simultaneous band")`; with it hidden, that no band is drawn,
that the fit holds one over every declared pair, which is experimental when it is, and that pointwise intervals do not adjust for a
bandwidth chosen after seeing the figure. The points' own support notes (`_points_at`) stay.

Tests: the four label combinations of points and band that can occur (an experimental pair always
makes the band experimental, so three), each with the band drawn and hidden, on the fit and after
save and load, read with `cleverly.plotting.notes` after a render.

## X206: what measured the dose band

`dose_response.py:1302` and `:1277` credit `scenario binary, tail` and state "Sample sizes 1,000 to 8,000".
The joint property is `binary_curve__simultaneous_band` alone
(`tests/studies/dose_response_properties.py`, `band_fit`: the `binary` scenario, 15 pairs,
n = 4,000). `tail` has one pair and measures a pointwise interval.

- Three constants beside `DOSE_RESPONSE_BAND_MEASURED`: the cell's scenario (`binary`), its rows
  (4,000) and its pairs (15). The supported reason names them. The band gets its own limits: the
  law and learner limit, one size and one family of pairs, other sizes and families extrapolated,
  and the identity scale. Every band support uses the band's limits, also when experimental. At fit time (`:1767`) a band that joins its pairs' reasons keeps its own
  limits, because `combine_support` would merge the pairs' size range back in.
- The pointwise reason, its `binary, tail` citation and its size range stay.
- The label rule stays: a band at another n reads `supported` with the extrapolation disclosed.
  Changing that would be a rule change, which leaves a batch.
- Docs: `technical-reference/dose-response.md` "Support label" separates the joint cell from the
  pointwise scenarios in its table and prose, and `examples/dose-response.ipynb` states the band's
  one setting. No artifact changes.

Tests: the constants equal the study's own declaration (scenario, `PROPERTY_N`, the count of
pairs) and the committed cell's `n`; `tail` declares one pair and has no joint row in the
committed properties; the reason does not name `tail`; fits at the study size and at a smaller
size carry the same disclosed limit; pointwise text unchanged.

## Plots and assessment

No new estimator, engine, target or option, so the sweep kinds and the plot matrix do not change.
Every plot and assessment operation is unchanged except the dose curve's notes (X204).

## Docs

`user-guide/reading-output.md` (the table of where a label shows), `user-guide/policies.md` (dose
table), `user-guide/inference.md` (band section), `technical-reference/dose-response.md`,
`technical-reference/inference.md` (band columns), the docstrings, and what
`python -m tests.docs_impact` lists. No roadmap item covers these rows.

## Order

X206, X272 (adds the helper), X205, X270, X204, then docs in each row's commit. No open questions.
