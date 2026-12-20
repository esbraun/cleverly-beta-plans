# X265 Describe dependence in banded placebo reports

Priority audit row · S3 · [EFA-082, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/51664f3963debd050db0bbb310294072b1a09cd4/external-review/external-follow-up-audit-findings.md#L3601) · fix

## Evidence

The same report says the treatment is independent of covariates and that the placebo dose depends on them. With the published point law, changing W2 by one shifts every possible dose by 0.5 at fixed W1 and donor position. The issue persists with an eligible classifier.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`G-band-fixed-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/51664f3963debd050db0bbb310294072b1a09cd4/external-review/external-follow-up-audit/G-band-fixed-results.md)
- [`reviews/G-density-refute.md`](https://github.com/esbraun/cleverly-beta-plans/blob/51664f3963debd050db0bbb310294072b1a09cd4/external-review/external-follow-up-audit/reviews/G-density-refute.md)
- [`probes/G/density_review.py`](https://github.com/esbraun/cleverly-beta-plans/blob/51664f3963debd050db0bbb310294072b1a09cd4/external-review/external-follow-up-audit/probes/G/density_review.py)
- [`runs/evidence/g-density-review.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/51664f3963debd050db0bbb310294072b1a09cd4/external-review/external-follow-up-audit/runs/evidence/g-density-review.jsonl)

## First step

Compare validation/refute.py lines 4981–4994 with validation/_band_placebo.py lines 85–90 and the published classifier controls on lines 1 and 5 of the independent reproduction.

## Acceptance criteria

- For point permutations and longitudinal donor draws describe the actual position mechanism and dependence on the receiving band. Keep the null, scope and cautions about treatment modeling and confounding clear.
- Verify conditions, scope and both summaries with descriptive and eligible readings. Check the ordinary unbanded control separately. Preserve estimates, draws and decisions.
