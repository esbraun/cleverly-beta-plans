# X80 implementation review, stage A

Verdict: **merge after fixes** (no blocker; the two majors are a stage B design change and a
user-facing convergence gap that needs a decision, not a wrong result).

Diff reviewed: `git diff 197a7f5...c027d16` on `claude/project-thread-0era73` (4 commits), against
plan rev 4 and the 2026-11-29 entry of `progress.md`. Reviewed 2026-11-29.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 2 |
| minor | 3 |
| nit | 4 |

## Verified, no finding

- **Check 1, plan conformance.** Every stage A item of sections 3, 4 and 6 is built: R-d1 and its
  constants deleted, and `ratio_trim` dropped from `refuse_hazard_settings` and its call;
  `trimmed_level_weights`, `bound_implied` (now shared by `Mechanism._trimmed_cumulative`) and
  `path_densities`; `HazardInputs.weight` read by the score, scale, direction, clever covariate,
  `path_weight` and `_cell_fits`; `_with_trims` at every return of `_run_hazard` and at the
  backward pass's return; the hazard branch of `_share_trimmed`; the separable refusal at the
  `resolve_separable` call site; the status reason; the docstrings. G65 and the docs are out of
  scope (stage B and C). Nothing outside the plan changed. The plan's deviations recorded in
  `progress.md` (tests in a new file, a ValueError from `influence()`) are sound.
- **Check 2, correctness, traced.** Shared walk: the hand construction in
  `_hazard_ratio_trim_support.py` is written from the declared mechanisms without calling the
  helper, and it pins the weight at both arms, the records and the direction, on both algorithms
  and both bound pairs. Path engine with a policy at node 2: the future mass
  (`after = prod_{s>k} q_{r,s}`) is right for every k. The slot weight equals the hand weight, and
  the prefix-class sum equals the iterated-mean weight. MTP walk and backward pass: both read
  `mechanism.cumulative(_with_unbounded)` of the regimen plan, which carries the trim.
  `msm=`: same weight array. Cross-fitted block: I ran the held law with estimated logistic
  learners at `n_folds=3` on both algorithms. Hazard and iterated-mean twins have equal
  thresholds and shares, the observed clever weight equals `q / cumulative` of the twin exactly
  (difference 0.0), and the status is trimmed. Truncation replay: it re-enters `_run_hazard` with
  the attached trims, and `test_the_truncation_curve_keeps_the_trim_at_every_point` pins
  reproduction and a trimmed refit at another pair. Signs, the zero-mass guard (never 0/0), the
  owner regimen's `has_policy`, and the lower-only bound on touched policy cells all match plan 2.2.
- **Check 3, tests.** The new files ran with `-n 4`, together with `test_hazard_refusals.py`,
  `test_sweep_coverage.py` and `test_plotting_result_matrix.py`: 1378 passed. The sweep rows
  `-k ltmle_hazard_ratio_trim` in `test_capability_row_sweep.py`: 15 passed. Mutation run on disk
  (the file was copied with its sha256 and restored, hash verified): `trimmed_weights` always
  returning the weights fails both no-op tests (`:411`, `:428`). The in-memory mutation controls
  of plan 4.6 and 4.7 are all present and parametrized.
- **Check 4, docstrings.** The claims in `hazard.py`, `ratio_trim.py`, `LTMLE`/`Targeting`,
  `_with_trims`, `LongitudinalDiagnostics` and the status reason are backed by code or a test.
  The exception is the corrupted math in minor 1.
- **Check 5, project rules.** No compatibility code. `TrimmedWeights` documents its fields under
  Parameters. Nothing depends on the Python version. The 1e-15 and 1e-14 tolerances compare two
  evaluations of the same `expit` arithmetic and `numpy.quantile`'s lerp, which differ by ulps
  only, so they survive library rounding.
- **Check 7, plots and assessment.** The kind `ltmle_hazard_ratio_trim` and the family
  `hazard_ratio_trim` exist, and both gates pass with no new exemption. The `influence()`
  ValueError is the right error. It comes from the generic `supplies_inference` guard
  (`plotting/_diagnostics.py`, the documented `Raises ValueError` of `influence`), the same path
  every withheld status takes, an iterated-mean trimmed fit included. Plan section 6's
  "CapabilityError" line is wrong, and stage C should say ValueError.
