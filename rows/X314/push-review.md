Merge after fixes. 0 blockers, 0 majors, 2 minors, 0 nits.

## X314 operator checkpoint push review

Static review of `shard_push.py` and `test_shard_push.py` at plans
`068274877691`, including their calls into `shard_backup.py`. Assumed
Windows Python 3.13, a trusted dedicated sparse worktree including the
shard prefix, independently pinned inputs and one writer per shard.
No tests, real pushes, study data or cloud resources were used.

## Verified, no finding

- The pinned reference fixes the shard. The private download is checked
  against the pending digest and prior chain. A private-only receipt
  stops before staging. Public files are limited to the receipt and
  numbered parts. The staged and committed trees must add exactly those
  paths as regular files with Git blob IDs computed from verified bytes.
- The fetch and push URLs must match the plans allowlist. The push names
  a single checked commit and full checkpoint ref, with no force, tag
  following or submodule pushes. The last read checks both remote and
  clean local heads. This uses the stated single-writer assumption.
- A failed push leaves a reusable child commit. A lost success response
  can be replayed at that same head without pushing again. The replay
  checks the original parent, message, receipt and tree. A partial stage
  requires private recovery as documented. The helper never acknowledges
  on behalf of the operator.
- The synthetic tests use local Git and intercept remote operations.
  They cover changed staged bytes, private-only refusal, a dirty index,
  retries and a second incremental commit. No shared tests or exemptions
  changed.

## Findings

- m1 (minor), `test_shard_push.py:105-108`. The in-checkout reference is
  an unrelated attributes file. Its digest would fail even with the
  private-location guard removed. Put a valid reference and separately
  a valid download under a second synthetic checkout, keeping the
  original digests. Assert the specific location rejection and zero
  pushes. This also avoids a dirty publisher tree masking the defect.
- m2 (minor), `test_shard_push.py:45-56,66-74`. Every successful fake push
  advances the remote. Removing the final remote confirmation at
  `shard_push.py:133` would leave these checks green. Add a fake success
  that leaves the ref unchanged, assert an unconfirmed-push error, then
  retry and require the same local commit to be published.

## Remediation

- m1. The test copies the valid reference and download into a second
  temporary Git checkout. Each input is tested separately with the original
  digests. Both must trigger the location error before any push attempt.
- m2. A simulated push now returns success while leaving the remote
  unchanged. The test requires the confirmation error, then retries and
  checks that the original local commit reaches the simulated remote.

All five tests passed on Windows Python 3.13.7 with
`python -B -m unittest test_shard_push` from `rows/X314`. Remote operations
were mocked. No production code changed.
