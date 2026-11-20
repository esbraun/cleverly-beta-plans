# K2d implementation review

Reviewer: Opus implementation review, independent of the implementer's context. 2026-11-20.
Scope: cleverly-tmle `git diff 4fca30081 ea297069f` (solver, frozen reference, witnesses, docs);
`evidence/k2d-replay/{replay,select,judge,selftest}.py` against plan rev 3.1; stage-1 evidence.
Scratch scripts are in `/tmp/claude-0/k2d-review/` (`mutplugin.py`, `judge_holes.py`, `exp1.py`,
`exp2.py`, `zero_witness.py`). All runs used one thread.

## Verdict: REVISE (judge only; the solver is ready with minor fixes)

The new solver is correct as far as I could test it. Every hand mutation I tried that changes its
result fails at least one witness. The one major finding is in `judge.py`: a row whose estimate or
standard error is NaN, None or missing on one arm comes out `explained`, when the plan says it
should be REVISE. The fix is a few lines plus selftest cases, and a short confirmation pass on
findings 1 to 3 is enough. No solver change is needed before the pilot. Any solver change made
because of findings 6 to 8 would rerun the pilot under plan item 4 ("Code identity").

## Findings

### 1 (major) Tier two classes a one-sided NaN, None or missing estimate or SE as `explained`

`judge.py:349-369` (`_tier_two`), reached from `judge.py:330-338`.

`_float_changes` sets the change to `inf` when one arm is NaN or None, so the column counts as
over tolerance. `_tier_two` then lets it through in two ways:

- `x is None or y is None` → `continue` (line 354). A None or missing value on one arm is skipped,
  so the row passes.
- With a finite baseline and NaN on the candidate, `abs(x - y) > TIER_TWO * se` compares NaN, which
  is always False (lines 362 and 365). The row passes.

