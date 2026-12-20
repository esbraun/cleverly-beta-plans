# External follow-up audit findings

- Auditor: Codex (GPT-6), workstream R
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none (source regressions only)
- Machine: shared Windows 11 build 26300, 16 logical CPUs, 31.69 GiB RAM (4.80 GiB available at first check), Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0, pytest 9.2.0, psutil 7.2.2, CatBoost 1.2.10. One worker, OMP, OpenBLAS, MKL and NumExpr each limited to one thread.
- Time spent: shared session, workstream R continuation. Same machine, ~7.43 GiB available at restart.

## Summary

Supplement to [R.md](R.md) for the earlier IDs without completed tests in the first pass. The original indicator now triggers a refusal, but a shift of its binary coding removes the refusal and still returns supported inference. R-101 needs independent finding review. The checks below compare results for fixed inputs, with no coverage inference or registered reruns. They leave the earlier TSV counts unchanged.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| R-101 | S1 | confirmed | validity | LONG | Adding one to a binary blip feature bypasses the SNMM identification refusal |

## Findings

### R-101: Adding one to a binary blip feature bypasses the SNMM identification refusal

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** LONG
- **Component:** StructuralNestedMean, discrete treatment, numeric blip modifier
- **Location:** `src/cleverly/longitudinal/structural.py:2844-2864,2868-2873,2902-2911,3076-3107,3444-3485`, `src/cleverly/_support_rows.py:6907-6914`. [Structural dynamic effects, Status and Refusals](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#refusals), lines 221–226 and 497–500.

**What is wrong.** The same data and linear blip model trigger an identification error for a 0/1 modifier and give an unqualified `supported` coefficient and SE for a 1/2 modifier. The latter sends no warning. The `G42.two_nodes` reason says “Row G42.two_nodes covers this configuration.” The historical A1 indicator is now refused correctly.

**Why it is wrong.** The docs do specify 0/1 cells, but say “the identification ratio's warning covers what the cells cannot see.” This is a two-valued feature. The per-feature check uses `_product(data, feature.factors) != 0.0`. With codes 1 and 2 both levels contribute, so the pooled rows show both treatments. The separate cell check drops the feature because `_is_discrete_factor` requires `(values == 0.0) | (values == 1.0)`. Finally, the warning checks the ratios for the individual columns, missing the unidentified direction Z − 1.

Here is an exact counterexample. Let B indicate W > 0 and Z = 1 + B. A2 is always 1 when B = 1. The fitted blip has an intercept and slope on Z. Replacing the slope by slope + h, the intercept by intercept − h and the untreated outcome regression by itself − h B changes observed Y by h B (A2 − 1), exactly zero on every possible observed row. It changes the blip for B = 1 by h. Thus the slope is arbitrary, irrespective of the example's chosen value 0.7. This conclusion needs no simulation or assumption about coverage.

**Reproduction.**

```python
import warnings, numpy as np, pandas as pd
from cleverly.longitudinal import StructuralNestedMean
from sklearn.ensemble import HistGradientBoostingClassifier as C, HistGradientBoostingRegressor as R
rng = np.random.default_rng(0)
n = 4000
w = rng.normal(size=n)
a = rng.binomial(1, 1/(1+np.exp(-w)))
l = w+a+rng.normal(size=n)
b = (w>0).astype(int)
t = rng.binomial(1, 1/(1+np.exp(-.5*l)))
t[b==1] = 1
y = w+l+a+(.5+.7*b)*t+rng.normal(size=n)
for offset in [0,1]:
    df = pd.DataFrame(dict(W=w,A1=a,L2=l,A2=t,Y=y,Z=b+offset))
    sn = StructuralNestedMean({"a":1,"n":0}, reference="n", blip_features={1:[],2:["Z"]},
        outcome_learner=R(max_iter=100,random_state=0), treatment_learner=C(max_iter=100,random_state=0),
        n_folds=5, random_state=0)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            fit = sn.fit(df,outcome="Y",treatment=["A1","A2"],baseline=["W","Z"],
                         time_varying=[[],["L2"]],family="gaussian")
            p = fit.estimates["blip[A2:1:Z]"]
            print(offset,p.psi,p.std_error,p.support.label,len(seen))
        except Exception as err:
            print(offset,type(err).__name__,str(err)[:100])
```

Run `../efa-env/Scripts/python.exe -B external-review/external-follow-up-audit/probes/R/continuation_blip.py ../efa-src` from plans. [Full probe](probes/R/continuation_blip.py) and [output](runs/R/continuation_blip.txt). The controls set the first k observations in B = 1 to untreated before constructing Y. Each comparison changes only the offset.

| untreated in B = 1 | expected both codings | Z = B | Z = 1 + B |
| --- | --- | --- | --- |
| 0 | refuse missing level | DataError | 53.17060, SE 89.42930, supported, no warning |
| 3 | refuse below floor 5 | DataError, about 3.0 effective | 0.57002, SE 0.58434, supported, no warning |
| 200 | fit and agree | 0.57293917, SE 0.08380508 | same within 2e-14 |

**Impact.** An analyst using ordinary survey codes 1 and 2 can report an effect modification coefficient that the data cannot determine, even with the library's strongest support label. The issue is identification, independent of the visibly large SE in this example. The three-row case also bypasses the protection added for X165-F10. No coverage claim is made about that variant.

**Suggested fix.** Include all two-valued factors in the cell rank and information checks, preserving the declared design span and coefficient meanings, and exercise shifted indicators in the full sample and training folds.

**Related.** X165-F1 and X165-F10, incomplete fixes. Prior X165-F1 used major severity. This variant receives S1 under section 9 of the follow-up because an unidentified coefficient reads supported without warning.

---

## Regression of earlier fixes

Run from the plans root using `../efa-env/Scripts/python.exe -B external-review/external-follow-up-audit/probes/R/continuation_routes.py ../efa-src`. [Probe](probes/R/continuation_routes.py) prints the expectation, result and warning types. All 15 comparisons completed without warnings.

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X151-F11 | No. At n=1,600 with declared two-phase probabilities (in sample and cross-fitted), cross-fitted case-control and 32-PSU JK1 refit, toggling learner retention changed the presence of the store and preserved psi, finite SE and support exactly. JK1 SE 0.02646638. | No for estimated two-phase sampling, in-sample case-control or 16 PSUs (SE 0.02655083). Both JK1 results experimental. | — |
| X157-F10 | No. Two-node binary longitudinal fit matched G10.rr_tilt at 0.25 and 0.5. Delta 2 lost the row and read experimental. | No. Moving to 0.249 or 1.001 also lost the row, citing rr_delta. This checks label routing only. | — |
| X175-F1 | No. Benchmarking W1 for ate[S=1] reproduced the independent short fit's psi, nu² and sigma². Using marginal psi instead would miss by 0.2426579. | No for binary Y or weighted continuous Y (marginal gaps 0.0521961 and 0.2335078). | — |
| X165-F1 | No for original n=4,000, A1 as modifier, five folds, HGB. Named missing-level refusal. | Yes, binary baseline modifier shifted by one. | R-101 |
| X165-F10 | Coverage unrun. Planted three-row cell refused with A1 or binary baseline. | Same sparse cell accepted after shift. | R-101 |
