# X137 part 1: discrete-time survival fit memory (X168-F5)

Rev 1, 2026-12-07

A comparison plan under the
[review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md). It
covers the X137 chokepoints that the audit measured on the survival routes (X168-F5, major,
owner X137): the per-node history copies, the pooled stacks and the hazard walk's working set.
The other X137 chokepoints (sequential baselines, g-formula projections, panel ingestion, Deep
LTMLE padding, history designs at R = 8 on treatment-over-time LTMLE) stay in the row for later
parts; X163's evidence puts LTMLE at 5.8 designs, under the audit's line.

Baseline: cleverly-tmle `main` b8768726. Prototype: branch `claude/project-thread-4ejr6p`
(a91f87c4), which carries parts A to C below.

## 0. Evidence

- Audit: [X168-F5](../../external-review/library-audit-2026-12-06/findings/X168-F5.md),
  [X168-F6](../../external-review/library-audit-2026-12-06/findings/X168-F6.md),
  [audit-evidence-X168.md](audit-evidence-X168.md) (on 7fec4e78), and X163's evidence
  (plans branch `claude/project-thread-tv7w2e`, `rows/X137/audit-evidence-X163.md`).
- Baseline on b8768726, X145 harness, X168's route `rows/X168/probes/survival_route.py`,
  `discrete_survival` family, 20 intervals, 100k x 100 (design 80.8 MB), L0, cross-fitted,
  one worker, warm medians of 3 (cells ran beside a profiling process, so times are LOADED and
  read only as a guide; memory is not affected):

  | cell | peak above data | designs | wall s |
  | --- | --- | --- | --- |
  | iterated mean, node-wise | 0.90 GB | 11.1 | 184 |
  | hazard one step, node-wise | 1.14 GB | 14.2 | 204 |
  | iterated mean, pooled | (running) | | |
  | hazard one step, pooled | (running) | | |

- Attribution: `tracemalloc` snapshots at the traced peak (numpy reports its buffers to it) on
  the same route at 10k and 30k, scratch probe `/tmp/x137/probe/peak3.py` (not committed; it
  groups the live allocations at the peak by their innermost library frame). At 30k x 100,
  iterated mean, node-wise (10.3 designs traced):
  - `LongitudinalData.covariate_history` (`longitudinal/data.py:3432-3447`): two histories live
    at once, each held twice (the `np.hstack` result and the `np.nan_to_num` copy), 4.0 designs,
    plus 0.5 design of `nan_to_num` temporaries. Called 1,080 times per fit
    (X168's profile), always rebuilding the same `[W]` on a baseline-only survival design.
  - The rest is n x T working arrays held by the recursion's records (`sequential.py:5822-5823`
    stitched initial and regression targets, `4657` pseudo-outcomes, `bound` clips, `535`
    cumulative products, `_nuisance.py:1519` out-of-fold predictions): about 6 designs at
    p = 100, flat in p, which is X168's "part flat in p".
  - Hazard one step, node-wise (14.9 designs traced at 30k): the walk's `HazardState`s
    (`hazard.py:1047-1074`) hold four `(n, T, L, J)` arrays each (logits, hazards, survival,
    incidence), three states live (start, current, candidate), and building one allocates five
    more temporaries of that size; `direction` (`hazard.py:2845-2915`) and `_score_parts` add
    per-regimen temporaries of the same size.
  - Pooled (10k): `stacked_design` (`pooled_hazards.py:176-200`) materialises R + 1 full
    `(n T, w + 1)` stacks before the fit (`pooled_hazards.py:260-261`, `hazard.py:1702-1704`;
    on the hazard route the censoring phase holds plans + levels + 1, per X168's F6 plan), and
    `fit_on_rows` copies the training rows out of the observed stack on top of them
    (`_nuisance.py:1714-1716`).

## 1. Scope

Analysis-preserving changes only: every estimate, standard error, influence curve, diagnostic
and saved artifact is bit for bit what b8768726 returns. No learner, fold, bin, grid, draw or
tolerance changes. Nothing is refused that was accepted.

- **A. Pooled stacks by index.** `stacked_design` returns a `StackedRows` that holds one
  `(n, w)` node design and the `(T,)` grid times and builds the rows asked
  (`rows(index)`), as `RowDesign` does for point counterfactual designs
  (`data/causal_data.py:247-327`). The fold loop already reads prediction designs through
  `_design_rows` (`_nuisance.py:1653-1661`); `fit_on_rows` reads its training rows the same way.
  The rows are gathered in blocks of 65,536 so the gather holds no second copy. Every pooled
  node has the same design (`refuse_pooled_designs`, `pooled_hazards.py:67-108`: one held
  treatment, no covariate block past node 1, no Markov window), so one node design stands for
  all of them; the build checks it by comparing the first and last node designs and raises an
  internal error if they differ.
- **B. One history copy, shared.** `covariate_history` builds `np.hstack` once and fills it in
  place (`np.nan_to_num(..., copy=False)`), which keeps `hstack`'s memory order (it follows the
  inputs: an F-ordered baseline gives an F-ordered history, and the learners' last bits depend on
  it; a C-ordered rebuild moved the estimates in the 16th digit in the prototype). Within a fit
  it is shared through `_fit_cache.cached` (weak, read-only, dropped with its last reader),
  keyed by the last node with a non-empty covariate block, so on a baseline-only design every
  node shares one entry. Outside a fit it computes as before.