If `prob_gap` and `grad_gap` are inside their deltas, the key is `explained`. Evidence
(`judge_holes.py`, using the selftest's own builders and `TOL`):

```
estimate NaN in candidate only        -> explained  {'estimate': inf}
std_error NaN in candidate only       -> explained  {'std_error': inf}
estimate None in candidate only       -> explained  {'estimate': inf}
estimate missing in candidate         -> explained  {'estimate': inf}
```

Plan item 5 says "NaN in one arm is a mismatch", and tier two covers only finite changes of at
most 1e-6 SE. This is the kind of error the replay must catch: a candidate replicate that fails
inside the estimator and records NaN would pass with no flip.

**Fix.** In `_tier_two`, return False whenever exactly one of `x` and `y` is None or NaN, or either
is infinite, and whenever the column is missing on one arm. Compare with `not (abs(x - y) <= bound)`
so a NaN fails. Add the four cases above to `selftest.py` as REVISE controls.

### 2 (minor) `same_refusal` skips the per-call checks

`judge.py:264-268`. When both arms raise with the same text, the key is `same_refusal` before the
judge looks at `refusal_mismatches` or `unmeasured`. Evidence (`judge_holes.py`):

```
same key error, candidate had a one-sided refusal  -> same_refusal
same key error, unmeasured call                    -> same_refusal
```

This needs two failures with the same text, which is unlikely but possible. One case: the
candidate refuses at a call where the reference solved it, and the baseline arm refuses later with
the same message. Plan item 1 makes any one-sided per-call refusal REVISE.

**Fix.** Return `same_refusal` only when `calls["refusal_mismatches"] == 0` and
`calls["unmeasured"] == 0`, and REVISE otherwise. Add both cases to the selftest.

### 3 (minor) The interval-indicator margin ignores `ci_lower` and `ci_upper`

`judge.py:233-239` and `248`. `_indicator_flip` reads `f"{name}_low"` and `f"{name}_high"`, which
gives `covered_low`. No row has that column. The rows carry `ci_lower` and `ci_upper`
(`project-baseline.jsonl`: canonical, derivative and patience implementation rows). So the judge
always falls back to `estimate ± 1.96 · std_error`, and that is not the interval the rows use.
On every implementation row of the project run, `ci_lower` differs from `estimate − 1.96 se`
(6 of 6, by about 2e-4 on `binary_pipeline`).

The margin is therefore off by about 1e-4. A real covered flip with a true margin near 2e-4 could
be classed `near_tie` (it would regenerate, not REVISE), and a genuine near tie could be classed
REVISE. The plan also says to use the `ci_lower`/`ci_upper` tolerances where those columns exist;
the code uses the `estimate` and `std_error` tolerances.

**Fix.** For `covered`, use `ci_lower`/`ci_upper` when present. Set the margin to
`min(|truth − ci_lower|, |truth − ci_upper|)` and the allowance to the larger of their two column
tolerances. Keep `estimate ± z·se` only for property rows that have no interval columns
(`tmle_covered` keeps its `tmle_*` pair). Add a selftest row that has `ci_lower`/`ci_upper`.

### 4 (minor) Tolerances can be set by keys that are not at fixed decisions

`judge.py:180-189` and `158-166`.

- `delta_risk` takes `risk_changes` from every pilot key, including keys whose `path`, `selected`
  or derivative pair flipped. There the index-aligned `cv_risk` entries belong to different
  candidates. `grad_gap` and `prob_gap` are also taken from keys with in-call flips. Plan item 4
  says "δ only from quantities at fixed decisions". The caps bound how far this can go for the
  three deltas.
- Column tolerances come from keys where `_agree` holds. `_agree` does not check row labels or
  integer and string columns, so a pilot key whose `covered`, `rejected`, `package_selected` or
  status text changed still sets float tolerances. Only `estimate` and `std_error` are capped
  (`judge.py:200-203`). `tmle_estimate`, `tmle_std_error`, `ci_lower`, `ci_upper` and
  `inference_estimate` are not, so such a key could inflate those tolerances without limit.

**Fix.** Take the three deltas only from keys where `_agree` holds. Have `_agree` also require
equal row labels and equal non-float columns. Cap `tmle_estimate` and `tmle_std_error` by the
estimate and SE caps, or state in `tolerances.json` why they are uncapped.

### 5 (minor) The unmeasured-call count cannot detect an unmeasured call

`judge.py:123` and `replay.py:175`. `calls` is incremented inside the wrapper, and the wrapper
appends an entry on every path it takes. So `calls != len(paths)` is false by construction and
cannot see a call that bypasses the wrapper. The plan meant this count to catch a missed by-name
import (review 3 finding 3).

Today no call bypasses it. The only by-name importer in `src/` is `estimators/ctmle.py:371`, which
is patched. `L1Logistic.fit` and `cv_penalty` call through module globals, and the study modules
use `L1Logistic`. `tests/canonical/ctmle_sequences/preflight.py` imports `penalty_path` by name,
but no replayed fit runs it. The check is still a no-op.

**Fix.** Count at a point the wrapper cannot hide. Wrap the candidate's `_Problem.__init__` (or
`_newton`) with a counter that records whether wrapper depth is 0. Any solve at depth 0 is an
unmeasured call. Add a selftest control that calls the unwrapped original and expects REVISE.

### 6 (minor) The plan's mutation control (a), the zero-coordinate check, is not witnessed

`tests/unit/test_l1_solver.py:297-301`. The plan's Witnesses ask for two controls on `_sign_fixed`:
(a) without the zero-coordinate check and (b) without the free-coordinate check. The test removes
all three checks at once. (b) has its own constructed system; (a) has none. Hand mutations
(`mutplugin.py`, whole test module):

```
no_zero_check  -> 32 passed            (unwitnessed)
no_sign_check  -> 3 failed             (contract[collinear], strong rule, quadratic[4])
no_free_check  -> 1 failed             (the constructed system)
```

The final solution stays protected by the outer KKT acceptance. Still, the plan declares this
witness and stage 1 recorded only "without any check".

**Fix.** Add a constructed system like (b)'s. This one is verified (`zero_witness.py`):
`H = [[1, 0.9], [0.9, 1]]`, `g = [-2, -2]`, `start = [0, 0]`, `step = [1, 0]`, `lambda = 0.5`.
The shipped `_sign_fixed` returns None. Without the zero check it returns `[1.5, 0]`, whose model
residual is `0.15`.

