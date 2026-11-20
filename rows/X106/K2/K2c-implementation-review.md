# X106 K2c-2 implementation review: `CTMLE(l1_solver="glmstar")`

Reviewer: Opus subagent, independent of the implementer, 2026-11-19. Inputs: plan rev 3.1 (the
tolerances section and K2c-2 only), `evidence/k2c-stage1/RESULTS.md`, cleverly-tmle
`git diff 2e52eb6 HEAD` (branch `claude/project-thread-dowgzn`, HEAD `69d4eff`), the replay
harness `evidence/k2c-replay/{replay.py,judge.py,RUNNER.md}` and `pilot/tolerances.json`, and
CLAUDE.md. Method: I read the code and checked the glmstar 0.7.1 source in the repo venv. I ran
no tests or timing jobs, because measurements were running on this machine.

## Verdict: MERGE AFTER FIXES

The library change is sound. The mapping, the null-fit and penalty-0 hand-off, polish, fallback
and refusal routing, the record wiring per branch and per training set, the facade, the
`SurvivalCTMLE` row, `PER_ARM_PARAMETRIC_OPTIONS`, the lock (glmstar is additive and holds no
version back) and the extra all look correct. Wheels exist for every CI platform. I found no
correctness bug in `penalty_path` that would change a result.

The blockers are elsewhere:
- **The replay harness and judge have three defects.** Two give false REVISE verdicts (findings
  1 and 2). The third leaves the margin pass blind to decisions the plan names (finding 3).
  Finding 3 decides what the 34 CPU-hour margin pass records, so settle it **before the runner
  brief is dispatched**. Findings 1 and 2 affect only the cheap replay and judge stages.
- **The docs and docstrings overclaim agreement** (finding 4).
- **Witnesses the plan requires are missing** (findings 5 and 6).

Merge also waits on the outcomes the plan already gates: the acceptance cells, the replay
verdict, and the support decision that rests on it.

## Judgement of the declared deviations

| deviation | judgement |
| --- | --- |
| `thresh=1e-18` instead of `1e-14` | Acceptable, with conditions (finding 9). Record the measurement in the stage-1 evidence, and re-derive the positive bounds the plan says must come from measured values. Those bounds are now loose. |
| `ImportError` instead of `CapabilityError` + `RefusalReason` | Acceptable. Repo precedent (`plotting/_core.py:100`, `utils/frames.py:67`) is `ImportError`, and no missing-dependency reason exists. Amend the plan's "Errors" bullet. The error also surfaces late in the fit (finding 12). |
| new fallback `absent_class` | Acceptable. glmstar sizes the multinomial from the labels it sees, and today the built-in path fits such a problem (the test shows it does not refuse), so falling back reproduces the built-in result exactly. Declare it in the plan's fallback list and in the technical reference (finding 10). |
| user guide shows the keyword inline, no runnable fence | Acceptable. The fast tier has no glmstar. |
| `pmax=p+1` | Acceptable. This is the plan's "at least p + 1". glmstar's `df_max` already defaults to `p + 1` (`fastnet.py:264-265`). RESULTS.md says the adapter pins `pmax=p`. Correct that line. |
| replay switches arms by wrapping `penalty_path`/`cv_penalty` | Acceptable in principle, because `ctmle.py` passes the same arguments under either keyword. The wrapping causes finding 1, and the record's own `l1_*` fields are never exercised by the replay. |
| first key of each path cell added to the replay set | Good. It is the only way the multi-arm (three-class) cells get replayed, since the pilot drew none (finding 7). |
| near ties from a built-in margin pass on `cv_risk` and wrapper active-set margins, not an instrumented copy | **Not acceptable as is** (finding 3). It covers the active sets and the final CV argmin. It does not cover the per-pass argmins and jump stops of `_forward_path`, the final-step argmin, or the patience comparisons, which the plan's M1 table lists and the record does not hold. |

## Findings

### 1. major: a glmstar fallback during the replay recurses without end
`evidence/k2c-replay/replay.py:157-169, 182` with `src/cleverly/learners/_l1_logistic.py:809`.

**Problem.** `install()` rebinds `l1.penalty_path` to the wrapper. `_fall_back` calls
`penalty_path(...)` by its module-global name, so in the glmstar arm a fallback re-enters the
wrapper while `_STATE["in_ctmle"]` is still `True`. The wrapper solves the built-in path, then
calls `original(..., solver="glmstar")` again. That call falls back again (every declared
fallback is deterministic), and the loop runs until `RecursionError`. `_fit_task` records the
error, and `judge.replay` classes the key REVISE (`judge.py:171-172`). So every key with a
genuine, correctly handled fallback becomes a false REVISE. Its `paths` entries are also
duplicated. The pilot had 0 fallbacks, so this never showed.

