# X177-F4 fix plan: point balance redraws, a faster pass and an honest work count

Rev 1, 2026-12-07. Finding: [X177-F4](../../../../external-review/library-audit-2026-12-06/findings/X177-F4.md).
Module: `src/cleverly/sensitivity/_balance_bands.py` (X177's). Base: cleverly-tmle main.

## Problem

The point `covariate_balance` redraw reference prices a call at `6 B n m` multiply-adds at
2e9 per second and caps that count at 6e10 ("about 30 seconds on one thread"). The real cost
has a per-draw term in `n x arms` that does not scale with m (uniforms, the own-score gather,
the weights, one masked (B, n) pass per arm and per contrast), so real time is 2x (m = 11) to
16x (m = 1) the counted time, and default calls reach 60 to 105 s and, at small m near the
large-call switch, about 700 s.

## Change

1. **Faster pass, result-neutral.** Replace the body of `smd` with per-arm GEMMs: for each arm
   `a`, one (B, n) float indicator `1{T = a}` times a precomputed (n, w) matrix `M_a` whose
   columns are `base x`, `base x^2`, `base`, `base^2` (the spread moments) and, for each focal
   arm of the call's contrasts, `omega_a x` and `omega_a`, where `omega_a = base / clip_a` (ATE)
   or `base clip_f / clip_a` (`a != f`) and `base` (`a = f`) for the tilted weights. Group and
   rest sums are sums of these per-arm blocks; the spread and SMD formulas are unchanged.
   `_own_score` and `_weights` go. For two arms, arm 0's block is the column total minus arm
   1's (one indicator, one GEMM). The elementwise products are the same numbers as before
   (`1 x (base x)`), so only the summation order changes. `M_a` is built once per call, not per
   batch, and the batch size is recomputed for the new memory profile (one (B, n) indicator
   plus the (B, w) results) within the same 256 MB budget.
2. **Honest count.** `default_draws` and `forced_seconds` price a draw at
   `(c0 x arms + c1 x m) x n` units, with `c0` and `c1` measured on the new pass at one thread
   (constants with a comment naming the measurement and machine), and the cap is set so that a
   capped call takes at most about 30 s on one thread, as the docs say. The cap, the floor
   `B >= 200 m` and the large-call switch keep their roles. The longitudinal bands
   (`_balance_time_bands.py`, which imports `_WORK_CAP`) keep their current count and cap: their
   cost is X181-F4 and X143's, and changing their cap would move the longitudinal study.
   So the point path gets its own constant names.
3. **Docs.** `validation-methods.md` "cost, work cap and large-call reference" row states the
   new count and time; the user-guide sentence on seconds stays true.

## Equivalence and witnesses

- E1 (neutral pass): on binary, three-arm and five-arm laws, ATE, ATT and ATC, weighted and
  unweighted, with and without a binding clip, with declared functions and categorical levels,
  the new `smd` matches the old one (kept in the test module as a reference implementation) to
  1e-12 relative on every drawn SMD, with identical NaN patterns (an arm empty in a draw), and
  `covariate_balance(..., random_state=s)` gives identical integer tail counts, p-values and
  bands for five seeds. Deliberate-mutation control: swapping `clip_f / clip_a` for
  `clip_a / clip_f` in the tilted block fails E1.
- E2 (count): `default_draws` on a grid of (n, m, arms) gives B with
  `measured one-thread time <= 1.5 x documented` on the cloud machine; recorded as a measurement
  in the PR, not a CI timing test. A unit test pins the arithmetic of the count and the switch.
- Existing tests in `tests/unit/test_covariate_balance_bands.py` that monkeypatch `_WORK_CAP`
  are updated to the point path's new constant name; each keeps its meaning (the work cap,
  the floor and the large-call switch, with their mutation controls).

## Studies

The inverse-weight calibration study's balance cells run at n = 2,000 (far under any cap: the
count change cannot reach them; checked by computing `default_draws` for each cell's layout
before and after) and B2N at n = 1e5 with the cap patched to 1 (normal reference, which this
change does not touch; the study's patch moves to the new constant name, a declared
result-neutral edit in `tests/canonical/provenance-revisions.md`). The longitudinal study is
untouched. Expected `study moved: none`; the PR shows the before and after `default_draws` per
cell.

## Baseline and improvement

Before and after, one thread, warm medians of 3: binary m = 1, 6, 11 at n = 100k and 300k;
three arms at n = 100k; the default call at n = 100k, p = 100 (normal reference, unchanged).
Improvement threshold: every default call within 60 s on one thread at n <= 300k (plan
section 4), and the stated time within 1.5x of the measured one.
