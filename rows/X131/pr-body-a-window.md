<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqMXWbTALDQx337NB4mEGL5p)_

<!-- Guides: docs/development/contributing.md and docs/development/pull-requests.md -->

## What this changes

Fix-21 fits the continuous-time nuisance hazards on the window up to the last target time, with the
censoring fit stopping strictly short of it, and adds `last` to the censored PIT. That moves every
fitted cell of `survival-calibration-continuous` (X131 Part A). This PR declares a second rerun of
that study, runs it in full at a fixed commit, and registers the result.

Read first: the "Second rerun declaration" in the docstring of
`tests/studies/survival_calibration_continuous.py`.

- **Switch knots inside the window.** The old knots were the medians of law C's event and
  censoring times (1.005 and 1.156). They sat past the target times of NPHc and CWc and near the end
  of the window of NPH and CW, so a windowed fit had little or no follow-up after the switch to
  see. (The driver's declaration says "at or past"; it is left as declared.)
  - In `tests/studies/_survival_calibration_laws.py`, each knot now halves its proportional base
    law's occurrences before `t80`. The base is `Cc` for the competing-cause twins and `C`
    otherwise.
  - The resulting knots are: event 0.533 and 0.447, censoring 0.546 and 0.440.
  - `event_knot` and `censoring_knot` replace `event_median` and `censoring_median`.
- **Switch sizes.**
  - The noncentrality search reran on windowed limit fits
    (`survival_calibration_continuous_switch.py` and its JSON).
  - A new `switch` part of P0 then checked each size on 400 windowed fits under a declared rule: a
    law below 0.85 steps up by 0.1.
  - NPH first read 0.77 and NPHc 0.81, so they stepped to 0.8 and 1.2, where both read 0.94. CW
    and CWc read 0.87 at 1.1 and 1.2.
  - `survival_calibration_continuous_p0_switch.json` keeps both rounds.
- **Reading path.**
  - `read_fit` passes `last=survival_diagnostics._last(result)`.
  - The oracle cells pass `last=TARGET_TIME[law]`.
  - The switch laws' target times and shares follow from the new laws.
  - Cells, counts, gates, seeds and streams did not move.
- **Result.** Two cloud shards ran at 8e4cda89, and the merge is committed in 400b5dce. Every gated
  cell passes.
- **Registration.**
  - `_CENSORED_PIT_READINGS` in `src/cleverly/validation/_interpretation.py` now quotes the new
    rates.
  - The observed-share ranges did not move, because the F laws and their target times are
    unchanged.

### Reproduction check

The oracle cells O1 to O3 read no fit, and their laws did not change. The declaration required their
per-draw records to reproduce the earlier registered run exactly. All 27,000 rows (three cells,
three readings, 3,000 draws each) match in every recorded column except `record_seconds`.

### Verdicts before and after

| cell | reading | before | after |
| --- | --- | --- | --- |
| F1 to F3 | survival size | 0.0073 to 0.0153 | 0.0093 to 0.0157 |
| F1 to F3 | censoring size | 0.0080 to 0.0130 | 0.0123 to 0.0153 |
| O1 to O3 | survival / censoring size | 0.0483 to 0.0630 / 0.0557 to 0.0637 | identical |
| D1 (NPH) | survival power | 0.884 | 0.934 |
| D4 (NPHc) | survival power | 0.941 | 0.943 |
| D3 (CW) | censoring power | 0.970 | 0.879 |
| D6 (CWc) | censoring power | 0.934 | 0.881 |
| D2 / D5 (INT, INTc) | survival reading, no verdict | 0.032 / 0.010 | 0.046 / 0.020 |
| M1 | mutation, both runs | 1 | 1 |
| primary | bias, coverage, SE ratio | -0.00095, 0.947, 0.987 | -0.00104, 0.947, 0.990 |

Every gate passes, and no D cell's size run is a defect suspect: each reads 0.010 to 0.015. The
blind spot INT now reads 0.046 (Wilson 0.035 to 0.061). That is at about the nominal 5%,
and the page and the row sentence say so.

Implementation review (Opus): no blockers or majors; four prose minors and a nit, fixed in 565451ae.

## Evidence

- `tests/unit/test_survival_calibration_continuous_design.py`: 61 passed.
- `tests/unit/test_survival_calibration_continuous_registry.py`: 26 passed.
- `tests/unit/test_method_evidence.py -k "survival-calibration-continuous or grid"`: passed.
- Regenerated: `survival-calibration-continuous` (400b5dce), at the declared commit 8e4cda89.

## Docs

- `docs/technical-reference/method-evidence/survival-calibration-continuous.md`:
  - the generated tables, refreshed by `python -m tests.studies.evidence.document`;
  - the result prose;
  - a paragraph on the second rerun;
  - the limitations row.
- `docs/technical-reference/continuous-time-survival.md`: the calibration section's rates.
- `docs/technical-reference/method-evidence/validation-grid.md`: the study's row.

Docs-waiver: docs/user-guide/refutation.md: it does not mention the censored PIT or quote its rates; only the reading sentences' numbers changed.

`python -m tests.docs_impact --worktree` passes once Fix-21 is on main (checked against its head, bec76ed1). `sphinx-build -W` passes.

### Shared-test edits

- `test_the_rows_state_the_measured_rates_and_the_blind_spot` now accepts a single percentage when
  both power cells round to the same one (CW 0.879 and CWc 0.881 both print as 88%).
- No assertion was loosened. The rates are still recomputed from `gates.csv`.

study moved: survival-calibration-continuous regenerated in this PR.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass (changed files)
- [ ] `mypy` passes (no typed `src/` change beyond a constant)
- [ ] `pytest -q -n auto --dist loadgroup`: not run in the cloud session (project rule); the targeted suites above pass and CI runs the full suite
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `nox -s docs` passes, if a document or a docstring changed
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4XdJwfuVCjUYzujWWy
