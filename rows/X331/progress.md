# X331 progress

## Current state

- State: code, tests and docs of plan sections 2b, 3, 4 and 6 are written. The study is declared and reviewed, not run.
- Branches: cleverly-tmle `claude/project-thread-bfil0o`, from main `102bf605`, with main `f51e492a` merged in, head `7245d8dd`.
- Open PRs: none. The code PR waits for the study.
- Running jobs: three shards of `learned-rule-optimal-regret` asked for (checkpoint branches `claude/x331-s1-ckpt` to `s3-ckpt`).
- Open decisions: none.
- Next step: three runner shards ([brief](study-brief.md)), merge them at the pinned commit, read the gates, register the study, write its evidence page, the small-effects text (plan section 7) and the printed reason from the numbers.
- For the code PR: label `full-ci`. The documentation check wants a waiver for the user-guide pages data-design, estimands, policies, refutation and sensitivity (none mentions the optimal rule) and for the names `fold_effect_spread`, `fold_effect_spread_by_level`, `fold_spread` and `reported_slope` (internal helpers).

## Deviations from the plan

| plan | done | why |
| --- | --- | --- |
| the estimate lives in `estimators/_regret.py` | `src/cleverly/inference/regret.py` | targets, contrasts and limits read it, and inference may not import estimators |
| with fewer than 5 folds the allowance "runs low" | the text says "unreliable" | simulated at V = 2 and 3 it runs high for a linear model (1.28 and 1.11 times the regret) |
| a clustered interval ends at the estimate's end plus the allowance | it also stays inside the parameter's range | a mean of a binary outcome could end above 1 |
| nothing on the license of omitted-variable limits | no limit of the optimal value is licensed any more | a limit is never labelled better than its estimate. The registry row `learned_rule+optimal_rule` stays as a record of what its cells measured, and the printed reading names the estimate as the cause |
| `ep_rule_condition` not named | removed | only the withdrawn rows read it |
| recorded studies stand on a theory argument | also a paired diagnostic, `tests/diagnostics/x331_regret_allowance` | it gives the size of the change in every recorded cell |

## Log

One dated entry per step, newest last.

- 2026-12-24: row opened.
- 2026-12-25: triage and plan rev 1. The choice to extend the interval was made without Eric's word; the plan's section 1 keeps the two fallbacks.
- 2026-12-25: plan review and plan rev 2.
- 2026-12-25: repeat plan review and plan rev 3, with pilots of very small effects and of the EP rule.
- 2026-12-25: check of rev 3, plan rev 4, closing check. Waiting for the independent challenge.
- 2026-12-25: independent challenge checked, plan rev 5.
- 2026-12-25: the owner chose `experimental` at every fit (plan section 2b).
- 2026-12-25: implementation. The interval code, the limits, the notes and their tests; every fit of the value reads `experimental`; the older limit studies' checks add the allowance; docs, tutorial and the ledger of recorded studies.
- 2026-12-25: implementation review and independent review, both answered; head `eb9eb8a0`.
- 2026-12-25: main `1cc77dba` merged, head `0fd0349e`. X319's `_reported_slope` in `inference/results.py` is this branch's property `ParameterEstimate.reported_slope`.
- 2026-12-28: X332 merged in; study written, piloted, declared at `7245d8dd` and design-reviewed. The pilot parts were scratch; the summary is in the study's pilot file.
- 2026-12-28: the hand-resolved merge of X332 (`5979df3d`) was [reviewed](merge-review.md): the combined code is correct; one wrong docs sentence, one repeated note and three nits, all fixed after the pinned commit. No run result depends on them. Three runners asked for.
- 2026-12-28: run merged and committed (`085b8f1e`), study registered, main merged, claims reviewed, PR 1358 opened. The printed reason and the guide name models that choose their own terms as the worst case.
