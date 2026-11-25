# X123 part (b): implementation review (branch `claude/x123-b`, `f2f21f8` on `95b494c8`)

**Verdict: merge after fixes.** Blockers 1, majors 1, minors 3, nits 3.

Reviewed against `rows/X123/plan-b.md` rev 2 (including its implementation notes) and
`plan-b-review.md`. Read only; three temporary source mutations were made and restored
(`git status` clean afterwards).

## Verified

- **Route equals the direct fit.** `_estimate_dose_response` (`study.py:7085`) calls the same
  `DoseResponseTMLE.fit` on `study.data`; `test_the_route_equals_the_direct_fit` compares psi,
  variance, influence curve, CI, both labels and reasons, band critical value, kind, reference and
  draws, `pair_support`, fold count and data/fold fingerprints in five configurations. The re-executed
  notebook reproduces main's numbers to the printed digit (every estimate, interval, band, Kish
  size and the 2.71 band multiplier) at n = 4,000 through the study route, so the registered
  dose-response evidence carries.
- **Engine fixes.** `restricted_mechanism` reason and `_experimental_notes` line are in place;
  mutating `_restricted_mechanism` to `False` fails 3 tests (proper subset, empty, direct fit).
  `dose_response_preflight` runs today's checks, then the observed-range check, then
  `refuse_unsupported_doses` (observed doses via `check_observed_support`, then kernels truncated
  to D). Replacing each kernel by its centre fails both cut tests. Refusal text matches the plan
  table exactly, `invalid_declaration`, before any learner, on both routes.
- **Band options** are forwarded to `simultaneous_bands` (`dose_response.py:1344,1347`) and to
  `dose_response_support`; the non-default band reason matches the plan text. But see B1.
- **Refusal texts and codes**: trial, longitudinal (X95), discrete, vector, `collaborative_tmle`/
  `drtmle` (F5), `adaptive_iptw`, unread fields per group, gap fields (X95), fold fields
  (`inference_gap`), `simultaneous=False` all match plan Section 1 word for word.
  `test_every_method_field_is_classified` partitions every field of the five groups.
- **Deviations.** (1) Finding 7: `tmle.py:5464` refuses `treatment_support=`/`dose_atoms=` without
  `policies=` before any learner; a probe confirms `tmle` is the only available method on a
  continuous `MSMProjection`, so no other engine can ignore the support. No new check needed.
  (2) `stratify_by` is refused by `CrossFitting` (F32) for every fit; the test asserts F32. (3)
  `learner_folds` witnessed by planned candidate counts with the default library: acceptable,
  the preview uses the same `_dose_response_estimator` as `estimate`.
- **Shared-test edits**: `engine_classes`/`DISPATCHED`/route count 6; `EXAMPLE_TARGETS`;
  `SUMMARY_CLASSES` gains `DoseResponseResult` and its exemption goes, with two fixtures; `PINS`
  for the new overlap words; `KINDS["dose_response_study"]`; plot-matrix family with cells
  identical to `dose_response`. No exemption added anywhere.
- **Notebook text**: main path 1,921 words (`scripts/render_for_reader_review.measure`; main was
  2,077); no refusal or error output; refute cell is one sentence linking
  `dose-response.md#assessing-the-curve` (heading exists).
- **Runs** (`-n 2`): `test_dose_response_study.py`, `test_dose_response.py`,
  `test_setup_summaries.py`, `test_summary_coverage.py`, `test_planned_fits_parity.py`,
  `test_planned_fits_refit.py`, `test_documentation_api.py`: 736 passed.
  `test_sweep_coverage.py`, `test_plotting_result_matrix.py`, `test_summary_contract.py`,
  `test_support_rows.py`, `test_documentation_prose.py`, `test_documentation_links.py`,
  `test_assessment_contract.py`, `test_render_for_reader_review.py`, `test_serialization.py`:
  10,333 passed. `test_capability_row_sweep.py -k dose_response` (both kinds and their mutation
  rows) passed. `test_documentation_runtime.py -k dose` (incl. semantics at documented size)
  and the user-guide/estimands, data-design, scope-and-refusals, msm-projections examples
  passed. The notebook has no refit cells, so `-m slow` selects nothing for it. `ruff check`,
  `ruff format --check .`, `mypy` on the five changed modules: clean. `python -m tests.prose`
  shows no finding on a touched page. `nox -s docs` not run.

## Findings

### B1 (blocker) Band-option forwarding to the band is unwitnessed

