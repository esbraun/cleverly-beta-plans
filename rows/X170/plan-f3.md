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

## 3. Result-neutral speedups (bit-for-bit or float-tolerance identical results)

Each item lands with a test that compares the new path to the old one on the existing fixtures
(estimates, standard errors, influence curves, diagnostics), to 1e-12 relative, and a mutation
witness where a term could vanish at the truth.

- **S1. Final pass on the walk grid.** The switched predictable variation (`engine._Predictable`)
  copies targeted jumps onto the full grid (event and censoring times). Between consecutive walk
  grid times the event hazards are zero, so the cause-specific terms only change at walk grid
  times; the censoring survival `S_c(u-)` at those times is read from the full grid by a gather
  (one index array per arm). Expected saving: G_full / G_walk (about 1.5x on the final pass).
  If a term in the switched variance is not piecewise constant between walk times, S1 keeps
  that term on the full grid and records why.
- **S2. Gathers instead of one-hot matrix products** in the off-grid diagnostic (`_OffGrid`) and in
  point-weight targets: index into the per-unit rows rather than multiply by a one-hot (G x k)
  matrix. Same floats when the one-hot product has exactly one nonzero per column (it does: the
  product with 0.0 and 1.0 is exact).
- **S3. Arm-local score terms.** Where `tilt="factual"` already restricts updates to the factual
  arm, skip the counterfactual arm's blocks in passes whose result they cannot change. Checked
  case by case against the bit-for-bit test; dropped if any differ.

Expected total: about 25 to 40% off the walk at 6k. This does not bring R0 under the audit's
30 min overhead line on one core (projected about 2.5 to 3 h after S1-S3, from 4.2 h). Rejected
halvings (5 of 7 trial passes) are a large share, but changing the step search changes results
and every registered survival study; not for 0.2.11.

## 4. State the cost before the fit (the finding's second route)

- **C1. `planned_fits` note.** `ContinuousSurvivalTMLE._planned_fits` adds one sentence to
  `PlannedFits.notes`: the walk grid size G (from the data, computed before any learner fit,
  as the event-support grid already is), cells per pass `2 J n G`, the pass count bound
  (`1 + LADDER * max_iter + 1`), and a one-core time range from a measured per-cell rate (two
  rates recorded in a module constant with the measurement that set them; the sentence says
  "about"). It names the cheaper options: a binned survival estimator via
  `TimeToEvent(grid=...)` (linear in n at a fixed grid), and `n_jobs` for the walk's blocks.
- **C2. Preview text.** The study preview prints the note (it already prints `PlannedFits.notes`;
  verify).
- **C3. Documents.** Technical reference `continuous-time-survival.md` (Memory and time section):
  the fit grows as n x G, about n^2, with the measured table (6k, 10k, 30k, and R0 once
  re-measured), and the cheaper options. User guide `survival-exact-times.md:56`: the same in one
  paragraph, replacing "a few seconds at 1,000 people" with a growth statement.
- **C4. Card to Eric.** With C1-C3 the audit plan section 4 makes the default's cost information
  rather than a finding. The overhead line (blocker above 30 min) is a separate threshold; the
  finding's own disposition offers the stated-cost route as a fix. Eric decides: accept the
  stated intrinsic cost for 0.2.11 (F3 closes as information after S1-S3 and C1-C3), or hold the
  release for a new fluctuation submodel (a new row after 0.2.11 in either case).

## 5. F4: the default budget

The kept blocks bought no time at 10k and 30k (1 GB budget equal wall). The budget changes how
often a block is rebuilt, never a result (bit-for-bit invariance is already tested across
budgets). Fix: under the default (no `max_memory_bytes`) the resident budget becomes
`min(RESIDENT_SHARE * available, DEFAULT_WALK_CAP)` with `DEFAULT_WALK_CAP = 1 GiB`, sized by
the measured equal-wall cells; an explicit budget is unchanged. The technical reference sentence
"The budget sets how many blocks are kept, so how long the walk runs" is corrected: it says what
was measured (the walk is compute bound; kept blocks save the rebuild of a block, which costs
less than the pass that uses it). The R0 re-measure checks the cap costs no time at R0; if it
does, the plan returns to review with the measured trade-off.

Tests: default budget under a monkeypatched `available_memory` (large value) picks the cap; an
explicit budget overrides it; the memory model's prediction under the default matches the cap.

## 6. Studies

No registered study result moves: S1-S3 are result-neutral (bit-for-bit tests), C1-C3 are text,
F4 changes block retention only. One scale re-measure after the fix, run by a Sonnet runner after
an Opus design review of its brief: R0 (n 100k, p 100, L0, one core) and n 10k/30k, default
budget and `max_memory_bytes=1e9`; plus the skipped runners A (R1) and B (threads, n_jobs 4).
It sets the measured per-cell rate for C1 and the R0 row in C3. Runner C's pre-fix R0, when it
lands, is registered as the before cell.

## 7. Order

1. Minors PR (F1, F2, shared memory helper) merges first.
2. S2, S1, S3 with their tests; F4 cap; C1-C3 text with placeholder measured rows; card to Eric.
3. Re-measure runner; fill the measured rows; implementation review (Opus medium); PR; merge.
