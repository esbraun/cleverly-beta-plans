# X91 part D follow-up: stalled cross-fitted separable targeting (plan, rev 2.1)

Owner: cloud thread "Fix stalled separable-effects targeting" (`claude/project-thread-vz3voh`).
Code: `src/cleverly/longitudinal/separable.py` on cleverly-tmle (part D, #585). Study:
`separable-effects` (G49). Branch `claude/project-thread-vz3voh` on cleverly-tmle (base main
56e004d, main merged at 0dfb6ac). The seeded-split test commits de526687 and 1d4d4d02 moved
here; the X91 thread reverted them on its branch (3fe9e2c8). The 0.2.3 freeze has lifted, so the
fix ships in 0.2.4.

Rev 2 answers the Opus medium review (`X91-D-stall-plan-review.md`, approve with changes).
Section 9 maps each finding to its resolution. The code in section 7 is implemented and pushed;
the study waits for the pilot rerun.

## 1. What fails

About 2% of cross-fitted separable fits stop short of `tol = 1e-10` with
`failure="newton_stalled"`: 165 of 8,400 primary draws of `separable-effects` at n = 16,000
(`convergence.csv`), relative scores 6e-4 to 1e-2, every fit's 24 records at once (one joint
walk). The unit law reproduces it at two folds (`_fit(n_folds=2, random_state=163)`, 9.8e-5). No
in-sample fit stalls. Every cross-fitted fit, converged or not, leaves the walk: on 60 converged
draws none converged in the walk alone, so all of them finished in the old one-step Newton phase.

## 2. Root cause

**The root is far from a cross-fitted start, and the old fallback takes undamped full steps.**

