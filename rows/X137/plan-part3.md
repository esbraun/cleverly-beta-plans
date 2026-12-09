# X137 part 3: X165-F11 memory at 1M (BlipProjection, StructuralNestedMean, learned regimen, separable)

Rev 2, 2026-12-09, answers [review 1](plan-part3-review-1.md) and replaces rev 1's B1/B2/S1 with
what a prototype measured. Finding: [X165-F11](../../external-review/library-audit-2026-12-06/findings/X165-F11.md)
(evidence `rows/X137/audit-evidence-X165.md`). Attribution at 10k x 100:
`rows/X137/part3/attribution/`. Prototype: tmle `claude/x137-part3` (head 44721e7f).

## Lines (Eric 12-09)

- R0 (100k x 100): 3 GB above data, as today. Every rung: at most 8 designs above data (one
  design = 8 n (width + 1) bytes; width 411 for blip and SNMM, 378 for the 2-node learned regimen).
- 1M x 100 (card cmsg_01SGEzGjUnRawkmyRzYxJfL9JmXhwPR48dCKUCETyfCTtT, 19:18Z): 8 GB plus one widest
  history design, the learner's copy counted like M_train: 3.43 designs at width 411, 3.64 at 378.
- **Blip line: open card cmsg_01SGEzGjUnRawkmyRzYxJfL99eEMCbvS1tjweP6FGwn5Nt.** Recommended:
  8 GB + 2 designs + the records the result returns (the node's own history panel counts as the
  second design, as F5's records rule counts retained records). The alternative keeps 1 design and
  needs blip's recursion to read rows of the full panel instead of per-node sub-panels (a refactor
  after 0.2.11). This plan reaches the recommended line; the ladder judges whichever Eric picks.
- Separable (pooled stack): 8 GB + M_train, M_train from the learner log as in part 2.

Judged on RSS above baseline (`ru_maxrss`), 1M extrapolated linearly from the two largest rungs;
tracemalloc attributes. At R0 the two agree within about 0.3 designs on these routes (measured
12-09; part 2's 4-design gap came from a sampling probe that held frames).

## Prototype result (RSS excess, 100k x 100, L0, one worker; designs)

| route | main | prototype | line |
| --- | ---: | ---: | ---: |
| BlipProjection (default) | 12.6 | 4.62 | 3.43 (card: ~5.3 incl. records under option 0) |
| StructuralNestedMean | 4.68 | 2.62 | 3.43 |
| LTMLE + LearnedRegimen (2 nodes) | 5.8 | 2.71 | 3.64 |

Every route's report is SHA-256 equal to main at 1.5k x 8, 2.5k x 30 (blip with and without
censoring, SNMM, learned 2 and 3 nodes) and 40k x 12 (`/tmp/x137/p3/route_eq*.py`, to be copied to
`rows/X137/part3/eq/`).

Blip's remaining 4.62: validated input 0.86 + node sub-panel H_t (about 1) + learner copy (about 0.9)
+ per-node records and mechanism history (about 1). The node sub-panel is the second design the
card names; without it blip lands about 3.6.

## Changes (bit-identical: same values, same column order, same row order)

**R1. History designs as row sources.** `LongitudinalData.history_rows(t, index)` and
`covariate_rows(t, index)` build `history_design(t)[index]` / `covariate_history(t)[index]` straight
into one preallocated array, a chunk of 8,192 rows at a time from each block, filled with
`nan_to_num` only when the chunk holds a non-finite value (review 3's preallocate-and-fill). Arm
blocks come from one shared generator `_arm_blocks` that `history_design` also uses, so the two
cannot drift. `HistoryRows(data, t, treatment, include_current)` and `CovariateHistoryRows(data, t)`
wrap them as the cross-fit's existing `RowSource` (`shape`, `rows(index)`). Readers converted:
- `sequential._fit_node_regression`: the outcome design is `CovariateHistoryRows` when the node has
  no policy block and no Markov order (policy and Markov designs stay as they are);
- `_retention_factor` and `_categorical_node`: observed and counterfactual mechanism designs;
- `structural._fit_nuisances`: one `_history(data, t)` (a `HistoryRows`, or a constant column when
  the history is empty) for the outcome and every treatment regression of t, replacing
  `_with_constant` (review minor: one function, docstring names both nuisances). No design is bound
  across loop passes, so review 5's two-alive peak is gone by construction; each regression builds
  its own rows, so no learner can see another's input (review 5's sharing risk does not arise).
