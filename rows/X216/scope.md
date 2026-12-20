# X216 Check the actual capped shift before citing T21

Priority audit row · S1 · [EFA-033, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit-findings.md#L363) · fix

## Evidence

At cap 3 the known-density row supports both tested outputs for +1 although the cited capped shift is +0.5. The map-type restriction alone cannot distinguish them.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-verified.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/D-verified.md)
- [`reviews/D2.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/reviews/D2.md)
- [`runs/evidence/independent.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/evidence/independent.jsonl)
- [`runs/D-3/cases.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/D-3/cases.md)

## First step

Trace Shift through _support.py lines 4319–4320 to the T21 row in _support_rows.py. Separate the mean from its contrast.

## Acceptance criteria

- Tie support to the measured policy including cap and shift. State what any additional range of shifts relies on. Require appropriate interval evidence for any extension.
- Pin the matched +0.5 control, the changed shift at fixed resolution, the separate uncapped shift and the non-shift Scale estimates and intervals with fit-wide experimental status. Check both mean and contrast and preserve extrapolation warnings.
