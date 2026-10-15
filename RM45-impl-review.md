# RM45 implementation review

Target: `cleverly-tmle` branch `claude/project-thread-eimhlw`, commit `77c9ac3b`, diff
`git diff origin/main...HEAD` (12 files, +583/-28). Plan: `RM45-plan.md` and its outcome note.

## Verdict

**Approve after one SHOULD-FIX.** All three defects are handled correctly, and the tests pin them.
The mutation controls fail when the fixes are removed. No registered study can move. The one
SHOULD-FIX: `_stored_pairs` silently collapses duplicate keys in a tuple-of-pairs input. That is a
new input form the constructor now accepts. It is small, and it needs a guard and a test.

## What I ran

| check | result |
| --- | --- |
| new and touched modules: `test_design_replace`, `test_empty_baseline_refusal`, `test_longitudinal_support_frame`, `test_longitudinal_data`, `test_sequential_baselines_declared` | 149 passed |
| neighbours: `test_refusal_codes`, `test_refusal_paths`, `test_sequential_baselines`, `test_causal_study`, `test_longitudinal_mtp_compositions`, `test_documentation_api` | 494 passed |
| mutation: `cleverly.study._stored_pairs` patched to identity (pytest `-p` plugin, no repo edit) | `test_design_replace`: 31 failed, 12 passed |
| mutation: `to_frame` re-fills `epsilon=0.0` and `converged=True` on bare rows | `test_longitudinal_support_frame`: 5 failed (all 4 baseline cases and the mixed-row control) |
| `ruff check` on the changed files, `ruff format --check src tests/unit docs`, `mypy` on `study.py` and `validation/longitudinal.py` | clean |
| `python -m tests.prose` | no gated finding; no new advisory long sentence on any changed line |
| `nox -s docs` | not run here (no nox, offline). The outcome note reports a `sphinx-build` with 183 offline intersphinx/glossary warnings, so the `-W` gate is unconfirmed until CI. The new anchors resolve: `user-guide/longitudinal.md` has `### What the reader refuses`, and `roadmap.md` has `### X63. Missing data, intermediates and designs` |

## (1) Support frame for untargeted sequential baselines

Correct.

- `_longitudinal_stagewise` (`validation/longitudinal.py:644-657`) now writes `epsilon=()` and
  `converged=None` when `step.fluctuation is None`. Only `baselines.py:222`, `baselines.py:625`,
  `sdr.py:640` and `ipsi.py:529` build such steps. Every LTMLE step (`sequential.py:2441`,
  `msm.py:741`) carries a fluctuation, so no LTMLE row becomes `None`. The hazard path
  (`step is None`) keeps `(nan,) * k` and the hazard verdict. That tuple is truthy, so the hazard
  frame keeps both columns, as before.
- `to_frame` keeps the SDR/IPSI branch first (every row has `sdr`). Baseline steps have
  `regression_target=None`, so `_sdr_node_row` returns `None` and they reach the new
  `any(row.epsilon ...)` branch, which drops both columns. Mixed rows fill `nan` and `None`.
- Readers of `LongitudinalStageRow.converged`: none outside `to_frame`. The grep found
  `validation/longitudinal.py:301` (this frame) and `:370` (`LongitudinalScoreRow`, a different
  class). `assessment.py:3008-3009` and `:3665` read only `share_truncated`, `effective_n` and
  `n_followed`. `RegimenFit.converged` (`sequential.py:751`) and `result.converged`
  (`estimator.py:2189`) read the steps, not the rows, and are unchanged. No serializer names the
  row class, and a frozen dataclass with `None` pickles. Under the no-compat policy a saved older
  report needs nothing.
- Side effect, in scope: SDR and IPSI rows also change from `converged=True` to `None`. That is
  the same correction (no solver ran). No test or doc read the old value.

## (2) `_stored_pairs` normalizer

Correct for its purpose. `replace(design)` now round-trips all four designs. Nested per-node pairs
on `LongitudinalTreatment` also round-trip, including tuple levels of a vector node (probed:
`{"a1": {(0, 1): "p01", (1, 0): "p10"}}` round-trips). The tests compare `replace` with direct
construction for 30 field changes. They also include a fit-level control:
`test_a_replaced_panel_fits_identically_to_one_built_directly` fails if `replace` keeps or drops
the mapping.

Boundary probes (plain constructor, no `replace`):

| input | result | judgement |
| --- | --- | --- |
| `PointTreatment(treatment_probabilities=((0, "p0"), (1, "p1")))` | accepted | new public form; inherent to making `replace` work. The plan's "public input forms do not change" is not literally true |
| `PointTreatment(treatment_probabilities=((0, "p0"), (0, "p1")))` | accepted as `((0, "p1"),)` | **SHOULD-FIX**: silent last-wins |
| `PointTreatment(treatment_probabilities=(([0], "p0"),))` | `TypeError: unhashable type` | NIT: was `DataError` |
| `((0, array), (1, array))` | `DataError` (same text) | correct |
| `()` on `PointTreatment` | `DataError` | correct |
| `()` on `LongitudinalTreatment` treatment or censoring probabilities | accepted as `()` | same as `{}`, which main already accepts; not a regression |
| `LongPanel(treatment_probabilities=[("a", "pa")])` or `"pa"` | `AttributeError` | pre-existing on main; out of scope |