**Fix.** In the wrapper, set `_STATE["in_ctmle"] = False` around both `original(...)` calls and
restore it in `finally`, so that nested calls pass straight through. Alternatively, make
`_fall_back` call a private, unwrapped built-in entry point. Add a harness self-test: inject
`GlmstarFallback` through `_glmstar.starts` on one key, and assert the line has no error, one
fallback, and decisions equal to the built-in arm.

### 2. major: the judge classes every active-set-only near tie as REVISE
`evidence/k2c-replay/judge.py:183-186`.

**Problem.** When the discrete decisions agree but some coordinates flip membership,
`flips == []`, so `margin = min([inf]) = inf`. Then
`inside = inf <= delta_risk and ... = False`, and the key is classed REVISE even when every flip
is inside `delta_active`. The plan (tolerances step 5, M1 "Active-set boundary") says boundary
coordinates inside δ are near ties: reported, not REVISE. This is exactly the kind of flip the
glmstar arm is expected to produce, because a coefficient can be exactly 0 under one solver and
1e-12 under the other.

**Fix.**
```python
risk_ok = not flips or margin <= tol["delta_risk"]
active_ok = count == 0 or flip_margin <= tol["delta_active"]
inside = risk_ok and active_ok
```
When `flips` is empty and every active flip is inside δ, also apply the estimate and SE
tolerance, and class the key as `near_tie` only when they hold. Add the plan's positive control
(finding 5) so the judge is shown to see ties of both kinds. Smaller items in the same file:
- `zip(..., strict=True)` at `judge.py:116` and `:178` raises when the arms return different
  numbers of records. Class that case as REVISE instead.
- `_risk_margin` is the margin of `selected` only. When the flip is in `final` or `stopped_at`
  (see finding 3), it applies an unrelated margin. That can class a large-margin flip as a near
  tie, which is the non-conservative direction.

### 3. major: the margin pass does not cover the pass-level, final-step and patience decisions
`evidence/k2c-replay/replay.py:212-232` and `judge.py:69-85, 152-163`.

**Problem.** The plan's M1 table requires margins for:
- the indexed path's argmin in every pass and its stop (`_forward_path`,
  `ctmle.py:5414-5419`, on training risks in every fold and on the full sample);
- the final step's argmin (`ctmle.py:4936-4939`);
- the patience counter.

Tolerances step 2 says the record holds none of these, which is why it asks for an instrumented
copy. The harness reads only the record's reported-path `cv_risk` (and stores `train_risk` but
never uses it), plus active-set margins. So:
- near ties in those decisions are never selected into the replay set;
- when a random key flips one of them, the judge classes it by the selected-candidate CV gap,
  which is the wrong quantity.

**Fix (before the margins run is dispatched).** Instrument the decisions in the worker, without
editing library code. Three routes:
- Wrap `ctmle._forward_path` with a version that wraps its `fluctuate` argument and records
  each pass's `scores` (runner-up gap, and `scores[choice] - best` for the jump stop).
- Wrap `_Selector`'s final-step method around `losses` (gap between the best and the
  runner-up).
- Wrap the patience loop's comparison (gap between the new score and the best). A local
  `np.argmin` proxy installed as `ctmle.np` is an acceptable shortcut if it records
  `(sorted[1] - sorted[0])` per call.

Then do two things:
- Store the smallest margin of each kind per key, use them in `near_ties`, and attribute each
  replay flip to its own decision's margin.
- Keep the plan's bitwise check: on five keys per study, the instrumented outputs equal the
  uninstrumented ones, and the refit rows equal the committed study rows for those keys. The
  harness checks neither today.

If the owner prefers to accept the narrower pass, amend tolerances step 2 and 6 in the plan to
say that flips in those decisions are classed REVISE, since no margin exists for them. Do not
leave them classed by the CV gap.

### 4. major: the docs and docstrings claim estimates agree "to that tolerance"
`src/cleverly/estimators/ctmle.py:2036`, `src/cleverly/methods.py:1590-1595`,
`docs/user-guide/methods-learners.md:214`, `docs/technical-reference/collaborative-tmle.md:345-346`.

