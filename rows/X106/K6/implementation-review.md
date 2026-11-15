# X106 part K6 implementation review

Reviewed: `git diff b2cc2573..dadd9ea7` (branch `claude/x106-part-k6`, one commit
`dadd9ea7 Write the Mammen multipliers in two exact passes instead of a fill and a masked copy`),
against comparison-plan.md rev 2 (K6a only; K6b withdrawn) and design-review.md. Code read and run
in `/home/user/cleverly-tmle` at the candidate head; old code taken from the diff's removed lines.
NumPy 2.5.4, Python 3.13, thread variables at 1. 2026-11-15.

## Verdict

**Merge.** The three nits are optional test tidies; none is a code defect or a blind spot of the
suite as a whole.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 0 |
| nit | 3 |

## What was checked

- **Scope.** The diff touches one branch of one function: the Mammen branch of
  `_fill_multipliers` (`src/cleverly/inference/multiplier.py`), 2 lines of code replaced and 5
  comment lines added. The Rademacher and normal branches, the constants, the threshold and the
  `rng.integers(0, 2**32, size=out.shape, dtype=np.uint32)` draw are byte-for-byte unchanged.
  K6b's absence matches its withdrawal in rev 2.
- **Bitwise equivalence, by reasoning.** `np.multiply(flags, LOW - HIGH, out=out)` casts the bool
  to 1.0 or 0.0. A set flag gives `1.0 * d = d` exactly; a clear one gives `0.0 * d = -0.0` since
  `d < 0`. Then `-0.0 + HIGH = HIGH`, and `d + HIGH = LOW` exactly because `d = LOW - HIGH` is
  itself exact (the test pins it with `Fraction`). Every elementwise result is exact, so rounding
  mode, SIMD width and FMA cannot change it, and the two ufunc calls store through float64 `out`,
  so nothing contracts across them. `multiply` writes every element of `out` whatever its
  strides, as the old `copyto(out, HIGH)` did. Generator use is identical (one call, same size,
  same dtype). Empty shapes do nothing on either side; no caller passes one.
- **Bitwise equivalence, by fuzz** (scratch script, candidate import, reference = the old three
  lines verbatim): 600 cases, rows 1 to 59, columns 1 to 299, C and Fortran bases with NaN
  prefill, full, `[1::2, ::3]` strided and offset-slice views, every fifth one transposed, random
  seeds; whole base buffer compared by `tobytes()` and generator state compared after the fill: 0
  mismatches. Also 40 x 100k: equal.
- **Callers.** `_multipliers` (`multiplier.py:533`, `np.empty(shape, dtype=float)`) and
  `_two_point_statistics` (`multiplier.py:636`, `xi = buffer[:size]` of a C-contiguous float64
  buffer). Both float64, as the new comment states.
- **Memory.** `tracemalloc` peak of one 40 x 100k fill: 20.0 MB, which is the uint32 draw (16 MB)
  plus the bool flags (4 MB). The bool-to-float cast inside `multiply` is buffered and allocates no
  full array, so the docstring's "allocating nothing large" still holds. Time: 16.0 ms per fill
  (min of 7), in line with the plan's 15.0 ms proposed figure.
- **The tests against the plan.** `_reference_fill` is the removed code verbatim (same three
  lines, same names). Shapes are exactly the plan's list (1x1, 1x7, 1x9, 3x1, 5x8, 4x1001,
  257x33), each checked by bytes and by generator state after the fill. Views are the plan's five
  (contiguous, leading block `base[:5]`, strided `[::2, ::3]`, transposed, Fortran), NaN
  prefilled; the test compares the whole base, so elements outside the view are checked untouched
  as well, and `not np.isnan(target).any()` proves every element of the view is written. The
  `Fraction` checks, the two-point bit set and the swapped/wrong-step mutation control are all
  present. 40 x 100k is left to the harness, as the plan says.
