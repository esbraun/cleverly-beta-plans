Merge after fixes. 0 blockers, 0 majors, 0 minors, 0 nits. No further fix in this scope.

# X316 replay implementation repeat and shared routing review

2026-12-24. Plans `f6d878776b62`, [prior review and remediation](replay-review.md).
Library `codex/x316-risks`, replay diff `90b8de50d69..4332c5dfc772` and first
review of the two shared routing edits in `90b8de50d69`. Static only under
guide/process and guide/step-prompts §5. No Python, tests, fits, probes,
docs-impact run or study. This does not clear the separate design review,
runner launch, evidence registration or any change of support.

## Verified, no finding

- Prior minor 1 resolved. tests/studies/curve_levels_replay.py:408–470,
  510–531,816–822. A fit warning followed by an exception reaches the
  stage's finally block before the checkpoint records the loss and re-raises.
  A later capture failure also keeps the returned fit's aggregated records.
  Emitted records have count one each. Both lists retain stage, category,
  count and the message digest. Neither message nor exception text enters
  the checkpoint. The successful trace adds its fields without overwriting
  the lists. tests/unit/test_curve_levels_replay.py:225–266 independently
  checks the digest, raw-text absence, counts, stage and exception propagation
  on the success, fit failure and capture failure paths.
- Runner and reducer compatibility. Replay lines 534–560,601–639,690–723,
  795–823 bind the driver bytes in the declaration, reject a recorded loss
  before reading its row on resume or merge, compare both warning lists
  across sides and the full capture against smoke. Use the same reviewed
  head script on both sides and fresh parts for its new digest. The projection
  still supplies loss, ratios and constants. tests/studies/curve_levels_recount.py:
  349–393,401–404,533–563 reads the verified projections and views without
  unpacking any warning tuples. No change to seeds, fit arguments or decisions.
- tests/tiers.py:103–110,473. All four modules import studies, so the
  explicit assignments are required by tests/unit/test_test_tiers.py.
  The learner declarations and historical inventory, synthetic recount and
  replay controls belong with the once-only study checks. Direct estimator
  fits checking masks run on every interpreter. The disjointness, presence
  and import checks still apply. No existing module moved to a cheaper tier.
- tests/docs_map.py:844–866 adds an inference review for the survival
  width declarations and audit paths. The longitudinal column and unit
  rules in docs/technical-reference/inference.md:726–774 depend on those
  designs. The two related pages remain advisory and the five guard paths
  name existing tests. No route narrowed, waiver, new exemption, floor or
  threshold change, red-cell acceptance or test gaming. List both shared
  edits in the eventual PR body.
