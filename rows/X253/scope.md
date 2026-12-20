# X253 Name both columns in a duplicate panel key

Priority audit row · S4 · [EFA-070, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit-findings.md#L3118) · fix

## Evidence

The panel reader gives the count and first offending pair but omits person and visit. The site field supplies clustering and cannot make the person identifier unique.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-crossings-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/C-crossings-results.md)
- [`briefs/C-crossings.md`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/briefs/C-crossings.md)
- [`reviews/C-crossings-preflight.md`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/reviews/C-crossings-preflight.md)
- [`probes/C/crossings_data.py`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/probes/C/crossings_data.py)
- [`runs/C/crossings-data.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/runs/C/crossings-data.jsonl)

## First step

Inspect the duplicate-key branch in longitudinal/panel.py lines 339–348 and the local-ID control in the crossing probe.

## Acceptance criteria

- Name the declared unit and decision-time columns alongside the count and first pair. Keep the one-row-per-key requirement.
- Verify the local-ID refusal and the successful globally unique identifier control. Preserve the separate inconsistent-site error.
- Check the reverse row order and verify no change to the caller frame.
