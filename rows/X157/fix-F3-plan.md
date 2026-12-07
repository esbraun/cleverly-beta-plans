# X157-F3 fix plan, rev 1: incremental support rows cover only the tilt range their studies measured

Finding: [X157-F3](../../external-review/library-audit-2026-12-06/findings/X157-F3.md) (blocker).
Branch: cleverly-tmle `claude/x157-f3-factor-range` from main `bcaa3232`. Study moved: none.

## Problem

No support key carries the size of an odds tilt, so `Incremental(1000)` matches T23 and reads
`supported`, though every incremental study fits tilts whose factors differ by at most 4. The
clever covariate of a tilt is bounded by the ratio of its largest to its smallest level factor
(`IncrementalSupport.guaranteed`); finite-sample behaviour grows worse with that ratio (smoke at
delta = 1000, weak overlap: coverage 0.875, SE/SD 0.83).

## The measure

The **tilt ratio** of one incremental intervention is max / min of its level factors, with 1 for
every level it leaves alone. Scalar `Incremental(d)` on a binary treatment: max(d, 1/d). A dict
`{"mid": 2, "low": 0.5}` on three levels: 2 / 0.5 = 4. A longitudinal regimen: the largest ratio
over its tilt nodes (static or other nodes add nothing). A fit's tilt ratio is the largest over
the interventions it reports. `Incremental(1.0)` has ratio 1.

## Measured range of each row (study constants, read at main)

| rows | study | factors | ratio |
| --- | --- | --- | --- |
| T15 | canonical-stratified-incremental-msm | 0.5, 1, 2 (`stratified_alternating_law.DELTAS`) | 2 |
| T23 | incremental-interventions | 0.5, 1, 2 (`discrete_law.IPSI_DELTAS`) | 2 |
| T31.incremental | known-treatment-mechanism | 2 (`known_mechanism_law.DELTA`) | 2 |
| T35.* | categorical-incremental | T_a {mid 2, low 0.5}, T_b {low 0.25} | 4 |
| G33.cross_fitted | longitudinal-incremental | 0.5 to 2 per node; `nine_tilts` band on geomspace(0.25, 4) | 4 (band cell); 2 for the others |
| G33.in_sample, .known, .two_nodes | longitudinal-incremental | 0.5, 1, 2 | 2 |
| G34.* | longitudinal-incremental-dropout | 0.5, 1, 2 | 2 |
| G37.* | longitudinal-repeated-ipsi | 0.5, 1, 2 | 2 |
| G43.* | categorical-incremental | T_a, T_b | 4 |
| G44.law_i | longitudinal-repeated-crossfit | `discrete_law_longitudinal_incremental.DELTAS` | 2 |
| mediation incremental rows | mediation-incremental | 0.5, 2 (`_mediation_incremental_law.DELTAS`) | 2 |

G33.cross_fitted takes 4 only if its Wald cells at ratio 2 and its band cell at ratio 4 together
license both kinds at 4; the review decides. Rev 1 proposes 2 for every kind except `band`, which
needs a per-kind limit; if that is out of proportion, the row takes 2 (the conservative reading).

## Mechanism

1. `SupportKey` options gain `tilt_ratio` (a float) on every fit that reports an incremental
   intervention: point keys (`point_key`, from `estimator.incremental`), longitudinal keys (a new
   `tilt_ratio` argument of `longitudinal_key`, computed by its callers from the regimens'
   tilt nodes), and the mediation key.
2. Rows that cover incremental families declare `tilt_ratio` as the measured maximum.
3. `SupportKey.differing_axes` compares `tilt_ratio` as `fit <= row * (1 + 1e-9)` and every other
   option by equality. A fit with a tilt ratio against a row with none, or the reverse, differs
   as today.
4. A fit outside reads `experimental` with the nearest row and the reason "options (tilt_ratio)";
   the row's `limits` gain a sentence naming the measured range ("measured at tilts whose level
   factors differ by at most 2"), so the summary says what was measured.
5. One helper computes the ratio (`interventions/incremental.py`, `tilt_ratio(intervention,
   levels)`), shared by all three keys.

## Tests (witnesses that fail if the gate is removed)

- Point: `Incremental(2.0)` and `Incremental(0.5)` read T23; `Incremental(2.01)` and
  `Incremental(1000.0)` read experimental naming `tilt_ratio`; a mixed fit of 2.0 and 3.0 reads
  experimental. Same pattern for T31.incremental (known g) and T35 (ratio 4 in, 4.01 out).
- Longitudinal: a G37 configuration at 2 in, 2.5 out; a per-node regimen (2, 0.5, 1.5) in; one
  node at 3 out. G43 at 4 in, 5 out.
- Mediation incremental: 2 in, 3 out.
- A deliberate-mutation control: with `differing_axes` comparing `tilt_ratio` by equality, the
  per-node and 0.5 cases flip, which the tests above catch.
- The row-table tests (`tests/unit/test_support_rows*.py`) still find each row's registered
  cells and no two rows matching one fit.

## Docs

`docs/technical-reference/` support pages for incremental rows: the measured range sentence;
the user guide's incremental section says intervals outside the measured range read experimental.
Run `python -m tests.docs_impact`. No study regenerates (a label change only).
