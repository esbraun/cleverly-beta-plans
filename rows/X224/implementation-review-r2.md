**Verdict: ready.**

# X224 implementation review, round 2

Commit reviewed: cleverly-tmle `9b66fb21`, as the difference from `87803499`. That difference
touches two docs pages and `tests/unit/test_mediation_result.py`, and nothing in `src/`.

## Earlier findings

| finding | state | basis |
| --- | --- | --- |
| 1. Major: the prose gate fails | Resolved | Both paragraphs are split where round 1 asked, and `tests/prose-report.md` is untouched. The author's run of the gate passes; it was not repeated here |
| 2. Minor: no test reads the functional or the outcome in some reasons | Resolved | Each of the three mutations now has an assertion on the phrase it changes, listed below. The author's run shows each one failing; it was not repeated here |

## Edited paragraphs

A word diff of the two pages shows no word added, removed or moved: the edits are the two paragraph
breaks and rewrapped lines. The statements that round 1 checked therefore stand, in the same order.
Each new paragraph opens with its own subject, and no pronoun refers back across a break.

## New assertions

These were read against `_scale_gap`, `mediation_support` and `ratio()`.

| mutation | assertion that fails, and why |
| --- | --- |
| `ratio()` always passes `"binary"` | The continuous fit with $Z$ must read "interventional ... continuous outcome on the ratio scale with a", with evidence `("X5",)` |
| `ratio()` always passes `"interventional"` | The natural block ratio must read "natural ... binary outcome on the ratio scale without a", and the incremental one "incremental ... with a" |
| `_result` inverts `confounder` for the incremental functional | The continuous incremental fit must name its own design, with and without $Z$ |

"with a" is not a substring of "without a", so an inverted design cannot pass. The new
parametrized test was also run as a script: each fit has six estimates, so its loop is not empty,
and all twelve read `experimental` with the right design in the reason.

## New findings

None.
