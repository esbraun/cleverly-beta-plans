## Summary

Fixes finding X182-F10, a support label that was wrong and blocks release 0.2.11. An in-sample `LTMLE` fit with `step_bound=1e-4` under the default `stopping="relative"` stopped at `max_iter` with its score unsolved, reported 0.5917 (the converged fit gives 0.6200), and still read `supported` on `G46.tmle.binary_k3`. The support key records `step_bound` as the default under relative stopping. That is correct for a walk that reaches `tol`, but nothing caught a walk that stopped short. `_option_support.py` claimed that such a walk "fails score_check()", but a longitudinal fit had no such check.

The fix is the longitudinal form of X150-F6. A targeting `TMLE` fit with an unsolved score row reads `experimental`, keeps its row, and its reason names the unsolved nodes.

- **Rule (`_support._unsolved_row`)**
  - Under a declared `stopping=` rule, a row is unsolved when its rule ratio exceeds one. This is the point check's bar.
  - Otherwise, a row is unsolved when its relative score exceeds the report's tolerance of 1e-3.
  - `converged` is not read. A node that solved its score but stopped on another criterion is still the targeted fit that the rows measured.
- **Score rows (`validation/longitudinal.py`)**
  - `LongitudinalScoreRow` gains `rule_ratio`.
  - The label is built from the same report that `diagnostics.score_equations()` gives, so the two cannot disagree.
- **Verdict (`longitudinal/estimator.py`, `_with_score_verdict`)**
  - The verdict runs once over every draw, before every reader of the classification: replicates, the median over draws, the jackknife and refit, bands, bootstrap and `record_fit`.
  - It restamps each draw's estimates, their contrast components and the unprojected levels.
  - SDR, IPSI and the sequential baselines are left alone.
  - Bootstrap replicates skip it, so there is no recursion.
- **Docstrings:** `_option_support.py` and `_stopping_options` now say the score condition catches the short walk.
- **Docs:** `docs/user-guide/settings.md` (the `max_iter` and `step_bound` rows) and `docs/technical-reference/longitudinal-tmle.md` (the label rule, and why it can differ from the report's `passed`).
- **Pre-existing report crash fixed on the way:** `SurvivalCTMLE` with two regimens on one arm (e.g. `{"a1": 1, "b1": 1, "a0": 0}`) shares one targeting record per arm, filed under the regimen that ran it. On main, `diagnostics.score_equations()` failed for the other regimen (argmax of an empty sequence). The verdict reads that report inside `fit`, so the crash would have stopped the fit. `_hazard_score_row` now reads the targets of the regimen that owns the shared walk. `test_regimens_on_one_arm_read_the_score_of_the_walk_they_share` fails without the fix.

## Tests

`tests/unit/test_longitudinal_score_label.py` is new and is listed in `EVERY_WITH_STUDY_IMPORTS`. Its 14 tests cover:

- the q03 witness: the bounded fit moves by more than 0.01 and reads experimental
- the converged fit keeping its label
- the band, bootstrap, save/load and contrast components carrying the verdict
- a spy showing that the verdict reads every draw
- a bounded MSM fit and a bounded policy-weighted fit reading experimental
- the predicate on a solved unconverged row and on a met declared rule
- G55 L4 under `scaled_var`, where the relative score is 1.24e-3 at rule ratio 0.96 and the fit stays supported; a mutation that ignores `rule_ratio` flips it
- a mutation that drops the verdict, which restores `supported`

Targeted sweeps passed (346 tests, then 1,298). They covered survival DRTMLE and C-TMLE, hazard and longitudinal node bounds, separable effects, the option-stopping designs, support rows and keys, the stopping-rule, step-bound and best-iterate modules, and tiers. The `threads_per_fit` repeat witness is red on main and is fixed by #1088. It is not touched here.

Shared-test edits: `tests/unit/test_survival_ctmle_retention.py` gains the shared-arm regression test above. `tests/tiers.py` adds `longitudinal_score_label` to `EVERY_WITH_STUDY_IMPORTS`. The module checks library behaviour and borrows the G55 law and the pricing law as fixtures. No threshold, allow-list or floor changed.

Docs-waiver: docs/development/pull-requests.md: process page, no process change
Docs-waiver: docs/development/testing-strategy.md: no tier or budget rule changed; one module joins an existing tier list
Docs-waiver: docs/technical-reference/collaborative-tmle.md: the shared-arm fix restores the score report the page already describes
Docs-waiver: docs/technical-reference/index.md: no method's validation evidence changed
Docs-waiver: docs/user-guide/assessment.md: score_equations() output is unchanged
Docs-waiver: docs/user-guide/longitudinal-estimators.md: the label rule lives in longitudinal-tmle.md, linked from settings.md
Docs-waiver: docs/user-guide/longitudinal-plans.md: plan construction and validation are unaffected
Docs-waiver: docs/user-guide/longitudinal.md: no workflow change; the label rule is in the technical reference

## Study moved

None. The change only touches labels. No estimate, interval or score moves, and no longitudinal study artifact records a fit's label. Probes on the registered laws all kept their label:

- **G55** (`scaled_var` and `sample_size`), 12 seeds each: 0 flips.
- **G51 DRTMLE**, first 200 draws of `both_1k` and `known_1k`: all supported. The worst relative score was 9.1e-4.
- **Separable effects and survival node bounds:** relative scores were at most 2.3e-5.

Plan: plans `external-review/library-audit-2026-12-06/evidence/X182/fixes/F10/plan.md` (rev 2), with plan review 1 and implementation review 1 beside it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CopL8XKTbSQYPF7zxm
