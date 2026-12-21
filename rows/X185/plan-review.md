amend then implement

X185 rev 1 at plans main e178ffe5ccea3c2aece5077b9f0c06b8dc468bc9 against cleverly-tmle e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.

Blocker 1 · major 1 · minor 0 · nit 0

| Check and claim | Verdict |
| --- | --- |
| 1. Code anchors in §§0, 3–8 | Checked the cited ranges. Configuration recording and estimate stamping are distinct. Scaling, skew hull, warning export model, summary, bootstrap, band and restamp locations agree. The key misses an observationally binary sample (1). |
| 2. Theory | No finding. Conditioning the fitted residual gives the product drift for the complete-data ATE. No estimated-index substitution in the linear-remainder audit. The no-shock equality is a coupling at fixed treatment assignments. It suffices even though conditioning on no shocks changes the marginal treatment count. |
| 3. Sources | No finding. Read stress.py and summarized the three committed audit files. Support, warnings and coverage agree with §0. The Beta generator, lack of declared bounds, grid, comparator and asymmetric-interval scope match the cited sources. No coverage repair follows. |
| 4. Scope | Finding 1. Existing refusals and explicit point-only separation otherwise make sense. |
| 5. Fast witnesses | Gaussian, heavy-tail and no-shock twins, hull signs, reversed arm, mutation and row deletion discriminate the proposed change. Add the witness below and pin collateral rows (2). |
| 6. Studies | No finding for the proposed Gaussian change. The phase recorder uses classification and statuses, dose_response reads pair support and learned-rule limits check a different axis. Warning capture in tests/studies concerns hazard, deep longitudinal, isotonic and learned-rule paths. No affected published value identified. Keep the §5 writer check after remediation, including any binary change. Artifact verdicts alone cannot prove neutrality. No study run or new calibration claim. |
| 7. Plots and assessment | No finding. No new route or key. Existing experimental reason consumers, plot matrix and sweep remain applicable. Verify display on actual affected operations as planned. |
| 8. Documentation | Finding 2. Grep of docs and tests finds additional current claims outside the named pages. No public X185 item. |
| 9. Open questions | None listed. Automatic family needs a decision. |
| 10. Nuisances | No finding. LinearRegression for Q and unpenalized LogisticRegression for g reproduce the audit with explicit parametric test fixtures. No new learner, learner tracking, study certification or learner-based label. Keep user choice, responsibility for validation and links to tools on learner pages. |

## Findings

1. **Blocker — an unbounded cost can still get silent binary support.** TMLE.fit defaults to auto (estimators/tmle.py:1793). data/validate.py:520–549 infers binomial from observed zeros and ones alone. _support.py:1988–1992 drops the bounds axis then. The predicate in §3 misses the following randomized ATE fit. Its population effect is +0.75 from a baseline difference of −0.25 plus an expected treated cost of 1. This is a single regression witness with no sampling claim. Run the following on standard input to .venv/Scripts/python.exe - from the library checkout.

~~~python
import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
r=np.random.default_rng(12)
a=r.binomial(1,.5,2000)
y=r.binomial(1,.65-.25*a)
s=a*r.binomial(1,.001,2000)
print(s.sum())
with warnings.catch_warnings(record=True) as w:
 warnings.simplefilter('always')
 f=TMLE(outcome_learner=LogisticRegression(C=np.inf),treatment_learner=LogisticRegression(C=np.inf),cross_fit=False,estimands=('ate',),random_state=1).fit(pd.DataFrame(dict(A=a,Y=y+1000*s,W=r.normal(size=2000))),outcome='Y',treatment='A',covariates=['W']).single()['ate']
 print(f.psi,f.ci,f.support,[i.category.__name__ for i in w])
~~~

Output summarized in print order

~~~text
0
-0.2569598081630951 (-0.2986861533435479, -0.2138302455272082) supported T01.binary []
~~~

   Separate a genuinely binary outcome assumption from an automatic empirical guess. Preserve support for genuinely declared binary outcomes. For auto-detected binary fits require an explicit population assumption or make support visibly conditional at the estimate on the outcome actually being binary and explicitly flag unseen costs. Pin the identical binary twin and cost sample through direct and workflow APIs, including the warning-suppressed reading. Recheck affected writers, controls and documentation.

2. **Major — omitted claims for other rows the plan demotes.** _support_rows.py:424–430,4436–4452,4499–4509,4706–4716,4749–4764 also match continuous T07, T52, in-sample T53, in-sample T59 and in-sample T55. docs/technical-reference/replicate-weights.md:156–170 lists unbounded in-sample configurations as covered, docs/roadmap.md:722 and docs/technical-reference/natural-extension-verdicts.md:85 describe T59 support, point-treatment-tmle.md:1033,1262–1263 and scope-and-refusals.md:442–444 describe T52/T53. tests/unit/test_option_support.py:65–84 and test_option_outcome_by_arm_witness.py:266–282 explicitly require supported labels. Enumerate matching registered rows, distinguish measured results from current interval labels on all affected pages and pin each affected group with the original row and limits, explicit tail reason and unchanged binary or bounded neighbors. Retain option deletion controls and audit T07/T55 statements too. Preserve historical values and the disposition gate.

## Remediation

| Finding | Disposition | Sections and resolution |
| --- | --- | --- |
| 1 | Adopted | §§1–5, 7. Binary support visibly requires a population binary outcome even under automatic detection. Both APIs expose unseen costs and the paired no-shock witness. Declared bounds carry a separate condition. Rechecked writer scope. |
| 2 | Adopted | §§3–5, 7. Enumerated the 15 affected rows, preserved row and deletion controls, and specified changes to support claims, tutorial outputs and semantic tests. |
