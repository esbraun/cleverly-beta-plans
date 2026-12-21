implement

X185 rev 2 at plans main 4fb2c7e4b74c9adc8838f5c1b47cd42a161fcd83 against cleverly-tmle e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.
Repeat review limited to the remediation table and changes since e178ffe5ccea.

Blocker 0 · major 0 · minor 0 · nit 0

| Claim | Verdict |
| --- | --- |
| Finding 1, binary counterexample and qualification | Resolved. With assignments fixed, no treated shock makes the two outcomes identical. The shock adds 1000 × .001 to the treated mean, moving the effect from −.25 to +.75. Both APIs reproduce silent support below. The population condition and unseen-cost sentence survive warning suppression. Genuine binary support remains conditional. A bounded declaration also leaves sample tail risk. |
| Family and support anchors | Verified data/validate.py:520–549, TMLE constructor at estimators/tmle.py:1793, study.py:724,947 and _support.py:1968–1992. The key cannot distinguish inferred from declared binary. The same assumption before the rate suffix preserves comparison at _support.py:323–345. Keeping it outside failure reasons at 3445–3509 preserves labels. |
| Rendering and tests | No finding. The outer fit, estimate repr and experimental summary anchors match. A separate note for supported outcomes, the persistent reason, both entry points, explicit and automatic families, prebuilt data, mutation and warning checks cover the new distinction. |
| Finding 2, matching rows and controls | Resolved. Enumeration below agrees exactly with §3 and the cited _support_rows.py constructors. T07, T52, T53, T55 and both T59 routes have matching contrasts. The option tests at test_option_support.py:65–84 and test_option_outcome_by_arm_witness.py:266–282 require the stated changes. Removal must independently lose the row and add the missing-row cause. |
| Documentation and tutorials | No finding. Checked §7 additions against the option, weighting, known-score and replicate pages including method evidence and roadmap. Checked the three notebook passages and their semantic callbacks. The main plot fit, both sampling fits and pilot alone are distinguished from weighting-only and adaptive results. Preserve numeric witnesses and regenerate outputs with stamps and refit checks as proposed. |
| Writers and consequential gates | No finding. validation/simulation.py:975–1002 does retain changed support fields. The transcription at evidence/properties.py:290–318 drops them and 955–983 supplies its own support value. The learned-rule and dose-response readers use other axes or pair support. Search of tests/studies Python for support fields and recorded warnings agrees with §5. Keep the compact before/after writer comparison and stop on changed published values. No study run or claim of improved coverage. |
| Nuisances and remaining scope | No finding. Unpenalized LogisticRegression for both binary nuisance fits is a fixed regression witness. No new learner, tracking or certification. User choice and responsibility remain unchanged. No new operation or support-key value and no open decision in the revision. |

## Findings

None.

## Reproduction

Run on standard input to .venv/Scripts/python.exe -B - from the library checkout.

~~~python
from cleverly._support import registered_rows
from collections import Counter
a={'P1','P2','P3','P4'}
rows=[r for r in registered_rows() if r.key.kind=='point' and r.key.engine==('tmle',) and r.key.treatment==('binary',) and r.key.family & a]
print(Counter(r.key.outcome for r in rows), [r.id for r in rows if r.key.family-a])
print([r.id for r in rows if r.key.outcome==('gaussian','unbounded')])
import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy,PointTreatment,ATE
from cleverly.estimators import TMLE
r=np.random.default_rng(12)
a=r.binomial(1,.5,2000)
y=r.binomial(1,.65-.25*a)
s=a*r.binomial(1,.001,2000)
w=r.normal(size=2000)
print(s.sum())
def kw():
 return dict(outcome_learner=LogisticRegression(C=np.inf),treatment_learner=LogisticRegression(C=np.inf),cross_fit=False,random_state=1)
for family in ('auto','binomial'):
 for v in (y,y+1000*s):
  f=pd.DataFrame(dict(A=a,Y=v,W=w))
  with warnings.catch_warnings(record=True) as caught:
   warnings.simplefilter('always')
   d=TMLE(**kw(),family=family,estimands=('ate',)).fit(f,outcome='Y',treatment='A',covariates=['W']).single()['ate']
   q=CausalStudy(f,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W',),outcome_family=family)).identify(ATE()).estimate(**kw())['ate']
   for e in (d,q): print(round(e.psi,6),np.round(e.ci,6),e.support.label,e.support.row,len(caught))
~~~

Output summarized

~~~text
binary 40, undeclared continuous 15, declared bounded 14, mixed []
T01.continuous, T07, T52.{scaled_var,sample_size}.{newton,one_step}.continuous,
T53.in_sample.continuous, T55.in_sample,
T59.linearized_in_sample_{brr,fay,jkn,bootstrap}, T59.refit_in_sample_{brr,fay,jkn}
treated shocks 0
all eight readings identical
-0.25696 [-0.298686 -0.21383 ] supported T01.binary 0
~~~
