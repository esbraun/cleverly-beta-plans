# X252 Name the invalid mapped assignment probability

Priority audit row · S4 · [EFA-069, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit-findings.md#L3082) · fix

## Evidence

Moving a gap between chance0 and chance1 yields identical refusals. The check has the column mapping but only reports the general probability rule.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-crossings-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/C-crossings-results.md)
- [`briefs/C-crossings.md`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/briefs/C-crossings.md)
- [`reviews/C-crossings-preflight.md`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/reviews/C-crossings-preflight.md)
- [`probes/C/crossings_data.py`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/probes/C/crossings_data.py)
- [`runs/C/crossings-data.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/runs/C/crossings-data.jsonl)

## First step

Follow known_columns from data/causal_data.py into data/known_mechanism.py lines 805–840.

## Acceptance criteria

- Repeat the two single-gap calls and check the specific column and its arm. Cover multiple invalid columns and a mapping supplied in a different order.
- Preserve the open probability interval, finite-value rule and sum check. Retain an informative refusal for arrays with no names.
- Verify the clean control still succeeds and the frame is unchanged.
