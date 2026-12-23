Merge after fixes

0 blockers, 0 majors, 1 minor, 0 nits. X202 repeat limited to implementation-review2.md and the mypy correction in `5e81771c724..5028346c5fa`.

## Verified, no finding

- I ran the two versions of `_names_keyword` in isolation with terminal resolution held constant. Both recognized a keyword-only sample_weight, accepted **kwargs only in variadic mode and returned False for absent or integer fit attributes.
- The diff leaves the router and the previous review's scoring and dropout controls unchanged. No test changed. I used focused probes only.

## Finding 1 (minor)

`src/cleverly/learners/_fitting.py:333` moves the fit lookup outside the exception handler. For an invalid learner whose fit property raises ValueError("unconfigured"), the old probe returned False in both modes and the new probe raised ValueError. TypeError also escapes. Move the lookup and callable guard inside the existing try block and check the raising property alongside missing and noncallable fit.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| 1 | Adopted | Library fa4324426d4 puts attribute lookup and the callable check inside the original exception boundary. Both new descriptor cases failed before the correction and passed afterward with all 19 fit-routing tests. |