**Problem.** The KKT check bounds each penalty's residual. It does not bound the estimate. Every
argmin downstream (pass argmins, CV selection, final step, patience, `cv_penalty`'s first
minimum, active-set membership) can flip at a near tie, and a flip moves the estimate by far more
than 1e-10. The plan itself expects reported near-tie flips. The claim is a statistical claim
that is false in exactly those cases (CLAUDE.md: keep every statistical claim accurate). The
technical reference also omits what the plan asks it to carry: the support decision's basis
(inheritance on the decision-equivalence replay) and the near-tie report.

**Fix.** Say that every kept penalty meets the built-in residual bound, so the paths agree to
that tolerance. The selection and the estimate then match the built-in solver except where a
choice is a near tie, where the two solvers can pick different candidates. Link the replay
evidence with its near-tie count once it exists. In the technical reference, state the support
decision and that it rests on the replay. Run `python -m tests.prose`, refresh
`tests/prose-report.md` (unchanged in this diff), and run `nox -s docs`.

### 5. major: the δ witness, its positive control and the boundary fixture are missing
`tests/unit/test_l1_glmstar.py` (whole module), plan tolerances step 5 and the M1 "Active-set
boundary" paragraph.

**Problem.** Nothing constructs a near tie, in risk units or at the active-set boundary, to show
that the counter sees one. No boundary fixture asserts the plan's rule: identical membership for
every coordinate above `delta_active`, and near ties counted. Finding 2 shows why that control
matters: the judge's counter misses active-only ties today. The edge-case test compares only
refusal status and the largest probability gap (`<= 1e-6`, `:499`). The plan says "decisions
compared".

**Fix.**
- Add a boundary fixture: tune λ so one coordinate has `|g_j| = λ` to within about 1e-12.
- Assert membership equality above δ, and count the coordinates inside δ as near ties.
- Add a positive control that feeds the judge's functions (or a shared helper) a synthetic pair
  with one risk tie and one active-set tie, and assert both are classed `near_tie`. Add a
  control above δ that must be REVISE.
- In `test_edge_cases_match_the_builtin_solver`, compare `fit.active` per penalty with
  near-tie exemption. Tighten the probability gap toward the measured 3.5e-10 (1e-8 leaves room
  for library rounding).

### 6. major: the adapter's declared failure detection is untested
`src/cleverly/learners/_glmstar.py:146-162`, `tests/unit/test_l1_glmstar.py:229-245`.

**Problem.** The fallback test injects `GlmstarFallback` by replacing `_glmstar.starts`, so it
bypasses the code that turns glmstar's observable into a reason. Three branches have no
coverage:
- "warning + short path → `nonconvergence`" and "short path, no warning → `short_path`"
  (`:152-153`);
- `nonfinite` (`:161-162`);
- the shape `ValueError` (`:155-160`).

A broken `if caught` test, or a broken shape check, passes the suite. The plan asks for "an
injected non-convergence code", meaning glmstar's own observable, which stage 1 names.

**Fix.** In the `needs_glmstar` block, monkeypatch `LogNet.fit` (or wrap the estimator) so that
it:
- emits `warnings.warn("Error code -3:...")` and truncates `coefs_`/`intercepts_`, then assert
  `GlmstarFallback("nonconvergence")`;
- truncates without warning, then assert `short_path`;
- sets one `coefs_` entry to `nan`, then assert `nonfinite`;
- swaps the axes on a fixture with `p != K`, then assert `ValueError` naming the shapes. This
  also makes the "swapped multinomial axes" mutation control test the adapter, not only
  `_kkt` (see finding 11).

### 7. minor: δ comes from binary pilot keys only, with no fixtures
`evidence/k2c-replay/pilot/tolerances.json` and plan tolerances step 3.

**Problem.** All 30 pilot keys are binary (`k = 2` on all 1236 measured paths). Step 3 says to
measure "on the fixtures and on a pilot ... and take the larger". The three-class fixture, which
polishes every penalty, and the weighted and edge fixtures do not enter δ. The multi-arm cells
are replayed (through the first-key rule) against a δ set without any multinomial measurement.
The risk δ also omits the final-step losses that step 3 lists.

**Fix.** Add a `judge.py tolerances` input from the fixture module: the gradient and probability
gaps of `penalty_path(..., solver="glmstar")` against the built-in path on the binary, weighted,
three-class and edge fixtures. Take the maximum. Record both sources in `tolerances.json`.

### 8. minor: a fatal glmstar code is mislabelled, and RESULTS.md describes it wrongly
`evidence/k2c-stage1/RESULTS.md` ("A fatal code raises") and `_glmstar.py:152-153`.

