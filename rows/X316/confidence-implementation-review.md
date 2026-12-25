Merge after fixes for this slice. 0 blockers, 0 majors, 1 minor, 0 nits.

# X316 confidence implementation review

Static review of cleverly-tmle codex/x316-risks at `8fc3258e1c8`,
including `06189f2939b`, routing `b3760b896c9` and sync `09d2ec7cbaa`.
Applied [width design](width-design.md) rev 2, [response](rejection-response.md)
and [diagnosis](rejection-diagnosis.md) at plans `d9d4c22ca3e3`.
No execution, data probes or docs-impact run. The census remains stopped.
The recovery CLI, its integration tests and deployment checks have a separate review.

## Verified, no finding

* Compared tests/studies/curve_levels_confidence.py to the original
  `35c27d86c80` inference/delta.py and evidence/properties.py and to
  `4332c5dfc772` curve_levels_replay.py (P). The row schema, ID, finite
  inputs, positive SE, binary flags and numeric tolerance preserve P's
  comparison except for the explicitly split confidence checks. Both
  publication calculations use the original normal quantile, inclusive
  truth coverage and strict two-sided zero test. A sub-tolerance shift
  across either publication boundary fails.
* Both saved views must identify the ordered difference and match psi,
  SE, alpha and limits. ID 44's negative Wald upper end crosses zero
  upwards while both intervals contain truth. The result is 11 to 10.
  Mirrored fixtures exercise each endpoint, both signs of change, ties,
  one-bit errors and an unexplained rejection change. No ID exception.
  The ledger leaves actual current scale and p unavailable.
* The ledger checks paired witnesses, ID order and digest format, retains
  smoke separately and counts each shard ID once. The caller still owes
  P._pair, fresh block hashes, smoke equality and regeneration on verification.
  Review of transitions remains required. No new calibration claim.
* The sync retains the upstream X326 tier and hold changes and leaves P,
  recount, width counts and point-survival evidence unchanged. The two
  tests/tiers.py ONCE additions classify study verification alongside
  replay and recount. tests/docs_map.py adds both sources and guards to
  the existing width area. No area narrowed, exemption, weakened gate,
  accepted red cell or moved library test. List both edits in the PR.
  The concurrent resume test must land before integration checks because
  test_test_tiers.py and test_docs_map.py reject missing modules and guards.

## Finding

**Minor** at tests/unit/test_curve_levels_confidence.py:159.
Both census entries exercise the same 11 to 10 transition. An aggregator
that always appends every census ID for review or skips coverage counts
would pass this test. Keep ID 44's pattern, add an unchanged ID and a
coverage change, and assert both marginal tables, joint counts and the
exact changed subset. The per-record tests already exercise those decisions.

## Remediation

| Finding | Decision | Library pin | Change |
| --- | --- | --- | --- |
| Minor, ledger aggregation | Adopt | `adf181170553d5495b969b074b8fc9849185ec55` | Retain 11 to 10, add unchanged 00 and coverage gain 01 to 11. Assert both marginal tables, every joint cell and review IDs 0 and 2 only. |

Ruff lint and format checks passed on the fixture file. No tests or studies ran.
