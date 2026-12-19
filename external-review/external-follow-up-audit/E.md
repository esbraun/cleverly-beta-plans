# External follow-up audit findings

- Auditor: Codex, E workstream
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: handled by A. E used the pinned editable checkout (0.2.11).
- Machine: Windows 11 build 26300, 16 logical CPUs, 31.7 GiB RAM, Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0. OMP_NUM_THREADS, MKL_NUM_THREADS, OPENBLAS_NUM_THREADS all 1.
- Time spent: ongoing. Workstreams run: E.

## Summary

Pilots complete for the original design. Main checks pending. No pilot-based findings.

## Confidence scorecard

Pending.

## Findings

Pending.

## Scale-envelope table

See H1 and H2.

## Support-label scope table

See D.

## Journey reports

See B1–B6.

## Regression of earlier fixes

Cell 3 extends X151-F5/F18. The pinned version returned an experimental label in the pilot.

## Coverage

### Design and pilot exclusions

The preregistrations are [E-1](briefs/E-1.md), [E-2](briefs/E-2.md) and [E-3](briefs/E-3.md). Run [stress.py](probes/E/stress.py) with the batch arguments in E-3. Truths come directly from the conditional means, independent of cleverly. Each pilot used one draw per cell and a separate seed. No pilot contributes to coverage.

* Cell 6 returned DataError naming W1 and its 100 levels. This agrees with [the documented 50-level cap](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#column-names-and-text-columns). Cell 9 tests the cap itself.
* Cell 7 labelled the result experimental. Reading .ci raised CapabilityError explaining the three-effective-cluster minimum. With sizes 19 × 10 and 310, 500²/(19 × 10² + 310²) = 2.55. Cell 11 instead uses sizes 19 × 20 and 120, with 11.36 effective clusters overall.
* All remaining cells keep their assigned draws without replacement. The C argument to scikit-learn produced a FutureWarning about deprecation. The JSON counts it separately from inference warnings.

## Areas that look sound

The two pilot exclusions agreed with documented limits.

## Open questions

Does the continuous interval's coverage hold far beyond the skewness reported under asymmetric-wald-intervals, Limitations?