### 7 (minor) A negative weight now raises `LinAlgError` where the old solver returned a fit

`src/cleverly/learners/_l1_logistic.py:513`. The binary Gram uses
`sqrt(w · p(1 − p) / n)`. A negative row weight gives NaN, and `lstsq` then raises
`numpy.linalg.LinAlgError` ("SVD did not converge"). That is not `L1ConvergenceError`.
`exp1.py`, n = 500, one weight of −0.5, penalty 0.02:

```
negative weight new raised LinAlgError SVD did not converge in Linear Least Squares
negative weight old: 3.0574501264091225e-17
```

`_normalized` checks only the total weight. `L1Logistic.fit(sample_weight=...)` reaches this
code, so the refusal behavior changes. CLAUDE.md asks for an explicit refusal of an unsupported
input, not a stray linear-algebra error. I found no study key with negative weights, so the
replay is unaffected.

**Fix.** In `penalty_path`, raise `ValueError("... non-negative weights ...")` before `_Problem`
when any weight is negative or not finite, and add a unit test. This is a deliberate refusal
change; name it in the packet.

### 8 (nit) After the shortcut, the first solved penalty is warm, not cold as the plan says

`_l1_logistic.py:939-952` and `968-973`. The shortcut branch sets `previous = penalty`. The first
penalty below `lambda_max` then uses the sequential threshold `2λ − λ_prev` from the
intercept-only point, not the cold `|g_j| ≥ λ` that "The change" names for that case. This is
mathematically sound: the intercept-only fit is the exact solution at `λ_prev`, and violator
growth backs it up. On a user grid that starts far above `lambda_max`, the threshold is negative
and keeps every coordinate.

**Fix.** Amend the plan sentence, or make the `_newton` docstring say that a shortcut penalty
counts as the previous solution.

### 9 (nit) The line-search witness does not pin the allowance and differs from the plan's setup

`test_l1_solver.py:315-337`. The plan asks for "a quasi-separated point" and "eight times the
Newton direction". The test uses a plain fixture at the null start and `8 × (solution − start)`.
The always-accept-unit-step mutation fails it (verified). Its bound reads `L._ROUNDING` itself,
though, so changing the allowance moves both sides:

```
allow_big  (_ROUNDING = 1e-3) -> 32 passed
allow_zero (_ROUNDING = 0)    -> 12 failed (L1ConvergenceError on 'plain' at 0.00019)
```

The second result matters. Below a residual of about 1e-8 the objective is flat to rounding, so
the 64-eps allowance carries the solve from there to 1e-14. With a strict line search, the path
refuses.

**Fix.** Assert `L._ROUNDING == 64 * np.finfo(float).eps` in the test, and add one sentence to the
`_line_search` docstring or the docs: in the last steps the allowance, not the descent test, keeps
the solve going.

### 10 (nit) The weights-dropped control shows a refusal, not the stored-versus-independent check

`test_l1_solver.py:129-152`. With weights dropped in `_Point.finish`, the path refuses at penalty
0.1235 (`exp1.py`), so the `abs(fit.kkt − independent) <= 1e-13` comparison (line 110) is never
what fails. That still catches a bug in code the step and the acceptance share, which is what
review 3 finding 4 was about. No control shows line 110 catching a bug confined to
`_Point.residual`.

**Fix (optional).** Add a control that scales `_Point.residual`'s result, or drops the weights
only there. The solve still converges, and line 110 must then fail.

### 11 (nit) The docs paragraph says the step is halved "until the objective does not rise"

`docs/technical-reference/collaborative-tmle.md:329-330`. The code accepts a rise of up to 64 ulps
relative (`_ROUNDING`). For a statistician reader, say "does not rise by more than rounding (64
ulps relative)". The module docstring has the same wording. Everything else in the paragraph
checks out against the code and the stage-1 evidence: the working set, the sequential strong
rule, violator growth, acceptance at `1e-10`, the stop near `1e-14`, and the witness file against
the frozen copy. The plan's other docs items (the `l1_solver` docstrings, G3's user-guide sentence
and the restated glmstar figures at lines 356-363) belong to later stages; the packet should carry
them.

## What I checked and found sound

