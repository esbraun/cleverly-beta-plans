implement

X314 rev 2 at plans `db2688185e5c16b7dce0b722bd6e784a4095d068` against library `b8da26d12e79ef2aeb272c4f4359bf7341aab83f`.

0 blockers, 0 majors, 0 minors, 0 nits. All four findings closed. Review limited to the remediation table and the plan changes since `e7c5ca3307ca` and their affected code. Paths below are relative to `src/cleverly/` except the user guide.

| Claim | Verdict |
| --- | --- |
| 1. Sparse reasons survive reconstruction and reach consumers (plan lines 69-70, 77, 127) | No finding. The merge covers the classification rebuild and recursive row record in `estimators/_arm_leverage.py:782-849`. The override reaches both `_support.py:4376-4384,4417-4433,6518` and `inference/results.py:2470-2476`. The flat-propensity witness catches a spurious stock reason. Missing and mixed cases check attribution and deduplication. Inclusive wording covers status-only readers in `assessment.py:5493-5502` and `validation/nuisance.py:801`. Copy tests match `inference/influence.py:1190-1219`, including retention of existing experimental reasons and unchanged copy statuses. |
| 2. D negative control isolates scale (line 100) | No finding. Multiplying the full covariance by the same positive factor scales the difference variance by that factor and cancels in the implied correlation. The revised control respects each report's leverage, component limits, df and fallback in `inference/influence.py:2459-2480,2532-2585,2793-2820`. Unit-scale reproduction and a nonzero-correlation shrinkage witness test the separate control without altering the fit. |
| 3. Incremental detection tail (line 102) | No finding. The exact sums below straddle the one-sided .005 cutoff at 2,285 and 2,286. The probability of fewer than 2,286 successes at .70 is below the amended bound of 5e-139. |
| 4. Reader explanation (lines 131-132) | No finding. The addition at `docs/user-guide/inference.md:307-328` covers above-floor concentration and distinguishes the warning from the calibration switch. See `estimators/drtmle.py:771`, `estimators/tmle.py:2072,9953` and `_support.py:2414-2424`. |

## Findings

None.

## Deterministic check

Exact binomial sums in order of the two null upper tails and the alternative miss probability. No fits, simulations or studies.

```powershell
python -c "from math import comb; f=lambda k:sum(comb(4400,j) for j in range(k,4401))/2**4400; print(f(2285),f(2286),sum(comb(4400,j)*7**j*3**(4400-j) for j in range(2286))/10**4400)"
```

```text
0.005416565177750093 0.004965856653045216 4.129753534577004e-139
```
