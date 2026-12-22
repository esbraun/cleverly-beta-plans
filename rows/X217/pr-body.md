## What this changes

Start with `_x76_by_arm_rows` in `src/cleverly/_support_rows.py`. With
`outcome_by_arm=True`, T53 previously extended ATE evidence to risk ratios,
odds ratios, post-fit contrasts and stacked arm means. X217 narrows the
support labels to the intervals the study checked.

Requesting a risk or odds ratio now makes every interval in the fit experimental,
including any ATE. Post-fit ratios and contrasts also read experimental. Request
`ate` directly, alone or with the arm means, to retain eligible ATE support.
On stacked binary and bounded fits only the ATE qualifies. The estimate name
is checked again when sparse-arm diagnostics update support. In-sample binary
fits retain support for both means and the ATE. Continuous in-sample intervals
without declared bounds, ATT and ATC remain experimental.

## Evidence

The `option-outcome-by-arm` study checked ATE calibration in four settings.
Its primary accuracy checks measured both means only on the in-sample binary
law. The R stratify fixture checks training parity. Users still choose and
validate their learners.

For this diff against main, all studies on the changed paths, including `option-outcome-by-arm`,
are **unaffected**. Only the support metadata changes. The fit, standard
errors, interval endpoints, inference statuses and study verdicts use the same
calculations. No study required a rerun. All study artifacts are byte-identical. The recorded-before note for the earlier variance and leverage changes remains in place.

In `tests/unit/test_option_outcome_by_arm_witness.py`, the shared assertion
that every estimate on a setting had the same label now checks each estimate
against its own expected label. This catches unsupported stacked means while
preserving the ATE positive control. New tests cover direct and joint requests,
derived estimates, retargeting, missing names and sparse-arm reporting. The
exact-law and training witnesses remain in place. No threshold, exemption or
allow-list changed.

## Docs

Updated `docs/user-guide/methods-learners.md` and the technical reference pages
`point-treatment-tmle.md`, `scope-and-refusals.md`, `evidence.md`,
`method-evidence/option-outcome-by-arm.md` and `method-evidence/validation-grid.md`.

Docs-waiver: docs/technical-reference/index.md: The options table still links to the T53 study and its per-arm regression section. Its continuous-outcome caveat still applies.

Docs-waiver: docs/technical-reference/inference.md: The inference statuses, sparse-arm correction and interval calculations are unchanged. The estimate name only determines which Wald intervals the T53 evidence covers.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] The cloud fast suite passed on Python 3.11, 3.12 and 3.13
- [x] `python -m tests.docs_impact --worktree --body-file` passes with the waivers above
- [x] `python -m tests.prose` findings are fixed or justified in `tests/prose-report.md`
- [x] Strict Sphinx passed with the same flags as `nox -s docs`
- [x] Build, strict Twine validation, archive and clean install checks pass
- Artifact hashes and line endings do not apply because no artifacts changed.
- X217 is an audit correction with no entry in `docs/roadmap.md`.

The local Windows suite stopped after seven scratch-path failures. The temp directory was inside the checkout. All seven reproduced there. All seven passed with external scratch in the [cloud test jobs](https://github.com/esbraun/cleverly-tmle/actions/runs/51098234903) at `7c274e0354b`.

The witness module had 22 failures and 31 passes before the fix.
The documentation links, settings, roadmap and layout checks passed. The evidence grid now counts all five declared limits. The grid, prose and link checks passed after this correction. The combined evidence, docs, design and witness run finished with 21,462 passed and 2,751 skipped.

pytest: 1081 passed across nine modules including all 53 witnesses, 7721 passed in the documentation checks, 1653 passed in the capability sweep and plot matrix.
