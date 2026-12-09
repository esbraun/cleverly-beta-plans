# X165-F6 fix plan: one id per row family (G66)

Rev 3, 2026-12-09 (reviews 1 and 2 remediated: [review-1.md](review-1.md)). Finding:
[X165-F6](../../../../external-review/library-audit-2026-12-06/findings/X165-F6.md) (owner X182,
the hot file `_support_rows.py`).

## Rule

A bare row id must not also be the family prefix of rows of a different engine. (A first
segment does not name one estimator in general: G39, G46 and G56 put the engine in the second
segment by design.) Today `G66` is the three-node learned-regimen LTMLE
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
  - `src/cleverly/_support_rows.py`: the learned-row hits (on main 6547af18 near lines 7174,
    7184, 7191, 7237, 7244, 8369; locate them by `git grep -nw G66` content, not line number);
    the hit near 8409 ("G66 rests on blip-projection", `EXEMPT_STUDIES`) is a blip citation
    and stays;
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
  evidence.md:599) stay. Finish with `git grep -nw G66` and read each remaining text hit; the
  ~40 binary parquet and csv.gz hits outside the learned-regimen studies are byte coincidences
  (review 2 decoded p0b-records.parquet: no column names G66) and are out of scope.
- Nothing resolves row ids by prefix in code. `row_options()` in `test_support_rows.py:117` reads
  options by first id segment, so a future `G47` entry in `X76_LONGITUDINAL_ROW_OPTIONS` would also
  apply to `G47.three_node`; the PR notes it in that table's comment.
- Assertions on a row in a reason string match the whole id (`"Nearest row: G47.three_node."`,
  or a regex with an end anchor), never a `"row: G47"` substring, which also matches dotted ids
  (as `test_blip_projection_record.py:88`'s `"Nearest row: G66."` does today).

## Tests

- `tests/unit/test_support_rows.py`: wherever a dotless id X is a registered row, every `X.*`
  row shares X's full `key.engine`, apart from an allowlist pinned to its members (`T49.drtmle`,
  `T49.drtmle.known`, `T49.ctmle_oat`; the test fails if an allowlisted row is gone or no longer
  differs). Review 2 ran this on main: it fails today only on G66 (bare `tmle` against six
  `blip_tmle` dotted rows) and the allowlisted T49 rows, and passes once the learned row is
  `G47.three_node` (G47 and it are both `('tmle',)`). Mutation control: re-add a bare `G66` learned
  row (engine `tmle`) and require the test to fail.
- The three-node learned fit witness reads `supported`, row `G47.three_node`.
- Docs: `docs_impact`; `nox -s docs`.