Every nuisance in these fits is a saturated cell mean on a binary `W`, three nodes and a
three-level `A`. With two folds a factor at one level (a "block", such as lambda_D at level 0) has
12 free values, one per (fold, W, node) cell. In the study 12 targets move each block (2 regimens
x 2 causes x 3 horizons), and their covariates span 10 or 11 of the 12 directions: exact zeros
come from duplicates (`a0` and `sep10` death at t = 1 both read lambda_D(1 | 0) alone) and from
covariates that vanish (h_Y for a death target at t = 1). What the root does, cell by cell
(draw 29, prototype root against each cell's in-fold empirical hazard):

| block and cells | at the root |
| --- | --- |
| Y nodes 1-2, D node 3 | exactly the cell's own-fold empirical hazard, the start with the folds swapped |
| D nodes 1-2 | not the in-fold hazard (D a1 k2 g3: empirical 0.326, root 0.359) |
| Y node 3 | not the in-fold hazard, and can move away from it (empirical 0.535, start 0.304, root 0.272) |

D blocks have rank 11 of 12 and Y blocks 10 of 12. Y node 3 is read only by the two relapse t = 3
targets. The 1 or 2 null directions per block run across the large node 1-2 D cells and the node-3
Y cells, and the state along them depends on the solver's path. On draw 0, 24 of the 48 targeted
cells keep a mean residual per row of 0.004 to 0.13 at a converged root.

So the root lies up to 2 logits from the start in small node-3 cells (14 to 30 units per fold-cell
at n = 16,000). The walk takes steps of fixed length along a fixed-metric gradient and crawls over
that distance (draw 29: relative score 9.2e-3 to 1.3e-3 in 103 steps, D cells 0.201 to 0.203
where the root needs 0.286), so its 50-step halving rule hands over. The old fallback took one
full Newton step at frozen covariates and then recomputed them. That step approximates the score
Jacobian by minus the information and drops the residual times dH/dc term, which is large far from
the root. Without step control the full step overshoots: on draw 29 the score norm ratio is 18 at
the full step and 0.78 at a tenth of it. Rev 1's "degenerate crossing" account is withdrawn; the
probes did not support it.

Split 163 of the unit law is the other kind. Its blocks carry 6 targets on 12 cells, so they are
not saturated, but nearly collinear targets (score Jacobian singular values down to 1e-10
relative) leave a residual that only the full Jacobian's small directions solve.

A third case: **a cell with no event in its own rows**. When a fold-cell holds no event of its
factor (draw 467: node 3, level 1, 32 rows, 0 deaths), its score is solved only at hazard 0,
outside the bound set by `alpha`. The logit stops at the clip and the fit stops short. Removing the
clipped rows' residuals takes the relative score from 1.1e-5 to 8.3e-7, so the solver also moves
other cells off their solution to offset the pinned residual. This is separation, as in a
logistic fit.

## 3. Does the stall matter statistically?

Yes, for what the fit reports, though not for coverage on this law. Refitting the 165 stalled
draws with the prototype:

| group | draws | rows | coverage before | coverage after | mean abs(move)/SE | 95th pct | max |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all stalled | 165 | 6,765 | 0.9536 | 0.9558 | 0.155 | 0.500 | 2.43 |
| now converged | 105 | 4,305 | 0.9547 | 0.9573 | 0.148 | 0.457 | 1.90 |
| stopped at the bound | 58 | 2,378 | 0.9533 | 0.9546 | 0.166 | 0.565 | 2.43 |

Two more draws (837, 3620) creep toward the bound (837: a logit at -7.50 against the clip at
-7.60). The stalled estimates sit up to 2.4 SE from the solved ones, so they are not the TMLE the
docs describe, and the study docstring's "second-order residual" reading is not borne out. The
mean standardized error is unchanged (-0.008), so the stall cost precision, not coverage.

**Roots are not unique, and the estimate along the null directions depends on the path.** On the
first 60 converged cross-fitted draws, the fixed code converges on all 60 and moves the estimates
by at most 0.13 SE. Path-dependent TMLE roots are normal: the asymptotics need P_n D* =
o_p(n^-1/2) and the remainder conditions at the reported state, which any of these roots meets.
The likelihood is a principled tie-breaker (among roots, the most likely). Measured on 55 of the
converged draws (section 5): the old root is slightly more likely than the new one (median 0.029
in negative log-likelihood over 16,000 units; the new root is the more likely in 12 of 55), and
the two estimates differ by at most 0.110 SE. The difference is negligible against the 0.11 SE, so
the plan does not add a likelihood tie-breaker. The docs state the path dependence and its size.

## 4. The fix

Keep the estimator (the factor-wise submodel, one coefficient per target and factor, all 2M factor
scores solved to `tol`) and fix the solver. `walk_separable` runs three phases and reports the
state with the smallest relative score:

1. **Walk** (unchanged). A fit the walk converges is bit for bit unchanged, which covers every
   in-sample fit (the review confirmed this for the in-sample robustness cells too).
2. **Classical iterative TMLE** (replaces the one-step Newton phase). Freeze the covariates; for
   each factor, maximize its weighted binomial log-likelihood on its own rows over its M
   coefficients, offset by the current logits (Newton-Raphson with step halving on the concave
   loss, minimum-norm least squares for duplicate and zero columns, clipped rows carrying no
   gradient); move the state; recompute the covariates (van der Laan and Rubin 2006). The exact
   inner fit is damped by its own likelihood, which the old full step was not.
3. **Newton on the full score Jacobian** (from the X91 thread's patch). Each of the 2M
   coefficients moves its own factor along its own covariate at its own level; the Jacobian is
   read by central differences of length 1e-6; the step is the minimum-norm least-squares solution
   of `J c = -s` at `rcond = 1e-10`.

**Caps and progress** (review finding 5). Each fallback takes full steps, keeps the best state,
and stops after `_PATIENCE = 6` steps without a fall of the relative score below `_PROGRESS = 0.9`
of the last mark, or at its cap (`_ITERATIVE_STEPS = 30`, `_JACOBIAN_STEPS = 20`). All steps count
against `max_steps`, so `max_iter_reached` keeps its meaning. Phase 3 is skipped when the fit
after phase 2 reads separated (below). On the bound draw 467 the implemented code stops after 58
steps in 50 s, where the prototype ran 24 phase-3 steps for 109 s.

**Phase 3 numerics.** Central differences are accurate to about the square of the step, so the
directions down to `rcond = 1e-10` are not noise. On split 163, from the walk's end: central
differences at rcond 1e-10 reach 6.1e-13 in 3 steps, forward differences 5.9e-13 in 5 steps, and
any rcond of 1e-8 or more, Sigma-weighted or not, floors at 2.4e-10 (1e-7 floors at 3.8e-9).
The root along those directions is what the targets need, so truncating them fails `tol`. An
analytic Jacobian (minus the frozen information plus the residual times dH/dc) would save score
evaluations; it is left for later because phase 3 runs only after phase 2 stops short, which on
the study is rare.

**Failure labels.**

- `cell_separated` (new literal and text): the fit stops short and rows that head for the clip
  carry at least half of the remaining Sigma-norm. A row heads for the clip when its factor logit
  at its observed level is within `_BOUND_MARGIN = 1` of the lower clip with no event, or of the
  upper clip with an event, on that factor's rows. The rule reads only the reported state and
  only scored rows (start states can hold clipped cells from an empty training fold). Text: a
  hazard that the targets move solves its score only at zero or one, because the rows of one cell
  hold no event of that cause (or only events); the bound set by alpha stops the fluctuation
  short, as separation does in a logistic fit. The vocabulary entry says the same in plain words.
- `newton_stalled`: otherwise, text updated to name the iterative and Newton phases.
- `max_iter_reached` and `line_search_exhausted` keep their meaning.

Why a new literal and not `bounds_pinned` or `separation_suspected`: every other `_classify`
labels `bounds_pinned` when more than 1% of scored rows sit at the bound, with the advice "check
positivity", which points the wrong way here (draw 467 has 0.26% of D rows at the clip, and
positivity holds). `separation_suspected` means a running-away epsilon in a one-coefficient
submodel. `bound_excludes_data` belongs to declared `node_bounds`, which separable fits refuse.
The new rule departs from the 1%-share convention on purpose: one small cell can hold the whole
residual. The margin catches the creeping draws (837's logit is 0.10 from the clip).

**The `alpha` question goes to Eric** (decision card posted in the thread, 2026-11-11). The lower
clip does not protect the covariates: lambda_D and h_Y near 0 enter only numerators and factors
(1 - lambda). Letting zero-event rows reach hazard 0 (the logistic MLE at infinity) would solve the
score exactly without knowing the folds. It changes the meaning of the declared `alpha`, so it is
Eric's choice. Recommended and implemented: keep `alpha` and label `cell_separated`.

**Record** (review finding 7). `HazardFit.phase` names the phase that reached the reported state
(`walk`, `iterative` or `jacobian`; None for non-separable fits). `HazardFit.algorithm` stays
`one_step`, the user-facing setting. The trace, norm trace and walk-loss trace hold every phase's
steps up to the reported state; steps of an abandoned tail are dropped.

**Theory.** The reported state is a finite composition of finite-dimensional fluctuations of the
out-of-fold fit (the walk, at most 30 phase-2 updates of M coefficients per factor, at most 20
phase-3 steps), so the cross-fitted argument (Zheng and van der Laan 2011) applies. It needs every
phase capped, and the technical reference says so.

**What the fix preserves.** Each phase moves lambda_D only along `H_D` at `a_D` and h_Y only along
`H_Y` at `a_Y`, so a converged state lies in the factor-wise family and the three-way robustness of
design section 2a holds whichever phase converged it. No change to the estimand, the influence
curve, the variance, the held cells or the shipped hazard engine.

## 5. Alternatives considered

The review asked for a line-searched version of the old phase (Armijo backtracking on the
Sigma-norm, then full-Jacobian Newton) and a choice on the evidence. Both were run on the same
captured inputs: 60 stalled draws and 55 converged draws (prototype labels; `x91-d-stall/`
scripts, `variants.py` in the session scratch).

| | exact iterative TMLE (chosen) | line-searched old Newton | old code |
| --- | --- | --- | --- |
| stalled draws converged | 39 of 60 | 19 of 60 (41 needed phase 3) | 0 |
| the rest | 19 at the bound, 2 creeping | at the bound or stalled | stalled |
| converged draws still converged | 55 of 55 | 42 of 55 | 55 |
| largest move from the old converged root | 0.110 SE | 1.444 SE | |
| where both converge, largest gap between them | 0.164 SE (stalled), 0.086 SE (converged) | | |
| median time per fit | 10.5 s stalled, 8.4 s converged | 43.6 s stalled, 8.9 s converged | |

The line-searched Newton's roots are slightly more likely (median 0.29 to 0.79 in negative
log-likelihood), but it fails more often and, on one converged draw, wanders 1.4 SE from the
root both other solvers agree on. The exact iterative TMLE wins on convergence, stability and
time. It is also the textbook algorithm the old code comment named.

| other alternative | why not |
| --- | --- |
| a line search on the walk, or a smaller `_STALL` | the root is up to 2 logits away; the walk's fixed-metric steps crawl however they are stepped |
| full-Jacobian Newton alone after the walk | fixes split 163 but stalls on the saturated draws (draw 29: line-searched, 6e-4) |
| damped iterative TMLE with half steps | converges linearly; split 163 needs about 40 outer steps for 1e-9 |
| stop at a statistical rule, abs(P_n D*) <= sigma / (sqrt(n) log n) | the stalled scores pass it, but their estimates sit up to 2.4 SE from the solved TMLE; a different default is a different estimator |
| fold-specific fluctuation coefficients | needs new theory (AGENT-BRIEF) |
| drop near-redundant target directions (truncated SVD) | floors at 2.4e-10 on split 163 and leaves those targets' scores unsolved |
| hazard 0 for zero-event rows | changes the meaning of `alpha`; Eric's decision (section 4) |
| a likelihood tie-breaker among roots | the gaps are at most 0.11 SE and the likelihood differences 0.03 nats; not worth a second solve |

## 6. Statistical claims in the docs

- Cell by cell: cells the covariates span go to their own fold's empirical hazard, up to two
  logits from the start; along the 1 or 2 free directions per factor the state depends on the
  path. Never "nearly the in-fold hazards".
- Path dependence: two solvers that both reach `tol` gave estimates up to 0.13 SE apart on 60
  draws.
- The bound case is separation; `alpha` stops it; the fit warns and is kept.
- The cross-fitted argument applies to the capped phases.

## 7. Code, tests and docs (implemented, branch at 2370976)

**Code.** `separable.py`: `_factor_fit` and `_iterative_direction` (phase 2), `_jacobian_direction`
(phase 3), `_separated` (the label rule), the capped phase loop, constants above, module docstring
rewritten. `hazard.py`: `HazardFit.phase`. `fluctuation/iterative.py`: `cell_separated` literal and
text, `newton_stalled` text, the comment on both. `_summary/vocabulary.py`: plain words.
`estimator.py`: the `targeting="iterative"` refusal now says the per-horizon algorithm restarts at
each horizon and does not target the two factors apart (no claim that no factor-wise iterative
form exists); `scope-and-refusals.md` row likewise.

**Tests** (`tests/unit/test_separable_effects_law.py`, 75 pass):

- split 163 converges through phase 3; with phase 3 off it ends `newton_stalled` (mutation
  control);
- study draw 29 converges through phase 2; with phase 2 off it ends `newton_stalled` above 1e-4
  (mutation control);
- split 0 converges, seeded;
- robustness witnesses and the both-wrong control through `walk`, `iterative` and `jacobian`;
- every phase moves each factor only at its own level (nonzero witness: the moved levels change);
- the record describes the reported state after each fallback;
- weights equal duplicated rows through each fallback (the walk held still, because its fixed
  Sigma reads weights as sampling weights);
- a held cell stays held through each fallback;
- `cell_separated` on a constructed input with no death at node 3 for W = 0, A = 0, logit at the
  clip;
- the separation rule on both sides of the margin (0.5 inside, 2 outside);
- phase 3 stops within its cap.

**Study code.** `convergence.csv`, the primary rows, the property rows and the pilot rows carry
`failure` and `phase` (each label once per fit). The pilot can resume from a checkpoint file.

**Docs.** `longitudinal-tmle.md` "Targeting" and the cross-fitted paragraph rewritten per section
6 (the pilot numbers go in after the rerun); `evidence.md` row "in the walk and in the Newton
phase" becomes "through each targeting phase"; `method-evidence/separable-effects.md` regenerated
after the run; prose ledger.

## 8. Study

`separable-effects` reruns under a fresh declaration, with an Opus medium design review first and
a run-only runner.

- **What moves.** Every cross-fitted fit: the primary `cross_fitted` scenario, `dr_mechanism_16k`
  and the cross-fitted calibration cell. In-sample fits are bit for bit unchanged. The declared run
  refits everything, so the in-sample rows reproduce.
- **Pilot.** The three cross-fitted labels (`cross_fitted_16k`, `dr_mechanism_16k`,
  `calibration_cross_fitted_16k`; 9,300 fits) rerun with the fix (queued on the local runner,
  2026-11-11). The sizes are recomputed by the shared rule from the rerun pilot; if the rule gives
  a different `PRIMARY_REPLICATES` or calibration size, the declaration takes it.
- **Declared reading before the run.**
  - Unconverged fits are kept and recorded in `convergence.csv` with `failure` and `phase`. The
    expected share is about 0.7% of cross-fitted fits, by the code's own label rule: almost all
    `cell_separated`, a few `newton_stalled` at relative scores near 1e-8.
  - Defect suspects, diagnosed before registration: a `newton_stalled` fit with a relative score
    above 1e-6; a fit with a factor logit at the clip on rows that hold an event of that cause
    (lower clip) or a row without one (upper clip), which separation does not explain; any in-sample fit that leaves the walk.
  - `FAILURE_BOUND = 0.01` counts fits that raise, not unconverged fits. The declaration says so.
- **Budget.** About 16,800 primary fits plus properties: 25 to 35 core-hours. Local when free.

## 9. Review findings and resolutions

| finding | resolution |
| --- | --- |
| 1 diagnosis | section 2 rewritten: far root, undamped full steps (norm ratio 18 at full step); crossing account withdrawn |
| 2 cell by cell | section 2 table and section 6; docs say spanned cells reach the in-fold hazard and the free directions are path dependent |
| 3 line-searched alternative | run on 115 draws; section 5 table; exact iterative TMLE chosen on convergence, stability and time |
| 4 label rule | `cell_separated` with margin 1 and half the Sigma-norm, reported state and scored rows only, departure from the 1% convention documented; `alpha` vs hazard 0 put to Eric |
| 5 phase 3 numerics | central differences; rcond 1e-10 kept with evidence (truncation floors at 2.4e-10); progress rule 0.9 within 6 steps; caps 30 and 20 counted in `max_steps`; phase 3 skipped when separated; analytic Jacobian deferred |
| 6 non-uniqueness | root likelihoods measured (section 3, 5); docs state path dependence up to 0.13 SE; theory note on caps |
| 7 record and API | `HazardFit.phase`, `phase` in `convergence.csv`; `algorithm` stays `one_step`; refusal reworded |
| 8 tests | weights and held cells through the fallbacks, separation margin both sides, phase-3 cap; the draw-29 control removes phase 2 |
| 9 study | every cross-fitted fit moves; declared reading by the code's label rule; second defect suspect added; phase recorded; `FAILURE_BOUND` note |

## 10. Order

1. Plan review, remediation (done; this revision).
2. Implementation and tests (done, pushed).
3. Pilot rerun (local runner), sizes, declaration, study design review (Opus medium), study run.
4. Docs with the study numbers, prose ledger, `nox -s docs`.
5. Implementation review (Opus medium), remediation.
6. PR on cleverly-tmle; merge on green CI.

## 11. Rev 2.1: what the first pilot rerun found (2026-11-11)

The three cross-fitted pilot labels rerun at f2ff022f (local, 9,300 fits): 99.4% of
`cross_fitted_16k`, 97.7% of `dr_mechanism_16k` and 99.45% of `calibration_cross_fitted_16k`
converged (before: 97.4%, 96.7%, 97.8%). Ten fits ended `newton_stalled` above the 1e-6
defect-suspect line of section 8, so they were diagnosed before declaring.

- **A defect (one fit, calibration 6110, 4.6e-3, reported state from the walk).** The inner fit
  of phase 2 read the clipped likelihood and gave rows at the clip no gradient. An out-of-fold
  start puts a cell at the clip when its training fold had no event there; when that cell's own
  rows hold events (22 rows, 9 deaths), phase 2 could not move it, while an empty neighbour cell
  (20 rows, 0 deaths) ran to the clip. Fix: the inner fit reads the logits without the clip (the
  state's clip still stops an empty cell), and stops on the Newton decrement rather than the loss
  decrease, which falls below the loss's rounding. Witness:
  `test_a_cell_that_starts_at_the_clip_moves_in_when_its_rows_hold_events` (one inner fit takes
  the clipped cell to its empirical hazard; under the clipped likelihood it stays at the clip).
- **A label miss (nine fits, 7e-6 to 1.5e-5).** Each had a cell with no event at the clip. The
  rule of section 4 asked whether removing the heading rows' residuals took half the score away,
  but the solver offsets those residuals by moving other cells, so the rest of the score stayed
  comparable to the whole (draw 674: heading part 97% of the whole, rest 51%). The rule now reads
  `cell_separated` when the heading rows' part has at least half of the whole score's
  Sigma-norm. All nine now read `cell_separated`.

All ten refit as `cell_separated` at 1.6e-5 or less; the earlier captured cases are unchanged in
outcome and two to four times faster (draw 29: 2.0e-12; split 163: 6.0e-13; draws 467 and 837
`cell_separated`). The first pilot's sizes (PRIMARY_REPLICATES 9,200 against 8,400) are not used:
the pilot reruns at a9ea944 and the declaration reads that run.