**Problem.** In glmstar 0.7.1, `fastnet.py:323-331` only logs a fatal `jerr` at debug level and
continues to `_extract_fits`. It does not raise. Examples are 8001/9001 (null probability of a
class below 1e-5) and the memory errors. The adapter then sees zero fits, with no warning, and
classes the outcome `short_path`. Or `_extract_fits` fails on the empty arrays and the raw
exception escapes past the fallback, so the fit crashes where the built-in solver might succeed.

**Fix.** Correct RESULTS.md. Read `estimator._fit["jerr"]` after `fit` (wrap the access with a
version-tolerant `getattr`). Map `jerr > 0` to a declared reason, either `nonconvergence` or a
new `fatal`. Add a fixture with a class whose weighted share is below 1e-5, and assert that the
fit falls back rather than crashes.

### 9. minor: with `thresh=1e-18`, the positive bounds are stale and iteration has no bound
`_glmstar.py:134`, `tests/unit/test_l1_glmstar.py:323-330`.

**Problem.**
- The bounds `BINARY_KKT = 1e-8` and `POLISH_SHARE = 0.25` come from the `1e-14` measurement,
  as the test comment admits. The plan calls the polish-count bound the deterministic work guard
  and says its numbers are set from measured values. Under `1e-18`, polishing is "nearly
  removed", so a mapping that stops early would still pass both bounds.
- With `maxit=10**8`, a coordinate-descent stall at a threshold near round-off would run for a
  very long time before glmstar reports anything.

**Fix.**
- Re-measure the pre-polish residual and the polish share under `1e-18` on the fixtures and in
  the stage-1 script. Record them in RESULTS.md with the reason for the change, and set the
  bounds from those numbers (for example, polish share at most a few percent).
- Add a cheap work witness: glmstar's pass count (`_fit["nlp"]`, if exposed) on the
  quasi-separated and near-collinear fixtures, under a stated ceiling.

### 10. minor: `absent_class` and `short_path` are missing from the docs; the derivative note is untested
`docs/technical-reference/collaborative-tmle.md:343-345`, `_method_summary.py:703-709`.

**Problem.** The technical reference lists the fallback causes as non-convergence, non-finite
and polish only. The derivative summary's `l1_fallback` note has no fixture or test (only
`lasso_fallback` exists in `summary_fixtures/point_methods.py`).

**Fix.** List all five reasons in the technical reference. Add a `derivative_fallback` summary
fixture through `dataclasses.replace` on the derivative record, as `lasso_fallback` does.

### 11. minor: the multinomial axis-swap mutation tests `_kkt`, not the adapter
`tests/unit/test_l1_glmstar.py:377-383`.

**Problem.** The test scrambles correct starts after `starts()` has returned them. A KKT check
always catches scrambled coefficients, so this control cannot fail because of an adapter defect.
The adapter's real protection against an axis swap is the shape check, which is untested
(finding 6).

**Fix.** Replace it with the injected `coefs_` axis swap of finding 6. Alternatively, mutate the
mapping line itself (monkeypatch a helper that does `coef[:, :] = coefs[k]`) and assert a
pre-polish KKT of at least 1e-6.

### 12. minor: the loader's identity check, error context and per-path cost
`_glmstar.py:60-101, 129, 148`.

**Problem.**
- The identity check compares paths only. If python-glmnet is installed over glmstar, both
  RECORDs list `glmnet/__init__.py` and the check passes. `module.LogNet` then raises a bare
  `AttributeError`, without the version or the install command the plan asks for.
- `TypeError` and `AttributeError` raised from inside `fit` also escape without that context.
- `load()` runs on every path call, repeating the metadata lookups and the RECORD parse.
- The `ImportError` arrives only at the first path, after the nuisance fits.

**Fix.**
- Verify the RECORD hash of `glmnet/__init__.py` (`entry.hash`) against the file, or assert
  `hasattr(module, "LogNet")` inside the identity check.
- Wrap the `fit` call in `except (TypeError, AttributeError) as error: raise type(error)(f"... glmstar {version} ... {_INSTALL}") from error`.
- Cache `load()` with `functools.cache`, and clear the cache in the loader tests.
- Optionally call `_glmstar.load()` at the start of `CTMLE.fit` when `l1_solver == "glmstar"`,
  so the error comes before any work. Availability stays a fit-time check, as the plan requires.

### 13. minor: the edge fixtures do not exercise the plan's p > n grid
`tests/unit/test_l1_glmstar.py:451-456`.

