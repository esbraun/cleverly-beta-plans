<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqSvQFhDiaF8SvjDTiyoAmAs)_

## What this changes

X187, part A (EFA-003). Changing how the arms are written no longer changes a result. Read
`CausalData.arm_code` in `src/cleverly/data/causal_data.py` first.

- **Wrong reference arm, any point fit.** `reference=` matched a level or an internal arm code, whichever
  came first. A numeric level that sorts below its position lost to another arm's code: `reference=0` on
  levels -1 and 0, or `reference=1` on 0, 0.5 and 1. The fit then reported another contrast, often with
  the opposite sign. This affected `TMLE`, `CTMLE`, `DRTMLE`, `AdaptiveIPTW` and `RieszTMLE`. Refit such
  an analysis.
- **Clustered ATT and ATC intervals.** With levels such as 10 and 20 and an explicit `reference=`, the
  standard error read the wrong rows. The estimate did not move. Text levels, and a named regime as the
  reference, raised a `ValueError`, for the ATE too. They now fit.
- **Clustered fits of a categorical vector treatment.** The effective cluster count ignored the arms, so
  the df, interval and support label could be too favourable. They now match the same arms coded as one
  column. `rank_exposures` and `AdaptiveIPTW` read the same count.
- **Printed question.** The summary named the wrong arms when a level was also a code, such as
  "2.0 compared with 2.0" for levels 1 and 2.
- **Refutation effects by arm.** `arm_effects=` matched codes too, and refused a valid declaration on
  levels -1 and 0. It now reads levels only.
- **New refusal.** `reference=` takes a level only. `TMLE(reference=1)` on levels 10 and 20 now raises a
  `DataError` that lists the levels.

## Evidence

`tests/unit/test_arm_label_invariance.py` fits the same rows under nine spellings of two arms and four of
three arms: each reported number, status and label equals the 0/1 fit's. It checks the ATT and ATC masks
against the treatment column, and its mutation controls restore each defect and fail.

No point estimate moves for levels 0 to K-1. No longitudinal number moves: that code passes no centring
mass and never resolves a point reference. No registered study's number moves, so none was regenerated: each explicit
`reference=` in a study is a level equal to its code, or text on an unclustered fit, and the one
categorical vector point fit is unclustered.

Shared test edits: `test_effective_clusters.py` and `test_generated_point_families.py` give their data
stand-ins the attribute that the code now reads. No threshold, floor or allow-list changes.

## Docs

Updated `docs/user-guide/estimands.md`, `docs/technical-reference/scope-and-refusals.md` and
`docs/architecture-invariants.md`.

Docs-waiver: docs/technical-reference/point-treatment-tmle.md: it describes the reference arm by its meaning, and that meaning is what the code now follows
Docs-waiver: docs/user-guide/data-design.md: it does not describe reference= or arm codes
Docs-waiver: docs/user-guide/methods-learners.md: it does not describe how a parameter key resolves to an arm
Docs-waiver: docs/user-guide/policies.md: policy and regime references are names, and their lookup did not change
Docs-waiver: docs/user-guide/refutation.md: it does not describe how a parameter key resolves to an arm
Docs-waiver: docs/user-guide/results-assessment.md: it does not describe the effective cluster count of a vector treatment

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes: targeted modules ran locally, CI runs the rest
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4ZDVXYXKYF3oS7JY9U
