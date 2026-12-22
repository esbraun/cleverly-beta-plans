# X220 documentation review

At library 6b001f9b320, the impact review found one major issue under the nuisance standard, point 4.
The survival guide (58–65), longitudinal reference (226–231) and method evidence for full-refit
bootstrap (23, 194) and point-treatment survival (60) describe learners. Readers need to know
they choose and validate their learners and where to find the tools. Correct each affected page
and check the links. The other three routed guides make no restricted mean support claim.
See the individual reasons in the draft PR body.

## Remediation

| Finding | Fixed in library commit | Reason |
| --- | --- | --- |
| 1 (major, shared by both reviews) | `508e3cd0c9e` | Under the nuisance standard, readers choose and validate their learners, including defaults. The survival guide gives a cross-fitted calibration check. The longitudinal reference and both study pages distinguish interval evidence from learner validation. The index and evidence manifest make that distinction when interpreting study results. All six link to the learner checks. |

For the six changed pages, `git grep -l 'nuisance-learners.md#checks-of-one-fits-learners'`
found zero links at `6b001f9b320` and six linked pages at `508e3cd0c9e`. The repository's
`test_every_relative_link_resolves(path)` passed for each page. Both `git diff --check` and
`python -m ruff format --check` passed on these paths. Running the guide's first fit with
`cross_fit=True` and calling `curve.diagnostics.learners(checks=("calibration",))` returned
a `LearnerAssessment`. The original example's `curve.diagnostics.learners()` did too.
These checks verify the diagnostic calls and links. No statistical claim or study changed.
