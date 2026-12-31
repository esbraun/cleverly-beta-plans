# X414: remove the support registry, its floors and their tests

The last of three rows for [cautions](../../guide/cautions.md) (owner, 2026-12-31). After X413 merges. Not statistical: no printed number or caution changes.

## Work

1. Delete the support rows (`_support*.py`, `_support_families/`), the 117 point floors that X413 replaced (the 628 longitudinal ones stay until [X418](../X418/scope.md)), `support_dispositions.py`, and the tests that only guard them. Keep what X413 still reads.
2. Stop CI from rechecking studies whose only use was to license a label. The studies stay as evidence.
3. Move the limits worth keeping to the evidence page of their method, each beside the cell that measured it. A stated failure is never lost.
4. Correct the figures below while moving them.
5. Drop X54's "Rerun pending" notes, its row in `tests/canonical/reruns-pending.md` and `MODEL_ENTRY_RAISES`. The rerun on cleverly-tmle branch `claude/x54-l3-rerun-register` is not registered.

## Figures to correct when they move

| closed row | what to put right |
| --- | --- |
| [X211](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X211/scope.md) | the SE ratio 0.9807 to 1.0762 belongs to the weighted five-visit case |
| [X212](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X212/scope.md) | the efficiency ratio 1.0101 to 1.1085 belongs to the three-arm cross-fitted case. The two-arm case passed |
| [X222](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X222/scope.md) | the learned-treatment point rows cite a control that must fail. It is no positive evidence |
| [X223](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X223/scope.md) | one citation of the iterative hazard fit points to a one-step fit |
| [X232](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X232/scope.md) | one CV-TMLE citation compares fold-targeted fits, not the pooled one |
| [X234](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X234/scope.md) | of two DR-TMLE studies with missing outcomes one is a bias control and no pass |
| [X235](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X235/scope.md) | the failed high arm is of the three-arm fit, with 741 of 800, 0.92625 |
| [X243](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X243/scope.md) | the failed efficiency check is of the six-level policy |
| [X258](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X258/scope.md), [X259](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X259/scope.md) | eleven DR-TMLE decisions quote old values, and four limits outlived their decision |
| [X364](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X364/scope.md), [X348](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X348/scope.md), [X383](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X383/scope.md) | which estimates each point study measured, and which settings the few-cluster study fixed |
| [X316](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X316/scope.md) | arm risks that no study scored |

Limits to add: [F47](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/F47/row.md) (cross-fitted longitudinal and blip intervals at 500 rows), [X314](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X314/scope.md) (DR-TMLE in sparse regions covers 0.929 to 0.944).

## Gate

The A/B replay again, with cautions, refusals and warnings equal. No evidence page loses a failed cell.
