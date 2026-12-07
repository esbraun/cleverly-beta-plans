# X177-F4 fix plan: point balance redraws, a faster pass and an honest work count

Rev 2, 2026-12-07 (plan review 1 folded in). Finding:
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
   per-arm matrix `M_a` whose columns are only those the call's contrasts read:
   - spread columns `base x`, `base x^2`, `base`, `base^2` for every arm under ATE, and for
     the focal arm only under ATT and ATC (the only spread the SMD reads there);
   - weighted-mean columns `omega_a x` and `omega_a`, with `omega_a = base / clip_a` (ATE) or
     `base clip_f / clip_a` (`a != f`), once per focal arm `f` actually used; when `a = f`
     the weight is `base`, so those columns are the spread block's and are not repeated.

   Group and rest sums are sums of the per-arm blocks over `contrast.group` and
   `contrast.rest` (not "every arm but the group"). The elementwise products are the same
   numbers as before (`1 x (base x)`), so only the summation order changes. Every arm,
   including arm 0 of a binary call, gets its own indicator and GEMM: no "total minus arm 1"
   shortcut, which loses the exact zero of an arm empty in a draw (review: nonzero in 167 of
   200 weighted cases) and so the NaN that sends that draw to both tails.

   `M_a` is never held whole: inside each batch it is built in row chunks and the products
   `ind[:, chunk] @ M_a[chunk]` are accumulated. The batch size follows a stated formula,
   about 18 bytes per (B, n) element (uniforms 8, int8 treatment 1, comparison temporary 1,
   float indicator 8) plus the chunk of `M` and the (B, W) results, within the existing
   256 MB budget. `clipped` is asserted finite and positive before the division (`M_a`
   divides for every unit, not only arm a's, so one zero clip would otherwise spread NaN
   through `0 x inf`).

   `_own_score` and `_weights` stay: `_moments` (the null form and the centre of the normal
   references) uses them. The new per-arm weight builder also gives the observed SMD's
   weights, and `tests/unit/test_plotting_weights.py`'s mutation control is re-pointed at it.
2. **Honest count.** Let `W` be the exact number of GEMM columns, an integer computed from the
   layout. A point draw is priced at `n x (c_draw + c0 x K + c1 x W)`, `K` the arms. The
   constants are integers (picoseconds per element), measured as follows: thread variables set
   before numpy is imported, one thread, warm medians of 3 of the whole `_smd_null_draws`
   (drawing included) per `B n` element, on the grid K in {2, 3, 5}, ATE, ATT and ATC, `W`
   small to large, n in {50k, 300k}; each constant set so the priced time is at least the
   measured time at every grid point (an upper envelope). The comment names the CPU, numpy
   and BLAS. The cap is set so that a capped call takes at most about 30 s on one thread, as
   the docs say. The cap, the floor `B >= 200 m` and the large-call switch keep their roles.

   The large-call switch moves: binary m = 1 switches to `normal_large` near n = 6e6 instead of
   5e7. The docs' formula `n m^2 > 5e7` is replaced by the new rule. The B2N design test
   `test_the_large_cells_need_the_patched_cap` (m = 4 and 20 at n = 1e5 must reach redraws
   under the shipped cap; at m = 20, B = 4000 so `B n = 4e8` must fit) is checked against the
   new cap in the PR, and its docstring's "n m^2 of 1.6e6 and 4e7" is updated.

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
   `python -m tests.docs_impact --worktree --body-file ...` and `nox -s docs` before the PR.

## Equivalence and witnesses

- E1 (neutral pass): on binary, three-arm and five-arm laws, ATE, ATT and ATC, weighted and
  unweighted, with and without a binding clip, with declared functions and categorical levels,
  and a longitudinal layer (three or more labels, `rest = (reference,)`, a strict
  `layer.local` subset), the new `smd` matches the old one (kept in the test module as a
  reference implementation) to `|new - old| <= 1e-12 max(1, |old|)` on every drawn SMD, with
  identical NaN patterns. `covariate_balance(..., random_state=s)` gives identical tail counts,
  p-values and bands for five seeds on laws with continuous covariates at moderate n (on small
  enumerated laws exact ties can flip, so those check the SMDs only).
- Empty-arm witness: on a weighted six-row enumerated law, the all-ones and all-zeros
  treatment vectors give NaN, as in the old code.
- Mutation controls, each failing E1: (a) `clip_f / clip_a` swapped; (b) the `base^2` column
  replaced by `base` (weighted law); (c) rest summed over every arm except the group instead
  of `contrast.rest` (K >= 3, ATT or ATC); (d) the ATE weight on the unclipped score (binding
  clip); (e) the two-arm "total minus arm 1" shortcut (the empty-arm witness). A zero clip
  is refused by the new assertion (its own witness).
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
  `tests/studies/inverse_weight_calibration.py`, recorded `study_module_sha256`, current hash;
  result-neutral). `src/` is not hashed, so the library edit needs no row.
- Longitudinal inverse-weight study: drawn SMDs move at the rounding level; observed SMDs and,
  barring exact ties, tail counts do not.
- PR line: "study moved: none" naming both studies with these reasons; a future regeneration
  would change `w1_smd` in the last bit (about 1e-16).

## Baseline and improvement

Before and after, one thread, warm medians of 3: binary m = 1, 6, 11 at n = 100k and 300k;
binary m = 1 at the cap (n = 1e6 stands for every capped call of that shape); three-arm ATT and
five-arm ATE at n = 300k; the old 700 s cell (n = 5e6, m = 1), which should now switch to
`normal_large`; the default call at n = 100k, p = 100 (normal reference, unchanged).
Improvement threshold: every default call within 1.5 x 30 s on one thread at any n, and the
stated time at least the measured one on the measurement machine.
