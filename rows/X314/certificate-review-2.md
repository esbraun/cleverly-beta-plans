Merge after fixes. 0 blockers, 0 majors, 0 minors, 0 nits. B1 resolved.

# X314 treatment certificate repeat review

Independent static review of [B1 and its response](certificate-review.md) at plans
`d24eb4332912`, library `131d5f14775..331be25b9d0` on `codex/x314-treatment`.
Scope covers the design helper, its two added unit tests and affected interfaces.
No tests, studies or replays run. This verdict covers the certificate fix only.
The existing row hold stays in place.

## Verified, no finding

- With gradual underflow unavailable, the integer magnitude check rejects the stored
  separator before grouping. Otherwise the columns differ by their integer bits.
  Scaling the second column by 1/2 loses the smallest subnormal and the reverse
  scaling fails the integer comparison. Only signed zeros canonicalize together.
  The treatment step constructs this design before it constructs the certificate.
- The regression constructs both signs by bit pattern and forces floating equality
  and exact fallback. Its incomplete basis passes because the projected correction
  is zero and the second raw score is only one smallest subnormal. The old grouping
  would return that incomplete design and fail the new refusal assertion.
- Input checks precede rational conversion. With gradual underflow disabled and
  minimum normal input t, the singleton and duplicate coefficient paths reject
  t/2 and t/4 respectively. Projection onto (1, 2) rejects t/5. Ordinary signed-zero
  copies still split (2, 0) into (1, 1). The test patches are fixture-local.
  No existing assertion, tolerance, shared test or exemption changed.

## Findings

None.
