# Fix-8 PR 0 implementation review

Reviewed: cleverly-tmle `claude/project-thread-vd8dst` at `f92d3f6` against base `1136744`
(`git diff 1136744 f92d3f6`, 9 files), plan rev 2.1 section 3.1 and the PR 0 rows of section 4.
Tests were run from `git archive` snapshots of both commits in `/tmp/claude-0/fix8-impl-review/`
(nothing written to the cleverly-tmle checkout).

**Verdict: merge-ready** (the findings below are optional polish; none blocks the merge).

Counts: 0 blocker, 0 major, 2 minor, 2 nit.

## Checks

| check | result |
| --- | --- |
| (1) matches plan 3.1 and the section-4 PR 0 rows | no finding. Every 3.1 row is present: `point_key` gains `stopping`, `step_bound`/`iterate` (defaults under `relative`), `outcome_by_arm`, `patience` (declared), `treatment_adjustment` (declared); `longitudinal_key` gains the three stopping options and keys `markov_order` as `is not None`; nearest-row text names differing options; `default_options`, `_x33_options`, `long_row` carry the defaults; `T49`/`T50` override `outcome_by_arm=True`; seven empty row hooks wired into `POINT_ROWS`/`LONGITUDINAL_ROWS`, seven empty case hooks wired into `CASES`; `_option_support.py` untouched; no key option in `OPTION_ALLOWLIST`. Every section-4 PR 0 test exists (`TestOptionKeys`, `test_every_point_row_keys_the_x76_options...`, `test_every_longitudinal_row_keys...`, the `sample_size` + `step_bound=0.05` witness, the relative-step-bound-keeps-T01 test and its control, the reason test) |
| (2) no label or estimator-output change | no finding. Targeted run on `f92d3f6`: 19 support/key/rows/dispositions/stopping/patience/projection/markov/trim/provenance files, 4610 passed; 28 option, AdaptiveIPTW, outcome_by_arm, treatment_covariates, hazard-rule, learned-rule, long-horizon, structural and DRTMLE-evidence files, 1434 passed and 1 failed (the pre-existing survival DRTMLE failure below); 11 more design, band and learned-rule files that import the support rows, 368 passed. `TestRecordSwitch::test_a_point_fit_records_and_changes_no_number` passes. The diff touches only the key, the rows, the reason text and the plain reason; `_stopping_options` reads by `getattr` and mutates nothing. `test_method_evidence.py` imports no support row or key (it reads committed artifacts), so PR 0 cannot move it; the implementer's partial grid run is enough there |
| (3) every option read on every path, and mutation controls can fail | no finding on the code (one minor on test coverage, finding 2). Paths: TMLE, CTMLE, DRTMLE and AdaptiveIPTW all reach the one `options` dict of `point_key` (`_support.py:777-785`); LTMLE (and its hazard/survival path) reaches `longitudinal_key`; SDR has no `stopping` attribute and reads the defaults by `getattr`, as it should; `SurvivalCTMLE` and `SurvivalDRTMLE` refuse every non-default rule, step bound, iterate, `patience` and `ratio_trim` before classification (`collaborative.py:1636-1667`, `drift.py:1673-1681`). No longitudinal estimator takes `outcome_by_arm`, `patience` or `treatment_covariates`. Every row key goes through `row()` or `long_row()` (the only other `SupportKey(` is the structural key), so no hand-built row can lack the new options. Mutation controls run here, on a copy, against `test_support_key.py` + `test_support_rows.py`: dropping `patience`, `treatment_adjustment` or `outcome_by_arm` from the key alone, from `default_options` alone, and from both together (the mutation that would silently put a declaring fit on its default row) each fails 3 to 30+ tests; dropping the `T49` override fails the `T49` case; keying `markov_order` by truth value fails the order-0 case |
| (4) the implementer's decisions | sound; see the notes below |
| (5) docs and prose ledger | accurate (nit 4 on layout). `python -m tests.prose` exits 0 on the branch, and `--update` leaves `tests/prose-report.md` byte-identical, so the ledger is current |
| (6) compatibility rule, needless code | no finding. No migration, alias or backfill. The new code is the minimum the plan asks for; the duplicated default dicts in the two test files are deliberate (deriving them from `default_options` would make the row test tautological) |

### Notes on the listed decisions

- **Option values in the reason.** Sound. `plain_support_reason` splits on ", " and on parentheses
  (`_summary/_estimates.py:123-129`), so a float, dotted class name or tuple would corrupt it;
  bare names for those are the safe choice, and `test_an_option_value_with_punctuation...`
  pins it.
- **Whole adjustment set keys `False`.** Sound. `_mechanism_covariate_names`
  (`data/causal_data.py:2475-2488`) returns `None` when the declared set equals the adjustment
  set in any order, and that fit runs exactly the default arithmetic; an empty subset keys `True`.
- **`markov_order=0` keys declared.** Sound: order 0 is a real restriction, and the test uses it
  as the truth-value witness.
