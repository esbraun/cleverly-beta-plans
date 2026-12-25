Needs another review. 1 blocker, 1 major, 1 minor, 0 nits.

# X314 implementation review of guarded entry and refits

Static review of library `codex/x314-treatment`, `07e95999cd5..2a5dadc2c283654266ec1a9db0560bbb0efdef84`.
Scope covers B1 and fixed g-only entry and refits in `estimators/{_dr_entry,_nuisance,composite,drtmle,reduced}.py`,
the consumers of their bounds and `tests/unit/test_dr_entry.py`. Paths below start at
`src/cleverly/` unless indicated. Checked against [missing safety](missing-safety.md),
[legacy safety](legacy-safety.md) and [treatment rules](targeting-repair.md).
The [hold](row.md) stays in force. No runs, tests, replays or study launches.
Caller transactions are reviewed separately.

## Verified, no finding

- Composite masks a retained unrecorded code before arm comparison. It bounds the binary treatment factor via the upper arm, then multiplies outcome and treatment recording factors. The off-simplex product is bounded independently. Factor and product summaries retain their own ranges, contacts and positive-weight changed mass.
- The five-regression fit uses the raw joint index for e and bounded divisors for signed targets. A missed outcome contributes to the arm-specific observation regressions and all-row treatment regressions, and drops out of e. A declaration bypasses treatment learning. Empty guards and the existing restrictions on partial guards for the randomized route remain in place.
- Guarded prediction paths preserve invalid observation, treatment and reduced probability returns before projection. Finite regression extrapolation retains outcome scaling. The slab checks use positive training complements, separate evaluation prediction calls and production/training failure priority. The added unit file exercises invalid returns, slab padding and companion isolation. No shared test, threshold or exemption changed in this scope.

## Findings

### B1. Blocker. A replay can change a declared treatment law

`estimators/drtmle.py:1128–1133`, `estimators/_dr_entry.py:99–108,156–163`,
`estimators/tmle.py:10545–10563`, `sensitivity/positivity.py:1943–1957`.
Fit fixed g-only with declared production .5, evaluation .03 and bounds (.01,.99).
A fresh (.1,.9) fit refuses the evaluation declaration. Direct retarget and the explicit grid instead admit that pair. The grid only checks companions with a treatment policy, direct retarget only checks declared values under that policy, and the new batch check accepts interior .03 before bounding it to .1. Direct retarget also permits moving production .5 under (.1,.45) on fixed g-only and declared randomized missing outcome. This changes the input to the estimating equations.

Check the active treatment pair against declared production and each declared companion before any guarded projection, including direct retarget. Apply the same rule to the grid, omitting incompatible default pairs and refusing explicit ones. Keep automatic complete-Q semantics. Extend `tests/unit/test_treatment_replay.py:79–110` to the above routes with an admissible pair as a control.

### M1. Major. A sweep validates a different divisor from the next design

`estimators/_dr_entry.py:111–128,186–219`, `estimators/targeting.py:2231–2242,2425–2436,3050–3057`,
`fluctuation/reduced.py:78–81,151–160,189`.
The validator uses the reduced object's stored bounds. The design uses the active bounds on these routes. Take primary g=.5, fitted lower bound .1, gr1=gr2=0 in one column and a requested pair (1e-310,.9), allowed by `sensitivity/positivity.py:1928–1934`. The old reciprocal is 10. The active reciprocal overflows, yet the direct ratio remains zero, so checking finite design values later cannot recover the missing check. The same gap affects composite gr1 and the first randomized stacked design with zero gamma_a or gamma_m and a tiny active floor, before the first five-regression refit.

Pass active design bounds through the entry and refit validation for production, training and evaluation. Preserve the original bounds for computing the ordinary signed regression targets and the active bounds for five-regression refits. Pin both sweep axes, an evaluation-only violation, and safe controls with a nonzero active floor whose reciprocal is finite.

### m1. Minor. Rejection detail can name the wrong equation and raw value

`estimators/_dr_entry.py:65–85,107–108,119–128`, `estimators/reduced.py:444–467`.
An infinite randomized e return falls through to outcome (8), although e supplies observation and treatment designs. The five-regression refit then retains that unrelated equation in rollback. A divisor rejection also records the projected denominator as raw, e.g. zero gr1 projected to a tiny floor. Give e an explicit shared mechanism or five-regression attribution and distinguish raw from effective values on divisor failures. Assert the public failure fields for both witnesses.

## Response

| Finding | Adoption |
| --- | --- |
| B1 | 078f45cebd2 and 70ea162899e check both production and companion declarations on guarded replay, including cached declarations. |
| M1 | 224c545c57c and 538a0caceb7 check active divisors on both sweep axes before use, with original signed-target bounds preserved. |
| m1 | 538a0caceb7 distinguishes raw and effective failures and names the shared residual. Active divisor and cause fixtures in 5219b543084. |

All 20 entry, 64 transaction and 15 replay cases passed through 70ea162899e, including 14 carry and randomized checks repeated at the final pin. No launch.
