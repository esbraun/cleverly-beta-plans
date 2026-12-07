# X178-F1 fix plan: cache keys that are exact or absent

Finding: [X178-F1](../../../../external-review/library-audit-2026-12-06/findings/X178-F1.md).
Code branch (cleverly-tmle): `claude/project-thread-h6som5` from main, one PR with F2, F3 and the
minors (`../minors/plan.md`). Related: X172-F11 (`validation/_refute_checkpoint.config_key`),
fixed on X172's branch with its own `_array_like_key`; X172 switches to the helper below once
this PR lands (agreed with the X172 thread 12-07).

## The defect

`_assessment_cache._normalize` (`:88-114`) keys any object it does not recognise by `repr`. A
pandas `Series` or `DataFrame` repr elides the middle rows, so two arguments that differ only
there share a key and the second call returns the first call's answer (`p04`: 0.024 against
3.99). The same fallback reaches every object whose repr is not its content: an ndarray inside a
dataclass field (NumPy elides beyond 1,000 elements), a polars frame, a learner whose
parameters hold an array, two different lambdas (`<function <lambda> at 0x..>` keys by address,
which a collected object can hand to a new one).

The module's own promise is that a key is "built from the operation name and the normalized
arguments" of a pure function. A key that is not exact is a wrong answer, so the rule becomes:
**a key is exact, or the answer is not filed.**

## Change

1. `_assessment_cache.exact_key(value) -> Any` (module-level, documented; `_normalize` becomes
   it). It returns a JSON-serialisable key or raises `NoExactKey(TypeError)`. Branches, in order:
   - `None`, `str`, `int`, `bool`, `float` (JSON writes the round-trip repr and bare `NaN`,
     `Infinity` tokens, which never collide with a string); `np.generic` via `.item()`.
   - objects with `_cache_token` (unchanged; before the mapping branch).
   - `np.ndarray`: a dtype without object fields digests its contiguous bytes with shape and
     dtype (as now); a dtype with `hasobject` keys its shape and each element through
     `exact_key` (its bytes are pointers). A masked array raises `NoExactKey`.
   - pandas `Series`, `DataFrame`, `Index` (detected by module name, as `_pack_cached` does, so
     no import): the type, `name`, column labels, each column's dtype and values (through the
     ndarray branch of `to_numpy()`), and the index the same way. A categorical column also keys
     its categories and their order. polars `Series` and
     `DataFrame`: type, name or columns, dtypes and values.
   - any other object with `__array__`: type name plus the ndarray branch of `np.asarray`.
   - `Mapping` (sorted by `str(key)`, as now, but a mapping whose keys collide as strings, such
     as `1` and `"1"`, raises `NoExactKey`), `tuple`/`list` as today's untagged list (the
     operations' signatures fix each argument's container type), `set`/`frozenset` sorted by
     the key's JSON.
   - `Enum` members: qualified class name and member name.
   - a class (`isinstance(value, type)`) is checked before the two branches below, so a
     dataclass type or an estimator class goes to the function rule.
   - dataclass instances: qualified type and each field through `exact_key`.
   - scikit-learn-style estimators (`get_params` callable): qualified type and
     `get_params(deep=False)` through `exact_key` (nested estimators recurse); any exception
     from `get_params` becomes `NoExactKey`.
   - functions and classes defined at module level of an importable module other than
     `__main__`: `module.qualname`. A lambda, a `<locals>` function, and any function, class or
     estimator (by its class) defined in `__main__` raise `NoExactKey`: a notebook redefinition
     keeps the qualname and changes the body (review 1 R1). A reloaded library module
     (autoreload) is not seen; the module docstring says so.
   - a recursion guard (a `seen` set of container ids) raises `NoExactKey` on a cycle.
   - anything else raises `NoExactKey`.
2. `_cached` catches `NoExactKey` from `_cache_key`: it computes, returns the answer unfiled
   (not copied, F7), and files nothing. `_invoke` (`assessment.py:3722`) guards its comparison
   and skips the alias when either side has no exact key. `_refute_checkpoint.config_key`
   (`:279`, `:287`, `:377`) converts `NoExactKey` into its `_refuse(...)` refusal (one small
   edit; X172's branch also touches `config_key`, so the X172 thread is told).
3. Docs: the module and `AssessmentCache` docstrings; `docs/user-guide/results-assessment.md`
   (the cache promise near line 164: an argument with no exact key is computed on every call,
   so an unseeded refit then draws a new seed each time); `docs/architecture-invariants.md`
   (the caching invariant near line 543 gains "a key is exact, or the answer is not filed").

## Why not repr with a digest of `str(value)`, or pickle bytes

`str` is the same elided text. Pickle bytes of equal objects can differ (dict order, memo
sharing), so equal requests would miss. The branch
list covers every argument type the facades accept today (columns, grids, estimand names,
negative controls, learners, bounds, callables in `refute`), and an unforeseen type costs a
recomputation, never a wrong answer.

## Tests (`tests/unit/test_assessment_cache_keys.py`, new, library tier)

- regression: the `p04` negative control (a `Series` edited in its middle rows) gives the
  second answer, through `result.diagnostics`/`sensitivity`/`refute` routes that take a Series.
- each branch: two values that differ only where repr elides key differently (Series, DataFrame,
  index, 2,000-element ndarray in a dataclass field, object array, polars when installed,
  estimator with an array parameter); equal content keys equal.
- deliberate-mutation witness: monkeypatch the frame branch back to the repr fallback and assert
  the regression test fails (written as a parametrised assertion on `exact_key` returning equal
  keys for the two Series, which the fixed code must not).
- a lambda argument: answer correct, `assessment_cache` unchanged in size.
- a `__main__`-style function redefined with another body: the second call recomputes.
- coverage sweep (review 1 R6): the default bound arguments of every routed sensitivity
  operation, `refute`, the diagnostics methods, and every `default_library` learner and
  `SuperLearner` key without `NoExactKey`, so a new argument type cannot silently stop caching.
- `_invoke` and `config_key` with an unkeyable argument: an answer, and the named refusal.
- existing cache tests (`tests/unit/test_assessment_cache*.py`) run unchanged.

## Study impact

None: no study reads a cache key, and a correct key changes only answers that were wrong.
`study moved: none`.
