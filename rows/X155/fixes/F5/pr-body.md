<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq5g2q1zXGXvQZfFNqYNaV9d)_

## Summary

Audit finding X155-F5 (major, memory). `fit_dictionary` kept every distinct joint categorical level of an outer fold's training rows as a tuple of Python floats, in every fold and for every dictionary. On a wide binary history nearly every row is its own level, so a direct `riesz_tmle` fit with `DirectRiesz(dictionary=Linear(...))` peaked at 11.47 GB at the audit's R0 cell (n = 100,000, p = 100, a 57 MB dictionary), against 1.19 GB for the analytic route on the same data.

- The default dictionary holds its joint levels as an `(L, k)` array from `np.unique(..., axis=0)`, and `_codes` looks rows up with one vectorized `np.unique(..., return_inverse=True)`. The order is the lexicographic order the sorted tuples had, so codes and columns are unchanged.
- A declared dictionary never codes the joint levels, so it holds none (`levels` has shape `(0, k)`). The appendix start (`low_columns`) reads a new `column_values` field: each categorical column's sorted training values, the same values it read off the joint levels before.

Measured on the audit harness cell (peak in GiB) (route `rows/X155/probes/route_riesz.py`, R0, L0, `dictionary="linear"`): 11.47 GB and 95 s before, 1.63 GB and 60 s after (overhead 59 s). Evidence is in cleverly-beta-plans `rows/X141/audit-evidence-X155.md`.

Left as is, with the reviewer: each fold still stores the sorted training values of every continuous column (`knots`, about four designs at R0) for a declared dictionary, which only the appendix start reads, as on main. A refused default dictionary still builds its level array (one `np.unique`, transient) before R-D4 refuses.

## Tests

- `test_the_default_codes_are_the_sorted_joint_levels_of_the_training_rows`: the array levels equal the sorted tuples of the training rows; each row's code matches the old dict lookup, including a `-0.0` and a level seen only off the training rows (unknown, zero on every crossed column); `column_values` hold each column's values.
- `test_a_declared_dictionary_holds_no_joint_levels`: 20,000 rows of 30 binary columns; the fold keeps no joint levels, and its pickled size is under a twentieth of the design.
- Both fail on main. Targeted runs: `tests/unit/test_riesz_*.py`, ruff, mypy. The full suite runs in CI.

## Docs

Docs-waiver: docs/technical-reference/riesz-tmle.md: the page defines the dictionary by its columns and joint levels, which are unchanged; it says nothing about how a fold stores them.
Docs-waiver: docs/technical-reference/scope-and-refusals.md: no refusal or its text changes.
Docs-waiver: docs/user-guide/capabilities.md: no capability or label changes; the fits are the same, with less memory.

study moved: none (exact: codes, columns and estimates are unchanged)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Zr2xouBuqxgKzK2C7