- **Mutation run** (scratch script that substitutes a mutant for `_fill_multipliers` in the test
  module and calls the three new tests; candidate restored after). Results, as shapes / views /
  exactness test:

  | mutant | shapes | views | exact |
  | --- | --- | --- | --- |
  | candidate | pass | pass | pass |
  | LOW and HIGH swapped | FAIL | FAIL | pass |
  | step `HIGH - LOW` | FAIL | FAIL | FAIL |
  | `add` pass dropped | FAIL | FAIL | FAIL |
  | flags inverted | FAIL | FAIL | pass |
  | last column not written | FAIL | FAIL | FAIL |
  | float32 step and offset | FAIL | FAIL | FAIL |
  | draw generated transposed | FAIL | FAIL | pass |
  | one extra draw after the fill | FAIL | pass | pass |
  | writes into a contiguous copy | pass | FAIL | pass |
  | `<=` in place of `<` on the threshold | pass | pass | pass |

  Every real mutant is caught by at least one test. The `<=` mutant differs only when a draw
  equals the threshold exactly (probability `2**-32` per element), so no sampled test can see it;
  that line is unchanged by the diff and the existing moment tests in `test_band_scale.py` pin the
  threshold's probability. Not a finding.
- **Tests run** (single process, `-p no:cacheprovider`): `tests/unit/test_exact_hot_paths.py`:
  36 passed. `tests/unit/test_band_scale.py` and `tests/unit/test_inference.py` with
  `-k "multiplier or fill or mammen or Mammen or rademacher or block"`: 27 passed.
- **Tooling**: `ruff check` and `ruff format --check` on both files: clean. `mypy` on
  `multiplier.py`: no issues.
- **Comments.** The new Mammen comment is accurate: two passes, "about 4x" matches the plan's
  19.0 ms to 4.7 ms for the write step, both exactness claims and the `-0.0 + HIGH` case are true
  and are pinned in the tests, and the float64 precondition matches both callers. It describes the
  new write, not the old one (design review 10). The module docstring of the test file is updated
  to cover the Mammen fill and stays true (every test there compares with a plain form).
- **CLAUDE.md**: no compatibility code, no docs touched, so no prose ledger change is due. The
  nonzero-witness rule is met: the `-0.0` term that vanishes in the clear-flag case is pinned by
  the bit-set check, and the mutation run above shows the byte tests fail on a wrong sign, step,
  mask or write.

## Findings

### 1. (nit) The views test does not compare generator state

Evidence: the "one extra draw after the fill" mutant passes
`test_mammen_fill_writes_every_element_of_a_view`, because that test checks bytes and NaN-freeness
but not `bit_generator.state`. Design review 3 asked for the state check after each view fill.
The shapes test catches the mutant, so the suite is not blind.

Remediation: keep the two generators in variables and add
`assert rng.bit_generator.state == twin.bit_generator.state, name` to the views test.

### 2. (nit) The views test is parametrized by index and builds every view twice

Evidence: `@pytest.mark.parametrize("index", range(5))` gives test ids `index0` to `index4`, so a
failure does not name the view, and `_views()` builds all five buffer pairs twice per case to use
one. The `name != "fortran"` conditional inside the loop plus the dict lookup make the helper
harder to read than the five cases it builds.

Remediation: parametrize over the names and have a helper `_view(name) -> tuple[base, target]`
that builds one pair, called twice; ids then read `[strided]`, `[fortran]` and so on.

### 3. (nit) The mutation control exercises hand-written mutants, not the fill

Evidence: `test_mammen_reference_catches_swapped_points` computes the swapped and wrong-step forms
inline and shows they differ from the reference. That proves the reference can tell them apart,
and it follows the repo's existing mutation-control pattern (for example
`test_marginal_sensitivity.py`), so it is acceptable. It never routes a mutant through the byte
comparison the comment refers to; the mutation run above does show that comparison fails on both.

Remediation (optional): monkeypatch the module's `_fill_multipliers` with each mutant and assert
that the shapes comparison fails, so the control fails exactly when the byte test is wrong. Or
leave it as is.

## Housekeeping

Scratch scripts ran from the session scratchpad with bytecode writing off; pytest refreshed
gitignored `__pycache__` files that already existed under `src/` and `tests/`. No tracked file
changed and `git status` is clean. Scratch directory deleted.
