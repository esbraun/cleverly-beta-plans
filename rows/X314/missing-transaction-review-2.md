Merge after fixes. All three fixes verified. 0 blockers, 0 majors, 0 minors, 0 nits.

# X314 B1 and fixed-g transaction repeat

Static review of `codex/x314-treatment` at `2a5dadc2c283654266ec1a9db0560bbb0efdef84..70ea162899eaf1ddfbcd7c03fc62c161ce039465` against the [prior findings and responses](missing-transaction-review.md) at plans `557f080aaa7a`. Scope limited to MT1 through MT3 and their dependencies. The row reports 64 passing transaction checks. No reruns or study launches. The outside hold remains in force.

## Verified, no finding

- MT1. Each arm replays the mapped tilt on all required rows within each stratum before proceeding. The randomized off-arm change from .5 to .625 fails that comparison even though its solve weight is zero. Arm prices and both scores and scale use the solve mask. Copies preserve the accepted columns and statistics for the assembly check, which also recomputes the pooled price. The tests inject finite changes at both boundaries and forbid continuation.
- MT2. Both fixed-g orders and reductions exercise second-round (8) and (10) failures and rejection before joint splitting. The tests check unchanged g, prior trace and vintages, and distinguish required training rows, excluded rows and evaluation-only failure. Randomized second-round failures in either component retain the previous observation diagnostics and all five refit vintages.
- MT3. Both diagnostic copies now price the committed outcome on their respective designs after score restatement. The closing copy for (10) also uses its own design. The trace and stall decision retain the original solve objective. The fixed-g fixture requires a second movement exceeding .05 and checks both scores and prices against direct sums after rejection.
- The new tests add controls without changing shared thresholds, exemptions or acceptance rules.

## Findings

None. No further remediation or repeat for this scope.