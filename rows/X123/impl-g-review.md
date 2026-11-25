# X123 part (g) implementation review

Reviewer: fresh-view implementation review, 2026-11-25. Branch `claude/x123-g`, commits
`5120148c4..8f9640b9b` (7 commits). Code read at `/home/user/wt-x123-g`, Python
`/home/user/cleverly-tmle/.venv/bin/python` with `PYTHONPATH=src` (cleverly from the worktree).

**Verdict: merge after fixes** (no blocker; one major, fixable in place with a test).

Counts: blocker 0, major 1, minor 3, nit 3.

## Verified

- Targeted tests, all green: `test_restricted_mean_estimand.py`, `test_method_engine_options.py`,
  `test_longitudinal_repeats.py`, `test_serialization.py`, `test_support_review_fixes.py`,
  `test_support_rows.py`, `test_survival_drtmle.py`, `test_plotting_result_matrix.py`
  (2009 passed); `test_sweep_coverage.py`, `test_documentation_prose.py`,
  `test_documentation_api.py`, `test_study_provenance.py`, `test_capability_row_sweep.py`
  filtered to the new kinds (590 passed); `test_documentation_runtime.py` for survival.md,
  methods-learners.md, results-assessment.md and the touched reference pages (10 passed).
  `ruff check`, `ruff format --check` (whole tree incl. docs) and `mypy` on study.py,
  estimator.py, _curves.py: clean. `python -m tests.prose` raises no finding in a changed
  paragraph and the ledger test passes, so `tests/prose-report.md` needs no change.
  `nox -s docs` was not run here.
- Plan conformance: every item of plan sections 1, 3.1 to 3.5, 4 (tests 1 to 15, 17), 6 and 7 is
  built. Sweep kinds `ltmle_restricted`, `study_time_to_event_restricted`,
  `study_time_to_event_restricted_contrast`, `study_continuous_survival_restricted` exist with
  the three `STUDY_TWINS` entries; the four plot families exist with pinned expectations. **No
  exemption added** (`UNSWEPT` untouched; the `MUTATIONS` set addition is the placebo-null
  expectation list, not an exemption).
- Theory traced on an uneven grid (1, 2.5, 4, 7): `_restricted_weights` gives
  RMST = 7 - 1.5F(1) - 1.5F(2.5) - 3F(4) (constant from `_restriction_time`, the grid time),
  RMTL = the same gaps with + sign per cause, differences subtract the reference's weights with
  constant 0. The tech-ref bound `0 <= RMST_bin - int S <= max gap * (1 - S(g_m))` is correct
  (left Riemann sum with g_0 = 0; P(T_bin <= g_k) = P(T <= g_k) under the grid rule), and the
  user-guide "never below, above by less than the longest gap" follows from it.
- Mutations run by me (source copied and restored byte for byte, `cmp` checked):
  (1) RMST constant `float(node)` in place of the grid time: `test_the_stored_rmst_weights_each_risk_by_its_gap`
  fails (the exact-law tests on the unit grid pass, so the uneven-grid witness is the one that
  matters, as planned). (2) `_restricted_fit_horizons` returns the declared horizons only:
  `test_the_fit_requests_every_grid_time_below_tau` fails. The module's own monkeypatch
  mutations (shifted spacing, reversed versus, swapped cause, tau in the key, dropped refit
  field, skipped replay rebuild, removed support kind, band widening) all bite.
- Support: `rmst_survival`, `rmst_contrast_survival`, `rmst_crossfit`, `rmst_contrast_crossfit`
  are a level and a difference at `RMST_HORIZON` and all passed in
  `tests/canonical/full_refit_bootstrap/properties.csv` (coverage 0.949, 0.94675, 0.95275,
  0.95475); G14.survival gets the difference kind only. The derived bootstrap keeps `derived`.
- Refusal texts R-g1 to R-g10 and R10 match the plan (R-g3 now `DataError`, a `ValueError`
  subclass, so old `except ValueError` callers still catch it).
- Implementer deviations, judged:
  - No score row per restricted mean: correct. The longitudinal `score_equations` lists solver
    rows per node; `validation/score.py:772` is the point-treatment check. The test pins equal
    rows and a pass; the tech-ref page states the weighted-sum identity. Accept.
  - `LongitudinalResult.restricted_weights`: needed, since a narrowed contrast result keeps no
    level risks and the truncation replay must rebuild from the stored combination. Accept.
  - Engine refusal of a tau whose lower grid times `horizons=` omits (`MethodConfigurationError`,
    `invalid_declaration`, before any learner): sound, tested, in the scope table. Accept.
  - `rmtl` on a `SurvivalDRTMLE` result refuses too: consistent (one-event RMTL = tau - RMST),
    tested, documented. Accept (see nit 1 for the alternative text).
  - Normalization at construction (R-g4 at `RegimeMean(...)`): that is plan 3.1. Accept.
  - Summary meanings and a contrast-only curve panel: tested. Accept.
  - Release-note line deferred to the PR body: acceptable given no draft notes file exists;
    the PR body must state the G14.survival engine-route label change (RMST and one-event RMTL
    differences turn `supported`).

## Findings

