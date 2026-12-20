# X254 Describe what a changed split-plan fingerprint establishes

Priority audit row · S4 · [EFA-071, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit-findings.md#L3162) · fix

## Evidence

Within-clinic reversal leaves 80 positions fixed and preserves grouped fold membership. The correct binding refusal says every label points at a different unit. A fingerprint mismatch cannot prove this.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-crossings-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/C-crossings-results.md)
- [`briefs/C-crossings.md`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/briefs/C-crossings.md)
- [`reviews/C-crossings-preflight.md`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/reviews/C-crossings-preflight.md)
- [`probes/C/crossings_state.py`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/probes/C/crossings_state.py)
- [`runs/C/crossings-state.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/7db3afd380d6fa727f3b20e4e43b1dba0d921b18/external-review/external-follow-up-audit/runs/C/crossings-state.jsonl)

## First step

Compare the binding branch of learners/crossfit.py lines 999–1012 with the unchanged replay and within-clinic reversal.

## Acceptance criteria

- State what changed and why position-based reuse can be unsafe. Avoid claims about which assignments changed.
- Check unchanged replay, partial reordering and an added covariate. Preserve the fingerprint guard and the separate row count check.
- Retain the option to draw a fresh plan and explain when deliberate unbinding is appropriate.
