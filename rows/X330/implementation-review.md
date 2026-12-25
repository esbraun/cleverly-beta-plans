# X330 part A implementation review

Reviewed 2026-12-25: cleverly-tmle `36e56a91..d93337d63`. Nothing in the repository was edited. The full and fast suites were
not run.

**Verdict: approve after the minor fixes.** No blocker and no major finding. No label, limit, note, message, estimate or
refusal differs. The findings are gaps in the new layout checks and comments that are false in their new module.

## What was checked

- **Identity, by a separate comparison** (runtime objects, not `registry_dump.py`). All 251 point rows and 208 longitudinal
  rows are equal in order, in every field, and in container type and inner order. Every module-level value is equal, wherever it
  moved. Every joined table has the same content and the same type (`dict` or `MappingProxyType`). Only the key order changed, in
  13 tables, and the rows built from them did not change.
- **Functions.** Bytecode, constants, defaults, annotations and docstrings are equal for every function kept whole.
  `_with_targets` differs as intended (`_joined` replaces two calls). `_with_shortfalls` and the two `_x76_stopping_*_rows`
  differ in the raw comparison, but their source is identical. The other differences are the cut functions.
- **Comments.** No comment line is lost except five section banners. The `STUDIED_DESIGNS` note was rewrapped to name its limits.
- **Readers.** Each name that a tracked `.py`, `.ipynb` or `.md` file reads from `_support_rows` still resolves, except two names
  in `tests/canonical/few_cluster_adaptive_learners` (`README.md:6`, `regenerate.py:177`) that were already gone in the base.
- **Patching.** Each name that a test patches on `_support_rows` is read there at call time by its reader in `src`. One
  patched name is also read by a moved function: `measured_shifts` (`_tmle.py:1984`) reads its own `STUDIED_SHIFT_PAIRS`, so the
  patch at `test_policy_map_label.py:494` no longer reaches it. That test passes, and an empty table there would only raise.
- **Pickles.** `RatioCell`, `TheoryAnchor` and `_RestrictedCalibration` have a new `__module__`. Nothing outside the registry
  names them, so no reader of a saved result was found that depends on it.
- **Imports.** Each family module imports first in a fresh interpreter, so there is no cycle. Three timings per tree overlap
  (30 to 46 ms before, 32 to 50 ms after).
- **Tests and tools.** 8,859 tests passed in 13 targeted modules: layout, docs map, tiers, refusal codes, provenance, dispositions,
  band cells, prose, links, policy maps, classify cache, long horizon and cluster limits. Ruff passes; mypy passes on
  `_support_rows.py`. The wheel takes all of `src/cleverly`.
- **Test edits.** They change import locations, one path key and one comment. No assertion is weaker.

Mutations of a copy, against `test_support_registry_layout.py`:

| mutation | result |
| --- | --- |
| builder dropped, builder listed twice, entry in another family, unlisted module, whole builder copied to another family | fails or stops the import, as it should |
| `SHORTFALLS` defined in `_build.py` or `_limits.py` | passes (finding 1) |
| table in `FAMILY_TABLES` that no line joins | passes (finding 2) |
| new `D99` row built by `_ltmle.py` | passes (finding 3) |
| unlisted builder without the `_rows` suffix, or with a default parameter | passes (finding 4) |
| private table name `_SHORTFALLS` | passes (finding 4) |
| `STUDIED_DESIGNS` entry for `G11` in `_ltmle.py` | passes (finding 12) |
| two builders swapped | passes; the registry dump covers order for this change |

## Findings

1. **Minor: a family table in a shared module is lost silently.** `_check_families` (`src/cleverly/_support_rows.py`, last
   function) reads only `_FAMILIES`. A `SHORTFALLS` in `_build.py`, `_limits.py`, `_exempt.py` or `_theory.py` is not joined and
   not refused, so a red cell would not reach its label. Fix: in the layout test, require that no shared module defines a name in
   `FAMILY_TABLES`.
2. **Minor: a name in `FAMILY_TABLES` need not be joined.** The list permits the table, but nothing checks that `_joined` is
   called for it. All 21 are joined today. Fix: derive the check from one place, for example record the names that `_joined` serves
   and compare them with `FAMILY_TABLES` at the end of the import.