- **Order of longitudinal options.** Sound and required: longitudinal options are compared as an
  ordered tuple, and `_x33_options` emits them in the same order as `longitudinal_key`.
- **Rewritten `test_option_support` mutation test.** Sound: with the key now catching a rule fit,
  dropping the hook can no longer restore `supported`; the new test shows each mechanism
  independently keeps the fit experimental and that removing both restores it.
- **`support.row=None` and loss of the T01 limits for option fits.** Sound. The fit is not what
  T01 measured, so carrying T01's limits was misleading; label, evidence roadmap ids and the
  condition text are unchanged. The same applies to a default (pooled) effect-modification
  projection fit, which now reads `row=None` with "Nearest row: T49..., differing on options
  (outcome_by_arm=False)" beside the existing condition text.

## Findings

1. **minor: the `CASES` doc comment is detached.** `tests/studies/support_cases.py:3026` keeps
   `#: The point-treatment cases: ordinary TMLE, DR-TMLE and C-TMLE.` but the seven new hook
   functions are inserted between it and `CASES` (at `1136744` it sat directly above
   `CASES`). Sphinx-style `#:` now documents nothing and reads as if it described
   `_x76_stopping_point_cases`. Remediation: move the hook block above the `#:` line.

2. **minor: no key test on DRTMLE or AdaptiveIPTW.** `test_each_point_option_lands_in_the_key...`
   parametrizes TMLE and CTMLE only. The code is shared, so no defect today, but a later
   `method == "drtmle"` branch that overwrites `options` would go unnoticed until Parts A and B.
   Remediation (cheap): add `(DRTMLE, {"outcome_by_arm": True}, ...)`, `(DRTMLE, {"stopping": "scaled_var"}, ...)`
   and one AdaptiveIPTW stopping case to the parametrization. Acceptable to defer to Part A/B,
   which test DRTMLE fits by plan.

3. **nit: two near-identical default dicts across tests.** `OPTION_DEFAULTS`
   (`test_support_key.py`) and `X76_POINT_DEFAULTS` (`test_support_rows.py`) are the same
   mapping. Leave as is or import one from the other; do not derive it from `default_options`.

4. **nit: line layout in `scope-and-refusals.md`.** The new paragraph has a line of about 140
   characters ("and `step_bound=` and `iterate=` only under a declared stopping rule. A fit that
   declares ..."), and the following paragraph leaves "experimental label. The rows" as a short
   line before the long `G45` link line. Reflow both paragraphs to the page's width. Content is
   accurate: only `T49`/`T50` declare an option today, and the value rule matches `_named_axis`.

## The survival DRTMLE test on origin/main

`tests/unit/test_survival_drtmle.py::test_the_study_layer_fits_a_time_to_event_design_by_drift_corrected_tmle`
fails identically on unmodified `1136744` (reproduced: `CapabilityError: SurvivalDRTMLE builds
no simultaneous band ...`), so it is not PR 0's. Cause: commit `45441cd` ("Flip the default band
to logit, Mammen and 10,000 draws") changed the library band defaults (`DEFAULT_KIND = "mammen"`,
`n_multiplier` 10,000), and `DRTMLEMethod().estimator_kwargs(longitudinal=True)` now forwards
`n_multiplier=10000, multiplier_kind="mammen", band_scale="logit"`. `SurvivalDRTMLE` still
hard-codes the old defaults both in its constructor (`n_multiplier: int = 2000`,
`multiplier_kind: str = "rademacher"`, `longitudinal/drift.py` around 1557-1558) and in
`_settings_refusal` (`drift.py:1667`: `self.n_multiplier != 2000 or self.multiplier_kind !=
"rademacher"` returns `BAND_REFUSAL`). A direct `SurvivalDRTMLE(...)` keeps passing, so only the
study-layer route fails. `SurvivalCTMLE` compares against the `DEFAULT_N_REPLICATES` /
`DEFAULT_KIND` constants and is unaffected; the fix belongs in a separate row (use the
constants in both places, and decide whether `band_scale` must also be checked).

## Test record

- `f92d3f6`, 19 key/rows/support files: 4610 passed.
- `f92d3f6`, 28 option-path files: 1434 passed, 1 failed (survival DRTMLE, pre-existing).
- `1136744`, the survival DRTMLE test alone: failed, same error.
- `f92d3f6`, 11 design/band/learned-rule files that import the support rows: 368 passed. Not run: `test_dose_response`, `test_bootstrap_intervals`, `test_ltmle_bootstrap`, `test_oat_repeated_stack`, `test_longitudinal_repeats`, `test_registry`, `test_documentation_api` (a combined run was stopped for time; none reads a changed option beyond the defaults every row now carries).
- Mutation controls (copy of `f92d3f6`): 8 mutations, each failed the new tests.
- Prose: `python -m tests.prose` exit 0; ledger unchanged by `--update`.
