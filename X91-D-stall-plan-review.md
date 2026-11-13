# Review: X91 part D stalled cross-fitted separable targeting (plan rev 1)

Reviewer: independent plan review (statistics and numerical methods), 2026-11-11.
Inputs read: `CLAUDE.md`, `X91-D-stall-plan.md`, `X91-D-design.md` (2a, 3a, R2, R6),
`src/cleverly/longitudinal/separable.py`, `tests/studies/separable_effects*.py`,
`tests/unit/test_separable_effects_law.py`, `x91-d-stall/proto.py` and both result files.
Probes ran on the captured inputs in `/tmp/claude-0/sep/` (scripts in the session scratchpad,
`pin.py`, `swap.py`, `rank.py`, `uphill.py`, `damped.py`, `jacls.py`, `jacw.py`, `roots*.py`). No
repository file was changed.

## Verdict: approve with changes

The fix holds up statistically. Phases 2 and 3 move λ_D only along H_D at a_D and h_Y only along
H_Y at a_Y, so the reported state stays in the factor-wise family, and the prototype numbers I
rechecked from the result files are right: 105 converge, 58 hit the bound, 2 creep toward it,
the largest move is 2.43 SE, and no converged draw moves more than 0.133 SE. Two things must
change before implementation. Section 2's account of the mechanism is partly falsified, and it
feeds a docs claim that is false (findings 1 and 2). Beyond those, the alternatives table leaves
out the one alternative that works (finding 3), and the label rule needs tightening (finding 4).

## Findings

### 1. [blocker] The diagnosis in section 2 is partly falsified. The old phase fails on its step length, not at a degenerate crossing

Evidence (draw 29, captured inputs):

- **The old Newton direction does go downhill at the handover state.** At the walk's end, the
  norm ratios along today's `_newton_direction` are: full step 18.0, half step 5.5, 0.1 step
  0.78, 0.01 step 0.975, 1e-3 step 0.9975. The relative score moves the same way (0.1 step:
  0.78). The plan's claim, from the X91 thread, that the step is "uphill at every fraction down
  to 1e-4" is false at this state. Only the full step fails, and the full step is the only one
  the loop at `separable.py:813-833` ever takes.
- **The covariates do not lose a direction at the stall.** Per block, the SVD of the covariates
  over the 4 (fold, W) groups by 3 nodes is the same at the start, at the walk's end and at the
  root. The smallest nonzero singular value is about 1e-3 relative for D and 2e-3 for Y, and the
  rank per node does not change. Also, the old phase's best state is the walk's end state itself:
  `n_iter` 103 and 1.339e-3 relative in both runs, so no Newton step ever improved on it.
- **The walk barely moves from the start.** The relative score goes from 9.2e-3 to 1.3e-3 in 103
  steps. D cells barely move (0.201 to 0.203, where the root needs 0.286). Only some Y cells at
  nodes 1 and 2 approach their crossing.

A better explanation: a cross-fitted start is far from the root, with logit moves up to 2.
Today's phase is a fixed-point Newton step that approximates the Jacobian by the information at
frozen covariates, −I. It drops the residual times dH/dc term, and that term is large far from
the root. With no step control, the full step overshoots. Phase 2 works because an exact inner
MLE controls the step at frozen covariates, not because it "crosses the swap". This matters for
two reasons: it is the stated basis for rejecting alternatives (finding 3), and it goes into the
docs.

Remedy: rewrite section 2 to say that the root is far away and that the old phase's full steps
are not damped. Keep the saturation count as the reason the root is far: Y nodes 1-2 and D node
3 swap to the other fold's values exactly. Drop the "directions vanish at the crossing" mechanism
for the walk and for the old phase, or support it with a probe at the stalled state. For phase 3
it holds partly: the score Jacobian J is badly conditioned, with singular values down to 1e-8
relative on draw 29 and 1e-10 on split 163, and my line-searched full-Jacobian Newton from the
walk's end stalls at 6e-4 on draw 29, as the plan says.

### 2. [blocker] "Saturated cross-fitted fits end at (nearly) the in-fold empirical hazards" is false for a large share of the cells