`tests/unit/test_dose_response_study.py:207-227`. A non-default `multiplier_kind` or
`band_reference` flips the band label through `dose_response_support`, so `_facts` differs from
the default fit even if the band itself is unchanged. Mutation run: deleting `kind=...` and
`band_reference=...` from the `simultaneous_bands` call (`dose_response.py:1344,1347`) leaves all
four `multiplier_kind`/`band_reference` tests green. The band would then be the Mammen/normal
band while its reason says "this band uses the rademacher multiplier with the t reference". This
gate passes for the wrong reason. The plan (Section 4) asks that each option "move the band".
Smallest fix: in `test_a_band_the_study_did_not_measure_reads_experimental` (or the forwarding
test), assert `result.band.kind == "rademacher"` / `result.band.reference == "t"`, and that
`result.band.critical_value` differs from the default fit's.

### M1 (major) Notebook figure rendered at double DPI

`docs/examples/dose-response.ipynb`, cell `plot`. Re-executed under the container's
`MATPLOTLIBRC=/etc/matplotlib` (`figure.dpi: 200`): PNG 1583x983 against 791x491 on main, and
the stored text output reads `<Figure size 1560x960 with 1 Axes>` against `780x480`. Every other
notebook's figures are 650 to 790 px wide. The font (Inter) and the content are unchanged. Fix:
re-execute with `figure.dpi` 100 (for example `MATPLOTLIBRC` pointing at a copy of
`/etc/matplotlib/matplotlibrc` with `figure.dpi: 100`), then check 791x491 and `780x480`.

### m1 (minor) Stratum in `ParameterKey` is the label, not the level tuple

`src/cleverly/study.py:7101` writes `stratum=(row.stratum,)`, a one-element tuple of the label
(such as `("W2=1",)`). `_point_parameter_keys` (`study.py:7394`) writes `data.strata_levels[code]`,
the level tuple, and plan Section 3 says "as `_point_parameter_keys` writes it". The test at
`test_dose_response_study.py` (`test_the_result_carries_the_question_and_its_keys`) pins the label
form. Fix: map each label to its level tuple through `data.stratum_label(code)` /
`data.strata_levels[code]`, and update the test.

### m2 (minor) Kernel truncation at D has no witness

`dose_response.py` (`dose_response_preflight`, `max(a0 - h, lower), min(a0 + h, upper)`). Every
cut-test kernel lies inside D, so dropping the truncation would pass all tests, yet it would
wrongly refuse a boundary pair whose support covers only D. Fix: one test with a pair whose
kernel extends past D and a support that covers D but not `a0 ± h` on some rows; it must be
accepted.

### m3 (minor) Planned refusal and round-trip tests partly missing

Plan Section 4 lists identify-time refusals for missing treatment, intermediate, dose atoms and a
declared mechanism; none is in `test_the_engine_refusals_now_raise_at_identify`. The trial design
is checked only through `_dose_response_design_refusal(object.__new__(...))`, not end to end. The
"few doses" case has about 9 distinct doses rather than the planned 19 boundary. The cluster case
passes an empty fragment, so no text is checked. The round trip does not check assessment-row
statuses, and the planned edit to `tests/unit/test_dose_response.py` (observed-range refusal before
any learner on the direct fit) was not made. The shared preflight makes the code path right. Fix:
add the four rows with fragments, a 19-dose row and a cluster fragment.

### n1 (nit) Hard-coded summary string

`src/cleverly/estimators/_dose_response_summary.py` (`_settings`): `"Why the rows are
experimental: "` is a literal, while the band's line uses `vocabulary.DOSE_SETTINGS_BAND_REASON`.
Move it to `vocabulary.py`.

### n2 (nit) Quadrature built twice per fit

`DoseResponseTMLE.fit` builds the quadrature and runs the memory preflight in `_prepared` and again
in `_fit_prepared`. Harmless; pass the tuple through if cheap.

### n3 (nit) Wording and line length

`tests/unit/test_planned_fits_refit.py:227` is 107 characters. `docs/roadmap.md` X95 (e) ends
"Each setting reads experimental until a registered study measures it", but each setting is
refused today. "Once implemented, each setting reads experimental..." is clearer.

## Pattern search

B1: `n_multiplier` has the same shape. Its label flip witnesses the route-to-engine step, but no
test checks that the band's `n_replicates` moves (`test_dose_response.py:360,400` read only the
default). That engine line predates this row, so it is out of scope, but the B1 fix can also
assert `result.band.n_replicates == 2_000`. m1: no other `ParameterKey` built from
a label was found. M1: no other notebook in `docs/examples/` has a doubled figure.