`history_design(t)` itself now returns `history_rows(t)`, so a full-matrix reader gets the same
bytes without the cached covariate history.

**R2. Prediction in row blocks.** In `_nuisance.cross_fit_companion`, a row source asked for every
row (one fold) is predicted 16,384 rows at a time, and a read-only ndarray design above 16,384 rows
is too (the learner's `owned` copy is then a block, not a design). Predictions are row-wise, so the
concatenation is bitwise (pinned by the equivalence run, and by a unit test per learner family the
X165 routes use).

**B1. Blip node fits drop their sub-panel inside the loop.** Right after `_read_node` and the prefix
stage read node k's fit (`blip.py` fit loop, review 4's placement), the stored fit is a shallow copy
with `data=None`, and the original is released. `BlipProjectionResult.node_fits` is a `NodeFits`
sequence (`Sequence[LongitudinalResult]`): iteration and indexing rebuild a fit's panel from
`result.data.from_node(times[k])` on access, one node at a time, cached per k in a
`WeakValueDictionary` so repeated access to a live fit returns the same object with its
`assessment_cache` (review 4). Pickling drops the cache. Readers that iterate (`assessment.py:6286`,
`validation/_learner_*`, `_weight_*`, `_blip_summary.py:141`, `blip.py` summaries) each rebuild one
panel at a time and drop it; the grep for identity use found none.

**B2. From-node baseline built from the parent's rows.** `from_node` fills H_t with
`_full_history_rows(t, rows)` (R1 on the parent, Markov order dropped as `full_history_design` does),
and subsets a parent whose absorbed covariate blocks are zero-width views, so `subset` does not copy
them first. On the sub-panel, `covariate_history` of the one remaining block returns a read-only view
**only** when that block is float64, C-contiguous and finite (checked in row chunks); any other
block takes the stacking path (review 2 a-c). The view is set read-only in both cache paths.

**L1. Learned regimen.** No route-specific change: R1 and R2 bring it to 2.71 of 3.64. On a miss at
1M the next step is attribution, not a line change (review 6).

**H1. Separable.** Measure M_train on the ladder and judge at 8 GB + M_train; attribution first on a
miss.

## Cost: time

Gathering from several blocks per fold is slower than slicing one cached matrix (about 2x per
gather at 90k x 411). Measured end to end at 100k x 100 with L0: SNMM 95 s vs 54 s on main (it
rebuilds the history per regression: outcome plus each treatment, per fold); blip and learned
times are in `rows/X137/part3/time.md`. L0's learners are light, so this is the worst ratio; with
the default library the fit dominates. The alternative that keeps SNMM's speed (one full design per
t shared by its regressions) costs one design, which the 1M line has no room for. The plan accepts
the time on the merits rule (a fit that fits in memory over one that does not) and states it in the
SNMM and blip docstrings' cost notes.

## Tests (each fails on a named mutation)

- T1 `history_rows`/`covariate_rows` equal `history_design(t)[index]`/`covariate_history(t)[index]`
  bit for bit over: no index, a sorted and an unsorted index, Markov order 1, a categorical with 3+
  levels, a dose node, a mixed node before the first declared node, include_current, a plan
  treatment, NaN and inf in a time-varying block at censored rows, and n not a multiple of 8,192.
  Mutations: skip the fill; fill only the first chunk; drop the Markov window.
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
  n_k x width(t) array of any node (fails on main).
- T6 `NodeFits`: indexing, slices, iteration, `len`, the same object while one is held, a new one
  after release, and `save`/`load` round trip with `node_fits[k].data` rebuilt (review 8).
- T7 SNMM: no two history matrices alive (weakref on the previous t's rows dead while t's are
  built), with a fixed simple learner.
- T8 R2: blocked prediction equals one-call prediction for each learner family on the X165 routes,
  at n = 2 x 16,384 + 17.
- Existing: blip, SNMM, learned, structural, sequential and longitudinal unit tests; the blip and
  SNMM notebooks' slow cells.

## Evidence

1. Equivalence: X165's routes plus censored blip, curve blip, `weights=` blip, Markov-order blip,
   cross-fit and in-sample, and the registered blip and SNMM study slices (the `eq-2bc` runner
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
- If blip's card goes to option 1, blip stays over its line in 0.2.11 and the refactor gets its
  own plan inside X137.

## Order

Plan review 2 (Opus medium) -> tests T1-T8 on the prototype, docstrings -> docs impact,
`nox -s docs` -> implementation review -> equivalence + ladder briefs, design review, runners ->
PR after #1097 and the 2b+2c PR -> close X165-F11.