Evidence (draw 29, prototype root, each cell's in-fold empirical hazard against its final value):

| block | in-fold empirical hazard reached? |
| --- | --- |
| Y nodes 1-2, D node 3 | yes, exactly (0.0526 → 0.0526, and so on) |
| D nodes 1-2 | no: D a1 k2 g3 empirical 0.326, final 0.359; D a0 k1 g0 0.277 against 0.286 |
| Y node 3 | no: Y a0 k3 g1 empirical 0.535, start 0.304, final 0.272, which moves *away* from it |

On draw 0, 24 of the 48 targeted cells keep a mean residual per row of 0.004 to 0.13. In the
large node-1 cells that is about 1 percentage point of hazard, or 15 events in 1,475 rows. Rank
explains it. Y node 3 is read only by the two relapse t = 3 targets, so its rank is 2 of 4. D
blocks have rank 11 of 12 and Y blocks 10 of 12, and their null directions run across the D node
1-2 cells and the Y node-3 cells. The root non-uniqueness lives in those directions, with weight
on large cells, so it is not a small-cell leftover.

Remedy: in the plan, the docs (section 6) and the study docstring, state what happens cell by
cell. Cells that the covariates span go to their in-fold empirical hazard. Along the 1 to 2 null
directions per block, the state depends on the algorithm's path, and those directions include
large early cells. Do not write "nearly the in-fold hazards".

### 3. [major] The alternatives table leaves out a line search on today's Newton direction, which converges the saturated draws

Evidence: today's `_newton_direction` with Armijo backtracking on the Σ-norm, starting from the
walk's end (`damped.py`):

| input | result |
| --- | --- |
| draw 29 | 2.96e-12 in 13 iterations, 3 s; steps 1/8 at first, full steps at the end (quadratic finish) |
| draw 48 | 1.2e-11 in 11 iterations, 2 s |
| draw 837 | 1.4e-5 (the bound case, as expected) |
| split 163 | stalls at 6.5e-5, steps shrink to 2e-6 |

So split 163 still needs full-Jacobian Newton, but the saturated kind does not need the new
inner solver. The table's "damped iterative TMLE (half steps)" row is a different method:
backtracking takes full steps near the root.

Both phase 2 and the line-searched Newton reach a root of the same equations in the same family,
and neither is preferred to first order. Phase 2 has merits of its own: it is the textbook
iterative TMLE, the likelihood rises monotonically at frozen covariates, and it makes the existing
code comment true.

Remedy: add the row. Run the line-searched Newton on the same 165 + 60 draws, which takes a few
seconds per fit. Choose on the evidence: convergence share, size of the root moves, and code
size. Either way, state the real reason the old phase fails (finding 1). A minimal design would
be: walk, then line-searched Newton at frozen covariates, then full-Jacobian Newton. That keeps
today's phase in a corrected form, which settles the plan's "flagged for review" row with
evidence rather than by preference.

### 4. [major] The `bounds_pinned` rule and text conflict with library convention, and the label misses the two creeping draws

Evidence:

- **The share threshold.** Every other `_classify` in the library (`fluctuation/iterative.py:1192`,
  `fluctuation/one_step.py:360`, `longitudinal/hazard.py:1357`, `mechanism.py:793`) labels
  `bounds_pinned` only when more than 1% of scored rows sit at the bound. Draw 467 has 32 of
  12,342 D rows at the clip, 0.26%. The plan's rule ("a moved factor logit at the clip") is a
  new semantics under the old name.
- **The text.** "check positivity" points the user the wrong way. The cell has no events in its
  own fold's rows (draw 467: node 3, level 1, 32 rows, 0 deaths, start logit −1.46, final
  −7.600). That is the separation case, as the plan itself says. The existing
  `separation_suspected` text ("the logistic MLE within the submodel is at infinity") describes
  it exactly.
- **What remains of the score.** It is not purely that cell's residual. On draw 467, with the
  residual on the clipped rows removed, the relative score falls from 1.1e-5 to 8.3e-7, which is
  still far above `tol`. The solver offsets the pinned residual by moving other cells off their
  solution.
- **The creeping draws.** Draws 837 (logit −7.50 against −7.60) and 3620 are bound cases the
  solver did not finish, but they would read `newton_stalled`.
