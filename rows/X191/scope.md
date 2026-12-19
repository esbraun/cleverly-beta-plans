# X191 Report degenerate negative controls accurately

Priority audit row · S3 · [EFA-012, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L606) · fix

## Evidence

For the candidate control `2W + 3A`, the negative-control report displays +3 while claiming the
adjustment set guarantees zero. The safeguard that withholds the Wald test is warranted.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/G/alias.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/G/alias.py)

## First step

Compare the adjustment-only and treatment-linked controls. Review the degeneracy checks and both
text paths in `validation/refute.py` against X172-F10. Determine what the standard error alone
establishes.

## Acceptance criteria

- Keep the small-SE safeguard. Avoid claiming the control is determined by W or has zero contrast
  unless independently established. The summary and detail must agree with the displayed effect.
- Compare `2W`, `2W + 3A` and the noisy planted alternative. Check both the explanation on degenerate
  inputs and the test on a variable control.
