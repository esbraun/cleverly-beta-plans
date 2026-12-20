# X214 Distinguish historical and current dose coverage

Priority audit row · S3 · [EFA-031, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/162943571b96a6e772cdeb5c3666b68596d0a7a5/external-review/external-follow-up-audit-findings.md#L1416) · docs

## Evidence

The Support paragraph quotes historical registered coverage and denominators without identifying the previous estimator. The tail split changed from 3,350 above and 650 below to 2,354 above and 1,646 below the floor.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-dose.md`](https://github.com/esbraun/cleverly-beta-plans/blob/162943571b96a6e772cdeb5c3666b68596d0a7a5/external-review/external-follow-up-audit/R-dose.md)
- [`briefs/R-dose-release.md`](https://github.com/esbraun/cleverly-beta-plans/blob/162943571b96a6e772cdeb5c3666b68596d0a7a5/external-review/external-follow-up-audit/briefs/R-dose-release.md)

## First step

Trace docs/technical-reference/dose-response.md lines 336–345 to the pilot and regenerated study at d04af48c.

## Acceptance criteria

- Distinguish the previous score, floor and registered run from the current measurements. Quote denominators and the registered split accurately. Preserve the limitations on descriptive readings.
- Check the current guide against the CSV by scenario, bandwidth, dose, stratum and floor group. Test the historical values as a negative control without recalibrating the study.
