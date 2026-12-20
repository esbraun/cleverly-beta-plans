# X290 Address supported dose interval undercoverage

Priority audit row · S1 · [EFA-107, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2590e0aadc6ee2c14d2c197816674bb0d6314ff9/external-review/external-follow-up-audit-findings.md#L4698) · fix

## Evidence

On 16,000 fresh contrast samples with bounded inverse density, n = 2,000, nominal 95% intervals for the smoothed mean at dose 0.1 and bandwidth 1 covered 14,925 times (93.281%, exact 99% limits 92.755–93.781%). The upper endpoint fell below truth 743 times. At dose 0.25, bandwidth 0.5, 15,041 covered. All intervals at these points were supported. All fits warned about other points. Earlier acceptance work found similar coverage. The unbounded location laws do not establish the uniform-overlap result.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-dose-F6-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2590e0aadc6ee2c14d2c197816674bb0d6314ff9/external-review/external-follow-up-audit/R-dose-F6-results.md)
- [`reviews/X158-final-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2590e0aadc6ee2c14d2c197816674bb0d6314ff9/external-review/external-follow-up-audit/reviews/X158-final-challenge.md)
- [`reviews/X158-witness-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2590e0aadc6ee2c14d2c197816674bb0d6314ff9/external-review/external-follow-up-audit/reviews/X158-witness-results.md)
- [`runs/R-dose/recount.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2590e0aadc6ee2c14d2c197816674bb0d6314ff9/external-review/external-follow-up-audit/runs/R-dose/recount.jsonl)
- [`runs/R-dose/witness.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2590e0aadc6ee2c14d2c197816674bb0d6314ff9/external-review/external-follow-up-audit/runs/R-dose/witness.jsonl)
- [`briefs/R-dose-main.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2590e0aadc6ee2c14d2c197816674bb0d6314ff9/external-review/external-follow-up-audit/briefs/R-dose-main.md)

## First step

Trace src/cleverly/estimators/dose_response.py:1274–1290,1327–1331,2011–2040 through the point object, frame and summary. Compare the measured binary and tail scenarios, X158-F6 acceptance and the earlier change to targeting. Keep the simultaneous band separate.

## Acceptance criteria

- Reproduce the two fixed pair readings and all four below-floor siblings on the archived contrast inputs. Distinguish a smoothed mean from the unsmoothed response. Preserve the existing control and above-floor checks, with and without other points in the request.
- Make the remaining asymmetric tail risk visible at the point of use and align support with the measured scenario. Check labels, interval reasons, user guide, exports and printed summaries together. Keep the caution for the other pairs and band.
- Assess any revised inference or support rule prospectively on separately reviewed, adequately powered pointwise checks with fresh seeds, miss directions, exact limits, controls and explicit scope. Retain the original acceptance criteria and report the nominal gap separately. No new universal floor follows from this audit.
