Needs another review. 0 blockers, 2 majors, 0 minors, 0 nits.

# X316 historical reduction review

2026-12-24. Static review of the two added recount files from library
`db5a9683934` through `8cc16b215e6`, with the ratio interface at `c1a9b7b6eb5`.
Plans `ca69a76d4ad5`, [width plan](width-plan.md) §§3–5, 7–8,
[prior review](width-review.md) and [incident](early-fit.md).
S means tests/studies and U means tests/unit. The paired collector and its
verification of source artifacts, masks, constants and target selection are
separate work. No Python, tests, fits, dispatch, docs checks or study runs.
No readiness or empirical verdict follows from this review.

## Verified, no finding

- S/curve_levels_recount.py:41–146,267–297 checks the deployed slice, original
  index and seed roster, both arms and three visits with two units or an
  explicit constant path. The nonconstant fields match S/curve_levels_replay.py
  `_ratio`. It compares paired units and paths before reducing. The old branch
  uses the original three-decimal export, past, pruned and answered rules
  (S/longitudinal_width_counts.py:254–272,469–548). An omitted or entirely
  constant draw prevents reproducing the complete historical slice.
- Lines 148–242,338–378. Stable minimum ranks and pruning order agree with
  X237. The raw rule charges losses and exact event failures once, keeps the
  full denominator and checks 1,600 − 8 = 1,592 independently. At 31 columns,
  123.99999995 clears a 124-unit design under live tolerance but fails the
  exact floor, including after combining pairs. The unit test checks 199/200
  kept in that case. Domination has the correct direction on all four bounds.
  A 31-column final regression on at most 1,000 rows exceeds .02 and neither
  deployed pair answers it. Two active final arms force a deployed miss.
- Lines 299–397 separate old, former raw, empirical and deployed counts.
  The synthetic eight-tail case in U/test_curve_levels_recount.py:160–185
  predicts 1,592 kept under the old and empirical rules and zero deployed.
  The diagnostic addition cannot turn a deployed failure green. No production
  support edits, learner selection, shared exemptions, threshold changes,
  sweep or plot changes in this diff. The synthetic tests invoke no fit.

## Findings

1. **Major. S/curve_levels_recount.py:244–258,320–336,380–388 and
   U/test_curve_levels_recount.py:87–104.** The diagnostic report gives
   membership changes for the measured vector. The directions are metadata.
   There is no proposed label or reason comparison for the reverse, the other
   views or even this vector. A fit already experimental for another reason
   can change width membership without becoming supported. The grouped
   matcher also accepts visit 4 at horizon 4 and cannot distinguish a level
   or another arm with identical ratios. This does not leak into deployment
   today. It leaves the exact scope and label diff required by §4 unverified.
   Add a diagnostic-only comparison on the retained views, applying extra
   answers only to the stated row, Wald/Wald difference in either direction,
   cause 0, target visit 3, outcome visit and contributing horizon 3.
   Preserve all old answers and pre-width reasons. Record changed labels,
   reasons and open reads. Exercise reverse, alias, level, other arm, later
   node, other kind and unrelated experimental status using identical
   ratios at 24 and 31 columns on 500 rows and 400 event units. Assert
   equality outside scope. Keep registration blocked on the actual live gate.

2. **Major. S/curve_levels_recount.py:399–427 and
   U/test_curve_levels_recount.py:160–185,237–241.** No test covers the
   command that preserves and verifies the adverse report. The slice check
   alone cannot detect a changed unrelated CSV entry. Moving the red exit
   before the write, skipping byte verification or removing the full-table
   check would leave the tests green. Add an isolated CLI test with a
   synthetic verified record source and temporary tables and output. Stub
   the pinned Git blob read, with no route to a worker. Assert the adverse
   exit leaves a complete report, a second write refuses to overwrite it,
   identical verification reaches the same stop, and a changed report byte
   or unrelated row in either table fails verification for the expected
   reason. Include a paired loss in a separate fixture to pin the historical
   reproduction stop and every denominator.

## Remediation

2026-12-24. Both findings adopted. Library `71b5e303961`, `ebbe7e42154`,
`55d3e821a22` with the replay observer at `91c81f569f3`. Pending fresh review.

| Finding | Change and verification |
| --- | --- |
| 1 | The version 2 command first derives thresholds and then verifies the census again while streaming full paired captures. It checks the live label, reason and open indices against each report, repeat and component. The diagnostic alone removes additional answered reads under exact target, row, kind, interval, direction, cause, role, unit, visit and horizon checks and reapplies the live support writer to the pre-width record. Reversed contributor order is a projection under symmetric difference coverage, labelled separately. Each changed view retains base, head and proposal states. Both directions must agree with the census on whether any width stays open. Tests cover aliases, neighboring targets, later reads, unrelated experimental reasons, partial answers and ties at 24 and 31 columns. No deployment edit or change to live registration gates. |
| 2 | Synthetic paired records and a stubbed blob reader exercise the command against temporary tables. The checks require the complete red report, exclusive creation, byte-identical verification with the same adverse exit, rejection of one changed byte and rejection of an unrelated edit in either table. A paired loss independently pins failed historical reproduction and all full denominators. |

Static Ruff formatting and lint and Git whitespace checks passed on both library files.
No Python, tests, workers, fits or census ran. Account for the second verification
pass and larger report in the reviewed resource budget.
