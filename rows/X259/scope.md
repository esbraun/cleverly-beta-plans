# X259 Remove obsolete current limits after study decisions retire

Priority audit row · S3 · [EFA-076, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit-findings.md#L3387) · fix

## Evidence

Four limits remained attached to current results after their study decisions were removed. D03 and D09 also give outdated failure statements. X258 covers different decisions that are still active.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-limits-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/D-limits-results.md)
- [`D-residual-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/D-residual-results.md)
- [`reviews/D-limits-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/reviews/D-limits-challenge.md)
- [`briefs/D-limits.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/briefs/D-limits.md)
- [`probes/D/limits.py`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/probes/D/limits.py)
- [`runs/evidence/limits.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/runs/evidence/limits.jsonl)

## First step

Inspect the four deletions in fbfb6c158d and compare the matched limit text with the registered Python cells.

## Acceptance criteria

- Reconcile the current quantitative and qualitative statements in both directions with the active evidence. Detect obsolete limits left after retirement.
- Check the original returned keys including experimental D03, supported D09 and C10, and point-only C02. Keep withheld intervals and genuine remaining failures.
- Distinguish R from Python, the discrete selector from in-sample greedy, and historical notes from current verdicts.
