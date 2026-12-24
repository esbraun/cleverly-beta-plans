Merge after fixes. 0 blockers, 0 majors, 0 minors, 0 nits.

# X316 historical reduction repeat review

2026-12-24. Both majors closed. Static review under guide/step-prompts §5 of
[the remediation table](recount-review.md) at plans `0a87719fd5aa` against
[width plan](width-plan.md) §4. Library `71b5e303961`, `ebbe7e42154` and
`55d3e821a22`, with replay through `5d31df34b74`. S denotes tests/studies
and U denotes tests/unit. No Python, tests, docs checks, workers, fits or
study runs. This verdict covers only the two fixes. It grants no run,
registration, adaptive work or support change.

## Verified, no finding

- **1. Scope and identity.** S/curve_levels_replay.py:299–404,563–593,641–674
  ties plans to contributors, reads to catalog indices and each paired view
  and component to its pre-width support, target, numbers and interval.
  S/curve_levels_recount.py:262–393 checks recorded labels, reasons and open
  indices before applying extra answers. Only the G14.three_arm Wald/Wald
  cause-zero difference between 2 and 0 at visit three qualifies. The reverse
  is a marked projection with contributor order reversed for ties. Both
  phases and directions must agree with the respective grouped decisions
  on whether any read stays open. Other views must equal the live head.
- **1. Witnesses.** U/test_curve_levels_recount.py:254–321. At 24 or 31
  columns on 500 rows and 400 event units, all four final reads exceed .02
  and the old ceiling. The proposed answers clear them, preserving an
  independent experimental reason. With only arm 0 at 160 event units its
  event read stays open against 164. Aliases keep identity. Levels, other
  arms, different intervals, later nodes and shared reads gain no answer.
  The live writer in src/cleverly/_support.py:336–356 preserves earlier
  conditions. No production edit, learner selection or shared exemption.
- **2. Preservation and refusal.** S/curve_levels_recount.py:534–end and
  U/test_curve_levels_recount.py:323–end. Both complete CSVs are checked
  against the pinned blobs. Both verification passes must finish before
  output, with ordered observations and equal projections. The synthetic
  command substitutes the verified reader and Git lookup, with no dispatch.
  It expects all 1,600 deployed failures and four comparisons per draw,
  exclusive creation, identical verification with the same adverse exit,
  and rejection of a changed byte or unrelated edit in either CSV.
  Both tables contain the mutation token. The separate paired loss at
  index 50 fails historical reproduction and remains in all five denominators.
  Real recorded failures stop earlier at replay line 558. The diagnostic
  cannot clear the live gate.

## Findings

None.
