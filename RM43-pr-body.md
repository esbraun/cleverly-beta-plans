<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_01SGEzGjUnRawkmyRzYxJfL9?thread=cmsg_01SGEzGjUnRawkmyRzYxJfL92ryJvRfXCo8MTSciRLuiKm)_

## What this changes

Before: the roadmap's Future investigations grid held 24 hard stops that an earlier rule had required a published derivation for. Several were API gaps, finite-category adaptations, evidence gaps or standard projections. The point-treatment full-refit bootstrap printed its percentile interval as inference for every `TMLE`, `DRTMLE` and `CTMLE` fit, cross-fitted fits included. Its registered study measured only the in-sample `TMLE` ATE with correctly specified nuisances.

After: every grid row has a written verdict under the three acceptance routes of the Eligibility rule. The verdicts are on a new page, `docs/technical-reference/hard-stop-review.md`. Read that page first. The moved claims are main-roadmap rows X47 to X57, plus additions to X5, X11 and X26. The grid is now a research queue that holds only the claims that need a new identification, regularity, asymptotic, adaptive-optimum, serial-dependence or arbitrary-dependence argument, with a column for that kind. Only an in-sample ordinary `TMLE` fit keeps the inferential bootstrap interval. Every other point-treatment bootstrap prints as a diagnostic, which matches the `LTMLE` rule (`LICENSED_BOOTSTRAP_DESIGNS`).

RM43 implements no moved capability and adds no reason codes, experimental status or support rows (RM42a and RM42b own those). Refusals stay refusals. Their messages now cite the row that owns the claim, and each keeps its failed condition and alternative.

How: five source-read dossiers covered the 24 rows. Two adversarial reviews then checked every verdict against its sources. A local research session read five paywalled sources. The consolidated verdicts drove the roadmap, page and code changes. A statistical review of the docs and a code review followed, and their findings are fixed.

| area | change |
| --- | --- |
| verdict page | one line per sub-claim: the refusal today, the sources read with exact locators and versions, the base result and steps or the objection, the verdict and the owning row. It also gives the inherited conditions of each moved part, and a list of the sources read only from an abstract |
| roadmap | rows X47-X57 with contracts. F8, F9, F10, F11, F23, F25, F3, F6 and F17 leave the grid. F2, F5, F7, F12, F13, F15, F16, F18, F19, F21, F22, F26, F27, F28 and F31 keep only their scoped stops. RM43 leaves the roadmap. The F18 ADML citation is corrected to arXiv:2307.12544v2 |
| refusals | re-cited messages, each pinned by a pre-fit test. Two wrong-reason messages are fixed: `CTMLE(policies=[Shift(...)])` on a binary treatment, and `CTMLE(incremental=)` now cites F5. A doubled word in `drtmle.py` is fixed |
| statuses | `reopened_by`: `few_cluster_plugin` and `constant_node_plugin` move to X54, and `estimated_weight_plugin` moves to X50 (`DRTMLE`) with F19 for the per-arm C-TMLE case, which `generated_design_plugin` already holds |
| bootstrap | `_bootstrap_inferential` is `False` for cross-fitted fits, for `DRTMLE` and for every `CTMLE` strategy. `inference.md`, the bootstrap evidence page and F2 state that an in-sample `TMLE` fit with a data-adaptive learner still prints the interval, and that F2 holds that gap |
| docstring | the `targeting_scheme="fold"` docstring now matches X11 (h) and the X53 (a) verdict. It no longer says that no published result covers fold targeting |

## Evidence

No registered study moves. The point bootstrap cells of `full-refit-bootstrap-and-derived-contrasts` fit an in-sample `TMLE`, which keeps its licence. No study reads a `DRTMLE`, `CTMLE` or cross-fitted point bootstrap as inferential. Red-cell owner ids F18, F19, F27 and F28 and their anchors are unchanged.

New tests: a pre-fit pin for each changed refusal; the per-arm OAT fit with estimated weights reports `generated_design_plugin`; and the bootstrap licence cases (in-sample `TMLE` inferential; cross-fitted `TMLE`, `DRTMLE`, greedy, discrete and oat `CTMLE` diagnostic). Each bootstrap case fails when its override is reverted.

Local fast suite: in progress; the result replaces this line.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes (run with `-n 2` in the cloud container; CI runs the full matrix)
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [ ] `nox -s docs` passes: the local build reports only intersphinx inventory warnings, because the container has no route to python.org, numpy or scikit-learn. No Markdown page warns. CI's `docs` job is the check
- [ ] `python -m build` and the package checks: left to CI (no packaging change)
- [x] regenerated artifacts: none

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01MaMazrPFVmYPCYMR7t2jpN
