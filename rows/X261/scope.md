# X261 Correct the foldwise pilot citation

Priority audit row · S4 · [EFA-078, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit-findings.md#L3465) · docs

## Evidence

The guide and properties comment point to D03 for a 200-draw foldwise pilot. D03 now describes pooled reduction and references later measurements. D13 also lacks that pilot.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-limits-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/D-limits-results.md)
- [`D-residual-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/D-residual-results.md)
- [`reviews/D-limits-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/reviews/D-limits-challenge.md)
- [`briefs/D-limits.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/briefs/D-limits.md)
- [`probes/D/limits.py`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/probes/D/limits.py)
- [`runs/evidence/limits.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/runs/evidence/limits.jsonl)

## First step

Compare the change in 05417fd71d with dr-tmle-foldwise.md line 267 and drtmle_foldwise_properties.py lines 69–73 and 330–339.

## Acceptance criteria

- Link the historical sizing claim to STRATIFIED_TC_PILOT and check the n=2,000 marginal and V=1 values.
- Identify D13 separately for the registered foldwise results. Keep the D03 pooled route distinct.
- Check both the prose and supporting code comment against the two returned sets of notes.
