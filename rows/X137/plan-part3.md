# X137 part 3: X165-F11 memory at 1M (BlipProjection, StructuralNestedMean, learned regimen, separable)

Rev 4, 2026-12-09, answers [review 3](plan-part3-review-3.md) by removing R2 and scoping the
finite-flag memo to one fit (rev 3 answered [review 2](plan-part3-review-2.md); rev 2 answered
[review 1](plan-part3-review-1.md) and replaced rev 1's B1/B2/S1 with what a prototype measured). Finding: [X165-F11](../../external-review/library-audit-2026-12-06/findings/X165-F11.md)
(evidence `rows/X137/audit-evidence-X165.md`). Attribution at 10k x 100:
`rows/X137/part3/attribution/`. Prototype: tmle `claude/x137-part3` (head 6e2f1535).

## Lines (Eric 12-09)

- R0 (100k x 100): 3 GB above data, as today. Every rung: at most 8 designs above data (one
  design = 8 n (width + 1) bytes; width 411 for blip and SNMM, 378 for the 2-node learned regimen).
- 1M x 100 (card cmsg_01SGEzGjUnRawkmyRzYxJfL9JmXhwPR48dCKUCETyfCTtT, 19:18Z): 8 GB plus one widest
  history design, the learner's copy counted like M_train: 3.43 designs at width 411, 3.64 at 378.
- **Blip line (Eric 12-09 23:18Z, card cmsg_01SGEzGjUnRawkmyRzYxJfL99eEMCbvS1tjweP6FGwn5Nt):
  8 GB + 2 designs + the records the result returns** (the node's own history panel counts as the
  second design, as F5's records rule counts retained records).
- Separable (pooled stack): 8 GB + M_train, M_train from the learner log as in part 2.

Judged on RSS above baseline (`ru_maxrss`), 1M extrapolated linearly from the two largest rungs;
tracemalloc attributes. At R0 the two agree within about 0.3 designs on these routes (measured
12-09; part 2's 4-design gap came from a sampling probe that held frames).

## Prototype result (RSS excess, 100k x 100, L0, one worker; designs)

| route | main | prototype | line |
| --- | ---: | ---: | ---: |
| BlipProjection (default) | 12.6 | 4.64 | ~5.3 (8 GB + 2 designs + records) |
| StructuralNestedMean | 4.68 | 2.62 | 3.43 |
| LTMLE + LearnedRegimen (2 nodes) | 5.8 | 2.77 | 3.64 |

Every route's numeric report columns (estimates, SEs, bounds; not the stored records) are SHA-256
equal to main at 1.5k x 8, 2.5k x 30 (blip with and without censoring, SNMM, learned 2 and 3 nodes;
10/10) and 40k x 12 (blip, censored blip, SNMM, learned 2 and 3 nodes; 5/5), base and candidate
6e2f1535 both run at one BLAS thread (`rows/X137/part3/eq/rev4/`). Review 3 also found rev 3's
blip and SNMM 40k hashes equal to main's at the default 4 threads, and main repeatable there:
OpenBLAS results depend on the thread count, not on the run. The changes left (R1, B1, B2) only move
where bytes are gathered, never the arithmetic a learner sees, so equality is expected at any fixed
thread count; Evidence 1 runs at one thread and at the study runners' count.

Blip's remaining 4.62: validated input 0.86 + node sub-panel H_t (about 1) + learner copy (about 0.9)
+ per-node records and mechanism history (about 1). The node sub-panel is the second design the
card names; without it blip lands about 3.6.

## Changes (bit-identical: same values, same column order, same row order)

**R1. History designs as row sources.** `LongitudinalData.history_rows(t, index)` and
`covariate_rows(t, index)` build `history_design(t)[index]` / `covariate_history(t)[index]` straight
into one preallocated array, 1,024 rows at a time (`_FILL_ROWS`): each covariate block's rows are
assigned straight into their column span, and `nan_to_num` runs on that span only for a block that
holds a non-finite value. Which blocks are clean (`_finite_covariates()`, scanned in 8,192-row chunks)
is memoised for one fit only: the memo holds a weak reference to the active `_fit_cache` scope and
is reused only while that same scope is active, the scope in which a panel's arrays are already
treated as fixed (`covariate_history` is shared read-only there). Outside a fit every call scans
afresh, so a block written in place between calls is still filled (review 3 #4). SNMM's nuisance
loop now runs inside `fit_cache()` (LTMLE, and so blip's node fits and the learned regimen, already
do). `__getstate__` drops the memo; a process worker therefore rescans once per fit (about 0.34 s at
1M x 411, review 3 #6, stated in the cost note), and threads, which do not inherit the context,
scan per call. Arm blocks come from one shared generator `_arm_blocks` that `history_design` also uses, so
the two cannot drift, and are encoded from the indexed codes only (`index=`), never all n rows
(review 2 #2). The spans' total width must equal `out.shape[1]`, else `RuntimeError` (review 2 #5). `HistoryRows(data, t, treatment, include_current)` and `CovariateHistoryRows(data, t)`
wrap them as the cross-fit's existing `RowSource` (`shape`, `rows(index)`). Readers converted:
- `sequential._fit_node_regression`: the outcome design is `CovariateHistoryRows` when
  `markov_order is None and not plan.has_policy` (`has_policy` is plan-wide: exactly the branch
  where `outcome_design` returns `covariate_history`); policy and Markov designs stay as they are;
- `_retention_factor` and `_categorical_node`: observed and counterfactual mechanism designs;
- `structural._fit_nuisances`: the outcome regression of t reads `_history(data, t)` (a
  `HistoryRows`, or a constant column when the history is empty; unreachable today since a baseline
  is required) and the treatment regressions read `_treatment_design(data, t)`, a thin wrapper over
  `_history` kept as the seam the M2 mutation control patches (`test_structural_nested_mean.py`).
  `_outcome_design`, `_with_constant` and the vestigial `design = None` / `del design` are gone. No
  design is bound across loop passes, so review 5's two-alive peak is gone by construction; each
  regression builds its own rows, so no learner can see another's input.
`history_design(t)` itself now returns `history_rows(t)`, so a full-matrix reader gets the same
bytes without the cached covariate history.

**R2 (removed in rev 4).** Rev 2-3 predicted large designs in row blocks inside
`cross_fit_companion`. Review 3 showed OpenBLAS sends a product with M x N x K <= 1e6 to a
small-matrix kernel, so full 16,384-row blocks still differ in the last bit from one call for narrow
multi-output learners (multinomial logistic at 16 columns, an MLP's output layer). Measured with R2
disabled, no route's peak moves at 100k x 100 (blip 4.62, SNMM 2.62, learned 2.77 vs 2.71 with it):
a single-fold row-source prediction builds a fresh, writeable design that `owned` does not copy, and
it is not at the peak. `_nuisance.py` is back to main's bytes, so the change has no batch dependence
and no reach into EP, collaborative, the LTMLE fit cache or the sensitivity modules.

**B1. Blip node fits drop their sub-panel inside the loop.** Right after `_read_node` and the prefix
stage read node k's fit (`blip.py` fit loop, review 4's placement), the stored fit is a shallow copy
with `data=None`, and the original is released. `BlipProjectionResult.node_fits` is a `NodeFits`
sequence (`Sequence[LongitudinalResult]`): iteration and indexing rebuild a fit's panel from
`result.data.from_node(times[k])` on access, one node at a time, cached per k in a
`WeakValueDictionary` (review 4). Pickling drops the cache. Every rebuilt fit is a `copy.copy` of
the slim fit, so all rebuilds of node k share the slim fit's `AssessmentCache`: it persists across
rebuilds, not only while one is held, and after `assess()` no `LongitudinalData` other than
`result.data` stays alive (review 2 #6). `NodeFits.slim` exposes the records without panels;
readers that never read `.data` use it and pay nothing: `validation/_learner_families.py`
(`blip_history_check`, its `in_sample` reads only `folds`) and `validation/_learner_assessment.py`
(~926) (review 2 #3). Readers that do read `.data` (`assessment.py:6286`, `_weight_*`,
`_blip_summary.py:141`, `blip.py` summaries) rebuild one panel at a time and drop it. Cost per
rebuild: one `from_node` gather of n_k x (width(t) + 1), about 3.3 GB and a few seconds at 1M x 100
for the last node, documented in the `NodeFits` docstring.

**B2. From-node baseline built from the parent's rows.** `from_node` fills H_t with
`_full_history_rows(t, rows)` (R1 on the parent, Markov order dropped as `full_history_design` does),
and subsets a parent whose absorbed covariate blocks are zero-width views, so `subset` does not copy
them first. On the sub-panel, `covariate_history` of the one remaining block returns a read-only view
**only** when that block is float64, C-contiguous and finite (checked in row chunks); any other
block takes the stacking path (review 2 a-c). The view is set read-only in both cache paths.

**L1. Learned regimen.** No route-specific change: R1 brings it to 2.77 of 3.64. On a miss at
1M the next step is attribution, not a line change (review 6).

**H1. Separable.** Measure M_train on the ladder and judge at 8 GB + M_train; attribution first on a
miss.

## Cost: time

Measured end to end at 100k x 100 with L0 ([part3/time.md](part3/time.md)): blip 271 s -> 150 s,
learned 77 s -> 62 s, SNMM ~52 s -> ~77 s. SNMM rebuilds the history per regression (outcome plus
each treatment, per fold: 400 fills) and gathering rows from the validated baseline's F-ordered
layout costs about 2x a fancy index of main's C-ordered stacked history. Review 2's one-call
concatenate into the row chunk and a transposed take were both measured slower on this layout than
the per-block assign kept (fill 68 s -> 55 s). L0's learners are light, so this is the worst ratio;
with the default library the fit dominates. The alternative that keeps SNMM's speed (one full design per
t shared by its regressions) costs one design, which the 1M line has no room for. The plan accepts
the time on the merits rule (a fit that fits in memory over one that does not) and states it in the
SNMM and blip docstrings' cost notes.

## Tests (each fails on a named mutation)

- T1 `history_rows`/`covariate_rows` equal `history_design(t)[index]`/`covariate_history(t)[index]`
  bit for bit over: no index, a sorted and an unsorted index, Markov order 1, a categorical with 3+
  levels, a dose node, a mixed node before the first declared node, include_current, a plan
  treatment, NaN and inf in a time-varying block at censored rows **including rows after 8,192
  under both a sorted and an unsorted index**, and n not a multiple of 8,192 or 1,024.
  Mutations: skip the fill; fill only the first 1,024-row fill chunk; scan only the first 8,192
  rows for finiteness; misalign the flags under a Markov window (`finite[start - 1 : time]`); drop
  the Markov window; width + 1 (must raise, review 2 #5).
- T1c finite memo: outside a fit, write a NaN into a block after one `history_rows` call; the next
  call fills it. Inside one `fit_cache()` scope the memo is reused (scan count 1); a new scope
  rescans. Mutation: memo without the scope check (rev 3's cached property).
- T1b routing witness: a plan with a policy node at 1 and a label node at 2; node 2's outcome
  design equals main's `outcome_design` (with the node-1 policy block). Mutation:
  `not plan.is_policy_node(time)` in place of `not plan.has_policy` (review 2 #4).
- T2 `from_node` baseline equals `full_history_design(t)` of the subset, with censoring (n_k < n),
  Markov order, held arms. Every array field, `weights`, `known_mechanisms` and the names of the
  rebuilt node panel equal the fitted one. Mutations that keep shapes: skip weight renormalisation,
  keep `markov_order`, leave `known_mechanisms` unshifted (review 7).
- T3 single-block view: shares memory and is read-only for a finite C-contiguous block, inside and
  outside a fit cache; a NaN block, an F-ordered block and a column slice of a wider array are
  copied and filled. Mutation: drop the finiteness check.
- T4 in-loop liveness: wrap the blip node fit and assert node k's sub-panel baseline (weakref) is
  dead while node k+1 fits; fails if the slimming moves after the loop (review 7).
- T5 result retention: walking `gc.get_referents` from a finished blip result finds no
  n_k x width(t) array of any node (fails on main). Mutation: store `fit` instead of `_slim(fit)`.
- T6 `NodeFits`: indexing, slices, iteration, `len`, the same object while one is held, a new one
  after release, every rebuild's `assessment_cache` is the slim fit's (`is`), and `save`/`load`
  round trip with `node_fits[k].data` rebuilt. `from_node` call count during `assess()` is pinned
  (the `slim` readers add none). Mutation: `blip_history_check` back on `node_fits`.
- T7 SNMM: no two history matrices alive (weakref on the previous t's rows dead while t's are
  built), with a fixed simple learner. Mutation: restore `_with_constant(history_design)` bound
  across passes.
- T8 (rev 4): `_nuisance.py` equals main's bytes (no test; checked in the implementation review).
- Existing: blip, SNMM, learned, structural, sequential and longitudinal unit tests; the blip and
  SNMM notebooks' slow cells.

## Evidence

1. Equivalence, at one BLAS thread and at the runners' thread count: X165's routes plus censored
   blip, curve blip, `weights=` blip, Markov-order blip, cross-fit and in-sample, a 3-level node
   (multinomial learners on row-source designs), the learned regimen at 3 nodes, and the registered
   blip, SNMM and learned-regimen study slices (the `eq-2bc` runner
   pattern); base tmle main at the branch point, candidate part 3 head; every estimate, SE and
   stored record bitwise.
2. Ladder (one cloud runner, X165 harness, L0, one worker): blip (default, censored, curve), SNMM,
   learned, separable at n 10k, 30k, 100k, 300k (p 100), and p 20 / 300 at 100k; base and
   candidate; RSS and traced side by side; wall time per cell. Pass: R0 under 3 GB, every rung under
   8 designs, 1M extrapolation under its line (blip's per the card).
3. Opus medium study design review of the ladder brief before it runs.

No study regenerates: every change is bitwise (checked by step 1).

## Risks

- A reader that writes into a design it receives would corrupt a later block's rows only if it
  kept a reference across calls; row sources build fresh arrays per call, so no state is shared.
- Weak caching in `NodeFits` means a reader that drops a node fit and re-indexes pays a rebuild
  (about one sub-panel); documented.
- A fit that writes into its own panel's blocks mid-fit would read stale finite flags inside that
  fit; no library code does (review 3 checked), the same assumption the shared `covariate_history`
  already makes.

## Order

Tests T1-T8 on the prototype, docstrings -> docs impact,
`nox -s docs` -> implementation review (Opus medium; it also checks this rev 4's two changes, which only remove
R2 and narrow the memo) -> equivalence + ladder briefs, design review, runners ->
PR after #1097 and the 2b+2c PR -> close X165-F11.
