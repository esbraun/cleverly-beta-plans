# X106 K5 implementation review (independent, Opus)

Reviewed: `git diff 70ccd44 1ca7ee8` in `/home/user/cleverly-tmle` (`src/cleverly/estimators/ep.py`,
`src/cleverly/interventions/_rule_learners.py`, `tests/unit/test_ep_contract.py`, new
`tests/unit/test_ep_sieve_reuse.py`) against comparison plan rev 2 and design review 1. Baseline
worktree `/tmp/claude-0/k5/base` (`70ccd44`). Scope: the code and the witnesses, not the
measurement design. Scripts: `/tmp/claude-0/k5/review2/mutate.sh`, `/tmp/claude-0/k5/review2/probe/`.

## Verdict: merge after fixes

The production code is correct and, on every configuration I ran, bit for bit equal to the baseline,
including refusal types and texts. The fixes are to the witnesses (findings 1 to 3). Findings 4 to 7
are nits. None of them changes a result.

## What was checked, with no finding

- **Bitwise against the baseline, both arms imported by `PYTHONPATH`** (sentinel `SieveDesigns`:
  False in the baseline, True in the candidate). `probe/bitwise.py` hashes beta, the debiasing
  coefficients, `score_before`/`score_after`, `targeted_t`/`targeted_r`, `cv_risks`, `chosen`,
  `inner_seeds`, `inner_warnings`, `predict` on 300 rows, and every warning's category and message.
  It covers 21 cases at n = 1,500 and five folds: `default2`, `default5` (with levels), log ratio,
  `wide` (`max_size=10`), `tensor`, `bspline`, `fixed` (size 4 of 6), a schedule, size 0,
  `Interactions(Additive(Cosine, Cosine), 2)` under CV, a declared final learner, weights, clusters,
  10% missing outcomes, `n_folds` 3 and 10, `outside="clip"` with a row outside the domain, the
  same row without clip (refusal), an oversize fixed size (refusal), and the learned rule with the
  EP loss under CV and at a fixed size (psi and influence curves). All 21 matched, including both
  refusal texts.
- **`check`.** A shared family is built only when `len(sizes) > 1`, which means CV. The size
  refusal cannot fire under CV, so resolving the largest member before the loop changes no
  outcome. Collinearity is still found at the first collinear size, in the same loop order.
  `matrix_rank` reads the read-only array without trouble.
- **`_curve_at`.** Called without a state (the outer final curve, and
  `tests/studies/ep_cate.py:506`), it builds `_FitState(shared=False)`, so the member is evaluated
  itself. The only reordering is that `unscale_levels` now runs before `evaluate`, and neither
  raises on this path. The pieces are read after the first design, as before.
- **Fold predictor (`ep.py:1424-1436`).** The state is built once per fold, after the inner fit.
  The held-out design is read from a per-fold `SieveDesigns`, keyed by the identity of the mapping,
  and only when `curve.learner is None`. `_raw` ignores the design when a learner is present, and
  the baseline also evaluated no basis there.
- **`EPCurve._raw`/`_predict`.** These are routing only. The public `raw` and `predict` pass `None`
  and are unchanged.
- **Rule learner.** The fixed path and the final curve use `reads(...)` without a family, so the
  member is evaluated itself. The CV path uses the resolved family for training and held-out rows.
  The `DataError` wrap still encloses `curve_from_pieces` only, and design evaluation is still
  outside it, as in the baseline.
- **`del predict, held` (`ep.py:521`).** It runs only after a fold's loop completes, and nothing
  after the loop reads either name. With no reference cycle (`predict` → `state`/`held_designs`
  → `held`, nothing pointing back), refcounting frees the fold's designs, pieces and inner fit
  before the next `fit_fold`. In the rule learner, the closure's `seeds` list lives outside
  `predict` and is unaffected.
- **Read-only flags.** I searched every consumer of `design` and the pieces: `debias_features`,
  `debias`, `_arm_increments`, `final_stage` (`lstsq` copies), `logistic_newton`
  (`learners/parametric.py:104`, reads only), and `one_step_risk`. `Debiasing` stores only new
  arrays. Outside the module, `nuisance_pieces`, `curve_from_pieces`, `_pieces` and `final_stage`
  are used by `tests/unit/test_learned_rule_ep.py` (it monkeypatches `ep_module.nuisance_pieces`
  and `final_stage`, both still looked up at call time), `tests/studies/_learned_rule_law.py`
  (calls the helpers directly, so no read-only views apply), `tests/studies/ep_crr_offset_pilot.py`
  (reassigns `ep._pieces`, which `_FitState.pieces` resolves at call time, and
  `replace(..., weight=rows.copy())` is unaffected), and `tests/unit/test_ep_contract.py:206`
  (calls `_pieces` directly). None of them writes into a shared array. The views leave the flags
  of the nuisance fit's own arrays alone, which matters because `treatment` and `rows` can be the
  data's own arrays when they are already float.
