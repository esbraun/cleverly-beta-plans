# X80 implementation review 2, stage A remediation

Verdict: **merge after fixes** (two minors: one in the declared limit's stated precision and
tolerance, one in the test coverage of the any-regimen switch; the code is correct as traced).

Diff reviewed: `git diff c027d16...47dd31c` on cleverly-tmle `claude/project-thread-0era73`
(4 commits), against plan rev 5 (`d378e18`) and the remediation table of `impl-review.md`.
Reviewed 2026-11-29. Not re-raised (accepted): one walk per regimen under `ratio_trim=` on both
algorithms, the untrimmed and no-op fits on the shared walk, `msm=`'s joint walk, and the point-only
status. Not reported (known): stage B, the G65 rows, stage C docs.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 2 |
| nit | 0 |

## First-review findings

| finding | resolved | checked |
| --- | --- | --- |
| Major 1, co-targeted regimens move the trimmed limits | yes | `_run_hazard` (`estimator.py:4169-4210`) recurses once per regimen with `[plan]`, `_own_slots`, `_own_hazards`. Traced below. `TestTheRegimensApart` (shared walk and path engine, both algorithms) is bit for bit, and the witness's always/policy/never values agree jointly and alone at 1e-8 on one frame |
| Major 2, joint one-step trimmed walk stalls | yes | No joint walk targets the static and policy regimens under a binding trim. `test_the_joint_one_step_fit_converges_on_{the_law,a_sample}` passes. `msm=`: the three-term model converges (tests). I also probed a saturated model (`1, dose, dose², time` over doses 0, 0.7, 1, which spans the three regimen scores as the stalled walk did). It converges with no ConvergenceWarning in 0.5 s on the quadrature law (W-blind) and in 0.3 s at n = 2,000, seed 7 (correct hazards). So the `msm=` convergence claim holds beyond the model the test picked |
| Minor 1, control characters | yes | C0 grep over `src`, `tests`, `docs` (`*.py`, `*.md`) is empty; the math reads `\bar`, `\tilde`, `\frac` |
| Minor 2, path records untested | yes | `check_path` asserts both cumulatives against the iterated-mean twin on the followers at rtol 1e-14, with a moved-cell witness |
| Minor 3, H17 memory | yes | `path_peak(trimmed=True)` adds 33 + 8J per nTU. 33 = three float arrays plus one bool array (one regimen's `TrimmedWeights`) plus the summed score weight. 8J = `_own_hazards`'s fancy-index copy. The model scales by the total U while each walk holds only its U_r, and the joint arrays are built only on a no-op fit. So the term is conservative. Every capped `path_slots` call site (`estimator.py:7226, 7715, 8295`) and `draw_bytes` pass `trimmed` |
| Nit 1, no-op on two engines | yes | `test_every_other_engine_no_op_returns_the_untrimmed_fit` (path one-step, MTP, backward, `msm=`) |
| Nit 2, plain reason | yes | `_inference_status.py:729-733` |
| Nit 3, helper Parameters | yes | `hazard.py:791-813` |
| Nit 4 and check 7, plan CapabilityError line | yes | plan rev 5 section 6 |

## Traced, no finding

- **Each regimen reads only its own slots.** Held design: `owner is None`, so every regimen gets
  all levels and the shared `initial`. Nothing mutates it in place: alone and joint are bit-equal.
  Path engine: `_enumerate_paths` appends each regimen's paths contiguously in regimen order, so
  `levels[owner == r]` is in the order `path_slots(data, [plan])` builds inside the recursion
  (`hazard_inputs`, `trimmed_weights`). `initial.hazards[:, :, slots, :]` matches the documented
  `(n, T, U, J)`, and `observed` is `(n, T, J)` and kept. `slots` is empty because no MTP regimen
  enters this branch. MTP is refused on a multi-node design (`hazard.py:4901-4908`), so the
  recursion of the MTP branch (`estimator.py:4223`) runs on a held design only, where its shared
  static regimens take the new branch with `levels` aligned.
- **One branch for every caller.** `LTMLE.fit` and the cross-fitted block (folds go to
  `fit_hazards`, the pooled mechanism to `_run_hazard`) call `_run_hazard` at `:8148`.
  `_refit_bound` calls it at `:12303`, and so does the truncation replay, which goes through
  `_refit_bound`. The backward pass was already per regimen. The switch does not depend on
  `g_bounds`: `moved` is touched and `P_k > 0`, both from the unbounded mechanism
  (`ratio_trim.py:399-434`). So a replay at any bound pair takes the fit's branch.
  `test_the_truncation_curve_keeps_the_trim_at_every_point` and the bootstrap test run
  multi-regimen binding fits through these callers.
- **Assembly.** The recursion's fits already carry `_with_trims`, and report order is
  regimen-outer, as before. Contrasts are differences of the per-regimen fits (`check_apart`,
  1e-15). The status reads the mechanism's trims, unchanged.
- **Untrimmed and no-op bit identity.** With no trim, `mechanism.ratio_trims` is empty and the
  gate is skipped. On a no-op fit, every per-regimen `trimmed_weights` is `None` exactly when the
  joint one is (the same cells, per regimen), and the gate's calls are pure. So the code falls
  through to the shipped path with `trimmed=None`.
- **Study helper frame.** `limit_fit` cuts one frame per quantile and cause count at every
  regimen's threshold in `MASS`, whatever the setting fits. So a regimen alone and in the joint
  fit read the same rows. `state(horizon, regimen)` picks that regimen's own walk, and
  `hazard_remainder` indexes the state by arm, not regimen, so it is right on a one-regimen
  state.
- **Tests.** `test_longitudinal_ratio_trim_hazard.py`, `test_option_ratio_trim_hazard_witness.py`
  and `test_longitudinal_memory_guard.py` at `-n 4`: 258 passed.
- **Mutation controls, on disk.** Each run copied `estimator.py` outside the repo with its sha256,
  then restored it, verified the hash (OK) and checked that `git status` was clean.
  - M2: drop `and msm is None` from the gate, so `msm=` splits. This fails 4 tests:
    `[msm]` records, `[msm]` engine, and both `msm=` convergence tests.
  - M1: `any(` to `all(`. See minor 2.

## Findings

### Minor 1: the one-step declared limit is fixed by the step size, not the tolerance; 1e-8 is a byte-reproduction check

- **Where:** `tests/studies/_option_trim_hazard_law.py:79-80` ("a one-step value is fixed to
  its walk's tolerance, about 5e-8"). Also plan rev 5 section 5 (`plan.md:400-403`), and
  `test_option_ratio_trim_hazard_witness.py:80, 177`, which compare a one-step value with
  `DECLARED_LIMIT` at `EXACT = 1e-8`. Plan section 5 D1 also reproduces the declared limit at
  1e-8, and "A failure is a defect".
- **Failing input.** The one-step, W-blind, trimmed, one-cause `limit_fit` of each regimen
  alone, varying one setting at a time. The table shows the value minus `DECLARED_LIMIT`.

  | change | always | policy |
  | --- | --- | --- |
  | none | 0 | 0 |
  | `TOL` 1e-10 to 1e-13 | +2.3e-10 | -2.6e-10 |
  | 60 quadrature nodes | -4.1e-10 | -5.6e-11 |
  | `STEP_SIZE` 3e-3 | -4.4e-8 | -1.5e-8 |
  | `STEP_SIZE` 2e-3 | -4.7e-8 | -3.0e-8 |
  | `STEP_SIZE` 1e-3 | -6.4e-8 | -4.9e-8 |
  | `STEP_SIZE` 1e-4 | -8.4e-8 | -6.6e-8 |

  `STEP_SIZE` 2e-2 and 5e-3 equal the declared value exactly. Every walk converged.
- **Reading.** With W-blind hazards the trimmed score equations have a set of solutions, and the
  one-step walk stops at the point its discretized path reaches. The reported value is therefore
  a property of the step size and the step-halving history. As the step goes to 0 it moves
  steadily toward a value about 7e-8 to 9e-8 below the declared one. The tolerance and the
  quadrature are far below that. The 5.1e-8 move between the old and new frames is the same
  effect: a different frame changed the step history. The size is far below the 0.008 SD
  scale, so no evidence changes. But at 1e-8 the declared-value check passes only while the
  frame, the step size and the walk's step decisions reproduce byte for byte. A later
  result-neutral change, such as a different frame cut or a step-search refactor, would fail
  the witness and D1. D1 would then report a defect that is not one. Changing the walk
  tolerance in the witness would not help, because tolerance moves the value by 2e-10.
- **Smallest fix.** Compare one-step values with `DECLARED_LIMIT` at 2e-7, which is more than
  twice the step-to-zero spread and the frame move. Do this in the witness (`:80`, `:177`) and
  in D1 (plan section 5). Keep 1e-8 for the per-horizon values, the remainder identity and the
  alone-versus-joint identity, because each of those compares two readings of one targeted
  state. Reword the helper comment and plan 5 to "fixed to the walk's step discretization
  (`STEP_SIZE = 1e-2`), about 1e-7". The alternative is to keep 1e-8 and state that D1 is a
  reproduction at `STEP_SIZE`, `TOL` and the declared frame. If you take it, D1's "a failure is a
  defect" must exclude a frame or step-search change.

### Minor 2: the any-regimen switch is unpinned; `any` to `all` survives every walk check

- **Where:** `estimator.py:4184` (`if any(trimmed_weights(data, [plan], ...) is not None ...)`).
  Plan rev 5 check 10 and section 3 say the switch happens when the trim moves a weight of some
  regimen.
- **Failing input.** Mutation M1 (`any(` to `all(`) on disk fails 1 of 111 tests in the two X80
  files, `test_each_bootstrap_resample_repeats_the_trim`, and only through its count of
  `trimmed_weights` calls (84 against 63). Every multi-regimen binding fit in the tests, both
  `TestTheRegimensApart` laws and the witness's three regimens, moves a weight of every regimen.
  So no test fits a moving regimen beside one whose trim moves nothing. Under `all`, such a fit
  would take the joint walk with the moving regimen's trimmed weight. The non-moving regimen's
  estimate would then depend on the co-targeted regimen, which the row decision rules out.
- **Smallest fix.** Add one case to `check_apart` or to `TestTheRegimensTogether`: two regimens,
  one with its threshold fixed above its largest factor (for example `law.fixed_thresholds` with
  never-treat's threshold at `inf`). Assert that each regimen of the joint fit equals its fit
  alone, and that the `any` to `all` mutation fails the new case.

## Remediation

Fixed on cleverly-tmle `claude/project-thread-0era73` in bbb4ed2 (2026-11-29).

| finding | action | where | check |
| --- | --- | --- | --- |
| Minor 1, one-step declared limit fixed by the step size | adopted the smallest fix: `DECLARED_TOLERANCE = {"iterative": 1e-8, "one_step": 2e-7}` beside `DECLARED_LIMIT`, with a comment naming the step discretization (`STEP_SIZE = 1e-2`, about 1e-7) as the cause; the witness compares declared limits at it (both sites), and keeps 1e-8 for per-horizon values, the remainder identity and joint-equals-alone | `tests/studies/_option_trim_hazard_law.py` (`DECLARED_TOLERANCE`), `test_option_ratio_trim_hazard_witness.py` (`check_wrong_trimmed`, `TestTheRegimensTogether`); plan rev 5 section 5 (Regimens bullet, D1) reworded, uncommitted in this repo | witness file 50 passed |
| Minor 2, any-regimen switch unpinned | new `test_a_regimen_whose_trim_moves_nothing_keeps_the_fits_apart[iterative, one_step]`: always-treat binding beside the policy with threshold `inf` (`limit_fit(..., override=)`, frame unchanged), each regimen equals its fit alone at 1e-8, always misses by more than 0.01, the policy returns the truth | witness file | M1 on disk: `estimator.py` copied outside the repo (sha256 b7847c58...8d28), line 4184 `any(` to `all(`: both cases fail (always -0.00894 joint against -0.04284 alone); restored, `sha256sum -c` OK, `git status` clean |

Note on the suggested case. Never-treat with threshold `inf` beside always-treat does not pin
the switch: the two regimens' covariates live on different arms (`q_always(0) = q_never(1) = 0`),
so one walk over them moves neither limit. Under M1 that case passed per horizon and missed by
only 1.3e-8 in one step. The test uses the policy, which shares the treated arm with always-treat.
