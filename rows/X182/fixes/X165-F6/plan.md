# X165-F6 fix plan: one id per row family (G66)

Rev 2, 2026-12-09 (review 1 remediated: [review-1.md](review-1.md)). Finding:
[X165-F6](../../../../external-review/library-audit-2026-12-06/findings/X165-F6.md) (owner X182,
the hot file `_support_rows.py`).

## Rule

A row id's first segment names one estimator. Today `G66` is the three-node learned-regimen LTMLE
row (`_support_rows.py:7244`, engine `tmle`, studies `learned-regimen-ltmle-three-node` and
`-adaptive`) and the first segment of the blip projection rows `G66.end_of_study.*`,
`G66.pre_node_censoring.*`, `G66.survival` (`:6754-6776`, engine `blip_tmle`). A reader of "row
G66" cannot tell which.

## Mechanism

- Rename the learned-regimen row to `G47.three_node`. `G47` is its two-node parent (`:7201`,
  engine `tmle`), whose limits say "More than two nodes are keyed apart (G66 at three)"; that
  becomes "(G47.three_node at three)". The blip rows keep `G66`: the blip projection manifest
  (`tests/canonical/blip_projection/manifest.json:258`) embeds "G66.end_of_study", and editing a
  hashed artifact is a re-stamp the project forbids. Review 1 decoded every learned-regimen
  result file: none names a row.
- Every site of the learned row id, found by review 1, changes in the same PR:
  - `src/cleverly/_support_rows.py:7231, 7241, 7244, 7248, 7294, 7301, 8426`;
  - study declarations `tests/studies/learned_regimen_ltmle_three_node.py:115,132` and
    `learned_regimen_ltmle_three_node_adaptive.py:76-86` (a study-module hash change, free under
    CLAUDE.md: recorded in `tests/canonical/provenance-revisions.md` if the provenance test asks);
  - READMEs `tests/canonical/learned_regimen_ltmle_three_node/README.md:30` and
    `learned_regimen_ltmle_three_node_adaptive/README.md:26-27` (not covered by the manifest
    sha256);
  - tests `tests/studies/support_cases.py:2867,2876`,
    `tests/unit/test_longitudinal_learned_regimen.py:734-742`,
    `tests/unit/test_longitudinal_learned_regimen_k.py:32,1035-1039`;
  - docs `roadmap.md:942`, `roadmap-delivered.md` (X11 (b2)(1) line), method-evidence
    `learned-regimen-ltmle-three-node.md:109`, `-three-node-adaptive.md:90`,
    `learned-regimen-ltmle.md:223`, natural-extension-verdicts.md if it names the learned row.
  - `release-notes-0.2.10.md:53` stays as shipped (0.2.10 had row `G66`); the next release's
    notes record the rename.
  Blip citations (blip-projections.md:307, blip-projection-ladder.md:90, `_support.py:4678`,
  evidence.md:599) stay. Finish with `git grep -nw G66` and read each remaining hit.
- Nothing resolves row ids by prefix in code. `row_options()` in `test_support_rows.py:117` reads
  options by first id segment, so a future `G47` entry in `X76_LONGITUDINAL_ROW_OPTIONS` would also
  apply to `G47.three_node`; the PR notes it in that table's comment.
- Assertions on a row in a reason string match the whole id (`"Nearest row: G47.three_node."`,
  or a regex with an end anchor), never a `"row: G47"` substring, which also matches dotted ids
  (as `test_blip_projection_record.py:88`'s `"Nearest row: G66."` does today).

## Tests

- `tests/unit/test_support_rows.py`: every row sharing a first id segment has the same
  `key.engine`, apart from an explicit allowlist pinned to its members (today `T49`, whose
  dotted rows include `drtmle` and `collaborative_tmle`; the test fails if the allowlist names a
  segment that no longer mixes engines). Review 1 checked this holds over all 457 rows once the
  rename lands, and fails today on `G66`. Mutation control: re-add a bare `G66` learned row
  (engine `tmle`) and require the test to fail.
- The three-node learned fit witness reads `supported`, row `G47.three_node`.
- Docs: `docs_impact`; `nox -s docs`.
