# X218 Check density grid resolution on T21

Priority audit row · S1 · [EFA-035, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit-findings.md#L444) · fix

## Evidence

The in-sample known-density route can use a three-bin approximation with the same supported label. The study used 320 bins in its primary fits and 20 or 320 in property fits, including coverage measurements at 20 with both nuisance functions correct.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-verified.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/D-verified.md)
- [`reviews/D2.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/reviews/D2.md)
- [`runs/evidence/independent.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/evidence/independent.jsonl)
- [`runs/D-3/cases.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/D-3/cases.md)

## First step

Trace density_bins_reading through _support.py lines 2254–2275 and the in-sample support key. Check the resolution actually used.

## Acceptance criteria

- Restrict the calibration claim to evidenced numerical settings. Distinguish the primary and property settings. Rebuild oracle edges to match each grid.
- Hold the +0.5 shift and cap 3 fixed. Test the study setting, the coarse grid and the separate learned-density route for both mean and contrast.
