# X106 part K6 design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/K6/comparison-plan.md` rev 1. Binding context: `rows/X106/plan.md` rev 3 sections 2
and 3.11 (not reopened here), `external-review/scaling-assessment-2026-11-14/review-procedure.md`,
part A's accepted harness (`rows/X106/A/comparison-plan.md`, "Harness" and "Counts and rules"),
and the assessment fixture `estimators/probe.py` (`plot_conditional`). Code: cleverly-tmle main
worktree at `/tmp/claude-0/wt/main` (`src/cleverly/inference/multiplier.py`, callers in
`estimators/tmle.py`, `effect_curves.py`, `survival/engine.py`, `study.py`). Reviewer: Opus design
review, 2026-11-15.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| K6a Mammen fill | READY (findings 2 and 3 before the unit witness is written; 4, 5 and 6 before any run) | none |
| K6b Rademacher fill | REVISE | 1 |

Counts: **blocker 0, major 1, minor 6, nit 3.**

## How the checks were made

Small checks only, on this container, thread variables at 1 (`OMP_NUM_THREADS`,
`OPENBLAS_NUM_THREADS`), NumPy 2.5.4, Python 3.13, main's `src/` imported through `PYTHONPATH`.
No number here counts toward a pilot. Scripts were kept in the session scratchpad.

- **Exactness of the Mammen rewrite.** `_MAMMEN_LOW - _MAMMEN_HIGH = -2.23606797749979` and
  `(LOW - HIGH) + HIGH == LOW`. Checked with `fractions.Fraction` on the doubles: the subtraction
  is exact (`F(LOW) - F(HIGH) == F(d)`) and so is the addition (`F(d) + F(HIGH) == F(LOW)`).
  `0.0 * d` is `-0.0` (sign bit set) and `-0.0 + HIGH == HIGH`.
- **Byte comparison, old against proposed, both kinds.** Same seed, shapes (1, 1), (1, 7),
  (1, 9), (3, 1001), (5, 8), (257, 33), (40, 100000); views C-contiguous, a leading slice of a
  larger buffer, a `[::2, ::2]` strided view, a transposed view and a Fortran-order array, all
  pre-filled with NaN. Every case was byte-identical (`view(np.uint64)`) and left the generator
  in the same state. A `float32` `out` also gave the same bits for both points, though no caller
  passes one (finding 3).
- **Callers.** `_fill_multipliers` has two callers: `_two_point_statistics`, whose buffer is
  `np.empty((block, rows), dtype=float)` and whose `xi = buffer[:size]` is a leading-row slice of
  a C-contiguous array (still C-contiguous, float64), and `_multipliers`, which allocates
  `np.empty(shape, dtype=float)`. Every band in the library reaches it through
  `multiplier_critical_value` (`simultaneous_bands`, `median_bands`, `EffectCurve.band` in
  `effect_curves.py:416`, survival and study paths through `simultaneous_bands`).
- **Kernel timing, 40 x 100k, median of 7 after a warm-up fill.** Mammen: old 30.0 ms, proposed
  15.5 ms (ratio 1.94); the `uint32` draw alone 7.1 ms. Rademacher: old 5.25 ms (5.2 to 5.9 ms
  over three runs, fresh or reused buffer), proposed 4.45 ms (ratio 1.18). Rademacher steps:
  packed draw 0.31 ms, `unpackbits` 0.21 ms, `copyto` 2.6 ms, `*= 2; -= 1` 2.9 ms,
  `multiply; subtract` 4.0 ms.
- **Public spot check, unprofiled, 100k, the probe's `plot_conditional` call with the band on**
  (wrapping only `_fill_multipliers` and `multiplier_critical_value` with timers). Mammen:
  `estimate` 8.39 s, critical value 8.08 s (one call, influence curves (100000, 2), no cluster),
  fill 6.89 s over 250 calls of a (40, 100000) float64 C-contiguous buffer. Rademacher
  (`multiplier_kind="rademacher"`): `estimate` 2.35 s, critical value 2.04 s, fill 1.32 s over the
  same 250 calls. Everything outside the critical value took 0.31 s of the Mammen fit.

## Findings

### 1. Major (K6b). The Rademacher baseline is about 4.5 times too slow in the plan, and both acceptance cells are out of reach

The plan's table gives the current Rademacher fill as 24.1 ms per 40 x 100k block. On this
container it is 5.2 to 5.9 ms, and inside the public fit the 250 fills took 1.32 s in total
(5.3 ms each). The proposed path takes 4.45 ms. The kernel ratio is therefore about 1.2 against
an acceptance threshold of 2 (expected 5). The public saving is about 250 x 0.9 ms = 0.2 s of a
2.35 s `estimate` stage, a ratio near 1.1 against a threshold of 1.25. Under plan 2.2 a pilot
ratio at or below the threshold has no n and the claim is REVISE. The module docstring already
records that the in-place widen-and-rescale replaced the expensive gather, so there is little
left on this branch.

