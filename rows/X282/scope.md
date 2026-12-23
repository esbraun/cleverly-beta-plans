# X282 Carry tilt interval status into exports

Priority audit row · S3 · [EFA-099, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/b3aa1ab116fd62aebbbdff149ef343ff9557c993/external-review/external-follow-up-audit-findings.md#L4334) · fix

## Evidence

Both live and restored weighted hospital fits identify 2 vs 1 as descriptive away from zero. Tables give bounds without that qualification. is_mar identifies zero tilt only. This does not establish an error in the bounds.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-journey-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/b3aa1ab116fd62aebbbdff149ef343ff9557c993/external-review/external-follow-up-audit/C-journey-results.md)
- [`reviews/C-tilt-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/b3aa1ab116fd62aebbbdff149ef343ff9557c993/external-review/external-follow-up-audit/reviews/C-tilt-challenge.md)
- [`runs/C/journey-hospital.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/b3aa1ab116fd62aebbbdff149ef343ff9557c993/external-review/external-follow-up-audit/runs/C/journey-hospital.jsonl)

## First step

Trace sensitivity/missingness.py:576–601,815–836 through sensitivity/_objects.py:143–155,521–524 and the summary.

## Acceptance criteria

- Preserve the interpretation per estimand and tilt through supported frame backends and save/load. Distinguish the original interval, descriptive targeted intervals, eligible targeted intervals and diagnostic spreads.
- Test the 2 vs 1 contrast after another contrast, both tilt directions and zero. Include measured and fallback controls. Verify that export leaves all numerical fields unchanged.

## After X286

X286 makes `MissingnessTilt.readings` hold one reading per (estimand, nonzero gamma). Export the status
from it, row by row, instead of one status per estimand.
