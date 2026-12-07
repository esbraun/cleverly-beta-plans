# X177-F4 fix plan: point balance redraws, a faster pass and an honest work count

Rev 4, 2026-12-07 (plan reviews 1 to 3 folded in; review 3 approved rev 4). Finding:
[X177-F4](../../../../external-review/library-audit-2026-12-06/findings/X177-F4.md).
Modules: `src/cleverly/sensitivity/_balance_bands.py` and `_balance_time_bands.py` (X177's).
Base: cleverly-tmle main.

## Problem

The point `covariate_balance` redraw reference prices a call at `6 B n m` multiply-adds at
2e9 per second and caps that count at 6e10 ("about 30 seconds on one thread"). The real cost
has a per-draw term in `n x arms` that does not scale with m (uniforms, the own-score gather,
the weights, one masked (B, n) pass per arm and per contrast), so real time is 2x (m = 11) to
16x (m = 1) the counted time, and default calls reach 60 to 105 s and, at small m near the
large-call switch, about 700 s.

## Change

1. **Faster pass, result-neutral.** `smd(lay, treatment)` keeps its signature (the
   longitudinal `stratum_null_draws`, the study code and the tests call it unchanged). Its body
   becomes per-arm GEMMs: for each arm `a`, one (B, n) float indicator `1{T = a}` times a
   per-arm matrix `M_a` whose columns are derived from the call's contrasts, not from the
   estimand:
   - a spread block (`base x`, `base x^2`, `base`, `base^2`; 2m + 2 columns) for each arm in
     the union of the contrasts' `spread`;
   - a weight block (`omega x`, `omega`; m + 1 columns) for each distinct pair (a, f) with
     a in `{c.group} | c.rest`, f = `c.focal` and a != f, the weights from the existing
     `_arm_weight` (`_balance_bands.py:585-592`, `base / clip_a` under ATE, `base clip_f /
     clip_a` otherwise); when a = f the weight is `base`, which the spread block of f holds,
     and the build checks that block exists.

   So W is (m = rows): ATE K(3m + 3); ATT (K - 1)(3m + 3); ATC (2m + 2) + (K - 1)(m + 1);
   longitudinal from its contrasts (`_balance_time_bands.py:262`). E2 pins these.

   Group and rest sums are sums of the per-arm blocks over `contrast.group` and
   `contrast.rest` (not "every arm but the group"). The elementwise products are the same
   numbers as before (`1 x (base x)`), so only the summation order changes. Every arm,
   including arm 0 of a binary call, gets its own indicator and GEMM: no "total minus arm 1"
   shortcut, which loses the exact zero of an arm empty in a draw (review: nonzero in 167 of
   200 weighted cases) and so the NaN that sends that draw to both tails.

   Memory and the batch: within a batch the drawn treatments are held as int8 (B, n), with the
   uniforms drawn in sub-batches of s draws (the stream does not depend on how draws are
   split). The rows are walked in chunks of c rows, c chosen from (n, W) only. The chunks are
   fixed by (n, W), but the last bits of a draw's sum may still vary with B through the BLAS
   kernel (B = 1 runs as gemv), as today; E1's tolerance covers it and no test asserts bitwise
   invariance in B. Per chunk, each `M_a` chunk (c, W) is built once and applied to every draw of
   the batch through a (B, c) float indicator; the chunk product is written with `out=` and
   added in place, and `M` chunks are built into preallocated buffers with `out=`. The formula
   is stated in `batch_size`'s docstring: the largest `B_batch` with
   `t B_batch n + 9 s n + 8 B_batch c + 8 c W + 16 B_batch W <= budget`, where t is the
   treatment code's bytes plus one for the comparison (2 for int8, 3 for int16 at K >= 127),
   `9 s n` the uniform sub-batch (8) and its comparison (1), and the rest the chunk
   indicator, the `M` chunk, and the product and its accumulator. The PR states the batch
   growth this gives against today's (about 16x when c and W are much smaller than n).

   Building `M` costs about `n W` per batch, which is not negligible: B_batch falls as 1/n, so
   this term grows as n^2 W (review 3 measured about 3 ns per `M` element, 15% to 178% of the
   GEMM cost at n = 3e6 to 1e7). It is priced: the per-draw price helper adds
   `c_build n W / B_batch(n, W)`, deterministic because B_batch depends on n and W only, and
   `c_build` is measured separately.

   The clip is checked finite and positive with an explicit `ValueError` naming the bound (not
   `assert`), since `M_a` divides for every unit, not only arm a's, and one zero clip would
   otherwise spread NaN through `0 x inf`. On a valid fit it never fires: the point bound has
   `0 < lower` (`utils/bounds.py:160`); the longitudinal denominators are positive through
   `resolve_cumulative_g_bounds`, the clip at `balance_time.py:1011` and `OWN_FLOOR`
   (1093, 1134); the observed path calls `smd` on the raw score when the config has no
   `g_bounds` (`balance.py:813-816`), where the check is the guard.

   The longitudinal `stratum_null_draws` uses the same `smd` and so the same chunked pass;
   `batch_size` becomes W-aware (`batch_size(n, W)`); it is computed once per stratum
   (`_balance_time_bands.py:525`), so the longitudinal caller passes the maximum W over the
   stratum's layers, and the formula adds the `labels[:, layer.local]` copy (`B n_l` bytes,
   line 528). Longitudinal memory falls the same way.

   `_own_score` and `_weights` stay: `_moments` (the null form and the centre of the normal
   references) uses them. The new pass builds its weights with `_arm_weight`; the observed
   SMD (`balance.py:871`) goes through `smd` too, so it moves at the rounding level, and
   `tests/unit/test_plotting_weights.py`'s mutation control (595-613, patching `_weights`) is
   re-pointed at `_arm_weight`.