- **Check b, the None guard.** `trimmed_weights` returns None only when no cell of any regimen at
  any level or slot is moved. A cap that binds only at an unobserved arm therefore returns the
  weights: the weight changes there, and the status stays `influence_curve`, as pinned by
  `test_a_cap_at_a_counterfactual_arm_only_keeps_the_interval`. The reverse cannot happen,
  because the weight differs from the untrimmed one only on moved cells. Edge case: a touched cell
  whose capped product is zero, because `g` or `c` is exactly 0 at a slot with `q > 0`, keeps
  `q/lower` uncapped. That matches the zero-entry convention of `node_ratio_entries` and cannot
  occur with logistic learners. No finding (see nit 1 for engine coverage).
- **Check c, shared-test edits.** All four are needed. None weakens a check. The R-d1 pin becomes
  a positive check with a nonzero witness (`> 1e-4`) on both algorithms. The X33 hazard case
  carries the shipped `moved > 1e-3` witness over cross-fitted repeats. The sweep kind snapshots
  the verdicts. The plot family adds an EXPECTED row and a dedicated test. The one assertion
  dropped from the old R-d1 test (that the iterated-mean fit keeps `ratio_trim`) is covered
  elsewhere.

## Findings

### Major 1: co-targeted regimens change the trimmed limits, so stage B cannot fit all three regimens at once

