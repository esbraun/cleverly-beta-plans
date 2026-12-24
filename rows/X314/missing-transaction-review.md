Needs another review. 0 blockers, 2 majors, 1 minor, 0 nits.

# X314 B1 and fixed-g transaction review

Static review of codex/x314-treatment at 07e95999cd5..2a5dadc2c283654266ec1a9db0560bbb0efdef84 against plans 10f298977185. Scope is targeting.py, _missing_dispatch.py, _treatment_transaction.py and the new test_missing_transaction.py and test_dr_safety_public.py. Entry and numerical internals have separate reviews. No runs, study clearance, or assessment of later dependent-output work.

## Verified, no finding

- The public impossibility controls inspect the actual pre-refit design and predecessor solves. Full-sample upper bounds are -1/32, -1/16 and -1/16. The capped prime independently demonstrates that the forbidden continuation could succeed.
- Composite uses masked codes and independent product columns. Randomized response uses bounded offsets and within-arm solve mass with population predictions. Treatment uses raw offsets, effective incoming probabilities, signed binary columns or independent higher-arm tilts. Product checks use the updated factors. The ordinary refit closure keeps the original fit bounds, while five-regression refits receive active bounds.
- The failed flags precede pricing, splitting and refit. A committed prior round survives a closing rejection. The cap and final score rulers remain separate. Balanced curve tests use nonzero corrections. No shared test relaxation or exemption.

## Findings

**MT1 major. _missing_dispatch.py:88–165, 183–223 and targeting.py:3520–3565.** The caller checks bounds and a pooled endpoint likelihood but never checks that a returned arm's required predictions still match the certified tilt, or that the assembled arrays match those arms. On the balanced randomized fixture change only one off-arm response prediction from .5 to .625 after solve_missing_step, leaving the zero coefficient and all scores unchanged. It passes the range, all displacement groups and the unchanged within-arm objective. The next arm and refit see an uncertified result. A finite wrong first-arm objective also reaches the next arm before detection, and opposite errors can cancel. The lower layer certifies its own internal result, but these are return and assembly boundaries. Reconstruct each required column from the fixed source, design and mapped coefficient and verify its fixed scores and objective before the next arm. Check assembly against those accepted columns and statistics before adoption. Inject the off-arm change, first-arm price error and a finite score or coefficient mismatch, forbidding downstream work.

**MT2 major. tests/unit/test_missing_transaction.py:21–206 and test_dr_safety_public.py:144–166.** The complete g-only transaction is witnessed at a capped prime only. The order matrix exercises composite and randomized data without slabs or evaluation. The older test_treatment_transaction.py:35–57 always sets a Q policy. A policy-dependent bypass in g-only (10), later rounds, stacked closing or carry checks would escape. Extend the fixed-g fixture to both orders and reductions, fail zero-score returns after a committed round and before joint splitting, assert fixed g and last safe trace and vintages. Poison a required training carry and then its evaluation counterpart, requiring abort versus identical production with evaluation discarded. Include an excluded-row control. Also fail randomized observation or treatment after a successful round to pin the five-family rollback and previous observation diagnostics.

**MT3 minor. targeting.py:2679–2774, 3635–3668 and _treatment_transaction.py:94–120.** In Benkeser order with g enabled, (8) is restated at the post-(10) outcome but its fit still holds the pre-(10) endpoint and objective until after the loop. In the other order the extra record can be stale instead. A rejection on the next round exposes a last-safe score and objective for different states in the same summary. Preserve historical inner prices separately if wanted. Align the diagnostic fit copies to the committed outcome and recompute prices on the indicated designs, leaving the stall objective unchanged. Pin a nonzero second outcome movement followed by rejection and compare the checkpoint to direct sums.

## Response

| Finding | Adoption |
| --- | --- |
| MT1 | 37bb8fa0738 verifies mapped coefficients, prices, scores and accepted columns on return and assembly. |
| MT2 | 2443c319a6c and 3b4389db0da exercise g-only failures, carry isolation, both orders, closing and a second randomized round. |
| MT3 | 2443c319a6c aligns outcome checkpoint prices with the committed pair without changing the stall test. |

All 20 entry, 64 transaction and 15 replay cases passed through 70ea162899e, including 14 carry and randomized checks repeated at the final pin. No launch.
