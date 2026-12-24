Needs another review. 1 blocker, 0 majors, 0 minors, 0 nits.

# X314 treatment design and certificate

Static review of `24734ad679c..131d5f14775` on `codex/x314-treatment` against [targeting repair](targeting-repair.md) and [numerical review 7](plan-numeric-7.md) at plans `68c79dc77176`. Scope is the two new private helpers and their unit tests. No test execution, study, replay or launch. Keep the existing hold.

## Verified, no finding

- Under gradual underflow, the scaling exponents invert correctly. Exact pivot relations check all rows. Mapping uses original units for the right inverse, including the (1,2) split, copies and zero columns. The certificate checks selected independence through the Gram matrix.
- For a valid basis the interval products, pairwise sums, inverse error row sums and residual box enclose the required projection. The integer fallback cancels column and weight scales and compares before diagnostics round. The two-row subtraction witness has exact score 2^-24 and fails even with zero rounded score. At a pure group the strict margin is zero despite a small correction.
- The weighted group fixture gives corrections q/6 and -q/5. The tests exercise equality, strict signs, rank loss, original-unit carries and stale success. No shared tests, thresholds, exemptions or nuisance choices changed. Endpoint validation, full indicator versus stratum weight normalization, optimizer dispatch and actual carries remain caller checks outside this diff.

## B1. Blocker. Floating comparisons can erase a separator before exact fallback

`src/cleverly/fluctuation/_treatment_design.py:52–58,73–77` uses floating nonzero and equality for grouping and the scaling round trip. When the processor treats subnormal operands as zero, two distinct stored columns can compare equal. The certificate's gradual-underflow probe occurs after the basis has been chosen. The exact fallback only projects on that basis.

Take stored binary64 columns (1,1,0,0) and (1,1,-δ,δ), with δ the smallest positive subnormal, A=(0,1,0,1), unit weights, n=4, s=.5 and tolerance 1e-10. Construct the last two entries via their integer bits. With denormals treated as zero the second column compares equal to the first and bypasses the span proof. The retained first column gives u=0. The exact scores are (0,δ), and every computed signed margin is .5. The certificate therefore passes. Yet the difference of the columns separates the last two rows and vanishes on the others. The correct full projection has magnitude .5 there and leaves zero signed margins.

Compare original zero, copy and scaling round trips by binary64 bits, canonicalizing signed zeros only. Alternatively refuse subnormal designs by bit inspection when gradual underflow is unavailable, before grouping. Pin the example with a deterministic test that emulates floating equality flushing subnormals and forces exact fallback. Require refusal at design or endpoint, and preserve ordinary signed-zero copies. Review the fix before proceeding.

## Response

| Finding | Disposition |
| --- | --- |
| Blocker 1 | Adopted in 331be25b9d0. Compare column and scale round-trip bits modulo signed zero. Guard subnormal mapping and conversion. Pin the four-row separator and refusal. |

Small deterministic fixtures in test_treatment_certificate.py passed 28 before this
change at 131d5f14775 and 30 after at 331be25b9d0. The separate eight bounded
qualification fixtures passed at 16c1f4ef688. No replays or simulations.