- **Where:** `plan.md` section 5, "Regimens" ("All three are targeted in one fit, so the policy
  adds no fit") and "Budget"; `tests/studies/_option_trim_hazard_law.py:76-91`
  (`DECLARED_LIMIT`, "each regimen in its own fit").
- **State.** On the quadrature law LH, with W-blind hazards trimmed at 0.95, the trimmed limit of
  a regimen depends on which other regimens the same fit targets. Each extra regimen adds a
  fluctuation direction at the arms the regimens share, which moves λ*. That is a property of the
  estimator, not a code defect.

  | regimen | targeted alone | targeted jointly |
  | --- | --- | --- |
  | policy, one-step | −0.032968 (declared) | −0.029991 (with always) |
  | never, one-step and iterative | +0.006296 | |
  | never, iterative | | 1.9e−12 (with always and policy) |
  | always, one-step | −0.0428442 (declared) | −0.0428441 (with never), −0.0428443 (with policy) |

  The policy's shift is about 0.38 SD at n = 2,000 (SD ≈ 0.0428/5.5). The always shift exceeds the
  1e−8 tolerance of D1.
- **Fix.** Amend section 5 before the design review. Fit each gated regimen in its own fit, as the
  witness does, so that the D1 limits are the declared ones. Fit never-treat in its own fit too, or
  declare its limits for the set it is fitted with. Re-cost the budget for 2 to 3 times the hazard
  fits per replicate.

### Major 2: a joint one-step trimmed fit of static and policy regimens does not converge, even with correct hazards

- **Where:** `hazard.py` `walk_curve` (`:3835-3850`, a first-order step that only halves), reached
  through `target_regimens(..., trimmed=...)`. The witness docstring says so
  (`test_option_ratio_trim_hazard_witness.py:16-19`).
- **Reproduction.** On the quadrature law, one-step, W-blind, trimmed at 0.95, always + policy +
  never: 20,000 steps, relative score 3.63e−6, 69 s. The trace falls about like 1/k (1e−4 at
  1,000 steps, 9.6e−6 at 10,000), with no floor and no oscillation. In the same setting:

  | fit | steps |
  | --- | --- |
  | untrimmed, joint | 964 |
  | trimmed, always + never | 336 |
  | trimmed, always + policy | 1,928 |
  | trimmed, per-horizon, all three | 5 iterations |

  On a finite sample (n = 2,000, my LH sampler, seed 7), the same three-regimen fit with the
  correct hazard learner and the default tol also fails: 20,000 steps, relative score 9.5e−7, a
  ConvergenceWarning, `converged=False`, 66 s. Untrimmed it converges in 155 steps.
- **Diagnosis.** The cause is not the trimmed weight. The direction, Σ (read from the trimmed D,
  per plan 2.3) and the curves are pinned by hand. The stalled walk drifts toward the limits that
  the converged per-horizon and pairwise fits reach, to within about 1e−5. Untrimmed, the policy
  covariate is exactly 0.7·always + 0.3·never, so its equation is redundant. The trim makes the
  targets nearly collinear instead, and the shipped diagonal-Σ first-order walk crawls on an
  ill-conditioned system. So it is a property of the one-step walk that the trim exposes, and a
  user-facing one: a static and a policy regimen fitted together with `targeting="one_step"` and
  `ratio_trim=` is a G65 composition.
- **Fix (smallest).** The study fits regimens separately (major 1). Stage C documents that a
  one-step trimmed fit of several regimens can stall and that separate fits or `per_horizon`
  avoid it. Add a fast test that pins the current behaviour (a joint fit warns or converges), so
  that a later walk fix shows. A walk change, such as letting `dx` grow after an accepted step or
  using the full Σ metric, is a separate row.

### Minor 1: control characters corrupt the math in `trimmed_level_weights`'s docstring

- **Where:** `src/cleverly/longitudinal/ratio_trim.py:348, 354, 360, 361`. The file holds a literal
  backspace, tab and form feed where `\bar`, `\tilde` and `\frac` were meant, inside an `r"""`
  docstring, so the math renders as `^Har u`, `^Iilde c` and `^Lrac`.
- **Pattern search:** a grep of `src`, `tests` and `docs` for C0 control characters finds this
  file only.
- **Fix:** retype the four lines with the backslash escapes.

### Minor 2: the path engine's trimmed cumulative records are untested

- **Where:** `src/cleverly/longitudinal/hazard.py` `_trimmed_observed`, multinode branch
  (`:4400-4412`).
- **Mutation:** forcing `moved = carried & False & ...` (records fall back to the untrimmed
  observed pair) passes all 84 tests of both new files. I checked the shipped code by hand: on the
  path law at both bound pairs, `cumulative_unbounded` and `cumulative` equal the iterated-mean
  twin's on the at-risk followers, difference 0.0. The code is right and the plan 4.1 claim is
  unpinned.
- **Fix:** in `check_path`, assert `fit.cumulative_unbounded` and `fit.cumulative` against the
  iterated-mean twin on the at-risk followers.

### Minor 3: H17's memory model does not count the trimmed arrays

- **Where:** `ratio_trim.py:899-903` and `hazard.py:2080` (`path_peak`).
- **State.** On the path engine a trimmed fit adds four `(R, n, T, U)` arrays (three float, one
  bool) and per-regimen `carried` copies in the score. That is about 25·R bytes per nTU value
  against the model's 165 + 150·J, while each slot has only one owner, so R−1 of every R planes
  are zeros. With R = 3 and J = 1 the peak rises about 24%, which uses most of the model's
  measured 18-53% headroom. `max_memory_bytes=` can be exceeded.
- **Fix:** on the multinode design store `(n, T, U)` arrays and index the regimen by `owner`, or
  add the term to `path_peak` when `ratio_trim` is set.

### Nit 1: the "bit-identical when nothing moves" claim is tested on two engines only

The shared walk is tested on both algorithms and the path engine on per-horizon. `msm=`, the MTP
walk, the backward pass and one-step on the path engine are not. They are identical by
construction: `msm=` shares the guard, and the MTP walk and backward pass go through
`_trimmed_cumulative`, whose untouched branch is `bound(raw)`. Adding one parametrized case is
cheap.

### Nit 2: the plot matrix pins only a prefix, and the plain reason reads narrow

`test_plotting_result_matrix.py` `EXPECTED["hazard_ratio_trim"]["influence"]` pins only the label
prefix. The dedicated test pins the text. Separately, `plain_reason` of `trimmed_ratio_plugin`
still says "outcome-model error", which is acceptable for hazards but could match the new
`reason`.

### Nit 3: two new helpers lack a Parameters section

`HazardInputs.carried(regimen)` and `weight_observed()` (`hazard.py:773-797`) have no Parameters
section. They are internal and unrendered.

### Nit 4: the plan is wrong about the plot refusal

Plan section 6 says the plots refuse with CapabilityError. The behaviour is the ValueError from
`influence()`. Fix the plan or the stage C docs, not the code.

## Answer to row check a, for stage B

The joint one-step stall is not a defect of the trimmed weight, of Σ or of the direction. The
untrimmed joint fit on the same law converges (964 steps), the per-horizon trimmed joint fit
converges (5 iterations), and the stalled walk drifts toward those limits. It is a conditioning
property of the shipped one-step walk that the trim exposes, and it reaches finite samples with
correct hazards (major 2).

Stage B must fit each gated regimen in its own fit, which fitting alone also requires for a
second reason: the trimmed limits depend on the co-targeted set (major 1). It must also declare
the never-treat limits for the set never-treat is fitted with, and re-cost the budget.

## Remediation, 2026-11-29

The row thread decided the two majors (not reopened here): under `ratio_trim=` each regimen is
targeted by its own walk. Commits on cleverly-tmle `claude/project-thread-0era73`: 63fd51d (per-regimen walks and their witnesses), 225b7e1 (H17 term), 2989a38 (docstring math, plain reason, helper Parameters), 47dd31c (path records, engine no-ops); validation in
`progress.md`.

| finding | verdict | where | note |
| --- | --- | --- | --- |
| Major 1, co-targeted regimens move the trimmed limits | adopted, by the row decision | `estimator.py` `_run_hazard` (split before `pairs`, helpers `_own_slots`, `_own_hazards`); `hazard.py` module docstring; plan 2.2, 2.3, 5 | When the trim moves a weight of some regimen, each regimen is fitted by its own walk on its own copy of the initial hazards (path engine: its own slots by `PathSlots.owner`), both algorithms; MTP regimens already had their own walk. A joint fit's regimen now equals that regimen fitted alone bit for bit (shared walk and path engine, both algorithms), and the review's always/policy/never limits agree jointly and alone at 1e-8 on one quadrature frame. The review's fix (fit each regimen in its own study fit, 2 to 3 times the fits) is not needed: the fit count is unchanged |
| Major 2, the joint one-step trimmed walk stalls | adopted, by the row decision | same | No walk targets the near-collinear static and policy targets together any more. Always + policy + never one-step trimmed converges with no ConvergenceWarning on the quadrature law (W-blind and correct hazards, about 100 steps per walk) and at n = 2,000, seed 7, correct hazards, default tol (64 to 81 steps, 0.6 s). The walk itself is unchanged |
| Major 2, `msm=` | verified, not refused | `test_option_ratio_trim_hazard_witness.py` | `msm=` keeps its joint walk. A trimmed one-step fit with a three-term working model converges without a warning on the quadrature law (W-blind hazards) and at n = 2,000 (correct hazards); on the hand law too. No refusal added |
| Minor 1, control characters in `trimmed_level_weights` | adopted | `ratio_trim.py:348-361` | backslash escapes restored; a C0 grep of `src`, `tests`, `docs` is now empty |
| Minor 2, the path engine's trimmed records untested | adopted | `check_path`; `TestMutationControls.test_untrimmed_path_records_fail_the_slot_hand_check` | both cumulatives against the iterated-mean twin on the at-risk followers at 1e-14, with a moved-cell witness; the review's mutation (`carried & False & ...`) now fails |
| Minor 3, H17 does not count the trimmed arrays | adopted, the second option | `hazard.py` `PATH_TRIM_BYTES` (33 per nTU), `PATH_TRIM_STATE_BYTES` (8 per nTUJ), `path_peak(trimmed=)`, `path_slots`/`_enumerate_paths(trimmed=)`; `_memory_guard.FitCounts.trimmed`; the H17 call sites | Counted from array sizes, not calibrated. With one walk per regimen the trimmed arrays hold one regimen's planes (R = 1 per walk), and the joint (R, n, T, U) arrays are never built on a binding multi-regimen fit, so the review's 25R term becomes 33 plus the regimen's copy of its initial hazards. Measured once (n = 20,000, two nodes, a policy at both nodes plus a static regimen, U = 5): the trimmed fit's traced peak was below the untrimmed fit's on both algorithms. `test_the_path_cap_counts_the_trimmed_arrays` pins the term and that H17 refuses a trimmed fit under a limit between the two predictions |
| Nit 1, the no-op tested on two engines | adopted | `TestTheNoOp.test_every_other_engine_no_op_returns_the_untrimmed_fit` | path engine one-step, MTP walk, backward pass, `msm=`, each with the trims attached and bit-identical estimates and curves |
| Nit 2, plot matrix prefix and the plain reason | adopted | `_inference_status.py` `plain_reason`; `test_plotting_result_matrix.py` | the plain reason names the hazard models; the dedicated plot test pins its full first clause. The EXPECTED row keeps the prefix, the matrix's convention for every ValueError row |
| Nit 3, two helpers without Parameters | adopted | `HazardInputs.carried`, `weight_observed` | Parameters and Returns added |
| Nit 4, the plan's CapabilityError line | adopted | plan rev 5 section 6 | ValueError from the generic withheld-status guard |
| Check 7, the same plan line | adopted | plan rev 5 section 6 | as nit 4 |

Side effects recorded: `tests/studies/_option_trim_hazard_law.py` builds one quadrature frame per
quantile and cause count, cut at every regimen's threshold, so a regimen alone and together read
the same rows. The one-step `DECLARED_LIMIT` values moved by at most 5.1e-8 (the old frames were
cut at the fitted regimen's threshold only; a one-step limit is fixed only to its walk's
tolerance across frames); the per-horizon values moved by under 1e-15. Never-treat's limits are
declared. `limit_fit` records each walk's states by label, and `sample(n, seed)` draws LH.