### major 1. A unit-grid restriction time of K + 1 is accepted, stored, and then crashes `to_frame()`, `summary()` and `meaning()`

`src/cleverly/longitudinal/estimator.py` `to_frame` (the `time` column, `self._time_of(self.restricted_index[name][3])`)
and `src/cleverly/longitudinal/_summary.py:251-254` (`result._time_of(node)`).

Failing input: `LTMLE(..., restricted_horizons=(5,)).fit(...)` on `TimeToEvent(grid=(1, 2, 3, 4))`
(or any integer-time `TimeToEvent`, whose grid is `1..K`), and the study route
`RegimeMean(PLANS, restricted_horizons=(5,))` on the same grid. `restriction()` accepts
2..K+1 on a unit grid (documented, and in the scope table), the fit stores
`rmst_regimen[one @ t=5]`, then `result.to_frame()` and `result.summary()` raise
`IndexError: tuple index out of range` because `_time_of(5)` reads `grid[4]`. Probe:
`/tmp/claude-0/x123/iscratch-g/p1.py`, `p2.py` (both routes). The sweep kinds use tau = 4 = K and
miss it.

Smallest fix: read a restricted row's time with `_restriction_time(node)` (which already returns
`float(node)` on a unit grid) in both places, and add a unit-grid tau = K + 1 case to the
module (to_frame time column 5.0, summary runs). Pattern search: the two `_time_of` calls above
are the only places a restricted node reaches `_time_of`; `plotting/_curves.py:_restricted`
draws `grid[1:]` and never asks for K + 1.

### minor 2. R-g8 misses the reference regimen; the probe-1 `KeyError` survives there

`src/cleverly/longitudinal/estimator.py` `_risk_names` (the R-g8 branch looks for
`f"{regimen} vs {reference}"` only).

Failing input: on a `RegimeContrast(PLANS, reference="zero", restricted_horizons=(7.0,))` study
result, `result.rmst("zero", 7.0)` and `result.rmst("zero", 7.0, versus="one")` raise the untyped
`KeyError: "unknown regimen 'zero'; this fit reports []"`, the defect plan probe 1 set out to
type. Also, `result.rmst("one", 4.0, versus="zero")` (an undeclared tau, `versus=` given) gets
R-g8's advice to "Read result.rmst(regimen, tau, versus='zero')", which the caller just did.

Smallest fix: raise R-g8 when the regimen is the reference or appears on either side of a
reported contrast key; when `versus` was given, the alternative names
`restricted_horizons=(tau,)` with the caller's tau. One test line each.

### minor 3. survival.md points the shown example at evidence that does not cover it

`docs/user-guide/survival.md`, the paragraph after the new RMST example ("Whether it reads
`supported` depends on the design that was checked by simulation ... gives the evidence for
this design").

The example is a four-time held grid `(1, 2, 3, 4)`, in sample. `G14.survival` (the row
`point-treatment-survival` licenses) is the five-visit held design, and the module's own
`four_node_held` case pins that a four-node held RMST difference reads `experimental`. A reader
running the example sees `experimental` after being told this page gives its evidence.

Smallest fix: say the example's interval reads `experimental`, and that the RMST difference
reads `supported` on the five-visit design that study checked (link kept). Run the prose step
after.

### minor 4. The "names its row" check of test 9 passes for almost any reason

`tests/unit/test_restricted_mean_estimand.py` `test_every_other_binned_fit_reads_experimental`:
`assert "Row " in support.reason or "row" in support.reason`.

Plan test 9 asks each experimental case to name its row. The assertion matches any reason
containing "row" (most support texts do), so a case that read experimental for an unrelated
reason (no row matched, a withheld status) would still pass. Smallest fix: assert
`support.row` is the expected row id where one matches, or the exact
"licenses no restricted mean" clause, per case.

### nit 1. `RMST_REFUSAL`'s alternative is stale

`src/cleverly/longitudinal/drift.py` `RMST_REFUSAL`: "Fit LTMLE(survival_model='hazard',
targeting='one_step') for the RMST." Any `LTMLE` now gives it, the one-step walk is the variant
that moves the declared risks, and the refusal now also fires for `rmtl`. The plan kept the
engine-route alternative, so optional: "Fit LTMLE(restricted_horizons=(tau,)) for the restricted
means."

### nit 2. The curve silently drops grid times on any `ValueError`

`src/cleverly/plotting/_curves.py:_restricted` `series()` catches `(ValueError, KeyError)` per
time, which includes `CapabilityError` and `DataError`. It only raises when every time fails, so
a partial failure for an unrelated reason draws fewer points with no note. Optional: catch the
missing-risk `ValueError` only, or add a figure note listing omitted times.

### nit 3. Test 3 checks the additivity on the binned route only

Plan test 3 says "on both routes". The continuous route's RMST + sum RMTL = tau is covered by
the existing continuous functional tests, not by this module. Optional: one line on the
`test_the_restricted_mean_redirect_runs` result.

## Outside this review

- The tracker note on the drift engine as an unaudited path for new targets is still to be
  filed (progress.md says so; outside (g)).
- The PR body must carry the G14.survival engine-route label change.
