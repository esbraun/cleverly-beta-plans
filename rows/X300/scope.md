# X300 Explain a Fay pattern mismatch

Priority audit row · S3 · [EFA-117, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit-findings.md#L5251) · fix

## Evidence

Unadjusted JK1 columns declared as Fay at rho 0.5 correctly refuse but the message asserts an adjustment and asks for PSU and df. The archived case supplied the PSU. A deliberately wrong type with borrowed df is outside the guide. The 4/31 variance factor is a source derivation only.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-historical-a-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/R-historical-a-results.md)
- [`reviews/R-fay-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/reviews/R-fay-challenge.md)
- [`runs/R-fixed/f2.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/runs/R-fixed/f2.jsonl)
- [`probes/R/replicate_variants.py`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/probes/R/replicate_variants.py)
- [`briefs/historical.md`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/briefs/historical.md)

## First step

Trace the multiplier and ambiguity checks in data/replicates.py:177–182,498–555,908–916. Compare the documented adjusted Fay path with the known JK1 generator and the X151-F2 swaps.

## Acceptance criteria

- Report the observed mismatch and advise checking the agency columns, type and rho first. Request only missing information for confirmed adjusted Fay. Avoid inferring provenance from multiplier patterns.
- Exercise both PSU counts with and without splitting. Preserve BRR and JK1 refusals, valid JK1 and Fay estimates, and agency-adjusted Fay with complete metadata. Check conditional wording for missing id, missing df and both.
