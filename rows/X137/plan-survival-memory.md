# X137 part 1: discrete-time survival fit memory (X168-F5)

Rev 2, 2026-12-07

A comparison plan under the
[review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md). It
covers the X137 chokepoints that the audit measured on the survival routes (X168-F5, major,
owner X137): the per-node history copies, the pooled stacks and the hazard walk's working set.
The other X137 chokepoints (sequential baselines, g-formula projections, panel ingestion, Deep
LTMLE padding, history designs at R = 8 on treatment-over-time LTMLE) stay in the row for later
parts; X163's evidence puts LTMLE at 5.8 designs, under the audit's line.

Baseline: cleverly-tmle `main` b8768726. Implementation branch `claude/project-thread-4ejr6p`
(283e5d45 carries A to C, the witnesses and the memory tests). Owner: the X137 thread; reviews
by fresh Opus subagents.

## 0. Evidence

- Audit: [X168-F5](../../external-review/library-audit-2026-12-06/findings/X168-F5.md),
  [X168-F6](../../external-review/library-audit-2026-12-06/findings/X168-F6.md),
  [audit-evidence-X168.md](audit-evidence-X168.md) (on 7fec4e78), and X163's evidence
  (plans branch `claude/project-thread-tv7w2e`, `rows/X137/audit-evidence-X163.md`).