2. **Honest count.** Let `W` be the exact number of GEMM columns, an integer computed from the
   layout. A point draw is priced at `n x (c_draw + c0 x K + c1 x W)`, `K` the arms. The
   constants are integers (picoseconds per element), measured as follows: thread variables set
   before numpy is imported, one thread, warm medians of 3 of the whole `_smd_null_draws`
   (drawing included) per `B n` element, on the grid K in {2, 3, 5}, ATE, ATT and ATC, `W`
   small to large, n in {50k, 300k, 3e6, 1e7} (1e7: the smallest batches where a default call
   still redraws); each constant set so the priced time is at least the
   measured time at every grid point (an upper envelope). The comment names the CPU, numpy
   and BLAS. The cap is set so that a capped call takes at most about 30 s on one thread, as
   the docs say. The cap, the floor `B >= 200 m` and the large-call switch keep their roles.
   A per-draw price helper is exposed, and the two tests that patch the cap to
   `6*n*rows*...` (`test_covariate_balance_bands.py:1068,1073`) are written in terms of it;
   the cap-to-1 patch (line 1135) stays.

   The large-call switch moves to wherever the floor's price passes the new cap; the switch
   point is not predicted before the constants are measured. The docs' formula `n m^2 > 5e7`
   is replaced by the new rule, and the PR states, for each baseline cell below, whether it
   redraws or switches. The B2N design test `test_the_large_cells_need_the_patched_cap` passes
   `SimpleNamespace(n=..., rows=m)` (`test_inverse_weight_calibration_design.py:339-340`),
   which the new price cannot read: it builds a real binary-ATE `BalanceLayout` instead. If
   m = 20 at n = 1e5 now falls under the switch, the assertion and its docstring ("n m^2 of
   1.6e6 and 4e7") change to say so; the study stays neutral because B2N patches the cap to 1.

   The point path's cap and constants get their own names (`_POINT_WORK_CAP` and so on).
   The longitudinal bands keep their count and cap (their cost is X181-F4's), but their
   constants `_WORK_CAP`, `_WORK_PER_DRAW` and `_WORK_RATE` move into `_balance_time_bands.py`,
   their only user, so a stale `mock.patch.object(_balance_bands, "_WORK_CAP", 1)` raises
   `AttributeError` instead of patching nothing. Their drawn SMDs move at the rounding level
   (they share `smd`); their observed SMD comes from `balance_time.py`'s own formula, so tail
   counts stay unchanged except on exact ties, which continuous covariates do not produce.
   X181-F4 is told that the longitudinal cost per draw changed.
3. **Docs.** `covariate_balance` docstring (`balance.py:633-634`); the `_balance_bands`
   constant comments and the `default_draws` and `forced_seconds` docstrings;
   `validation-methods.md` line 242 (count, time, switch formula) and line 299 ("Part A's work
   cap" becomes the longitudinal cap); the test-table row (line 323) if its wording changes.
   The `_MEMORY_BUDGET` comment (`_balance_bands.py:81`, "four batch x n arrays"), the
   `batch_size` and `_smd_null_draws` docstrings, and the large-call note text
   (`balance.py:1048-1052`).
   `python -m tests.docs_impact --worktree --body-file ...` and `nox -s docs` before the PR.

## Equivalence and witnesses

- E1 (neutral pass): on binary, three-arm and five-arm laws, ATE, ATT and ATC, weighted and
  unweighted, with and without a binding clip, with declared functions and categorical levels,
  and a longitudinal layer (three or more labels, `rest = (reference,)`, a strict
  `layer.local` subset), the new `smd` matches a `math.fsum` reference to
  `|x - ref| <= 1e-12 max(1, |ref|)` on every drawn SMD, and the old one (kept in the test
  module as a reference implementation) matches it to 1e-9, with identical NaN patterns. The
  old code forms a rest as total minus group, which loses digits when the rest is nearly
  empty (review 3: up to 3e-11), so new is not compared to old directly. `covariate_balance(..., random_state=s)` gives identical tail counts,
  p-values and bands for five seeds on laws with continuous covariates at moderate n (on small
  enumerated laws exact ties can flip, so those check the SMDs only).
- Empty-arm witness: binary ATT on a weighted law of about 1,000 rows with non-dyadic weights,
  over several seeds, the all-ones treatment vector (arm 0 is the rest arm and is not in the
  spread, so only an exact zero sum gives NaN; on six rows the subtraction is often exactly
  zero and would not catch the mutation). A six-row law keeps the plain NaN-pattern checks:
  all-zeros, and the ATE and ATC cases, which give NaN through the spread.
- Mutation controls, each failing E1: (a) `clip_f / clip_a` swapped; (b) the `base^2` column
  replaced by `base` (weighted law); (c) rest summed over every arm except the group instead
  of `contrast.rest` (K >= 3, ATT or ATC); (d) the ATE weight on the unclipped score (binding
  clip); (e) arm 0's sums taken as precomputed column sums of `M_0` minus the arm-1 GEMM (the
  ATT empty-arm witness; the PR records that this mutation was run and turns the NaN finite on
  at least one witness seed; the test asserts NaN on every seed). A zero clip
  is refused by the new `ValueError` (its own witness).
- Memory: test (h), the 200k-row peak under 256 + 64 MB, is kept, and a three- or five-arm ATE
  case where `M` dominates is added.
- E2 (count): a unit test pins the arithmetic of `W`, the count and the switch.
- `test_balance_time_bands.py` passes unchanged. Tests that monkeypatch `_WORK_CAP` move to the
  point path's new name or to `_balance_time_bands`; each keeps its meaning.

## Studies

- Inverse-weight calibration, point cells: at n = 2,000 the largest balance call is bal20
  (B = 16,000, `B n = 3.2e7`, about 1-2 s), far under any cap; the PR prints `default_draws`
  per cell before and after. B2N stays on the patched path (cap patched to 1, normal
  reference, untouched), and its `RuntimeError` guard catches a patch that reaches nothing.
  Its patch is renamed to the point cap: one row in the "Study module edits after a run" table
  of `tests/canonical/provenance-revisions.md` (study `inverse-weight-calibration`, source
  `tests/studies/inverse_weight_calibration.py`, recorded `study_module_sha256` `36bf...`,
  current hash; result-neutral). At main the module already hashes to `f938...` with no row,
  so the row also judges those earlier edits, by diffing the module at the manifest's run
  commit `9ae9e6bc` (fetched, or read from PR #998's commits; main has one squashed commit,
  73047960) against main. `src/` is not
  hashed, so the library edit needs no row. The pilot's `balance_alone` (n = 2,000, default
  draws, run by the design test at line 773) is another caller, unaffected.
- Longitudinal inverse-weight study: drawn SMDs move at the rounding level; observed SMDs and,
  barring exact ties, tail counts do not.
- PR line: "study moved: none" naming both studies with these reasons; a future regeneration
  would change the point study's bal2 field `w1_smd` (`inverse_weight_calibration.py:776`) in
  the last bit (about 1e-16), since the observed point SMD also goes through `smd`.

## Baseline and improvement

Before and after, one thread, warm medians of 3: binary m = 1, 6, 11 at n = 100k and 300k;
binary m = 1 at the cap (n = 1e6) and at n = 3e6, 5e6 and 1e7 (the old 700 s cell; the PR states
whether it redraws or switches, and its time either way); three-arm ATT and five-arm ATE at
n = 300k; the default call at n = 100k, p = 100 (normal reference, unchanged).
Improvement threshold: every default call within 1.5 x 30 s on one thread at any n, and the
stated time at least the measured one on the measurement machine.