- **Stopping and stored residual.** `_Point.residual` uses the full-length gradient from `finish`
  (every coordinate, every class; for binary, the class-1 intercept only). It matches `_kkt`
  term for term. On 44 contract paths (11 kinds × 4 seeds, 99 penalties each), every penalty
  ended at or below `_SOLVE_TARGET`: worst 9.98e-15 (`exp2.py`). The stall rule at line 736 never
  fired there, and no quadratic model hit the sweep cap. Mutations `stop_at_tol` (10 failures)
  and `residual_ignores_zero` (12 failures) are caught.
- **Strong rule and growth.** `_working_set` works per covariate over all classes. `_grow` adds
  every `|g_j| ≥ λ` after each accepted step, and acceptance always reads the full residual, so a
  screened-out violator cannot survive acceptance. The strong-rule witness's positive control
  mirrors `_newton`'s threshold exactly. Its mutation (`_grow` returning the old set) makes the
  path refuse.
- **Quadratic subproblem.** The coordinate update, the sign-fixed system (right-hand side with
  `−H[free, zero] · trial[zero]`, where `trial[zero] = −start`) and the three acceptance checks
  are correct. Every wrong closed form is rejected by `_model_residual`, so a bug there cannot
  produce a wrong step. The off-support sign-error mutation fails 4 tests. The multinomial free
  block is singular, and `lstsq` plus the free check handles it.
- **Gram.** The binary `dsyrk` upper triangle is symmetrized correctly. The multinomial blocks
  `p_k(δ_km − p_m)` match `_hessian_parts`. Intercepts sit in each block's row 0 and are not
  penalized. Coordinate descent skips zero-diagonal coordinates, which only arise from total
  curvature underflow.
- **Warm starts.** `point` and `previous` carry the accepted point and its gradients. The residual
  is recomputed at the new penalty before the first step. The glmstar branch neither reads nor
  writes `point`, and accelerated penalties are exactly the non-shortcut positive ones. The polish
  `_solve(..., previous=None)` is cold and returns the independent `_kkt`, so the polish and
  fallback logic match the old solver.
- **Refusals.** `L1ConvergenceError` keeps its text, reason and alternative. Penalty 0 is still
  `_mle` (bitwise witness). The absent-class case matches the frozen copy's refusal status. The
  stored `L1Fit.kkt` reaches no C-TMLE decision or record (`git grep` over `estimators/`).
- **Frozen reference.** `tests/unit/_l1_reference.py` equals main's module apart from its
  docstring, absolute imports and lint pragmas.
- **Harness mechanics.** Candidate first, then the reference inside `try` with warnings ignored,
  record, then re-raise. The depth counter, `solver="builtin"` and `work=None`, patching both
  `l1.penalty_path` and `ctmle.penalty_path`, the reference blob guard and the shared-blob guard
  all match plan item 1. `select.py`'s strata substrings select the intended cells in
  `project-baseline.json`. Stratum 7 reads K2c's `arm == "glmstar"` and `polished` fields, which
  exist: 817 + 754 + 12 polished keys.
- **Fast suite.** `pytest -q tests/unit/test_l1_solver.py`: 32 passed in 14.9 s. The prose tests
  pass, and `python -m tests.prose` raises no new finding on the changed paragraph.

## Notes for the packet (no change requested)

- `k2d-replay/` has no fixtures script, so `tolerances.json` will come from the pilot alone
  (`fixtures: false`). Plan item 4 says "on the fixtures and on the pilot". Either add a K2d
  `fixtures.py` (contract fixtures against the frozen copy, writing `grad_gap` and `prob_gap`) or
  state the omission.
- Tier one still applies to `ci_lower`, `ci_upper` and `inference_estimate`. Any key whose
  estimate is `explained` by tier two will also exceed those columns' tier-one tolerances, and the
  judge will call it REVISE. That errs on the safe side but may give false REVISEs. If it happens,
  extend tier two to columns that are deterministic functions of the estimate and SE, and say so
  in writing before the replay.
- `refusal_mismatch` compares whether each solver raised, not the exception type. A ValueError
  against an L1ConvergenceError on the same call is caught only at the key level.

