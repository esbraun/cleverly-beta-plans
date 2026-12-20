# X297 Qualify exact Riesz solve counts

Priority audit row · S3 · [EFA-114, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/f2c30ed327c0958cebc8db998ab8377a2c6362b8/external-review/external-follow-up-audit-findings.md#L5062) · fix

## Evidence

An exact forecast of 144 Lasso solves produced 142 boundedness checks, 140 optimizer calls and two never-reached slots. One optimizer call was unfinished and raised a convergence warning. Count it as a call. All four final fits converged. Fixed and Linear controls traversed all slots.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/R-riesz-result.md`](https://github.com/esbraun/cleverly-beta-plans/blob/f2c30ed327c0958cebc8db998ab8377a2c6362b8/external-review/external-follow-up-audit/reviews/R-riesz-result.md)
- [`probes/R/riesz_witness.py`](https://github.com/esbraun/cleverly-beta-plans/blob/f2c30ed327c0958cebc8db998ab8377a2c6362b8/external-review/external-follow-up-audit/probes/R/riesz_witness.py)
- [`runs/R-riesz-witness/replay.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/f2c30ed327c0958cebc8db998ab8377a2c6362b8/external-review/external-follow-up-audit/runs/R-riesz-witness/replay.jsonl)
- [`runs/R-riesz-witness/replay.stderr`](https://github.com/esbraun/cleverly-beta-plans/blob/f2c30ed327c0958cebc8db998ab8377a2c6362b8/external-review/external-follow-up-audit/runs/R-riesz-witness/replay.stderr)
- [`R-res-early-light.md`](https://github.com/esbraun/cleverly-beta-plans/blob/f2c30ed327c0958cebc8db998ab8377a2c6362b8/external-review/external-follow-up-audit/R-res-early-light.md)

## First step

Compare riesz/engine.py:598–608 and riesz/min_distance.py:576–599,1022–1042 with the public exact-fit contract. Separate nominal slots, rejected checks, unvisited penalties, solver invocations and convergence.

## Acceptance criteria

- Use an honest bound on the representer and total counts where paths can stop. Clearly identify any separate nominal slot count. Preserve exact reporting where justified.
- Cover two skipped tails, a full path, a fixed penalty and both tuning rules. Check rows, minima, totals and rendered text against counted attempts. Preserve chosen penalties, estimates and legitimate convergence warnings.