- **Nothing retained.** `EPFit`, `EPEstimator` and `EPCurve` hold no design or `SieveDesigns`. The
  weak-reference witness passes and fails under the mutation (M1).
- **Upstream resolution order.** An `Indicators` with no levels is refused before either arm
  reaches `ep_fold_curve`, with the same `CapabilityError` text (`probe/resolve_order.py`).
- **Tooling.** `ruff check` and `ruff format --check` are clean on the four files. `mypy` is clean
  on `ep.py`, `_rule_learners.py` and the new test. Targeted tests,
  `pytest -n 4 tests/unit/test_ep_sieve_reuse.py test_ep_contract.py test_learned_rule_ep.py
  test_ep_exact.py test_learned_rule_ep_declared_design.py`: 244 passed, 1 skipped (a pilot not yet
  run). The Fortran fit-level control ran on this BLAS; it did not skip.

## Findings

### 1. Minor (witness). The rule learner's per-size witness cannot see the size step, and `uncached` does not restore its per-size pieces

`tests/unit/test_ep_sieve_reuse.py:313-341` (`rule_fit`,
`test_the_ep_rule_learner_equals_its_per_size_fit`) and the `uncached` fixture (`:204-215`). The
witness compares only psi and influence curves. Those depend on the size step only through the
chosen size, so a bug that moves the CV risks without flipping the argmin passes. The fixture also
patches `_FitState.pieces`, which the rule learner does not use; it caches its pieces in the
`cached` dict (`_rule_learners.py:558-562`). The plan says the fixture re-reads the inputs per size
for both learners, but for the rule learner both arms of the comparison share the cache.

- Mutation M2 (reversed `take` positions in `SieveDesigns.at`): 15 EP witnesses fail. The rule
  witness and all of `test_learned_rule_ep.py` pass (79 passed).
- Mutation R3 (pieces reused across inner folds with equal row counts): the rule witness passes.
  It is caught only by `test_learned_rule_ep.py`'s risk-arithmetic tests (3 failures).

**Fix:** in `rule_fit`, wrap `ep_fold_curve` (as the rule work guard already does) and add each
returned `EPRuleRecord`'s `cv_risks` bytes, `chosen` and `seeds` to the compared tuple. Then make
the per-size arm also re-read the rule learner's pieces. The simplest route is to give
`_FitState` a reader callable (`_FitState(read=lambda: nuisance_pieces(...), designs, values,
width)`) and use it in `ep_fold_curve` in place of the `{"values", "designs", "pieces"}` dict, so
that one fixture patch covers both learners. This also removes the string-keyed cache (finding 6).

### 2. Minor (witness). The nesting witness does not compare strides or Fortran contiguity, as the plan says it does

`tests/unit/test_ep_sieve_reuse.py:96-100` (`assert_same_design`) checks dtype, shape,
`c_contiguous` and bytes. The plan ("Layout (gating, 6)") and design review finding 6 require
strides and both contiguity flags. I checked every `NESTED` family at every size: adding
`cached.strides == own.strides` and `cached.flags.f_contiguous == own.flags.f_contiguous` gives 0
mismatches. **Fix:** add the two assertions.

### 3. Minor (witness). The rule learner's held-out keying has no witness

The check is at `_rule_learners.py:612`. Mutation R2 replaced it with `if not held_designs:`, so
the first fold's held-out design would be reused for any later mapping. All 117 tests in
`test_ep_sieve_reuse.py` and `test_learned_rule_ep.py` still passed. The guard is defensive today,
because `cross_validated_risks` passes one mapping per fold and builds a new predictor per fold.
No live result is wrong, but the copy is unguarded while the EP copy has
`test_each_held_out_mapping_gets_its_own_design`. **Fix:** run the same probe through the rule
learner, for example by patching `ep.cross_validated_risks` during `rule_fit()` with the probing
wrapper.

### 4. Nit (docstring). `read_only_pieces` has no Parameters or Returns

`ep.py:858-867`. The name is public and `_rule_learners.py` imports it across modules, but the
docstring is a three-line summary with no sections. numpydoc `validate` reports PR01 and RT01. The
module is not rendered, so the Sphinx build is unaffected, but its sibling `nested_columns`
follows the house form. **Fix:** add `pieces : _Pieces` and a Returns section, with a one-line
summary.

### 5. Nit (robustness). `nested_columns` now calls `==` on same-type bases

