# X170 fix plan: F3 (walk cost) and F4 (default memory budget)

Thread "Fix X170 survival fit-time blocker", implementation phase. Base: cleverly-tmle main
3a651535. Findings: `external-review/library-audit-2026-12-06/findings/X170-F3*.md`, `X170-F4*.md`.
Scope rule (Eric 12-10): only work needed for release 0.2.11.

## 1. What the profile says

Profile at n = 6,000, p = 10, one core, default settings (`/tmp/x170/phase.py`, not committed):

| phase | wall |
| --- | --- |
| nuisance (learners) | 14.4 s |
| walk: initial pass | 3.1 s |
| walk: 7 trial passes (2 accepted steps, 5 rejected halvings) | 2.4 to 4 s each |
| final pass (switched variance on the full grid, 3,518 times; reduced grid 2,291) | 14.5 s, of which predictable variation 11.5 s |
| total | 48.8 s |

Every walk pass costs about 2 J n G cells with G about the count of events before the last target
time (about 0.58 n under the audit's law). So the walk is quadratic in n by construction.

## 2. Can the walk be factored to about n + G per step? No.

The targeted hazard of unit i at grid time t is
`expit(logit h_i(t) + eps * H_i(t))` with the clever covariate
`H_i(t) = g_i^-1 S_c,i(t-)^-1 (F_i(tau) - F_i(t)) / S_i(t)` (cause-specific incidences F,
survival S, censoring survival S_c). Each unit's covariate depends on that unit's own survival
path through every earlier grid time, and the logistic tilt is not separable in (i, t). Even with
a proportional-hazards initial fit (`h_i(t) = 1 - exp(-exp(x_i b) dL0(t))`) the update leaves the
proportional family after one step. The score at a step sums over every (i, t) with t at or
before the target. A factored walk would need a different fluctuation submodel (for example a
universal least-favourable submodel along the baseline hazard only), which is a different
estimator: new theory claims, new studies, outside 0.2.11. The estimand-preserving cost of one
step is therefore about n x G, and the finding's second route applies: the n x G cost belongs to
the estimator, so it is stated up front and the overhead the library adds on top is removed.

## 3. Library overhead to remove (results equal to float rounding)

Review 1 (Opus medium, 12-10, findings below as R1.n) corrected this section.

- **S1. Final pass on the walk grid.** At a time the walk grid drops every cause hazard jump is
  0, so the switched variance term `sum c^2 dl - (sum c dl)^2` is 0 there
  (`_targeting.py:709-741`); the censoring survival `S_c(u-)` at walk-grid times is gathered from
  the full-grid product. Exact in the maths, but the BLAS summation order changes, so results
  match to about 1e-12, not bit for bit (R1.1). Consequences:
  - `tests/unit/test_continuous_survival_blocks.py:306,376` (`np.array_equal` of `predictable`
    against the full-grid dense reference) move to a 1e-12 relative tolerance; the docstring at
    `engine.py:2527-2529` is rewritten; `_continuous_dense_golden` comparisons are checked.
  - NaN propagation is kept: a full-grid dropped time with a non-finite clever covariate gave NaN
    (non-finite times 0). S1 checks the dropped columns for non-finite covariates and falls back
    to the full grid for that block; a witness test pins it.
  - Restricted-mean targets (R1.2): `initial.target_weights` sit on dropped times too
    (`engine.py:2308-2312`). The weights of each run of dropped times are summed onto the
    walk-grid time before it, for `W_q(u)`, the tail sums in `_martingale_block`
    (`_targeting.py:780-797`) and the plug-ins (`_targeting.py:862`). Tests cover point and
    restricted targets, each against the full-grid path.
  - Expected saving: G_full / G_walk on the final pass (1.5x at 6k), about 8% of the fit.
- **S2. Gathers instead of the one-hot product** in the off-grid diagnostic (`_OffGrid`): exact
  for finite values; where a gathered value is non-finite the product's NaN is reproduced (R1.10).
  Saves the 100-column product only; the weights are already on the walk grid.
- **S3 dropped** (R1.3): the default is `tilt="all"`, so a factual-arm skip does nothing for it.
- **S4 (measure first).** A retry with held pairs recomputes every row of a block
  (`_chunked.py:701-725,1110-1114`) though the operations are per unit; only rows holding a low
  pair need it. Count retries on the 6k profile; implement only if they are a material share.

No measured total is claimed until the re-measure. Even optimistic savings leave R0's walk well
above the 30 min overhead line on one core; the step search (5 of 7 trial passes rejected at 6k)
is not touched, since changing it changes results and every registered survival study.

## 4. State the cost before the fit

- **C1. `planned_fits` note.** `_planned_fits` adds one sentence to `PlannedFits.notes`. The walk
  grid is only known after the learners are fitted (`walk_grid` includes every time a fitted
  initial hazard jumps, `engine.py:1936,2019,2671`), so the note states a range (R1.5): from the
  event-support count before the last target (lower bound) to the full grid of distinct times
  (upper bound; reached by a smooth hazard learner). It states cells per pass `2 J n G` at both
  ends, the pass bound (`1 + LADDER * max_iter + 1`), and a one-core time range from the
  measured per-cell rate (module constant with the measurement that set it; worded "about").
- **C2. Cheaper options, stated honestly** (R1.6): a binned survival estimator via
  `TimeToEvent(grid=...)` is linear in n at a fixed grid but targets a binned-time estimand;
  `n_jobs` cuts wall time across the walk's blocks, not CPU time.
- **C3. Preview and documents.** The preview prints the note (verify it prints `notes`).
  Technical reference `continuous-time-survival.md` (Memory and time): the fit grows as n x G,
  about n^2, with the measured table; user guide `survival-exact-times.md:56` says the same in a
  paragraph instead of "a few seconds at 1,000 people".
- **C4. Card to Eric** (R1.6). The stated-cost route of plan section 4 only turns an
  unusable-default class from major into information. The overhead threshold is separate: wall
  minus learner time includes the walk, so F3 stays a blocker after S1-S2 unless the threshold is
  amended. The card offers: (a) a dated threshold amendment in the X137 form ("the TMLE walk's
  intrinsic n x G cost, stated before the fit, counts as estimator cost, not library overhead";
  library overhead is then measured with the walk's per-cell cost at its measured floor), F3
  closing as information once C1-C3 and S1-S2 land; (b) hold 0.2.11 for a new fluctuation
  submodel with linear-cost steps (new theory and studies); (c) ship with F3 open as a known
  blocker. Recommended: (a), since section 2 shows the cost belongs to the estimator and the
  audit README already says intrinsic cost is otherwise not a finding.

## 5. F4: the default budget

The point engine sizes kept blocks in `resident_count` (`_memory.py:1108`, from
`engine.py:2700`), not `resident()`, which is the longitudinal engine's (R1.7); X171-F6 also
edits `_memory.py`, so this lands after X171's change and builds on it.

- Under the default (no `max_memory_bytes`) the point engine's resident budget becomes
  `min(RESIDENT_SHARE * available, cap)`; an explicit budget is unchanged. Where the platform
  reports no available memory, the default uses the cap instead of keeping every block.
- The cap is applied only where it was shown to cost nothing. The 1 GB equal-wall evidence is
  for factored (Cox) sources. For model-calling sources (`calls_model`, `_chunked.py:1370`) every
  rebuild reruns predict over n x G cells and replay grows with accepted steps. The re-measure
  adds one model-calling learner cell at 10k and one `max_iter` larger cell; if either loses
  time, the cap applies to factored sources only and the trade-off is stated.
- The technical reference's sentence "The budget sets how many blocks are kept, so how long the
  walk runs" is corrected to what was measured.
- Tests: default under a monkeypatched large `available_memory` picks the cap; under `None`
  available picks the cap; an explicit budget overrides; the memory model's prediction under
  the default matches.

## 6. Studies

No committed artifact or verdict moves: verdicts are recomputed from committed artifacts, S1
and S2 change switched standard errors only at float rounding (declared result-neutral in the
PR), C1-C3 are text, and F4 changes block retention only. The slow notebook refit check runs if
a tutorial reports switched standard errors. One scale re-measure after the fix, by a Sonnet
runner after an Opus design review of its brief: R0 (n 100k, p 100, L0, one core), n 10k/30k
at the default and `max_memory_bytes=1e9`, a model-calling learner cell at 10k, a larger
`max_iter` cell, plus skipped runners A (R1) and B (threads). Each cell records wall, phase
split, peak RSS against the 3 GB and 12 GB lines, the predicted `peak_bytes`, kept-block count
(zero kept at R0 is reported as such), replay and retry counts, and the walk grid size. It sets
the per-cell rate for C1 and the R0 row in C3. Runner C's pre-fix R0 is registered as the
before cell.

## 7. Order

1. Minors PR (F1, F2, shared memory helper) merges first.
2. Card to Eric (C4). S2, S1 (S4 if measured worthwhile) with their tests; C1-C3 text with
   placeholder measured rows; F4 cap on top of X171-F6.
3. Re-measure runner; fill the measured rows; implementation review (Opus medium); PR; merge.