- **C. The hazard walk's working set.** `HazardState.__post_init__` reuses its arrays in place
  (exp into the hazards, the denominator into the event sum, the running products into one
  buffer), so a state costs its four arrays and at most one temporary of their size.
  `direction` and `_score_parts` do the same with their per-regimen temporaries, each operation
  kept in its shipped order. `walk_curve` keeps the start state alive only while a reader needs
  it.
- **D. Recursion records.** The cross-fitted stitch (`sequential.py:5810-5870`) releases each
  fold's outputs once they are scattered, and stores that are equal by construction share one
  array (`bound` returns its input when nothing is clipped; the raw and bounded cumulative
  products share one array when no bound binds). Each such sharing goes through
  `_fit_cache.frozen`, so a later write raises rather than corrupting a shared value.
- **E. Memory guard.** X168's F6 fix (cleverly-tmle branch `claude/project-thread-xf4rn5`
  at 4b03d2a7, in review; plans `rows/X168/fixes/F6/plan.md`) adds the pooled term:
  `pooled_phases()` in `_memory_guard.py` returns one (stacks, nodes) pair per phase,
  `pooled_bytes()` prices it from `POOLED = {c0, stack, rows}` (generated from
  `tests/diagnostics/x106_j2d_memory/pooled/constants.json`; fitted c_stack 1.068, c_rows 7.79
  doubles per cell, every cell over-predicted 1.35 to 2.95 times). This PR builds on that branch
  (or on main once it merges): it sets the stack count in `pooled_phases` to what A holds (the
  R + 1 base node designs plus one gathered training block, so `k` counts n x (w + 1) designs
  and the gather term is one block of T rows per unit), adjusts `pooled_bytes` if the build
  no longer holds the stacks beside the gather, reruns X168's calibration (`rows/X168/fixes/
  F6/cal/grid.py OUT fit check`, then `fit.py OUT`), copies `cells.jsonl`, `constants.json` and
  `fit.out`, and updates the pinned counts in `tests/unit/test_longitudinal_memory_guard_pooled.py`.
  The guard must still never under-predict a calibration cell. The node-wise family constants
  are refitted on the guard's existing cells only if a node-wise prediction falls below its
  measured peak after B to D.

Out of scope here: wide time-varying histories at R = 8 (LTMLE), the sequential baselines, the
g-formula, panel ingestion and Deep LTMLE; the hazard walk's T^3.9 time (a later part: it is time,
not memory, and X168 has no T ladder).

## 2. Theory

None changes: the arrays are the same numbers in the same memory order, computed by the same
floating-point operations in the same order. The equivalence is checked, not argued (section 4).

## 3. Code

| file | change |
| --- | --- |
| `longitudinal/pooled_hazards.py` | `StackedRows`; `stacked_design` returns it; first/last node check |
| `estimators/_nuisance.py` | `fit_on_rows` and `_design_rows` read any design with `rows()`; `Design` alias gains `StackedRows` through a small protocol |
| `longitudinal/data.py` | `covariate_history` one copy, fit-cached; `_covariate_history` builds it |
| `longitudinal/hazard.py` | `HazardState.__post_init__`, `moved`, `direction`, `_score_parts` in place; `walk_curve` start-state release |
| `longitudinal/sequential.py` | stitch releases fold outputs; shared equal stores |
| `utils/bounds.py` | none (`bound` keeps its contract; the sharing is at the call sites that cache) |
| `longitudinal/_memory_guard.py` | E, after X168-F6 |

## 4. Tests and equivalence witnesses

- **Bit-for-bit estimates.** A new test module `tests/unit/test_survival_memory.py` fits the
  survival routes at small n (iterated mean, hazard one step, hazard iterative, each node-wise
  and pooled; one cause and two causes; with and without censoring; cross-fitted and single
  fold; a bounded hazard node; a trimmed fit) and compares estimates, standard errors, influence
  curves and the curve frame against values recorded on b8768726 with `np.array_equal` (no
  tolerance). The recorded values are written by a script in the test module's docstring and
  committed as a small `.npz`; a library-version rounding change regenerates them under the
  usual rule (CLAUDE.md "Tests and tooling").
- **StackedRows.** For random index sets, single fold (`None`) and an empty index,
  `rows(index)` equals the materialised stack's `[index]` with `np.array_equal` and has its
  flags (C order for an index, `vstack`'s order for `None`), on C- and F-ordered node designs.
  Mutation control: a stack whose node designs differ (a fixture that bypasses
  `refuse_pooled_designs`) raises the internal error.
- **History.** `covariate_history` returns a read-only array inside a fit, equal to the old
  expression with the same flags, on F- and C-ordered baselines, with NaN and inf fills, and
  with time-varying blocks (where entries differ by node). A mutation test writes into it inside
  a fit and expects `ValueError`.
- **Memory regression tests** (tracemalloc, in the fast suite, n small): the pooled fit's traced
  peak is below 1.6 times one stack plus the node-wise peak of the same fit; the node-wise
  iterated-mean and hazard peaks are below fixed design multiples set from the after-change
  measurement with 15% headroom. These guard against a later change rematerialising a stack.
- Existing suites that must stay green: `test_pooled_hazards*.py`, `test_hazard*.py`,
  `test_longitudinal_data.py` (including `test_the_fill_cannot_reach_the_estimate`),
  `test_sequential*.py`, `test_survival*.py`, `test_memory_guard*.py`, plus the fast suite in CI.

## 5. Measurement (comparison) and studies

- Fixtures: the four R0 cells of section 0, plus the n ladder (10k, 30k, 100k, 300k) and the
  p ladder (20, 100, 300) node-wise for both models, and pooled at 10k, 30k, 100k for both
  models; 8-interval pooled hazard (X168-F6's witness cell). Same harness, route, seeds,
  L0, one worker, warm medians of 3, on an otherwise idle 4-core cloud session, before and after
  on the same machine.
- Thresholds, fixed now: node-wise peak above data at R0 at most 8 designs on both models (the
  audit's line); pooled peak above data at R0 at most 3 GB on both models; extrapolated to
  1M x 100 from the 100k and 300k rungs, under 8 GB above data node-wise. No R0 wall-time
  regression beyond 10% (warm medians, idle machine). Estimates bit-identical on every cell
  (the harness records them).
- If a threshold is missed after A to D, the plan is revised with the measured remainder, not
  the threshold.
- Studies: none. The change is result-neutral by construction and by the witnesses, so no
  study reruns (CLAUDE.md, "A refactor is not a reason to regenerate a study"); module hashes in
  manifests are not gated. If `tests/unit/test_study_provenance.py` lists a new module, it joins
  the list.

## 6. Plots and assessment

Unchanged: no estimator, option, target or result field is added or removed; every plot,
refutation, validation and sensitivity operation reads the same results.

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md` "Memory": the pooled fit now holds one
  gathered training block rather than R + 1 stacks (with E).
- `docs/user-guide/run-time-and-memory.md`: the pooled-hazard figure, if it states one.
- The scaling chokepoint list in `docs/roadmap.md` if it names these survival chokepoints.
- `python -m tests.docs_impact` before the PR.

## 8. Order and dependencies

A and B first (largest, done in the prototype), then C, D, the witnesses and memory tests, the
after-measurement, then E with X168 (F6). One cleverly-tmle PR. X136 ("Cut memory of parallel
nuisance fits") also edits `estimators/_nuisance.py`; this PR touches only `fit_on_rows` and
`_design_rows` there, and syncs with X136's branch if they overlap.

## 9. Open questions

1. Should the pooled fit go further than one training block (for example a learner that reads
   the stack by index, or fitting in node blocks)? Recommendation: no. The learner needs its
   training matrix, and fitting in blocks is a different estimator (a different analysis).
2. Should histories be held strongly for the fit (saving the 1,080 rebuilds' time as well) rather
   than weakly? Recommendation: weakly. A strong hold keeps T distinct histories alive on a
   design with time-varying covariates, which is the X163 LTMLE peak; the weak cache shares
   what is live and costs nothing extra.