Remediation: withdraw K6b's speed claim before any run. Either drop the change and record it as
"assessed, below practical threshold" with the numbers above (preferred: it touches a path whose
bytes matter and buys about 0.2 s), or keep it as a no-speed-claim tidy in the manner of part A's
A2, judged only on the bitwise witnesses and the 10k public nonregression. Correct the table row
and say what the 24.1 ms figure measured, so the earlier attempt is kept as the procedure
requires.

### 2. Minor (K6a). State the exactness argument at its true strength, and pin it with exact arithmetic

The plan says the result "does not depend on platform under round-to-nearest". It is stronger
than that: both `LOW - HIGH` and `(LOW - HIGH) + HIGH` are exactly representable (checked with
`Fraction`), and `0.0 * d` and `1.0 * d` are exact. Each elementwise operation therefore has an
exact result, which every IEEE rounding mode, every SIMD loop width and any fused multiply-add
returns unchanged. The two ufunc calls are separate and the intermediate is stored as float64 in
`out`, so no contraction across them can happen anyway. Denormals and FTZ/DAZ do not arise. A
test that asserts `HIGH + (LOW - HIGH) == LOW` in floating point only checks the current rounding
of that one expression.

Remediation: replace the sentence with the argument above. In the unit witness, pin
`Fraction(float(LOW)) - Fraction(float(HIGH)) == Fraction(float(LOW - HIGH))` and
`Fraction(float(LOW - HIGH)) + Fraction(float(HIGH)) == Fraction(float(LOW))`, so a change of
constants that makes either step inexact fails by name.

### 3. Minor (K6a, K6b). Declare the `out` precondition and widen the unit shapes

No caller passes anything but a float64 buffer (see "Callers"), and the byte test above passed
for strided, transposed and Fortran-order views. The plan does not say so, and its unit shapes are
all fresh C-contiguous arrays. Nothing in the new witness checks that every element is written:
the old `copyto(out, HIGH)` wrote every element first, and the new path relies on `multiply`
writing every element of `out`.

Remediation: state in the plan (and the docstring) that `out` is a float64 array, and add
`out.dtype == np.float64` as an assertion or a documented precondition. Add to the unit witness a
leading slice of a larger buffer (the `buffer[:size]` case, partial last block), a `[::2, ::2]`
strided view and a transposed view, each pre-filled with NaN, compared byte for byte with the
reference and with the generator state checked after the fill.

### 4. Minor (K6a). The public bitwise witnesses cover one caller shape only

Every public cell is the conditional TMLE fit, unclustered, with two estimands. The other
shapes that reach the kernel are not compared: a point TMLE target family with its default band
(several estimands), a clustered band (`cluster_sums` makes the buffer `(block, G)`, with `G`
not a multiple of 8 or 4), and `EffectCurve.band`, which defaults to Rademacher with 1,000 draws
over grid columns. The existing `test_filling_in_place_draws_what_allocating_drew` is blind to
this change, because both its sides go through `_fill_multipliers`. The twin-generator reference
is the only discriminating fast test.

Remediation: add three untimed harness cells, compared bitwise between arms on the same machine
(critical value and every band limit): point TMLE with its default estimands and band at 10k; a
conditional fit with a cluster column of, say, 997 clusters at 10k; and `fit.effect_curve().band(grid)`
with `kind="mammen"` on a 50-point grid. Write the unit reference as the baseline code verbatim
(`copyto(HIGH)` then `copyto(LOW, where=flags)`; `copyto(bits)`, `*= 2`, `-= 1`) rather than an
`np.where` paraphrase, so the reference is the old implementation and not a restatement of it.
Do not pin public critical values in the fast suite: `test_the_block_size_moves_the_answer_only_by_rounding`
explains why such pins would be pinning BLAS blocking.

### 5. Minor (deviation). The deviation is acceptable; record its evidence and reconcile the plan's figure

The deviation is acceptable under plan 2.1. The plan's caution about the draws guards the
analysis (kind and count), and K6a keeps every multiplier bitwise from the same generator state,
which is mode E at the strictest tolerance. The plan's own premise, "the multiplier code is
already byte-bounded", is about memory and does not speak to time. The withdrawal of basis reuse
is supported: in the unprofiled spot check everything outside the critical value took 0.31 s of
an 8.39 s fit, and the plan's 12-term `BSpline` profile leaves about 0.8 s. Two gaps remain. The
plan 3.11 figure ("bands took 10.2 s of the 16.3 s 100k profile") is not reconciled with the 9.4 s
fit here; the difference is mostly part A1's constant-cell check (about 3.2 s), which has since
landed. The profile behind the withdrawal is not in the evidence directory.

