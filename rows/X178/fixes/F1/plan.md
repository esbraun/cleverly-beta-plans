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
   - `None`, `str`, `int`, `bool`; `float` (JSON writes the round-trip repr; `nan`, `inf`
     written as tagged strings so `json.dumps` with `allow_nan` stays unambiguous);
     `np.generic` via `.item()`.
   - objects with `_cache_token` (unchanged; before the mapping branch).
   - `np.ndarray`: a numeric, bool, datetime or fixed-width string dtype digests its contiguous
     bytes with shape and dtype (as now); an `object` dtype keys its shape and each element
     through `exact_key` (its bytes are pointers, so today two equal object arrays miss and a
     reused address could collide).
   - pandas `Series`, `DataFrame`, `Index` (detected by module name, as `_pack_cached` does, so
     no import): the type, `name`, column labels, each column's dtype and values (through the
     ndarray branch of `to_numpy()`), and the index the same way. polars `Series` and
     `DataFrame`: type, name or columns, dtypes and values.
   - any other object with `__array__`: type name plus the ndarray branch of `np.asarray`.
   - `Mapping` (sorted by `str(key)`, as now, but a mapping whose keys collide as strings, such
     as `1` and `"1"`, raises `NoExactKey`), `tuple`/`list` (tagged by type so `(1,)` and `[1]`
     stay apart only where they did before: keep today's untagged list so existing keys of
     plain arguments are byte-for-byte unchanged), `set`/`frozenset` sorted by the key's JSON.
   - `Enum` members: qualified class name and member name.
   - dataclass instances: qualified type and each field through `exact_key`.
   - scikit-learn-style estimators (`get_params` callable): qualified type and
     `get_params(deep=False)` through `exact_key` (nested estimators recurse).
   - functions and classes defined at module level: `module.qualname`. A lambda or a
     `<locals>` function raises `NoExactKey` (no identity key, since an address is reused).
   - anything else raises `NoExactKey`.
2. `_cached` catches `NoExactKey` from `_cache_key`: it computes, returns the answer unfiled
   (copied per F7), and files nothing. `AssessmentFacade._invoke`'s alias filing
   (`assessment.py:3722`) skips the alias in that case, and every other `_cache_key` /
   `_normalize` caller (grep) is checked to handle the exception or to take only exact values.
3. Docs: the module docstring and `AssessmentCache` docstring say an argument with no exact key
   is computed every time and never filed; the assessment user guide's cache paragraph gets the
   same sentence.

## Why not repr with a digest of `str(value)`, or pickle bytes

`str` is the same elided text. Pickle bytes of equal objects can differ (dict order, memo
sharing) and are unstable across versions; the saved cache would then miss on load. The branch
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
- unchanged keys: the key strings of a fixed set of plain requests (`support()`,
  `score_equations(tolerance=1e-3)`, `evalue(estimand="ate")`) equal their pre-fix strings, so a
  saved cache still hits after the fix (save files keep their caches).
- existing cache tests (`tests/unit/test_assessment_cache*.py`) run unchanged.

## Study impact

None: no study reads a cache key, and a correct key changes only answers that were wrong.
`study moved: none`.