- **The start state.** The initial state can hold clipped cells from an empty training fold
  (draw 467, group 3, D node 3, level 1, 3,998 unit entries). The rule must read only the
  reported state and only scored rows, as the plan says. Make that explicit.

Remedy: use a rule that reads the data and has a margin. Label a fit pinned (or separated) when
scored rows of a moved logit lie within a declared margin of the clip (for example 1 on the logit
scale, the same margin the study reads), their residuals all push outward (no events at the lower
side, all events at the upper side), and those rows account for most of the final Σ-norm. Use
`separation_suspected`, or rewrite the text so it names a cell with no events in its own rows.
Document that this departs from the 1%-share convention, and why. The plan's choice to label the
fit unconverged is defensible, since it keeps the declared α.

Also put the principled alternative to the user: the *lower* clip does not protect the
covariates. λ_D and h_Y near 0 appear only in numerators and in factors of the form (1 − λ). So
the limit solution λ = 0 for zero-event rows, the logistic MLE at infinity, would solve the score
exactly without knowing the folds. That answers the plan's reason for rejecting it ("the engine
does not know the folds"). Adopting it changes the meaning of the declared α, so it is the
user's decision, not the implementer's.

### 5. [major] Phase 3's numerics: rcond below the accuracy of the differences, a patience rule that never fires, and cost

Evidence:

- **rcond.** J's singular values on split 163 run to 6e-10, 2.4e-10, 8.8e-11 and 4.5e-12
  relative. A forward difference of 1e-6 gives Jacobian errors around 1e-6 relative, so
  `rcond = 1e-10` keeps directions that are mostly noise. From the walk's end, with central
  differences and Σ weighting, rcond 1e-10 reaches 6e-9 on split 163 but not 1e-10. On draw 29,
  rcond 1e-6 gets to 5.9e-5 where 1e-10 gets to 6.2e-4. Convergence to 1e-10 rests on
  directions below the accuracy of the differences.
- **Patience.** Any tiny gain counts as a new best. Draw 467 ran 24 phase-3 steps for
  1.15e-5 → 1.10e-5 (109 s), and the slowest fit took 140 s.
- **Cost.** Each step costs 2M score evaluations, O(M²nT), so a fit with 100 targets costs about
  17 times as much.

Remedy:

- Compute J analytically: J = −I(frozen), which phase 2 already builds, plus the residual times
  dH/dc term, computed by differencing only the covariates or with a Jacobian-vector product. Or
  use Broyden updates seeded with −I. Failing that, use central differences, and set rcond from
  the difference error (about 1e-7 to 1e-8 for central differences).
- Count a step as a new best only when it improves by a set fraction (as `_STALL` does: halve
  within N steps).
- Put a hard cap on each phase, counted against `max_steps` so that `max_iter_reached` keeps
  its meaning.
- Run the pin check after phase 2 and skip phase 3 when the fit is pinned.
- Line search: Newton with an exact Jacobian goes downhill for *any* weighted norm. The
  prototype's "line search blocked convergence" means either an inexact or noisy J or the
  mismatch between unweighted lstsq and the Σ-norm merit. Solve the lstsq in the metric of the
  merit (rows scaled by Σ^{-1/2}). In my probe that alone did not rescue draw 29, so full steps
  with the best state kept are acceptable for phase 3, provided the cap and the patience rule
  above.

### 6. [major] Root non-uniqueness: the handling is acceptable, but the plan should measure a principled tie-breaker and say how large the effect is

There is no first-order reason to prefer one root. Path-dependent TMLE roots are normal, and the
asymptotics need only P_n D* = o_p(n^{-1/2}) plus the remainder conditions at the reported state.
"End of a declared algorithm" is acceptable. A principled tie-breaker does exist, though: among
roots, take the one with the highest likelihood. When every targeted cell is spanned, that is the
in-fold NPMLE, the state where every cell residual is zero. On draw 0 the two algorithms' roots
differ in loss by 0.029, with the *old* root more likely, and their estimates agree to 0.000 SE.
On draw 29 the prototype's root is the more likely by 58.

Remedy: on the 60 converged draws, report the loss of both roots next to the moves of up to
0.13 SE. If one algorithm's root is consistently more likely, cite that as its merit. The docs
should say that the estimate along the null directions depends on the algorithm, by up to about
0.13 SE on this law, and the reason (finding 2).

