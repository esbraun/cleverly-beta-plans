# X293 Scope ranking memory notes

Priority audit row · S4 · [EFA-110, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/5d344997e66a88218b47f7375f2ef42806e79dd6/external-review/external-follow-up-audit-findings.md#L4794) · fix

## Evidence

The plan for 100 exposures counts 2,000 fits and gives no aggregate peak. Its lone 13.0 MiB prediction describes an individual candidate. Identical notes collapse without a candidate qualifier. This finding concerns wording only.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-res-early-pilots.md`](https://github.com/esbraun/cleverly-beta-plans/blob/5d344997e66a88218b47f7375f2ef42806e79dd6/external-review/external-follow-up-audit/R-res-early-pilots.md)
- [`reviews/R-res-early-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/5d344997e66a88218b47f7375f2ef42806e79dd6/external-review/external-follow-up-audit/reviews/R-res-early-challenge.md)
- [`runs/R-res-early/rank3keep0.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/5d344997e66a88218b47f7375f2ef42806e79dd6/external-review/external-follow-up-audit/runs/R-res-early/rank3keep0.jsonl)
- [`runs/R-res-early/rank3keep1.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/5d344997e66a88218b47f7375f2ef42806e79dd6/external-review/external-follow-up-audit/runs/R-res-early/rank3keep1.jsonl)

## First step

Trace exposure_ranking.py:1885–1894 into _planned_fits.py:1822–1824. Check how different candidate widths and repeated notes appear in the public plan.

## Acceptance criteria

- Identify the candidate scope of each individual memory check. Explicitly exclude joint adjustment and accumulated results from the estimate. Preserve the retention guidance and the absence of an aggregate guarantee.
- Check one and multiple candidates, identical and distinct notes, both retention modes at execution, and stand-alone point plans. Preserve fit counts, ranking entries and existing guard behavior.
