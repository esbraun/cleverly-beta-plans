Merge after fixes - both pilot findings and the overlapping primary-review2 finding are resolved.

0 blockers, 0 majors, 0 minors, 0 nits.

# X316 fixed-arm pilot repeat review

Static repeat against plan rev 2 and remediation table 4ce1e4dee773. Reviewed
library 9c06254e86d and 9f69648c777 plus the pilot and primary routes in
9556743ea17. No Python, tests, draws, workers, fits or studies ran. This
closes the reviewed implementation findings only. Design review, launch and
the row's merge gates remain separate.

## Verified, no finding

- Pilot 1 and primary-review2 finding 1. A zero SE on draw 1 raises
  InvalidInterval after the structural checks. Only that exception enters
  the extraction loss path. A wrong target raises a fatal ValueError.
  The row check encodes the failed vector under pilot_loss. In a mixed
  batch the decoder verifies class, stage and original key before restoring
  the loss in place. The synthetic round trip checks the original message
  including its newline, clocks, warnings, seed and completed diagnostics.
  Plain worker errors and malformed messages stop with the key and record.
- Pilot 2. For either G17 size, scoring arm1 still requires all nine fitted
  arm and visit pairs. Success and numerical extraction loss share the
  diagnostic check. Only a fitting loss can omit diagnostics. The iteration
  lengths match the hazard record or the sequential steps. Ordered nodes,
  counts and minima match the scored-node representation. Mutations cover
  every omitted G17 pair, a missing interior node, invalid time, counts,
  nonfinite summaries, missing extraction diagnostics and an invalid stage.
  Zero support with an empty node and nonconvergence remain admissible.
- Isolation after early-fit.md passes by static inspection. Pilot fixtures
  inject every callable into collect and construct Outcomes directly.
  Merge reads synthetic parts. No test enters the pilot fit driver. The
  primary autouse fixture disables ambient checkpoints, blocks Parallel,
  maps inline and replaces both real draw and fit with raising guards
  before test-specific mocks. The runner resolves those patched functions
  at call time. No worker or estimator fit is reachable in these tests.
- Shared edits are necessary. The two study test modules belong in ONCE
  under the study-import rule enforced by test_test_tiers.py. The docs
  map adds the pilot, primary helper and all eight runner modules to
  measured longitudinal risk levels, preserving prior routes and guards.
  No threshold, floor, waiver or validation exemption changed. Include both
  shared routing edits in the eventual PR description.

## Findings

None.