## Confirmation (2026-11-20)

Checked: the uncommitted `evidence/k2d-replay/{judge,replay,selftest}.py` changes in the plans
working tree, and cleverly-tmle `git diff ea297069f 11d1de649`. The scripts are in
`/tmp/claude-0/k2d-review/`.

**Verdict: READY.** Findings 1 to 3 are fixed. Findings 4 to 11 are fixed or answered, and the
diff introduces nothing wrong. Two nits remain below; neither blocks the pilot.

- **Finding 1, fixed.** Rerunning `judge_holes.py` against the new judge: estimate NaN, SE NaN,
  estimate None and estimate missing on the candidate only now all come out `REVISE`.
  `_tier_two` fails a one-sided None, NaN or missing value, fails any infinite value, and compares
  with `not (abs(x - y) <= bound)`. Tier two now also covers `inference_estimate` (1e-6 SE) and the
  interval bounds ((1 + z) · 1e-6 SE). That is the right bound for `est ± z·se` when the estimate
  moves by at most 1e-6 SE and the SE by at most 1e-6 relative. It answers the false-REVISE note.
- **Finding 2, fixed.** A one-sided refusal or an unmeasured call under a shared key error now
  comes out `REVISE` (`judge_holes.py`).
- **Finding 3, fixed.** `covered` uses `ci_lower`/`ci_upper` and the larger of their tolerances.
  It falls back to `estimate ± z·se` only when the row has no finite bounds (the property rows).
- **Finding 4, fixed.** Every delta and column tolerance now comes from keys where `_agree` holds.
  `_agree` also compares row labels, the set of columns in each row, and the non-float values. Every
  column is capped. `selftest.py judge` passes all 31 cases plus the new tolerance controls: a
  flipped key adds nothing, and an uncapped column stops the judge.
- **Finding 5, fixed.** `_Problem.__init__` now counts solves built outside the wrapper
  (`bypassed`), and the judge counts each one as unmeasured. `bypass.py`, baseline arm: a direct
  `penalty_path`, an `L1Logistic.fit` and a `cv_penalty` gave 5 wrapped calls, 5 entries and
  `bypassed: 0`. One call to the unwrapped original then gave `bypassed: 1`. Only
  `penalty_path` builds an `l1._Problem` (`_glmstar` imports the class for typing only, and the
  reference module has its own class), so nothing will raise a false alarm.
- **Findings 6, 9 and 10, witnessed.** Hand mutations on the new suite (38 passed unmutated, 14.3 s):

  ```
  no_zero_check            -> test_a_zero_coordinate_that_violates_its_condition_is_rejected FAILED
  allow_big (_ROUNDING=1e-3) -> test_the_rounding_allowance_is_64_units FAILED
  ```

  The residual-only control (`_Point.residual` returning 0) asserts that `kkt_residual` exceeds
  1e-10, so an independent check now catches a bug confined to the stored residual.
- **Finding 7, fixed.** `_normalized` refuses negative or non-finite weights with `ValueError`,
  and a unit test covers -1, NaN and inf. NaN and inf were refused already, through the total
  weight, so the only new refusal is a negative weight. The packet should name it as a deliberate
  refusal change. The change touches `_l1_logistic.py`, so the pilot must run on `11d1de649` or
  later. It has not run yet, so nothing needs rerunning.
- **Findings 8 and 11, fixed.** The `_newton` docstring now states the warm rule after a shortcut.
  The module docstring and `collaborative-tmle.md` state the 64-ulp allowance and why it is needed.

Remaining nits (no change needed before the pilot):

- `replay()` compares row labels but not each row's set of columns. A column present only in the
  candidate's rows is ignored, because both the float and the exact loops iterate over the
  baseline row. A column missing from the candidate is caught. `_agree` already checks the column
  set; the same check could go into `replay()`.
- The `inference_estimate` tier-two bound is in units of the estimate's SE, which is valid only on
  the identity scale. Every row in the project run has `inference_scale` `identity` or none. If a
  non-identity row appears, hold it to tier one.
- `collaborative-tmle.md:331` is now an unwrapped line of about 140 characters. That is cosmetic;
  rewrap it when the file is next touched.
