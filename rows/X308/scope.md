# X308 Explain CatBoost prediction threads

Priority audit row · S3 · [EFA-125, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/a153a6dc46388219e8361e9e0797736f12ed0ecc/external-review/external-follow-up-audit-findings.md#L5828) · docs

## Evidence

A classifier configured for one training thread received no prediction thread count. Across 256 serial replays, the default used 5.637 effective CPUs versus 1.002 with an explicit prediction limit. The original prediction windows were short. Neither concurrent oversubscription nor a LightGBM effect was demonstrated.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.

- [H-threads-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/a153a6dc46388219e8361e9e0797736f12ed0ecc/external-review/external-follow-up-audit/H-threads-results.md)
- [reviews/H-threads-challenge.md](https://github.com/esbraun/cleverly-beta-plans/blob/a153a6dc46388219e8361e9e0797736f12ed0ecc/external-review/external-follow-up-audit/reviews/H-threads-challenge.md)
- [runs/H-threads/explicit.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/a153a6dc46388219e8361e9e0797736f12ed0ecc/external-review/external-follow-up-audit/runs/H-threads/explicit.jsonl)
- [runs/H-threads/default.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/a153a6dc46388219e8361e9e0797736f12ed0ecc/external-review/external-follow-up-audit/runs/H-threads/default.jsonl)

## First step

Trace binary treatment prediction through learners/_fitting.py:803–805 and 741–743. Compare the runtime guide with CatBoost 1.2.10 prediction defaults. Keep the constructor behavior separate from X146-F4.

## Acceptance criteria

- Explain the distinct limits on training and prediction. Show how to configure both while preserving clone behavior and the numerical pool limit.
- Verify the binary classifier adapter example across folds with explicit and omitted prediction counts. Check original and controlled replay calls separately. Avoid promising thread counts for other backends.
