<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqTumkwrHN6622QbvhBWn4cc)_

## What this changes

The registry licensed the targeted missingness tilt's interval without reading its `gamma` or its confidence level. On a fit the study covers, `gamma=5`, `gamma=-2` and an 80% interval all read as validated, with no warning in the summary or the figure. The study measured 95% intervals at `gamma` -1, 1 and 2.

Each `(estimand, gamma)` pair now has its own reading (X286, audit finding EFA-103):

| interval | reading |
| --- | --- |
| -1, 1 or 2 at 95% | licensed by its own cells |
| another nonzero `gamma` in (-1, 2) at 95%, estimate `supported` | licensed by interpolation |
| the same, estimate not `supported` | descriptive |
| outside [-1, 2], another level, or any `arm_gamma` | descriptive |

- `MissingnessTilt.readings` holds `(estimand, gamma, reading)`, and `descriptive` lists `(estimand, gamma)` pairs. The new `studied` field says what the study measured.
- The summary and the figure name every cause that holds.
- `tipping_gamma(use_ci=True)` returns the crossing nearest zero, so its row in the combined report is read over the whole span that claim covers.

Read `src/cleverly/validation/_interpretation.py` first (`CalibrationScope.tilts`, `levels`, `cap_between_cells`).

## Evidence

- No estimate, standard error, limit or frame column changes. A test pins `ate` and `rr` at -2, 1 and 5 to the values from `main` before the change.
- No study reruns: the registry narrows, and the manifest, artifacts, thresholds and seeds are untouched.
- Mutation controls: dropping either axis, taking the range by absolute value, or removing the supported-estimate rule each changes an asserted answer.
- The influence curve's skewness and kurtosis are computed from the study's law across the range, as the support for the interpolation. That is a property of one law and not a coverage measurement.
- Targeted tests pass locally. The full suite was not run locally; CI runs it.
- The three changed test modules also pass with #1273 merged in, which moves support labels.

Shared-test edits: two modules join `EVERY_WITH_STUDY_IMPORTS` in `tests/tiers.py`, `T4_CODES` gains the three new note codes, and `AXIS_WORDS` gains the two new axes. No threshold, floor or exemption changes.

## Docs

Updated: `docs/technical-reference/validation-methods.md`, `docs/technical-reference/method-evidence/missingness-tilt.md`, `docs/user-guide/sensitivity.md`.

Docs-waiver: docs/api/plotting.md: it lists which object each plot takes, and that is unchanged; only the text of a tilt figure's notes moved
Docs-waiver: docs/user-guide/plots.md: it says which plot answers which question, not what a tilt figure's notes say
Docs-waiver: docs/user-guide/assessment.md: it names the two missing-outcome analyses and their retarget flag, not the wording of the tipping row
Docs-waiver: docs/user-guide/refutation.md: it describes the refutation tests, and no row of theirs restricts the two new axes
Docs-waiver: docs/development/pull-requests.md: two modules joined an existing tier list; the tier rules are unchanged
Docs-waiver: docs/development/testing-strategy.md: two modules joined an existing tier list; the tier rules are unchanged

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (left to CI; targeted modules pass)
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (left to CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings (none regenerated)
- [x] `docs/roadmap.md` is updated: X286 has no entry there

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4XbBx3QnBwFV11xHUj