Theory note, minor: mixing the walk, a bounded number of phase-2 iterations and phase-3 steps
gives a finite composition of finite-dimensional fluctuations of the out-of-fold fit. So the
cross-fitted (CV-TMLE) argument still applies, but only with every phase capped (finding 5).
State that dependence on the cap in the technical reference.

### 7. [minor] The record and API semantics

- `HazardFit.algorithm` stays `"one_step"` (`separable.py:855`) while every cross-fitted fit
  finishes in the iterative or Newton phase.
- The trace mixes phases without markers. Record which phase reached the reported state (a
  `phase` field, or segment indices), and write it to `convergence.csv` so the rerun can check
  the claim that fits the walk converges are unchanged.
- The iterative refusal says Separable "is targeted by the one-step walk over the two hazard
  factors; the per-horizon algorithm ... has no factor-wise form" (`estimator.py:4585-4591`,
  `test_the_per_horizon_algorithm_redirects_to_one_step`). After this change a factor-wise
  iterative TMLE finishes every cross-fitted fit, so the first clause becomes inaccurate. Reword
  it around the per-horizon restart, which is still unbuilt.

### 8. [minor] The tests: the plan is mostly sound, but some cases are missing

Each new phase has a mutation control, and the robustness witnesses are parametrized over the
phases, with the both-wrong control as the nonzero witness. I checked feasibility: draws 29 and 48
reach phase-2 convergence in 6 to 7 outer steps, about 10 s per draw. Add these:

- **Line-search control.** The draw-29 control removes phase 2's exactness. If finding 3's
  line-searched Newton is adopted instead, the control becomes "full steps without the line
  search".
- **Held cells and weights through phases 2 and 3.** A held cell stays ±∞ (the inner MLE's
  offset mask), and `test_observation_weights_equal_duplicated_rows` also passes with handover
  forced (`_STALL = 0`). Phase 2 is the first code to use `inputs.weights` inside a likelihood fit.
- **A second bound fixture.** Add a creeping case, a cell with no events whose logit starts
  within the margin, so finding 4's rule is tested on both sides of the clip. The planned fixture
  (a constructed input with an empty in-fold cell) is feasible and should stay small, because
  phase 3 is the slow part in bound cases.
- **Cost.** A test that phase 3 stops within its cap on the bound fixture.

### 9. [minor] The study plan is right in scope, but tighten the declared reading

- **Scope.** Rerunning only the cross-fitted pilot labels is right. I confirmed that the
  in-sample engine robustness cells converge in the walk alone (6 fits:
  `event_hazard_wrong` and `competing_hazard_wrong`, 13 to 21 steps, with `_NEWTON_PATIENCE = 0`).
  In-sample primary fits start at a root.
- **Make "what moves" explicit.** It is *every* cross-fitted fit (all 60 sampled draws finished
  in the Newton phase), not the 2%.
- **The label rule.** Declare the expected share and the defect-suspect rule in terms of the
  code's label rule (finding 4), not a separate 0.5 margin.
- **A second defect suspect.** Add one: a pinned fit whose pinned rows hold events, which would
  mean the bound is not explained by separation.
- **Record the phase.** Record per fit the phase that converged (finding 7).
- **Failure bound.** The study's `FAILURE_BOUND = 0.01` does not count unconverged fits. Say so
  in the declaration, since 0.7% sits close to it and a reader may conflate the two.

### 10. [minor] Claims I confirmed

From the result files:

- 165 stalled draws: 105 converge, 58 pinned (relative scores 1.4e-10 to 2.3e-5), 2 creepers
  (837 at 1.0e-8, 3620 at 4.6e-9).
- Largest move 2.43 SE.
- All 60 converged draws have a walk-only failure and converge in phase 2, the largest in 22
  outer steps; largest move 0.133 SE.
- Draws 29 and 48 converge in 7 and 6 outer steps.

From probes:

- Blocks span 10 to 11 of 12 fold-cell directions, with one exact zero.
- The start state is the other fold's cell mean, with the fold pairs swapped.
- Full-Jacobian Newton alone stalls on draw 29.
