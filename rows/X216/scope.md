# X216 Check the shift and cap for both density routes

Priority audit row · S1 · [EFA-033, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/a03c237b338234c5730b5cbfbfc9b6f473a3a2c6/external-review/external-follow-up-audit-findings.md#L506) · fix

## Evidence

At cap 3 the known-density row supports both tested outputs for +1 although the cited capped shift is +0.5. The map-type restriction alone cannot distinguish them.

The same selector admits +0.5 capped at 1.5 without warning on T-point-shift-learned-density. Its study used cap 5. The limits name the positive magnitudes and three folds, omit the cap value and explicitly allow any cap. The cap-1.5 replay used ten folds and a different law. Separately at three folds, −0.5 and +3 retained support with extrapolation warnings. These are checks of the label. No measured coverage failure follows.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-verified.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/D-verified.md)
- [`reviews/D2.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/reviews/D2.md)
- [`runs/evidence/independent.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/evidence/independent.jsonl)
- [`runs/D-3/cases.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/D-3/cases.md)
- [`reviews/R-learned-density-scope.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a03c237b338234c5730b5cbfbfc9b6f473a3a2c6/external-review/external-follow-up-audit/reviews/R-learned-density-scope.md)
- [`reviews/R-learned-shift-adjudication.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a03c237b338234c5730b5cbfbfc9b6f473a3a2c6/external-review/external-follow-up-audit/reviews/R-learned-shift-adjudication.md)
- [`R-historical-a-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a03c237b338234c5730b5cbfbfc9b6f473a3a2c6/external-review/external-follow-up-audit/R-historical-a-results.md)
- [`runs/R-fixed/shift.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/a03c237b338234c5730b5cbfbfc9b6f473a3a2c6/external-review/external-follow-up-audit/runs/R-fixed/shift.jsonl)
- [`probes/R/primary_policy.py`](https://github.com/esbraun/cleverly-beta-plans/blob/a03c237b338234c5730b5cbfbfc9b6f473a3a2c6/external-review/external-follow-up-audit/probes/R/primary_policy.py)

## First step

Trace Shift through _support.py lines 4319–4320 to T21 and T-point-shift-learned-density in _support_rows.py. Compare each licensing grid with the shared rule at lines 3281–3288 and 3318–3323. Separate the mean from its contrast.

## Acceptance criteria

- Tie support to the measured policy including cap and shift. State what any additional range of shifts relies on. Require appropriate interval evidence for any extension.
- Pin the matched +0.5 control, the changed shift at fixed resolution, the separate uncapped shift and the non-shift Scale estimates and intervals with fit-wide experimental status. Check both mean and contrast and preserve extrapolation warnings.
- Cover learned density separately at 40 bins. Contrast the measured +0.5 capped at 5 with a changed cap under matched conditions. Check both measured uncapped shifts and changes in sign or magnitude. Distinguish the 1,200-draw primary mean evidence from the 19,600-draw contrast checks. Retain the bin and splitting restrictions.
- Check the support reason and limits together. Preserve extrapolation warnings independently. Avoid a universal threshold in raw dose units. Review tests/unit/test_policy_map_label.py and tests/unit/test_point_shift_learned_density_design.py for assumptions about arbitrary shifts.
