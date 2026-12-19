# External follow-up audit findings

- Auditor: Codex, Astra 6.3 high
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: 0.2.11 in A. All other probes used the pinned 0.2.11 source.
- Machine: Windows 11 build 26300, 10 cores / 16 logical processors, 31.7 GiB RAM. Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0, CatBoost 1.2.10, LightGBM 4.7.0, PyArrow 26.0.1, polars 2.2.0, matplotlib 3.11.2. Native BLAS, MKL and OpenMP threads set to 1.
- Time spent: shared session, see consolidated report; workstreams run: C

## Summary

The most serious failure occurs after a clustered point fit. A separate ingestion error survives the earlier label fix.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| C-001 | S2 | confirmed | seam | POINT | Clustered point fits can crash or change intervals when arm labels change |
| C-002 | S3 | confirmed | seam | DATA | An unused integer column bypasses the column-label refusal |

## Confidence scorecard

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Data and clustered point fits | with stated caveats | conditional centring warrants scrutiny | text reference crash | small cells | C-001, C-002 |

## Findings

### C-001: A clustered ATE crashes after fitting when the reference arm has a text label

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** POINT
- **Component:** PointTreatment, explicit ATE, ATT or ATC reference, cluster, optional sampling weights
- **Location:** `src/cleverly/estimators/tmle.py:8965,10692-10715` (`code = 0.0 if reference is None else float(reference)`), [arm labels in the estimands guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/estimands.md#L47-L56).

**What is wrong.** The clustered variance calculation tries to turn the original user label into a float. It does so before it checks whether any requested target needs conditional centring. The ATE needs none.

**Why it is wrong.** The guide accepts an explicit reference and preserves original labels. Relabelling the same binary intervention from 0/1 to no/yes leaves the unclustered answer unchanged. A clustered fit reaches the variance calculation before throwing a raw conversion error. This is a routine input, with no unsupported method requested.

**Reproduction.** Run `python -B external-review/external-follow-up-audit/probes/C/labels.py`. The short form shows the failing pair.

```python
import numpy as np, pandas as pd, cleverly as c
from sklearn.linear_model import LogisticRegression
g=np.random.default_rng(669)
x=g.normal(size=2000)
a=g.binomial(1,1/(1+np.exp(-.4*x)))
y=g.binomial(1,1/(1+np.exp(-.9*x-.5*a)))
for labels,ref in [(a,0),(np.where(a,'yes','no'),'no')]:
    f=pd.DataFrame(dict(x=x,A=labels,Y=y,h=np.arange(len(x))%80))
    d=c.PointTreatment(outcome='Y',treatment='A',adjustment=('x',),cluster='h')
    q=c.CausalStudy(f,design=d).identify(c.ATE(reference=ref))
    print(q.estimate(outcome_learner=LogisticRegression(),
          treatment_learner=LogisticRegression(),cross_fit=False,random_state=669)['ate'])
```

The numeric estimate is 0.0811963909, supported. The identical text-coded fit should give that result but raises `ValueError: could not convert string to float: 'no'`. With weights the numeric comparator is 0.0719256528 (experimental) versus the same error. Removing only clustering restores exact equality with and without weights.

An integer reference outside 0/1 does convert to float, but the centring mask compares it to encoded treatment codes. This makes the same defect silent on ATT and ATC. Both read experimental here. See the conditional centring specification in `docs/technical-reference/inference.md:694-721` and the stated invariant “the codes are an encoding detail” in `src/cleverly/estimators/tmle.py:7385-7391`. Compare the treatment code lookup in `src/cleverly/estimators/tmle.py:7379-7419` to the masks at `10708-10714`. Reproduce with `python -B external-review/external-follow-up-audit/probes/C/centring.py` and the same command with `--balanced`.

```python
import numpy as np, pandas as pd, cleverly as c
from sklearn.linear_model import LogisticRegression
g=np.random.default_rng(669)
x=g.normal(size=4000)
h=np.arange(len(x))%80
a=g.binomial(1,np.where(h<10,.93,.2))
y=g.binomial(1,1/(1+np.exp(-.9*x-.5*a)))
for ref,treated in [(0,1),(10,20)]:
    f=pd.DataFrame(dict(x=x,h=h,a=np.where(a,treated,ref),y=y))
    d=c.PointTreatment(outcome='y',treatment='a',adjustment=('x',),cluster='h')
    q=c.CausalStudy(f,design=d).identify(c.ATT(reference=ref))
    e=q.estimate(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
                 cross_fit=False, random_state=669)['att']
    print(e.psi,e.ci,e.support.label)
```

Expected identical intervals. The experimental ATT point estimate remained 0.0994634183883361, but [0.06905464, 0.12987220] became [0.06915697, 0.12976987]. ATC also changed. A second example with 120 equal clusters and independent allocation reproduced smaller changes. These are small interval errors. No frequency of wrong decisions is inferred.

**Impact.** A user may discard the cluster specification to get an answer, changing the uncertainty analysis. Numeric relabelling can silently change reported uncertainty even when the point estimate is identical. The failure occurs after nuisance estimation.

**Suggested fix.** Skip conditional centring for other targets and resolve each needed reference through the fitted treatment encoding.

**Related.** X157-F4 concerned RiskRatioTilt. This is ordinary clustered point TMLE.

---

### C-002: An unused integer column bypasses the column-label refusal

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DATA
- **Component:** CausalStudy ingestion, unused columns
- **Location:** `src/cleverly/study.py:7181,9816` (`native = frame.select(unused).to_native()`), [X147-F5](library-audit-2026-12-06/findings/X147-F5.md).

**What is wrong.** A frame with valid string names in all model roles fails while copying an unused column into the study.

**Why it is wrong.** The earlier label fix explicitly refused integer role names. A user still gets an internal expression parser error for a column outside every role. The audit requires a named input error here.

**Reproduction.** Run `python -B external-review/external-follow-up-audit/probes/C/unused.py`.

```python
import numpy as np, pandas as pd, cleverly as c
g=np.random.default_rng(669)
f=pd.DataFrame(dict(x=g.normal(size=100),a=g.integers(2,size=100),y=g.integers(2,size=100)))
for k in ('unused',1):
    c.CausalStudy(f.assign(extra=1).rename(columns={'extra':k}),
        design=c.PointTreatment(outcome='y',treatment='a',adjustment=('x',)))
```

The string case succeeds. The other raises `InvalidIntoExprError` and suggests `nw.col`. Expected either successful treatment as unused or a CleverlyError naming column 1.

**Impact.** An exported spreadsheet can block study setup despite all declared roles being valid.

**Suggested fix.** Validate the full frame's labels before selecting unused columns, or handle those columns with backend-native label semantics.

**Related.** X147-F5, incomplete on an unassigned column.

## Scale-envelope table

No independent timing conclusion. See H1 and H2.

## Support-label scope table

See [workstream D](D.md).

## Journey reports

See B1 through B6.

## Regression of earlier fixes

See [workstream R](R.md).

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| C | String, categorical, boolean, nullable and numeric treatment, weights × clusters, index, order, learner retention, Arrow and polars | — | Incomplete crossing of repeated CV, nuisance pipelines and parallelism. |

## Areas that look sound

Reversing rows and columns moved the point and interval endpoints by less than 2e-16. Arrow, polars, nullable and boolean versions agreed. The deliberately reversed intervention flipped the sign. The weighted reversed endpoints differed from exact reflection by about 1.7e-6, outside the strict probe tolerance, so exact symmetry is inconclusive.

## Open questions

None specific to this slice.
