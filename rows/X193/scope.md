# X193 Reconcile external-control trial evidence

Priority audit row · S3 · [EFA-015, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L646) · docs

## Evidence

The trial limitations table says selective enrollment has no result. The completed s6_cv study
missed its bias criterion. Study A also has two published coverage ranges for the same 16
scenarios.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/B3/read_gates.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/B3/read_gates.py)

## First step

Read the 16 gated scenarios and the selective-enrollment exception. Read the committed trial and
selective-enrollment records. Compare `method-evidence/adaptive-tmle-trial.md`, `adaptive-tmle.md`
and the selective study page. Keep the distinction between gated and reporting-only scenarios.

## Acceptance criteria

- Link to the completed exception. State that the upper bias endpoint 0.03657 exceeded the margin
  0.03557 for the cross-validated form. Retain the experimental qualification.
- Reconcile Study A to 0.9325–0.9550 across all 16 gated scenarios. Verify both pages against the
  committed records without changing the verdict or regenerating the studies.
