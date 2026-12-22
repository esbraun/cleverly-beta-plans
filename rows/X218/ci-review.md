Merge after fixes. Both CI remedies and the diagnostic claim pass review.

0 blockers, 0 majors, 0 minors, 0 nits.

Fresh repeat on audit/x218 from 1ad20d9507b to 90669682cfb following ci-remediation.md, implementation-review-2.md and sync-review.md. Scope is the four changed files and the effects of the fixes.

## Verified, no finding

- The standard builder still evaluates quantiles once and records the surviving count before refinement. A replacement receives the masked doses, request and name. Its edges determine assignment and occupancy. Explicit edges bypass it. The new test uses 20 requested and 20 final bins, so inferring survival from agreement would be observable. DensityDiagnostics carries the unknown count through to _t21_grid, which requires all three counts on each draw. The new docstring and nuisance-learners wording agree with the unknown-grid exclusion in point-treatment-tmle.
- Traced both replacement sites. tests/longitudinal_mtp.py replaces the shared builder and both imported references. The pre_fix context in mtp_density_tails_fits.py replaces the builder for the oracle and fit together and retains the histogram read. No additional fit bypass found. The W1 mutation again exercises the shared builder with the same law, seeds, sample size and 0.05 bound. The added G witness requires actual refinement, verifies the unrefined fitted edges inside the control and checks restoration.
- Ran both new W4d tests directly with the branch interpreter. Both passed. In separate in-memory mutations the masked test failed when forced through the standard builder and when a replacement falsely reported the requested count as realized. Checked the supplied local logs for nine failures before and 84 passes after on the expanded selection.
- The thread spy waits only for jobs greater than one in the explicit count test. Each fit logs before waiting. A fresh directory counts distinct process and thread pairs, so a serialized run cannot satisfy the barrier and times out after 30 seconds. The exact count and distinct worker assertions remain. Serial, loky and threading parameters, inheritance, refit and bit equality checks remain intact. No sibling use of that concurrency assertion found. The parent owns the skew and serialized probes.
- Both shared test edits exercise the original requirements. No relaxed check, learner tracking, threshold, exemption, tier, dependency, study or evidence change. The identity check concerns the grid function alone. No new interval or learner claim. No version-specific interface introduced.
- git diff --check passed. The PR-wide python -m tests.docs_impact --worktree with the X218 body passed. Applying that whole body to the four-file slice alone omits earlier page edits and leaves unrelated waivers stale. No new waiver needed. No study or full suite run in this review.

## Findings

None.