**Problem.** The plan says "p > n (grid ratio 1e-2)". The fixture uses the default grid, which
ends at 0. So the built-in solver refuses at the MLE, and the test compares only the refusal
text. The positive penalties, and the `pmax` hand-off, are never compared for agreement. The
quasi-separated fixture probably takes the same refusal route.

**Fix.** Use a grid ending at `1e-2 * lambda_max` for `p_greater_than_n`, and add a
quasi-separated variant with a grid ending above 0. Then the agreement and no-fallback
assertions actually run on those fixtures.

### 14. minor: CI details
`.github/workflows/ci.yml:229-260`, `.github/actions/setup-env/action.yml:51-58`.

**Problem.**
- The new job is inserted between the `minimal-install` job's explanatory comment and the job
  it explains, so that comment now sits above `glmstar`.
- On Windows, `echo "$PWD/.venv/Scripts"` writes an MSYS path (`/d/a/...`) to `GITHUB_PATH`.
  It probably works for the bash steps that follow, but that is unverified.
- The plan limits the non-Linux rows to the KKT, mapping and refusal witnesses. They run the
  whole module.
- The PR must state the added CI minutes, as the plan requires.

**Fix.**
- Move the glmstar block (with its comment) after `minimal-install`, or above the comment.
- Use `cygpath -w "$PWD/.venv/Scripts"`, or run the step as `uv run pytest ...`. Whichever is
  used, confirm one green Windows run before marking the job reliable.
- Either restrict the non-Linux rows with `-k`, or amend the plan.
- State the CI minutes in the PR.

The `-k "TestTheSolver or not sequence_witness"` expression is correct: it keeps every
`test_l1_glmstar` test and only the solver rows of the witness module.

### 15. nit: version parser and minor wording
- `_glmstar.py:52-57`: `"0.7.1rc1"` and `"0.7.1.dev0"` parse as `(0, 7, 1)` and pass the
  floor, although they precede the release. Use `packaging.version.Version` if it is available,
  or treat any pre-release or dev suffix on the floor version as below it.
- `ctmle.py:711`: the `PER_ARM_PARAMETRIC_OPTIONS` text renders as "the stacked interval needs
  l1_solver='builtin'; strategy='oat' fits no L1 path". The constructor refuses first, so the
  text is unreachable. Shorten it to `"l1_solver='builtin'"`.
- `_glmstar.py:130`: the `absent_class` test could run before `load()`, so it is testable
  without glmstar.
- `_l1_logistic.py:757`: `if residual > KKT_TOLERANCE` lets a NaN residual skip the polish and
  then refuse. Use `if not residual <= KKT_TOLERANCE`, to match the rest of the function. It is
  unreachable today, because non-finite starts fall back first.
- The plan list includes `ctmle_derivative_dr_pilot.py`, but the replay does not cover it. That
  is defensible, since it is a design pilot and not a grid row. Say so in the replay evidence.

## Checked and correct

- **Path handling.** Penalties at or above the null gradient keep the built-in null fit, and
  penalty 0 keeps `_mle` (no warm start, bitwise). `problem.z` (columns used, standardized) and
  mean-1 weights feed glmstar. The binary map is `(0, b0)` with column 1. The shapes are
  asserted. The polish starts from glmstar's point. A failed polish reruns the whole built-in
  path, so the refusal text matches.
- **Record wiring.** `self.work.l1` is per branch through `_SearchWork`, and fold selectors
  carry their own. `_l1_record` aligns with `counts()`. On the derivative strategy, one
  `L1Work` per training set covers the inner-fold `cv_penalty` paths and the pair path. Records
  off lasso stay empty.
- **Routing.** The constructor `ValueError` covers greedy, ordered, discrete, learners, oat and
  derivative with `treatment_candidates`, and its fragment is registered in
  `test_refusal_codes.py`. `SurvivalCTMLE` has its own check and table row. The facade passes
  the keyword in both translations. A test checks the assessment cache key. The keyword stays
  out of the support key.
- **Lock.** The lock adds 10 packages, changes none, and has glmstar wheels for linux x86_64,
  win_amd64 and macOS arm64 from cp311 to cp314.
- **Imports.** glmstar's import imports `matplotlib.pyplot` (`cox.py`, `scorer.py`). Its
  warning filters are all scoped to `catch_warnings`, so the import changes no global state
  except the matplotlib import, which belongs in the `import_l1` cost. Nothing imports glmstar
  until a path runs with the option.