Remediation: put the profile script, its command and its raw output in
`rows/X106/K6/evidence/<date>/` before the pilot, with an unprofiled `estimate` time beside the
profiled one (the procedure separates them). Add one sentence reconciling the 16.3 s figure with
A1. Scope the withdrawal to what was measured (100k, `Linear(['W1'])` and the 12-term `BSpline`).
After acceptance, add a one-line note to plan 3.11 that K6's target changed and why.

### 6. Minor (harness). Inherit the RSS nonregression and say why the 300k rung is absent

Plan 2.2's small-data nonregression has two limits: 10k wall time (upper bound at most 1.10,
0.05 s floor) and incremental stage RSS (at most 1.05, 20 MiB floor). K6a names only the first.
The change allocates nothing new (the `uint32` draw and the bool flags are as before, and the
bool-to-float cast in `multiply` is buffered), so the RSS limit should pass, but it must be
measured. The default ladder is 100k, 300k and 1m; K6 has 100k and a descriptive 1m with no
reason given for dropping 300k.

Remediation: state that incremental stage RSS at 10k is judged under part A's harness rules.
Either add 300k as a descriptive cell (3 pairs) or say that 1m covers the other block regime
(at 1m the block is 4 replicates, 2,500 fills of 4 x 1m) and 300k adds nothing to it.

### 7. Minor (scope). Name the other speedups in the draw loop and exclude them explicitly

The plan should record what else in `_two_point_statistics` was assessed, so a later part does not
repeat the work or slip a non-bitwise change in as E.

- A smaller block. At 100k, the proposed fill plus `xi @ centred` took 0.364 ms per replicate at
  a 16-replicate block against 0.465 ms at 40, about 22% less. The multipliers stay bitwise
  across blocks that are multiples of four, but the critical value moves by `dgemm` rounding
  (about 1e-15, `test_the_block_size_moves_the_answer_only_by_rounding`). Not bitwise, so not in
  K6. A later E component under the 1e-12 contract, with `_BLOCK_BYTES` re-measured after K6a,
  could take it.
- An algebraic split, `xi @ c = HIGH * c.sum(0) + (LOW - HIGH) * (flags @ c)`. It changes the
  summation and is not bitwise. Excluded.
- Writing the comparison straight into the float buffer (`np.less(u, threshold, out=out)`, then
  `out *= LOW - HIGH; out += HIGH`). Exact (byte test passed), 15.0 ms against 15.5 ms, about 3%.
  Below threshold.
- The `uint32` draw (7 to 10 ms) becomes about half of the candidate fill. Any cheaper draw changes
  the multipliers and is mode A.

Remediation: add a short "assessed and excluded" list with these four items and their numbers.

### 8. Nit. The table's `k = 3` should be `k = 2`

The probe fixture (`Linear(['W1'])`) gives a critical value over influence curves of shape
(100000, 2). Correct the table row, or name the fixture that has three estimands.

### 9. Nit (harness). One sentinel covers both components

Both changes sit in `_fill_multipliers`, so its code hash cannot tell a K6a-only candidate from a
K6a-plus-K6b one. If K6b is withdrawn (finding 1) this is moot. Otherwise say that both
components are measured against one candidate head that carries both changes.

### 10. Nit. Update the comments in both branches

The Rademacher comment describes "the widen-and-rescale in place" and the Mammen comment the
copy-based write. Rewrite both to describe the new writes and why they are exact, so the code
does not carry an explanation of the old implementation.

## Checks with no finding

- K6a is bitwise for every input the function sees: any shape, any stride, the `buffer[:size]`
  partial block, and both float64 callers. The generator call, its dtype, the threshold and the
  draw order are unchanged, and the generator state after the fill matches.
- Type resolution does not affect the result. Under NumPy 2 (NEP 50) `multiply(bool, float64
  scalar)` and `multiply(uint8, 2.0)` select the float64 loop. Under NumPy 1.x value-based
  casting (the floor is `numpy>=1.24`) the float scalar's kind is higher than the array's, so the
  float64 loop is selected again. In any case every intermediate is exactly representable.
- K6a's expected public effect holds. 250 fills at 27.6 ms falling to about 15 ms save about 3.1 s
  of 8.39 s, a ratio near 1.6 against the 1.25 threshold. The kernel ratio of 1.94 clears 1.5 with
  margin for the 2.2 sizing rule.
- The kernel timing method (median of 5 fills after one warm-up, in a fresh process per arm) suits
  a 15 to 30 ms stage. The pilot seeds, the 120 s and 600 s budgets, and the fresh-subprocess
  isolation follow part A.
- The mutation controls (swapping `LOW` and `HIGH`, writing `HIGH - LOW`, Rademacher
  `subtract(out, 2.0)`) each fail the byte test against an independent reference. The reference
  is drawn from a twin generator, not from the candidate, so it is not blind to a term that
  vanishes.
- Study impact (none, bitwise), the library decision (NumPy only) and rollback (one function)
  are complete for a bitwise E component.
