merge after fixes

0 blockers, 0 majors, 0 minors, 0 nits. All four previous findings are resolved.

## Verified, no finding

Repeat review of `bf9f8f81ce6..db64d09b1447` against the two remediation tables at plans `d5b877cfa0fa`. Only the fixes and touched paths were reviewed.

- Implementation 1. In `_arm_leverage.py`, arm code 0 still selects the first vector and mask. The shared measured and unavailable prefix now displays the original level, so levels (-1, 0) produce arm -1. The contrast and reconstructed band tests also cover text and both sources. AdaptiveIPTW uses the same lookup in its missing-class refusal while retaining the recorded-row mask and code comparison. The real-data fixture puts the first level only in folds 0 and 1, exercising that refusal for numeric and text levels.
- Implementation 2. The new DR override test isolates calibration by holding the earlier leverage result and final coefficient fixed. With 20 weights of 20 and 400 of 2, the squared-share effective count is 9600² / 3206400, or 28.74. Both strata are locally flat. I ran this deterministic test directly and it passed. An in-memory mutation passing no strata to the calibrator failed the test as required.
- Notes 1. The two passages in `inference.md` agree with `_reduced_ratio` in `influence.py`. Only the univariate branch reads gr2. The bounded bivariate subtraction leaves 1/gr, and the unguarded coefficient stays 1/g. The finite-law ratios are now explicitly univariate.
- Notes 2. The DRTMLE docstring agrees with the eligibility checks in `_leveraged` and the disabled variance calibration. It explains the experimental status, unchanged limits and continued diagnostic under either switch setting. The comment confines possible double correction to replacing the main denominator alone.
- The test stub needs the label lookup and the warning helper needs the new keyword. The real level assertions independently check the mapping. No existing assertion, threshold, shared exemption or allow-list was relaxed. No study or simulation ran.

## Findings

None.
