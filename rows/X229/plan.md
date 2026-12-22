# X229 plan: no measured support from the standalone repeated band
Rev 2, 2026-12-22

Code anchors are at cleverly-tmle `4b1b2f40`. Scope and evidence: [scope.md](scope.md), EFA-046.

## 1. Scope

`median_bands` returns `UNCLASSIFIED` support, as `simultaneous_bands` already does. No number
moves: critical values, endpoints, scales, per-draw values and the indexed fits keep their values.
Nothing new is refused. The critical-value line of the same function is X228's, which X151 fixes on
`claude/x151-f18-pr` (its I11); this row does not touch it.

## 2. Reasoning

A supported label needs the row, its band kind and family, the multiplier, scale and reference, the
draw count and, for a t band, the fit's shape. `band_support` (`_support.py:4915-5019`) reads all
of these, and `CausalStudy._narrow_bands` labels a narrowed family.
`median_bands` receives estimates only: it has no `Classification`, and an estimate's `Support`
speaks for its pointwise interval. `combine_support` over those (`multiplier.py:1715, 1725`)
therefore turns pointwise evidence into a joint claim. The t reference is one instance. The same
code also reads `supported` with the Rademacher or normal multiplier, the identity scale, too few
draws, or a subset of the measured family, so a check of the reference alone would
leave the defect. Even the default options do not suffice, because the helper cannot tell whether
the family it got is the one the row measured. So the helper states no joint evidence at all, and
the fit, which holds the classification, sets the label.

Rejected: passing a `Classification` into the helper (a second copy of the engines' own call), and
combining pointwise support with a t-only exclusion (leaves the other cases above).

One output is lost: `combine_support` also carried the estimates' outcome conditions, so
`summary()` of a direct band on a repeated point fit printed the outcome-assumption note. A direct
band now prints none, as from `simultaneous_bands`. Each estimate keeps the note.

There is no influence curve, remainder or interval change, so the linear-remainder check does not
apply.

## 3. Code

- `src/cleverly/inference/multiplier.py`: drop `support=combine_support(...)` from both returns of
  `median_bands` (`:1715`, `:1725`); drop the `support` parameter of `_t_bands` (:1208, :1220), which
  then has no caller. The third return, for replicate weights, is already unclassified; drop the unused `combine_support` import (:206).
- The `support` field text of `SimultaneousBands` (:451-453) says it combines the estimates'
  support. Correct it: `UNCLASSIFIED` from a direct call; a fit sets it from its row, the band
  options, the draws and its shape. State the same in the `Returns` section of `median_bands`.
- Unchanged, because each overwrites the helper's label: `LTMLE._bands`
  (`longitudinal/estimator.py:10986-11021`), the structural engine
  (`longitudinal/structural.py:2708-2749`), a repeated projection
  (`estimators/tmle.py:5198-5225`), and `CausalStudy._narrow_bands` (`study.py:4408-4432`), which
  combines the fit's own band label with the narrowed-family label.

## 4. Tests

In `tests/unit/test_longitudinal_repeats.py`, on the G44 law D fixture, whose five estimates are all
`supported` (asserted first, so the check cannot pass on an experimental family):

1. For `band_reference` `"t"` and `"normal"`, rebuild the fit's band with `median_bands` from its
   splits. Bands, per-draw critical values, critical value and t degrees of freedom equal the fit's
   exactly. The helper's support is `UNCLASSIFIED`.
2. The fit's own t band reads `experimental` and names the repeated t band.
3. Control: the fit's own band still reads `supported` on `G44.law_d.tmle` with Mammen multipliers,
   the logit scale, the normal reference and 10,000 draws, all passed explicitly because the
   fixture has other defaults. This fails if the fix strips the engine's label.
4. In `tests/unit/test_replicate_weights.py`, the replicate-weight return is `UNCLASSIFIED`.

On the base code test 1 fails for both references; record that run.

## 5. Studies and rerun classification

No run. No number on any path changes, and no study reads the label of a direct `median_bands`
call: `grep -rln median_bands tests/studies tests/canonical` finds only the frame list of
`tests/studies/evidence/band_rerun.py:381`. Every registered repeated-band study
(`longitudinal_repeated_crossfit`, `structural_nested_mean_repeated`, `projection_evidence`,
`projection_compositions`) is *unaffected*: its numbers and its fit's label do not change. So are
`band_t_reference`, `band_t_reference_held_out` and `default_simultaneous_bands`. No row goes in
`recorded-before.md`.

## 6. Plots and assessment

No estimator, engine, target or option is added. A plot or table of a fit reads the fit's own label,
which does not change.

## 7. Docs

`docs/technical-reference/inference.md`, "The t reference" (about :1526): the sentence naming
`median_bands` says a repeated t band reads `experimental` on every row, which becomes true. Add to
the paragraph on `median_bands` (about :1468) that a direct call to either function carries no
measured support, because the function sees neither the fit's row nor its shape. In the section on inference
statuses (:666-668), limit "the band carries `support`" to the band of a fit. The object index does
not change.

## 8. Order

One cleverly-tmle PR for X229. It touches different lines from X151's PR, so either can merge first.
X228 closes with X151's merge.

## 9. Open questions

None.