- Baseline on b8768726, X145 harness, X168's route `rows/X168/probes/survival_route.py`,
  `discrete_survival` family, 20 intervals, 100k x 100 (design 80.8 MB), L0, cross-fitted,
  one worker, warm medians of 3 (cells ran beside a profiling process, so times are LOADED and
  read only as a guide; memory is not affected). Memory is the largest of the 3 warm fits, the
  statistic F5 used:

  | cell | peak above data | designs | wall s |
  | --- | --- | --- | --- |
  | iterated mean, node-wise | 0.90 GB | 11.2 | 184 |
  | hazard one step, node-wise | 1.18 GB | 14.6 | 204 |
  | iterated mean, pooled | 7.11 GB | 88.0 | 183 |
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
  The rows are gathered in blocks of 65,536 so the gather holds no second copy. The whole stack
  (`rows(None)`, the single-fold path's predictions) is built into one preallocated array, block
  by block, in the memory order `np.vstack` gives (F when the node design is F-ordered and not
  C-ordered, else C), so it is held once and not twice. Every pooled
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
  (the event sum becomes the denominator; with C-ordered logits, which every shipped constructor
  builds, the quotient is written over `exp(eta)`; with other logits it keeps the shipped
  expression, whose layout differs on the `full` branch; the running products share one buffer),
  so a state costs its arrays and one temporary of their size (measured 4.0 cell-sized arrays
  against 9.0). `direction` evaluates each shipped expression into reused buffers, in the
  shipped order, writing only to arrays it allocated. `walk_curve` holds the start state only as
  its first iterate: `_target` hands it over in a list it empties, so it is released at the
  first accepted step.
- **D (dropped).** Rev 1 proposed sharing equal recursion stores and releasing the stitch's
  fold outputs. The attribution after A to C puts the iterated-mean peak in the inference phase,
  after the stitch, and the stores rev 1 named are result fields read by the validation and
  learner-assessment tools (`regression_target` by `validation/longitudinal.py:1008`), so D
  would save nothing at the peak. The cumulative products are already shared inside a fit
  (`sequential.py:470-497`).
- **E. Memory guard.** X168's F6 fix (cleverly-tmle branch `claude/project-thread-xf4rn5`
  at 4b03d2a7, in review; plans `rows/X168/fixes/F6/plan.md`) adds the pooled term:
  `pooled_phases()` in `_memory_guard.py` returns one (stacks, nodes) pair per phase,
  `pooled_bytes()` prices it from `POOLED = {c0, stack, rows}` (generated from
  `tests/diagnostics/x106_j2d_memory/pooled/constants.json`; fitted c_stack 1.068, c_rows 7.79
  doubles per cell, every cell over-predicted 1.35 to 2.95 times). This PR builds on that branch
  (or on main once it merges): it sets the stack count in `pooled_phases` to what A holds (the
  R + 1 base node designs and one gathered training block when cross-fitted; on one fold the
  training rows and one whole stack at a time), adjusts `pooled_bytes` to match, and models the
  single-fold path separately if one constant cannot fit both (F6's calibration has 9
  single-fold cells of 55). It reruns X168's calibration on the final code (`rows/X168/fixes/
  F6/cal/grid.py OUT fit check`, then `fit.py OUT`), copies `cells.jsonl`, `constants.json` and
  `fit.out`, and updates the pinned counts in `tests/unit/test_longitudinal_memory_guard_pooled.py`.
  The check runs both ways: no calibration cell may be under-predicted, and the ratio of peak to
  prediction is recorded for every pooled and node-wise guard cell before and after. Where B and
  C push a node-wise ratio below the band the calibration had before the change, the node-wise
  constants are refitted on the guard's cells; otherwise the post-change band is recorded as the
  reason to keep them. No cell that completes within 15 GB may be refused at
  `max_memory_bytes` of 15 GB (audit section 4's guard row).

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
| `estimators/_nuisance.py` | `fit_on_rows` reads its rows through `_design_rows`, which calls `rows()` on any design that is not an `ndarray`; `fit_on_rows`'s `design` is typed `Design`, and `Design` gains `StackedRows` |
| `longitudinal/data.py` | `covariate_history` one copy, fit-cached; `_covariate_history` builds it |
| `longitudinal/hazard.py` | `HazardState.__post_init__` and `direction` in place; `_per_survivor_into`; `_target` hands the start state to `walk_curve` |
| `longitudinal/_memory_guard.py` | E, after X168-F6 |
| `tests/unit/test_longitudinal_pooled_censoring.py:159`, `tests/unit/test_keep_learners_longitudinal.py:356` | index `stacked_design(...).rows()` |
| `tests/unit/test_survival_memory.py` | new: witnesses and memory tests (section 4) |

## 4. Tests and equivalence witnesses

The equivalence gate has three layers, each comparing two paths run in the same environment, so
a library version that moves a last digit moves both sides alike (CLAUDE.md, "Tests and
tooling"). No recorded values are committed.

- **Fast suite, `tests/unit/test_survival_memory.py`** (library tier: it imports no study code;
  xdist group none; about 30 s on 2 workers, so it stays inside its shard's budget in
  `tests/ci-budget.json`, checked before the PR):
  - *Fits against the old paths, patched in.* The materialised stack (`stacked_design(...)
    .rows()`), the two-copy history and the shipped `HazardState.__post_init__` and `direction`
    (copied into the test as functions) are patched in, and the fit must equal the shipped fit
    with `==` on every estimate, influence curve, cumulative product and step array: pooled
    iterated mean and hazard, one and two causes, one fold and three; node-wise histories on
    both models; the hazard walk on one and two causes, one fold and three, with `n_iter > 0`.
  - *Same-process reference expressions.* `StackedRows.rows(index)` equals the materialised
    stack's `[index]` and `rows()` equals the stack with equal strides, for C and F node designs,
    shapes `(37, 4)`, `(37, 1)` and `(1, 4)`, random, sorted, empty and edge indices, and a
    gather block smaller than the index. `covariate_history` equals the shipped expression with
    equal contiguity on C and F baselines with NaN and inf fills; inside a fit it is read-only and
    the same object at every node of a baseline-only panel (the sharing itself).
    `HazardState` built from read-only logits, with and without `full`, equals the shipped
    construction in values and strides.
  - *Writes.* The hazard-walk witness runs the shipped `direction` with every state array
    read-only, so a write to an argument raises.
  - *Mutation controls.* A panel with covariates after node 1 reaches `stacked_design` directly
    and must raise the different-designs error. Each memory bound below is paired with a test
    that runs the old path and must breach it.
  - *Memory.* `tracemalloc` peaks with a learner that predicts its training mean, so the peaks
    are the library's arrays and not a learner's: the pooled fit beyond the node-wise fit, on a
    3,000 x 42 panel with 8 nodes, under 1.2 stacks on one fold and three (measured 0.0 to 0.49;
    the old path 2.11 to 4.33); one history build under 2.1 history sizes (1.63; old 2.63);
    one `HazardState` under 4.5 cell-sized arrays (4.0; old 9.0).
- **Shadow run over the existing fixtures** (scratch pytest plugin, not committed; output in the
  PR body and `progress.md`). Every call of `HazardState.__post_init__`, `direction`,
  `covariate_history` and `StackedRows.rows` inside the 40 existing survival, hazard, pooled,
  separable and competing-risk test modules is checked against the shipped expression in values
  and strides, and its inputs are checked unchanged. Those modules carry the branches A to C
  touch that the fast-suite matrix does not: observation weights, trims, MSM per-unit
  coefficients, multinode `prefix_sum`, full, empty and held cells, bounded nodes, time-varying
  covariates on the hazard route, separable effects, clusters, non-converged walks. The plugin
  counts the calls per branch, and a branch with no call is named in the PR as uncovered.
- **Public-API A/B against b8768726**: the review's `ab.py` (one venv, the baseline tree and the
  candidate on `sys.path` in turn), extended with observation weights, clusters, two causes and
  pooled `n_jobs=2`, compared with `np.array_equal(..., equal_nan=True)`; and every harness cell
  of section 5 compares the before and after estimates bit for bit.
- Existing suites that must stay green: `test_hazard_*.py`, `test_hazard_pooled.py`,
  `test_longitudinal_pooled_censoring.py`, `test_keep_learners_longitudinal.py`,
  `test_longitudinal_data.py` (with `test_the_fill_cannot_reach_the_estimate`), `test_*survival*.py`,
  `test_longitudinal_memory_guard*.py`, plus the fast suite in CI.
- History readers that now get a read-only array inside a fit (sweep of `src/` at b8768726):
  `sequential.py:3507` (outcome design, to the learner's `predict` and `fit`), `data.py:3508`,
  `3550`, `3645` (window and frames built from its columns), `riesz/longitudinal.py:236`, `852`
  (`np.asarray`, no copy), `validation/refute.py:1448` (`np.asarray` then `hstack`). None writes
  to it; a learner that wrote to its input would raise rather than corrupt, and scikit-learn's
  `copy_X=False` estimators accept a read-only `X`.

## 5. Measurement (comparison) and studies

- **Cells.** The four R0 cells; the n ladder (10k, 30k, 100k, 300k) and the p ladder (20, 100,
  300) node-wise on both models; pooled at 10k, 30k and 100k on both models, cross-fitted, and
  pooled R0 with `cross_fit=False`; one pooled R0 cell with `n_jobs=4` (worker memory, since A
  changes what crosses the process boundary); the 8-interval pooled hazard (X168-F6's witness).
  X145 harness, X168's route and seeds, L0, warm repeats 3.
- **Protocol.** Before (b8768726) and after (the branch head) run in alternation, cell by cell,
  on one otherwise idle 4-core session. Memory is judged on the largest warm fit (F5's
  statistic), with the warm median beside it. Time: a pilot of the R0 iterated-mean cell, before
  and after twice each, sets the noise; the gate is the after median within 10% of the before
  median, or within twice the pilot's spread when that is larger.
- **Judgement: every cell**, against audit section 4's memory rule (more than 8 designs above
  the input in any ladder fit, or a ladder extrapolation over 8 GB at 1M x 100; pooled over
  3 GB at R0), each cell marked met or breached in the evidence table.
- **Expected after the change**, from the section 0 attribution: B removes about 4 designs from
  the iterated-mean peak and moves it to the inference phase, where the result's per-node
  records (about 6 designs at p = 100, n x T x R arrays) and the bootstrap's 32 MB block remain;
  C removes about 3 of the hazard peak's states and temporaries (traced 15.1 to 11.9 designs at
  10k); A removes 3 to 4 stacks from the pooled peak, leaving the learner's training rows (about
  0.9 x the at-risk share of one stack cross-fitted) beside the node-wise peak.
- **Known residuals, which no analysis-preserving change in this row can remove:**
  1. *The p = 20 rung.* Its peak is the n x T x R part that does not grow with p: the per-node
     records each `RegimenFit` keeps (initial, targeted, pseudo-outcome, regression target,
     clever covariate per node, regimen and horizon), which `result.fits[...].steps` exposes and
     the validation and learner-assessment tools read. At 100k x 20 one design is 16.8 MB, so
     40 such n-vectors per node already pass 8 designs. The row keeps this open as F5's residual
     (a). X137 part 2 ("result records") assesses it: which of those records a result must keep
     whole, which it can keep once where several fits hold equal arrays, and what that costs
     the readers; the audit's p = 20 cell then judges it.
  2. *Pooled at 1M.* The learner's training matrix is n x T x (w + 1) rows times the at-risk and
     training-fold shares: about 9 GB at 1M x 100 with 20 nodes. That is the input the pooled
     estimator gives its learner, not a library copy; shrinking it means fitting in blocks or on a
     subsample, which is a different estimator. A disk-backed `np.memmap` for the gathered rows
     keeps the bits but moves the cost to I/O and the page cache, and is rejected for that
     reason. The guard (E) predicts the training matrix, so such a fit is refused before training
     on a machine without room for it. The row keeps this open as F5's residual (b) and asks
     the next plan review to amend the pooled 1M line to "the node-wise line plus the learner's
     training matrix", which is what an analysis-preserving fit can meet.
  F5 is not reported fixed on the R0 cells alone: the evidence file lists every cell, and the
  finding's disposition names residuals (a) and (b).
- **Rollback.** Each of A, B and C is its own commit; a part whose cell regresses (memory up, an
  estimate changed, or time beyond the gate) is reverted, and the plan is revised with the
  measured result.
- **Studies.** None. The change is result-neutral by construction and by the witnesses, so no
  study reruns (CLAUDE.md, "A refactor is not a reason to regenerate a study"); module hashes in
  manifests are not gated. If `tests/unit/test_study_provenance.py` lists a new module, it joins
  the list.

## 6. Plots and assessment

Unchanged: no estimator, option, target or result field is added or removed; every plot,
refutation, validation and sensitivity operation reads the same results.

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md`, "Memory" and the guard's pooled-hazards
  paragraph F6 adds ("At its peak a phase holds k + 1 stacks"): the pooled fit holds the base
  node designs and one gathered training block, not R + 1 stacks.