## (3) Empty-baseline refusal kept as `implementation_gap` under X63

The claims hold, and the RM42a contract is met.

- `longitudinal/data.py:1307-1314`: `if baseline is None` raises `DataError` with
  `reason=IMPLEMENTATION_GAP`, `alternative=NO_ALTERNATIVE`, `roadmap="X63"`. The rendered message
  carries "X63 in docs/roadmap.md tracks this" (asserted in `test_empty_baseline_refusal.py`).
- `data/validate.py:510-518`: `check_covariates` refuses zero columns with the same code and
  `roadmap="X63"`. The decision is therefore consistent with the point-treatment path.
- `docs/roadmap.md`: X63 part (c) is "a fit with no covariates" and now names the three layouts.
  X65 part (g) (`roadmap.md:1587`) reads "It depends on X63 part (c)". The X63 heading exists. The
  RM42 contract wants an owning heading or row and the id in the refusal text, and both hold.
- The tests cover the wide frame, the long panel and `TimeToEvent`. They assert the code, the id,
  the alternative and the text, with a one-covariate control. The refusal fires at `CausalStudy`
  construction, so it fires before any learner.
- Keeping it is the right call. Lifting it needs an intercept-only nuisance design across
  learners plus the X63 acceptance checks, and that is feature work.

## (4) Docs and ledger

- `sequential-baselines.md` `## Diagnostics`: short sentences, a named actor, and the test is
  cited. Accurate.
- `scope-and-refusals.md` row: the code, the raising class, "before any learner" and the test
  file are all correct, and the X63 link anchor matches.
- `user-guide/longitudinal.md`: the `baseline=` row and the refusal row are accurate. "The wide
  layout refuses the same declaration" is verified by the `_wide` case.
- `roadmap.md` X63: the intro now names `LongitudinalData`. The new acceptance bullet ("a long
  panel with no baseline covariate equals the equivalent wide frame exactly") is a sound check.
- `tests/prose-report.md`: one row for `evidence.md:101` (hash `ae2a94cffa6a`). `evidence.md` is
  not in this diff, and that hash is absent from main's ledger, so this judges a finding already
  unjudged on main. The reason is accurate for that paragraph. It is acceptable, but it is outside
  RM45, so say so in the PR body.

## (5) Registered studies

No study can move. No module under `tests/studies` or `tests/canonical` calls
`diagnostics.support()`, reads a `LongitudinalStageRow`, or calls `replace` on a design. The
`dataclasses.replace` hits there act on laws and specs, and the `support()` hits are
`gm_outcome_support()`. The normalizer's new branch runs only on a tuple-of-pairs input, which main
refused. The refusal edit changes a message and a code, not a result.

## Findings

### SHOULD-FIX

1. **Duplicate keys in a tuple-of-pairs input are dropped silently.** Evidence:
   `PointTreatment(outcome="y", treatment="a", adjustment=["x"], treatment_probabilities=((0, "p0"), (0, "p1")))`
   stores `((0, "p1"),)`. A stored form never holds duplicates, because it came from a mapping, so
   only user input reaches this case. The input is a contradictory declaration.
   Fix: in `_stored_pairs` (`study.py:646`), convert only when the keys are unique and hashable.
   Otherwise return the value unchanged, so each design's existing `DataError` fires. Or raise a
   `DataError` that names the repeated key. Then add both cases to
   `test_a_value_that_is_not_a_declaration_is_still_refused`. Also correct the plan/PR wording:
   the constructor now accepts the stored tuple-of-pairs form, so the public input forms do widen.

### NIT

2. An unhashable key in a tuple of pairs raises `TypeError` instead of `DataError`. The guard in
   finding 1 also fixes this.
3. `test_a_value_that_is_not_a_declaration_is_still_refused` uses no tuple-shaped input, so it does
   not exercise the boundary `_stored_pairs` adds. Add a tuple of 3-tuples, `((0, array),)`, and
   `()` on `PointTreatment`.
4. The `LongitudinalDiagnostics` docstring names SDR but not IPSI among the fits whose rows now
   carry `converged=None`. It also does not state the `nan`/`None` fill for mixed rows. One
   sentence fixes both. "**On an SDR fit** five columns take their place" now follows a paragraph
   about all no-fluctuation fits. Write "replace the targeting columns" to keep the antecedent.
5. `to_frame` on an empty report now omits `epsilon`/`converged`. Main emitted them as empty
   columns. No caller is affected. Mention it only if someone builds empty reports.
6. Record in the PR body that the `evidence.md` ledger row and the known
   `test_ctmle.py::...test_but_oat_reports_the_table_from_its_own_fits[per_arm]` failure come from
   main, not RM45. Run `nox -s docs` in CI, because the local `-W` build was not clean offline.

## Disposition (2026-10-15)

SHOULD-FIX and NITs 2, 3, 4 done in the library commit after 77c9ac3b (DataError for a repeated or unhashable key, tuple-shaped refusal tests for the four designs, docstring fixes, plan wording corrected). NIT 5 and 6 noted: no caller builds empty reports; the `evidence.md` ledger row was dropped after main split that paragraph, and the `test_ctmle.py` per-arm failure is still on main after the merge (db00dea1), owned by X58.
