<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqY9rEjXn4Hg6onUX1puccWt)_

## What this changes

A longitudinal placebo, negative control or time-to-event E-value limit now prints a verdict only on the kind of fit whose study measured one.

A longitudinal fit recorded its class and its number of visits, but not its survival model, treatment decisions, time, regimen kinds, method settings, weights or repeated splits. So a hazard `LTMLE` with one held treatment read the size measured on an iterated-mean fit with two decisions, and an iterated-mean fit read the E-value coverage measured on a hazard fit. The placebo null holds on each of those fits, but the size and power of the test were never measured there.

- Both builders of a longitudinal configuration record those facts: five new axes, plus the weights, the hazard targeting, the repeated splits and declared censoring. The `procedure` axis lists the method settings that no other axis holds, such as declared IPW bounds, `isotonic=`, `alpha=` or a Markov restriction.
- The 13 rows of `refuter-calibration-longitudinal`, the `time_to_event` row of `evalue-limit-coverage` and the four `LTMLE` rows of `longitudinal-calibration` restrict them to the values their cells ran.
- `check_scope_containment` requires every longitudinal row to restrict each axis and a passing cell to have run it. The band study's rows are exempt until X322, which owns their weights and regimens.
- The "nearest fits studied" text compares method, outcome and treatment first, so the longer list of axes does not make an unrelated row look nearer.

A fit outside the rows keeps every number, reads `L0` with `passed=None`, and names each condition it misses. Read `src/cleverly/validation/_interpretation.py` first.

## Evidence

- 37 fits that read `L2` on `main` read `L0` here, each naming its own conditions (`tests/unit/test_longitudinal_verdict_scope.py`; I ran the same fits against `main`'s library to confirm that all 37 were red).
- The fits the studies measured keep their verdicts, through `refute` and `evalue`. So do a tighter solver, a constant dynamic regimen, a swapped reference and `node_bounds=` at the full range.
- Each new axis has a mutation control: a row that drops it, or adds one unmeasured value, fails containment.
- No estimate, standard error, interval or support label changes. Every registered study is unaffected: no fit, draw, statistic, threshold or cell verdict moves, and each row still covers its own cells. No artifact changed.

Edits to shared tests and lists:

| edit | why |
| --- | --- |
| `test_refuter_calibration_longitudinal_registry`, `test_longitudinal_calibration_registry`, `test_sensitivity_limit_coverage_registry` | `cells.csv` predates the new facts, so the tests fill them from the study's declaration and pin them on a fresh study fit |
| `test_check_summaries` | words for the new axes; "declared treatment or censoring model" replaces "declared treatment model" |
| `test_refutation_gate` | one docstring, for the nearest-row order |
| `tests/tiers.py` | the new module checks library behaviour on study laws, so it joins `EVERY_WITH_STUDY_IMPORTS` |

No threshold or floor is lowered.

## Docs

Updated: `validation-methods.md`, `structural-dynamic-effects.md`, `refuter-calibration-longitudinal.md` (it also said 20 rows where the registry holds 13, and that another learner prints no verdict), `evalue-limit-coverage.md`, `user-guide/refutation.md`. The longitudinal tutorials' stored placebos and E-values were descriptive already.

Docs-waiver: docs/development/pull-requests.md: one module joined a tier list, no rule changed
Docs-waiver: docs/development/testing-strategy.md: one module joined a tier list, no rule changed
Docs-waiver: docs/user-guide/longitudinal-estimators.md: it promises no refutation verdict on any fit

## Checks

Two implementation reviews; the second found no blocker or major. Targeted runs, not the fast suite (CI runs that):

- `test_longitudinal_verdict_scope` (73 passed), the edited registry, summary and gate modules, and the summary contract cases that the targeting words had broken.
- `ruff`, `mypy`, `tests.docs_impact` and `nox -s docs`.
- A throwaway merge with #1281 and with #1284 (X264). #1281 merges cleanly. #1284 needs both sides kept in the nearest-row comparison of `resolve`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4XvgiaWMgpaXzpMdwM