- `docs/user-guide/longitudinal-estimators.md`: F6's sentence "Pooling stacks one copy of the
  data per time point for each regimen and treatment level ... 9.8 GB against 1.6 GB" with the
  after figures.
- Check only (no pooled figure or X137 survival entry at b8768726):
  `docs/user-guide/run-time-and-memory.md`, `docs/roadmap.md`.
- `python -m tests.docs_impact --worktree` before the PR.

## 8. Order and dependencies

A to C and the fast-suite witnesses are on the branch. Then the shadow run and the A/B, the
measurement (section 5), the implementation review, then E with X168 (F6) on the final code. One cleverly-tmle PR. X136 ("Cut memory of parallel
nuisance fits") also edits `estimators/_nuisance.py`; this PR touches only `fit_on_rows` and
`_design_rows` there, and syncs with X136's branch if they overlap.

## 9. Open questions

1. Should the pooled fit go further than one training block (a learner that reads the stack by
   index, or fitting in node blocks)? No. The learner needs its training matrix, and fitting in
   blocks is a different estimator. The consequence is residual (b) in section 5.
2. Should histories be held strongly for the fit rather than weakly? Weakly in general: a strong
   hold keeps T distinct histories alive on a design with time-varying covariates, which is the
   X163 LTMLE peak. On a design with no covariate block past node 1 (the F5 survival case) every
   node shares one entry, and holding that one entry strongly would cost one design and remove
   the 1,080 rebuilds. It is decided by measurement: the R0 iterated-mean cell runs with and
   without the strong hold, and the strong hold ships if it cuts the warm wall time by more than
   the gate's noise without raising the peak above data.