3. **Minor: a row built in the wrong family passes.** The layout test checks a table entry against its own module, but not a row
   id against its family. Plan section 3 fixes that map. Fix: test the id prefixes or numbers of each module, or say in the test
   docstring that this is not checked.
4. **Nit: the builder and table filters have holes.** `built()` (`tests/unit/test_support_registry_layout.py`) skips a builder
   without the `_rows` suffix or with a parameter, and `_check_families` skips a private or lower-case mapping. Fix: select
   functions by their return of `SupportRow`, or state the naming rule in `_support_families/__init__.py`.
5. **Minor: three comments are false or stranded in their new module.** They were already misplaced in the base, but a family
   module makes them misleading.
   - `_support_families/_ltmle.py:432-444` says "The longitudinal rows: `LTMLE`, `SDR`, ... `G63`" directly above
     `_learned_regimen_rows`, which builds `G47` only, in a module without `SDR`, `G28`, `G46` or `G60`.
   - `_support_families/_projection.py:22` says "The point-treatment rows: `T`, `D`, `C`, `T35`, `AI`" above
     `_projection_rows`, which builds `T49` and `T50`.
   - `_support_families/_build.py:407-409` says "The point rows of the X76 option studies, one function per part". Those
     functions are now in `_tmle.py` and `_ctmle.py`.

   Fix: delete the three, or move the first two to `LONGITUDINAL_ROWS` and `POINT_ROWS` in `_support_rows.py`.
6. **Minor: both `_measured_bands` docstrings describe the other family.** The copy in `_sdr.py` speaks of "the two long-horizon
   bands", and the copy in `_long_horizon.py:475` of `G23.cross_fitted`. Neither builds the row it names. Fix: keep one clause in
   each.
7. **Nit: four references no longer resolve in their module.** `_support_rows.py:317` (`_t_band`), `:341` (`_lh_note`), `:411`
   (`_band`), and `_support_families/_build.py:805` (`POLICY_CELLS`). Fix: give the full path.
8. **Nit: the pull request needs a docs waiver.** `python -m tests.docs_impact --base 36e56a91` fails on
   `docs/technical-reference/index.md`, which is routed and not changed. Fix: read the page, then waive it with the reason or edit
   it.
9. **Nit: one path lost its `src/`.** `tests/studies/evidence/support_dispositions.py:1247` says
   `cleverly/_support_families/_mtp.py`, where the line named `src/cleverly/_support_rows.py` before. Fix: restore the prefix and
   rewrap.
10. **Nit: `_ctmle` now has two meanings.** `_support_rows._ctmle` was a function and is now a module, and `_build._ctmle` is the
    function. No reader breaks. Fix: rename the function, for example `_ctmle_engine`, if the split script allows it.
11. **Nit, for a later rerun.** `tests/studies/projection_evidence.py:873` and `projection_methods.py:724` list
    `_support_rows.py`, which no longer holds the `T49` and `T50` rows. The lists must stay equal to the recorded manifests now. Add
    `_support_families/_projection.py` and `_build.py` when either study next runs.

12. **Nit: a longitudinal `STUDIED_DESIGNS` entry in a family is overridden without an error.** `_support_rows.py` joins
    `{**_joined("STUDIED_DESIGNS"), **LONGITUDINAL_DESIGNS}`, and `G11` is in both after the mutation. The base had the same rule,
    but the new join promises to refuse a repeated key. Fix: refuse an overlap there too.

## Not checked

The full fast suite, `nox -s docs`, and the 2,826 case lines, which were not rerun here. Equal rows, tables and function code
imply equal classification, because `_support.py` did not change.

## Remediation (cleverly-tmle `f13512fc9`)

| finding | answer |
| --- | --- |
| 1, 2, 3, 4, 12 | adopted: import refusals and layout tests, each with a control |
| 5, 6, 7, 9 | adopted. The reference in the docstring of `_policy_weighted` stays, so that the dumps stay equal |
| 8 | a waiver in the pull request body |
| 10 | rejected: no reader breaks, and a rename would touch every C-TMLE row |
| 11 | noted in progress.md for the next run of either study |