`ep.py:782`: `type(member) is type(family) and member == family`. The baseline never compared
bases. A subclass of a shipped basis that adds an ndarray dataclass field (accepted by
`check_basis` through `isinstance`) would raise `ValueError` ("truth value ... ambiguous") here,
in a CV fit that the baseline completes. This is exotic and no shipped type reaches it. **Fix
(optional):** test `_nests` on both before the equality, and treat an exception from `==` as "not
the family": wrap it in `try` and return `None` on `(ValueError, TypeError)`.

### 6. Nit (simplification and consistency) in `ep_fold_curve`

`_rule_learners.py:545-562, 595-616`. `reads()` takes an unused `fitted` parameter. The cache is a
string-keyed dict that duplicates `_FitState`. Unlike `EPEstimator` (`len(sizes) > 1`), the CV path
always passes the family, even when `max_size == 1`. That is harmless, because the family then is
the member and is returned without a copy, but the two learners are written differently. Finding
1's `_FitState(read=...)` refactor removes all three.

### 7. Nit. Resolving the largest member earlier

`_rule_learners.py:595` resolves it before the first inner nuisance fit, and `ep.py:1331` resolves
it before `member(1)` in `check`. In the baseline, a nuisance-fit `DataError` in the rule learner
would have come before a resolution error. The only resolution error, `Indicators` without
levels, is refused upstream in both arms with the same text, so nothing observable changes. A
one-line comment at line 595 would state why the order is safe.

## Mutations run (scratch edits in place, restored with `git checkout`; tree clean at the end)

| id | mutation | target witness | outcome |
| --- | --- | --- | --- |
| M1 | remove `del predict, held` (`ep.py:521`) | release | `test_no_fold_state_outlives_its_fold` fails (1 failed) |
| M2 | `take(positions[::-1])` in `SieveDesigns.at` | nesting, cached vs per-size | 15 fail (8 nesting, 7 EP fit). The rule witness and `test_learned_rule_ep.py` pass: finding 1 |
| M3 | fancy indexing `self._design[:, positions]` | layout | 15 fail, including `test_fancy_indexing_would_change_the_layout` and 6 EP fits |
| M4 | read-only flag removed from `read_only_pieces` | read-only pieces | `test_a_size_step_that_writes_into_a_shared_input_raises` fails |
| M5 | fallback removed (`except ()`) | fallback | 3 fail (both error types, and the domain-text check) |
| M6 | `_nests` uses `isinstance` | subclass | `test_a_subclass_of_a_nested_basis_is_not_nested` fails |
| M7 | EP held-out keying reduced to `if not held_designs` | keying | `test_each_held_out_mapping_gets_its_own_design` fails |
| M10 | family design left writable | read-only family | 2 fail |
| M11 | `check` shares the family for a single size | single-size work guard | `test_a_single_size_never_evaluates_the_family` fails |
| R2 | rule held-out keying reduced to `if not held_designs` | (none) | 117 passed: finding 3 |
| R3 | rule pieces reused across inner folds of equal size | rule cached vs per-size | rule witness passes; 3 risk-arithmetic tests in `test_learned_rule_ep.py` fail: finding 1 |
| R5 | rule CV path without the family (`reads(rows, fitted)`) | rule work guard | `test_the_rule_learner_evaluates_the_basis_once_per_set_of_rows` fails |

My first R3 attempt referenced an undefined name and failed for that reason. It was discarded and
rerun with a module-level dict; the result above is from the rerun.

## Remediation (implementer, 2026-11-18, cleverly-tmle `1b8694a`)

| finding | done |
| --- | --- |
| 1 rule witness narrow; uncached misses rule pieces | `FitState` now takes a `reader` and both size steps use it, so the `uncached` fixture covers both; `rule_fit` digests every fold's `EPRuleRecord` (mode, sizes, risk bytes, chosen). Reversed positions now fail the CV rule witness |
| 2 strides and Fortran flag | added to `assert_same_design` |
| 3 rule held-out keying untested | `test_the_rule_learner_keys_each_held_out_mapping`; removing the identity check fails it |
| 4 `read_only_pieces` docstring | Parameters and Returns added |
| 5 `==` on a subclass with an array field | `_equal` returns `False` where the comparison gives no truth value |
| 6 `reads` dict and eager family | replaced by `FitState`; the family is resolved only when the CV branch has two or more sizes |
| 7 resolution order | comments at both sites name the upstream refusal |

Design review 2's witness findings (4 to 8) are in the same commit: declared-learner work guards
(`F + 2`, `F + 1` per rule curve; forcing the held-out read fails both), the fit-level layout
control skips on an equal Fortran digest, the release witness counts without `gc.collect()`, and a
rule-learner release witness. Targeted tests: 320 passed, 1 skipped.
