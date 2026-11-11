# X91 part D follow-up: stalled cross-fitted separable targeting (plan, rev 1)

Owner: cloud thread "Fix stalled separable-effects targeting" (`claude/project-thread-vz3voh`).
Code: `src/cleverly/longitudinal/separable.py` on cleverly-tmle main (part D, #585). Study:
`separable-effects` (G49). Base: cleverly-tmle main. The seeded-split test commits de526687 and
1d4d4d02 move here; the X91 thread reverted them on its branch (3fe9e2c8). Merge waits for the
0.2.3 freeze (#616) to lift.

## 1. What fails

About 2% of cross-fitted separable fits stop short of `tol = 1e-10` with
`failure="newton_stalled"`: 165 of 8,400 primary draws of `separable-effects` at n = 16,000
(`convergence.csv`), relative scores 6e-4 to 1e-2, every fit's 24 records at once (one joint walk).
The unit law reproduces it at two folds (`tests/unit/test_separable_effects_law.py`, `_fit(n_folds=2,
random_state=163)`, 9.8e-5). No in-sample fit stalls.

Reproduced in this session: split 163 (unit law, M = 18 targets) and study draws 29 and 48
(M = 24), capturing `walk_separable`'s inputs.

## 2. Root cause

**The targets saturate the factor cells, so the scores can only be solved by swapping the two
folds' cell hazards.** Every nuisance in these fits is a saturated cell mean on a binary `W`, three
nodes and a three-level `A`. With two folds every unit's state is one of four `(fold, W)` groups,
so a factor at one level (a "block", for example lambda_D at level 0) has 12 free values: 2 folds
x 2 values of W x 3 nodes. In the study, 12 targets move each block (`a0` and `sep10` move lambda_D
at 0; `a1` and `sep10` move h_Y at 1; and so on: 2 regimens x 2 causes x 3 horizons). Their 12
covariates span 10 to 11 of those 12 directions (the exact zeros are duplicates, such as `a0` and
`sep10` death at t = 1, which both read lambda_D(1 | 0) alone, and covariates that are identically
zero, such as h_Y for a death target at t = 1). So solving the block's scores forces each
`(fold, W, node)` cell to (nearly) its own in-fold empirical hazard. That is design rev 2.1's
saturation (R2), here on the fold-cells.

A cross-fitted start gives each fold the other fold's cell hazard. The in-fold hazard is therefore
the start with the two folds swapped (checked cell by cell on draws 0 and 29: draw 0, which
converges, ends exactly at the swapped values at node 3). Reaching it moves logits by up to 2 in
small node-3 cells (14 to 30 units per fold-cell at n = 16,000), and the path passes where the two
folds' hazards are equal. There the two folds' covariates nearly coincide, the directions that
separate them vanish, and:

- the one-step walk, whose covariates move with the state, slows to a crawl (a gradient flow into
  a degenerate direction), and its 50-step halving rule hands over;
- the Newton phase takes **one** Newton step at the current covariates and then recomputes them.
  Near the crossing that step is not a descent direction once the covariates move (the X91 thread
  found it uphill at every fraction down to 1e-4), so it cycles until the patience runs out. The
  code calls this phase "the classical iterative TMLE", but the classical algorithm solves the
  fluctuation MLE at fixed covariates to convergence before recomputing them; one step is a
  truncation of it;
- Newton on the full score Jacobian (the X91 thread's fallback) cannot cross either: the Jacobian
  columns along the vanishing directions go to zero, so its steps creep (a damped Gauss-Newton run
  on draw 29 lowered the score norm by about 1% per step over 40 steps).

Split 163 of the unit law is the other kind: its blocks `D@1` and `Y@0` carry 6 targets on 12
fold-cells (3 regimens), so they are not saturated, but nearly collinear targets leave the
fixed-covariate Newton cycling near 1e-4. There, Newton on the full score Jacobian converges
quadratically (X91 thread: 4 steps to 5e-12).

**A third case, found while testing the fix: the solution can lie outside the probability bound.**
When a saturated fold-cell holds no events of its factor in its own fold (14 units, 0 deaths at
node 3 on draw 837), its in-fold hazard is 0, so the scores are solved only at
lambda = 0. The factor logit stops at the clip, `logit(1 - alpha)`, and the score that remains is
that cell's residual, about 1e-5 relative. No solver can do better inside the declared bound; this
is the separation case of a logistic fluctuation.

## 3. Does the stall matter statistically?

Yes, for what the fit reports, though not for coverage on this law. Refitting all 165 stalled
draws with the prototype of section 4:

| group | draws | rows | coverage before | coverage after | mean abs(move)/SE | 95th pct | max |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all stalled | 165 | 6,765 | 0.9536 | 0.9558 | 0.155 | 0.500 | 2.43 |
| now converged | 105 | 4,305 | 0.9547 | 0.9573 | 0.148 | 0.457 | 1.90 |
| stopped at the bound | 58 | 2,378 | 0.9533 | 0.9546 | 0.166 | 0.565 | 2.43 |

(2 more draws creep toward the bound without reaching it, section 4.)

**The solution is not unique in saturated cross-fitted fits.** On 60 draws that converge today
(the first 60 converged cross-fitted replicates), the prototype also converges on every one, and
none converges in the walk alone: every cross-fitted fit today finishes in the one-step Newton
phase. Its estimates differ from the committed ones by at most 0.13 SE (largest eight: 0.006 to
0.133). Both states solve every factor score to `tol`, so the score equations have more than one
root in the fluctuation family. The covariates of a block span 10 to 11 of its 12 fold-cell
directions, so the state along the remaining direction depends on the path. No first-order
argument prefers one root; the differences are of the order of the cell-level remainder, which
is not small when node-3 fold-cells hold 14 to 30 units. The plan does not try to choose among
roots: the reported state is the end of a declared algorithm (the walk, then the classical
iterative TMLE, then Newton), and the docs say the solution is path dependent in saturated
cross-fitted fits. The stalled estimates sit
up to 2.4 SE from the solved ones, so the stalled fits are not the TMLE the docs describe, and the
"second-order residual" reading in the study docstring is not borne out at n = 16,000. The mean
standardized error is unchanged (-0.008 before and after), so on this law the stall cost precision
of the reported state, not coverage.

## 4. The fix

Keep the estimator (the factor-wise submodel, one coefficient per target and factor, solving all
2M factor scores to `tol`) and fix the solver. `walk_separable` runs three phases and reports the
state with the smallest relative score, as now:

1. **Walk** (unchanged): the one-step walk until `tol`, the 50-step halving rule, or the shortest
   step. A fit the walk converges is bit for bit unchanged, which covers every in-sample fit.
2. **Iterative TMLE with the exact fluctuation MLE** (replaces the one-step Newton phase). Freeze
   the covariates at the current state; for each factor, maximize that factor's weighted binomial
   log-likelihood on its own rows over its M coefficients, with the current logits as offset
   (Newton-Raphson with step halving on the concave loss; minimum-norm least squares for the
   duplicate and zero covariates; the clip respected); move the state by the fitted coefficients;
   recompute the covariates; repeat. Full steps, best state kept, stop after 6 outer steps without
   a new best. This is the classical iterative TMLE (van der Laan and Rubin 2006; van der Laan and
   Rose 2011, ch. 4) on each factor's logistic submodel. With the covariates frozen, the fold
   directions do not vanish during a step, so one inner solve crosses the swap. Draws 29 and 48
   converge in 6 to 7 outer steps.
3. **Newton on the full score Jacobian** (new, from the X91 thread's patch), from the best state
   when phase 2 stops short: the Jacobian of the 2M scores along each coefficient's own covariate
   (factor-wise, at its own level), by forward differences of length 1e-6; the step is the
   minimum-norm least-squares solution of `J c = -s` (`rcond = 1e-10`); full steps, best state
   kept, stop after 6 steps without a new best. Split 163 converges in 4 steps. The phase costs 2M
   score evaluations per step, so it runs only after phase 2 stops short.

**Failure labels.** A fit that ends short of `tol` reads `failure="bounds_pinned"` when a factor
logit that a target moves sits at the clip in the reported state (the existing literal and text:
"pinned against their [1 - alpha, alpha] bounds ... check positivity"), and `"newton_stalled"`
otherwise, with its text updated to name both phases. `"line_search_exhausted"` and
`"max_iter_reached"` keep their meaning.

**Prototype result** (the 165 stalled study draws, phases as above): 105 converge (to 1e-11 or
less), 58 stop at the bound with relative scores 1.4e-10 to 2.3e-5, and 2 (draws 837 and 3620)
stop at 1e-8 and 5e-9 while a cell's logit approaches the clip (837: -7.50 against -7.60). Those
two read `newton_stalled`. So the share of unconverged cross-fitted fits falls from 2.0% to about
0.7%, every one of them at the probability bound or approaching it, with residual scores four
orders smaller. Median time per stalled fit 10 s, slowest 140 s (bound cases, where phase 3 runs).

**What the fix preserves.**

- Each phase moves lambda_D only along `H_D` at `a_D` and h_Y only along `H_Y` at `a_Y`, one
  coefficient per target and factor, so the reported state lies in the factor-wise submodel family
  and solves each factor's scores apart. The three-way robustness of design section 2a holds for a
  converged fit whichever phase converged it. Section 5 tests this with a witness through each
  phase.
- No change to the estimand, the influence curve, the variance, the held cells, the refusals or the
  shipped hazard engine. In-sample fits and fits the walk converges are bit for bit unchanged.
- Saturated cross-fitted fits end at (nearly) the in-fold empirical hazards in the saturated
  cells. That is what the 98% of fits that converge today already do; the fix makes the other 2%
  do the same. The docs say so in plain words (section 6).

## 5. Alternatives considered

| alternative | why not |
| --- | --- |
| a line search on the walk, or a smaller `_STALL` | the walk's covariates move with the state, so it crawls into the degenerate direction however it is stepped |
| the X91 fallback alone (full-Jacobian Newton after the one-step Newton) | fixes split 163, not the saturated draws: the Jacobian degenerates on the way to the swap (draw 29: 1.3e-3 to 1.3e-3) |
| damped iterative TMLE alone (half steps) | converges on both kinds but linearly; split 163 needs about 40 outer steps for 1e-9 |
| stop at a statistical rule, `abs(P_n D*) <= sigma / (sqrt(n) log n)` | the stalled scores pass it (at most 0.07 SE on draw 29), but the stalled estimates sit up to 2.4 SE from the solved TMLE, and the separable engine reports `tol` like every other engine; a different default would be a different estimator, not a fix |
| fold-specific fluctuation coefficients | a training-fold fluctuation replacing the pooled one needs new theory (AGENT-BRIEF) |
| keep today's one-step Newton phase first and add phases 2 and 3 only after it stalls | leaves the 98% of fits unchanged, but keeps a truncated iterative TMLE that cycles as the first fallback; both reach a root where they converge, and the roots differ by at most 0.13 SE on 60 draws, so cleanliness decides. Flagged for the review |
| drop near-redundant target directions (truncated SVD) | leaves those targets' scores at the fold-difference residual, the same 1e-3 |
| hold an in-fold empty cell at zero | the engine does not know the folds, and a held cell is a data fact on the pooled rows (design R6); the bound case is reported as `bounds_pinned`, the library's convention for a solution outside the declared bound |

## 6. Code, tests and docs

**Code** (`separable.py`): replace `_newton_direction` and its loop with `_factor_mle` (the exact
fluctuation MLE of one factor at frozen covariates) and the phase-2 loop; add `_jacobian_direction`
and the phase-3 loop; patience constants `_ITERATIVE_PATIENCE = 6`, `_JACOBIAN_PATIENCE = 6`; the
record's `trace`, `norm_trace` and `walk_loss_trace` hold every phase's accepted steps up to the
reported state; the failure label rule above; module docstring. `fluctuation/iterative.py`: the
`newton_stalled` text. `_summary/vocabulary.py`: the plain-words entry if it needs to change.

**Tests** (`tests/unit/test_separable_effects_law.py`):

- Convergence from cross-fitted starts, each with a mutation control that fails without the phase
  it needs:
  - split 163 (3 regimens) converges; with phase 3 disabled it ends `newton_stalled`;
  - study draw 29 (`tests.studies.separable_effects.draw_scenario("cross_fitted", 16_000, 29)`,
    the declared fit, about 10 s), where the targets saturate every block, converges in phase 2;
    with phase 2 truncated to one Newton step per covariate update (today's behavior, with phase 3
    after it) it ends short (1.3e-3, X91 thread). The unit law does not give such a case: today's
    code converges on all 40 four-regimen splits scanned (0 to 39), and so does the prototype;
  - split 0 (3 regimens) still converges, seeded (the X91 commits).
- Robustness through each phase: the wrong-lambda_D and wrong-h_Y witnesses and the both-wrong
  control, parametrized over `walk`, `iterative` (handover forced at once, as today's `newton`
  phase) and `jacobian` (phase 2 skipped), each against the truth at 1e-10.
- Factor-wise structure: with regimens `{a0, sep}`, no phase moves lambda_D at level 1 or h_Y at
  level 2 (nonzero witness: the shared-level cells do move). A mutation that adds the Jacobian
  step to every level fails it.
- The record describes the reported state after each phase (extends
  `test_the_newton_record_describes_the_reported_state`).
- `bounds_pinned`: a fixture with a fold-cell that holds no events in its own fold (a constructed
  engine input, not a cross-fitted fit) ends with that label and a logit at the clip.
- `test_separable_effects_design.py::test_the_pilot_reads_each_fits_convergence` keeps reading the
  label; its docstring and the design-test docstrings that cite 2.6% are updated.

**Docs.** `docs/technical-reference/longitudinal-tmle.md` "Targeting" and the cross-fitted
paragraph (the three phases, saturation undoing the folds in saturated cells, the bound case);
`method-evidence/separable-effects.md` regenerated text and its unconverged paragraph;
`evidence.md` row "in the walk and in the Newton phase"; the prose ledger.

## 7. Study

`separable-effects` reruns under a fresh declaration, with an Opus medium design review first and
a run-only runner.

- **What moves.** In-sample primary and the in-sample robustness engine cells: nothing (the walk
  converges). Cross-fitted primary, `dr_mechanism_16k` (cross-fitted) and the cross-fitted
  calibration cell: every fit that does not converge in the walk.
- **Pilot.** The sizing (`PRIMARY_REPLICATES = 8,400`) reads the pilot's lowest cross-fitted
  coverage. Rerun the three cross-fitted pilot labels (`cross_fitted_16k`, `dr_mechanism_16k`,
  `calibration_cross_fitted_16k`; 9,300 fits) with the fix, recompute the sizes by the shared rule,
  and declare from the rerun pilot. If the rule gives a different `PRIMARY_REPLICATES` or
  calibration size, the declaration takes it.
- **Declared reading before the run.** Unconverged fits are kept and recorded in `convergence.csv`
  as now. The expected share is about 0.7% of cross-fitted fits, every one `bounds_pinned` or
  approaching the bound. A cross-fitted fit that ends `newton_stalled` with no logit within 0.5 of
  the clip is a defect suspect to diagnose before registration, not a reporting row.
- **Budget.** About 16,800 primary fits plus the properties and the pilot labels: roughly 25 to
  35 core-hours (stalled fits are slower). Local (16 cores, about 2 h) when the queue is free,
  otherwise a cloud runner (about 8 h on 4 cores).

## 8. Order

1. Plan review (Opus medium), remediation.
2. Implementation with the tests above; targeted tests only in the cloud.
3. Pilot rerun (runner), sizes, declaration, study design review, study run (runner).
4. Implementation review (Opus medium), remediation.
5. PR on cleverly-tmle; merge after the 0.2.3 freeze lifts and CI is green.
