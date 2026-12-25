Merge after fixes. 0 blockers, 0 majors, 0 minors, 0 nits.

# X314 held treatment replay, repeat

Reviewed the two [prior findings and responses](replay-review.md) at plans
`af3ba5c75bc3`. Scope on library `codex/x314-treatment` from `939ede429e8`
through `066b8519f64` was limited to `1ec466eee88`, `1fa9771018e` and the
paths they touched. Static review only. The parent reported ten passing
replay checks. The row hold still applies.

## Verified, no finding

1. **Blocker resolved.** With production 0.5 and evaluation 0.03, the
   evaluation declaration now rejects [0.1, 0.9] before projection in full
   fits and held replay. Explicit sweeps preserve the refusal and default
   sweeps screen every repeat. The asymmetric fixture also checks that
   [0.01, 0.99] and free replay project no entries.
2. **Major resolved.** The low-probability fixture checks that the warning
   describes reference contact and leaves treatment uncapped. The overlap
   key, curve header, fitted row, full grid and assessment distinguish the
   free fit from a constrained trial at the same pair. Ordinary and
   constrained fits retain the applied-limit wording.

The added replay tests require no shared exemption or threshold change.

## Findings

None. No further replay remediation required.
