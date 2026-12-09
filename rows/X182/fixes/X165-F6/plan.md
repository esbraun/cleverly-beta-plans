# X165-F6 fix plan: one id per row family (G66)

Rev 1, 2026-12-09. Finding: [X165-F6](../../../../external-review/library-audit-2026-12-06/findings/X165-F6.md)
(owner X182, the hot file `_support_rows.py`).

## Rule

A row id names one family. Today `G66` is the three-node learned-regimen LTMLE row
(`_support_rows.py:7244`, studies `learned-regimen-ltmle-three-node` and `-adaptive`) and the
prefix of the blip projection rows `G66.end_of_study.*`, `G66.pre_node_censoring.*`,
`G66.survival` (`:6754-6776`). A reader of "row G66" cannot tell which.

## Mechanism

- Rename the learned-regimen row to `G47.three_node`: `G47` is its two-node parent
  (`:7201`), whose limits already say "More than two nodes are keyed apart (G66 at three)";
  that text becomes "(G47.three_node at three)". The blip rows keep `G66`, because the blip
  projection artifact (`tests/canonical/blip_projection/manifest.json`) records it and an
  artifact edit is a re-stamp the project forbids; the learned-regimen artifacts name no row
  (to confirm with `git grep -w G66 tests/canonical` before the edit: binary hits in parquet
  and gz files are byte noise and are checked by decoding, not grep).
- Update every citation of the learned row: release-notes-0.2.10.md:53 (a shipped note:
  correct the id, the note describes the current library), roadmap.md:942,
  roadmap-delivered.md (X11 (b2)(1) line), method-evidence `learned-regimen-ltmle-three-node.md`,
  `-three-node-adaptive.md`, `learned-regimen-ltmle.md:223`, natural-extension-verdicts.md if it
  names the learned row, and any test pinning `"G66"` for a learned fit. Blip citations
  (blip-projections.md:307, blip-projection-ladder.md:90, `_support.py:4678`, evidence.md:599)
  stay.
- Confirm nothing resolves a bare id as a family prefix in a way the new `G47.three_node`
  changes (row lookups by `startswith("G47")`, evidence page grouping, `support_dispositions`).

## Tests

- `tests/unit/test_support_rows.py`: no bare row id is the dotted prefix of a row of another
  family, where family = the set of study slugs a row cites; the mutation control re-adds a bare
  `G66` learned row and requires the test to fail.
- The three-node learned fit witness reads `supported`, row `G47.three_node`.
- Docs: `docs_impact`; `nox -s docs`.
