# X389 and X390 independent change review

Scripts and outputs: [evidence-review/change](evidence-review/change/). The report calls that folder `scratch`.

**Verdict for `df3c1b3d6bf0011258e7589482d04049ade67bd3`** — Request changes. 2 blockers, 4 major, 2 minor.

Base is `3e2fe8ff77aef201fcbadd6e344bd4af0fd6205a`. The replay regression is new. The wrong RMST lookup predates this change. The scripts take `base` or `tmle` as their argument, with `head` for the exported mutation copy.

### Blocker · `src/cleverly/longitudinal/estimator.py:15900–15922,16087–16103` · Replay loses sparse support and still passes its equality check

At the fitted bound, the 48-row survival contrast loses F44 on the never-treated risk under the default floor. With 140 rows and the new test’s floor of 57.5, the risk changes from experimental to supported. Both comparisons return true because they strip the components. The base retains F44 in both cases. The main estimates are intact.

This regression affects single-draw contrasts with sparse levels hidden by `src/cleverly/study.py:9954–9961`, especially in small panels. Restoring the pre-report record removes F44 and the history check sees only the remaining contrasts. Check the replayed levels before narrowing, copy their support and compare component support at the fitted bound. Confidence high. Each output pair gives the fit then replay, with F44 membership last.

`loss.py`

```python
import sys, warnings, cleverly as c
from pathlib import Path
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal import estimator as E
from sklearn.linear_model import LinearRegression, LogisticRegression
assert Path(c.__file__).parents[2].name == sys.argv[1]
warnings.simplefilter("ignore")
cols=dict(outcome=("Y1","Y2"),treatment=("A1","A2"),baseline=("W1","W2"),
          time_varying=((),("L2",)),censoring=("C1","C2"))
opts=dict(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),
          n_folds=2,learner_folds=2,random_state=17,simultaneous=False)
from cleverly.estimators import _arm_leverage as arm
for n,floor in [(48,arm.ARM_SUPPORT_FLOOR),(140,57.5)]:
    arm.ARM_SUPPORT_FLOOR=floor
    f,_=make_longitudinal_survival(n=n,seed=0)
    s=c.CausalStudy(f,design=c.LongitudinalTreatment(**cols))
    r=s.estimate(c.RegimeContrast({"never":0,"always":1},reference="never",
                                  restricted_horizons=(2,)),**opts)
    d=r.repeats[0]
    re=E._refit_bound(r,d,r.config.g_bounds)
    print(n,"matches",E._fitted_replay_matches(r,d,re))
    for v in [r,re]:
        p=v.estimates["rmst_regimen[always vs never @ t=2]"].components[0]
        print(round(p.psi,5),p.support.label,"F44" in p.support.evidence)
```

```text
Base
48 matches True
0.27936 experimental True
0.27936 experimental True
140 matches True
0.19933 experimental True
0.19933 experimental True
HEAD
48 matches True
0.27936 experimental True
0.27936 experimental False
140 matches True
0.19933 experimental True
0.19933 supported False
```

### Blocker · `src/cleverly/longitudinal/estimator.py:3580–3588,11851–11863` · A contrast overwrites a level

Both revisions accept a third regimen named `always vs never`. Its RMST is 1.858529. Looking up the returned name in the same result gives 0.057862, the difference. Only 8 of 10 restricted entries survive because RMST and RMTL each lose a level. This predates the change. It happens deterministically for this naming collision, likely rare with hand-written labels. Reject a generated name already assigned to a different restricted key before inserting into the dictionaries. Confidence high.

`collision.py`

```python
import sys, warnings, cleverly as c
from pathlib import Path
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal import estimator as E
from sklearn.linear_model import LinearRegression, LogisticRegression
assert Path(c.__file__).parents[2].name == sys.argv[1]
warnings.simplefilter("ignore")
f,_=make_longitudinal_survival(n=140,seed=0)
cols=dict(outcome=("Y1","Y2"),treatment=("A1","A2"),baseline=("W1","W2"),
          time_varying=((),("L2",)),censoring=("C1","C2"))
opts=dict(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),
          n_folds=2,learner_folds=2,random_state=17,simultaneous=False)
name="always vs never"
r=E.LTMLE({"never":0,"always":1,name:(1,0)},reference="never",
          restricted_horizons=(2,),**opts).fit(f,**cols)
x=r.rmst(name,2)
print(len(r.restricted_index),x.name,round(x.psi,6),
      round(r.estimates[x.name].psi,6),r.restricted_index[x.name][:2])
```

```text
Base
8 rmst_regimen[always vs never @ t=2] 1.858529 0.057862 ('always', 'never')
HEAD
8 rmst_regimen[always vs never @ t=2] 1.858529 0.057862 ('always', 'never')
```

### Major · `src/cleverly/study.py:9954–9961`, `src/cleverly/longitudinal/estimator.py:2346–2347` · Narrowing leaves replay keys for discarded contrasts

With only horizon 2 reported, the public truncation curve raises `KeyError` for the discarded time-1 contrast. The crash predates the change. HEAD increases dangling entries from one to three on the mean by adding both restricted differences. I reproduced this before and after loading with one draw, not two. It requires a support replacement on a dropped contrast. The test floor forces this uncommon condition. Filter `replaced_components` and `replaced_support` alongside each draw’s estimates. Confidence high.

`dangling.py`

```python
import sys, warnings, cleverly as c
from pathlib import Path
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal import estimator as E
from sklearn.linear_model import LinearRegression, LogisticRegression
assert Path(c.__file__).parents[2].name == sys.argv[1]
warnings.simplefilter("ignore")
f,_=make_longitudinal_survival(n=140,seed=0)
cols=dict(outcome=("Y1","Y2"),treatment=("A1","A2"),baseline=("W1","W2"),
          time_varying=((),("L2",)),censoring=("C1","C2"))
opts=dict(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),
          n_folds=2,learner_folds=2,random_state=17,simultaneous=False)
from cleverly.estimators import _arm_leverage as arm
arm.ARM_SUPPORT_FLOOR=57.5
s=c.CausalStudy(f,design=c.LongitudinalTreatment(**cols))
for cls in [c.RegimeMean,c.RegimeContrast]:
    r=s.estimate(cls({"always":1,"never":0},reference="never",horizons=(2,),
                     restricted_horizons=(2,)),**opts)
    d=r.repeats[0]
    print(cls.__name__,sum(k not in d.estimates for k,i in d.replaced_components))
    try: r.diagnostics.truncation_curve([r.config.g_bounds]); print("pass")
    except Exception as ex: print(type(ex).__name__,str(ex)[:90])
```

```text
Base
RegimeMean 1
KeyError 'ate_regimen[always vs never @ t=1]'
RegimeContrast 1
KeyError 'ate_regimen[always vs never @ t=1]'
HEAD
RegimeMean 3
KeyError 'ate_regimen[always vs never @ t=1]'
RegimeContrast 1
KeyError 'ate_regimen[always vs never @ t=1]'
```

### Major · `src/cleverly/study.py:8912–8924` · Parametric g-formula ignores incomplete declarations when listing methods

Both revisions offer the method for a second-visit tilt when probabilities are recorded only for those still at risk. Preview and fit both reject the 44 missing declarations out of 200. This is a common layout after an early event. No learner setting supplies the missing probabilities. Reuse the natural-treatment checks from `src/cleverly/longitudinal/estimator.py:15258–15259` on the resolved plans when computing availability. Confidence high.

`missing.py`

```python
import sys, numpy as np, pandas as pd, cleverly as c
from pathlib import Path
from cleverly.interventions import Incremental
assert Path(c.__file__).parents[2].name == sys.argv[1]
r=np.random.default_rng(3)
n=200
y=r.random(n)<.25
f=pd.DataFrame(dict(u=r.normal(size=n),a=r.integers(2,size=n),
    b=np.where(y,np.nan,r.integers(2,size=n)),p=np.where(y,np.nan,.5),
    q=np.where(y,np.nan,.5),y=y.astype(int),z=(y|(r.random(n)<.3)).astype(int)))
d=c.LongitudinalTreatment(("y","z"),("a","b"),("u",),((),()),
    treatment_probabilities={"b":{0:"p",1:"q"}})
e=c.CausalStudy(f,design=d).identify(c.RegimeMean({"late":(0,Incremental(2.))}))
m="parametric_gformula"
print(y.sum(),next(x.available for x in e.available_methods() if x.name==m))
for call in [e.planned_fits,e.estimate]:
    try: call(method=m); print("pass")
    except Exception as ex: print(type(ex).__name__,str(ex).split(".")[0])
```

```text
Base
44 True
CapabilityError treatment_probabilities at node 'b' is missing for 44 unit(s)
CapabilityError treatment_probabilities at node 'b' is missing for 44 unit(s)
HEAD
44 True
CapabilityError treatment_probabilities at node 'b' is missing for 44 unit(s)
CapabilityError treatment_probabilities at node 'b' is missing for 44 unit(s)
```

### Major · `src/cleverly/study.py:8912–8924` · Parametric g-formula is offered for a three-arm tilt

A valid mapping doubles arm 2’s odds on a three-arm competing-risks design. The only unknown-mechanism offer fails both calls in both revisions. With known probabilities HEAD now offers four methods including the same impossible one, where the base crashed. This affects every such categorical tilt, uncommon outside multi-arm studies. Apply the binary-node check from `src/cleverly/longitudinal/estimator.py:15268–15269` to actual tilted decisions when listing this method. Confidence high.

`vector.py`

```python
import cleverly as c, numpy as np, pandas as pd, sys
from pathlib import Path
from cleverly.interventions import Incremental
assert Path(c.__file__).parents[2].name == sys.argv[1]
r=np.random.default_rng(8)
f=pd.DataFrame(dict(t=r.integers(1,3,200),e=r.integers(1,3,200),
                    a=r.integers(3,size=200),u=r.normal(size=200),p=1/3,q=1/3,z=1/3))
for k in (None,{0:"p",1:"q",2:"z"}):
    d=c.TimeToEvent("t","e","a",("u",),causes={1:"x",2:"y"},treatment_probabilities=k)
    e=c.CausalStudy(f,design=d).identify(c.IncrementalMean((Incremental({2:2.}),)))
    try: names=[m.name for m in e.available_methods() if m.available]
    except IndexError: print(bool(k),"IndexError"); continue
    print(bool(k),names)
    for m in ['parametric_gformula']:
        for call in (e.planned_fits,e.estimate):
            try: call(method=m); print("pass")
            except Exception as ex: print(m,type(ex).__name__,str(ex).split(".")[0])
```

```text
Base
False ['parametric_gformula']
parametric_gformula CapabilityError the parametric g-formula simulates an odds tilt of a node with two levels only
parametric_gformula CapabilityError the parametric g-formula simulates an odds tilt of a node with two levels only
True IndexError
HEAD
False ['parametric_gformula']
parametric_gformula CapabilityError the parametric g-formula simulates an odds tilt of a node with two levels only
parametric_gformula CapabilityError the parametric g-formula simulates an odds tilt of a node with two levels only
True ['tmle', 'gcomp', 'ipw', 'parametric_gformula']
parametric_gformula CapabilityError the parametric g-formula simulates an odds tilt of a node with two levels only
parametric_gformula CapabilityError the parametric g-formula simulates an odds tilt of a node with two levels only
```

### Major · `tests/unit/test_longitudinal_truncation_refit.py:661–679` · The new test misses the report and component-only rows

The test loops over draws without checking `fitted.estimates`. The full engine result also exposes both risks, so collecting only top-level rows suffices. Both repeat counts pass even after removing all main restricted components or reverting the row collection. The single-repeat control fails on the base as expected. This evidence gap affects every run of this test. Check the main pair before and after loading, and add a narrowed replay whose component row is absent from the top-level rows. Confidence high. The test seeds its data with 0 and folds with 17.

`mutation.py`

```python
import sys, inspect, runpy, pytest, cleverly, warnings
from cleverly.longitudinal import estimator as E
from pathlib import Path
assert Path(cleverly.__file__).parents[2].name==sys.argv[1]
warnings.simplefilter("ignore")
tests=runpy.run_path("scratch/head/tests/unit/test_longitudinal_truncation_refit.py")
test=tests["test_the_levels_in_a_restricted_difference_follow_their_own_report"]
for mutant in (["control"] if sys.argv[1]=="base" else ["control","rows","main"]):
    with pytest.MonkeyPatch.context() as p:
        if mutant=="rows":
            code=inspect.getsource(E._refit_bound)
            code=code.replace("(estimate, *(estimate.components or ()))","(estimate,)")
            ns={}
            exec("from __future__ import annotations\n"+code,vars(E),ns)
            p.setattr(E,"_refit_bound",ns["_refit_bound"])
        if mutant=="main":
            from dataclasses import replace
            original=E._SequentialEstimator._with_restricted
            def broken(self,result):
                r=original(self,result)
                return replace(r,estimates={k:replace(v,components=None)
                    if k in r.restricted_index else v for k,v in r.estimates.items()})
            p.setattr(E._SequentialEstimator,"_with_restricted",broken)
        for count in [1,2]:
            try: test(count,p); print(mutant,count,"pass")
            except AssertionError: print(mutant,count,"fail")
```

```text
Base
control 1 fail
control 2 pass
HEAD
control 1 pass
control 2 pass
rows 1 pass
rows 2 pass
main 1 pass
main 2 pass
```

### Minor · `src/cleverly/study.py:4389–4393,8857–8870` · A later tilt on a held competing-risks design is advertised

With two causes and a plan assigning 0 then tilting by 2, identification succeeds. With a known baseline the base raised `IndexError`. The change lists four methods and all four refuse both preview and fit because there is only one decision. With unknown treatment the one false offer predates the change. This is an invalid plan, uncommon unless porting a wide panel. No missing mechanism reached estimation. Reject multi-decision plans during identification using the existing held-plan resolver. Confidence high.

`held.py`

```python
import cleverly as c, numpy as np, pandas as pd, sys
from pathlib import Path
from cleverly.interventions import Incremental
assert Path(c.__file__).parents[2].name == sys.argv[1]
r=np.random.default_rng(8)
f=pd.DataFrame(dict(t=r.integers(1,3,200),e=r.integers(1,3,200),
                    a=r.integers(2,size=200),u=r.normal(size=200),p=.5,q=.5))
for k in [None,{0:"p",1:"q"}]:
    d=c.TimeToEvent("t","e","a",("u",),causes={1:"x",2:"y"},treatment_probabilities=k)
    e=c.CausalStudy(f,design=d).identify(c.RegimeMean({"late":(0,Incremental(2.))}))
    try: names=[m.name for m in e.available_methods() if m.available]
    except IndexError: print(bool(k),"IndexError"); continue
    print(bool(k),names)
    for call in [e.planned_fits,e.estimate]:
        errors=[]
        for m in names:
            try: call(method=m)
            except Exception as ex: errors.append(type(ex).__name__)
        print(call.__name__,errors)
```

```text
Base
False ['parametric_gformula']
planned_fits ['CapabilityError']
estimate ['CapabilityError']
True IndexError
HEAD
False ['parametric_gformula']
planned_fits ['CapabilityError']
estimate ['CapabilityError']
True ['tmle', 'gcomp', 'ipw', 'parametric_gformula']
planned_fits ['CapabilityError', 'CapabilityError', 'CapabilityError', 'CapabilityError']
estimate ['CapabilityError', 'CapabilityError', 'CapabilityError', 'CapabilityError']
```

### Minor · `src/cleverly/study.py:4378–4380`, `docs/technical-reference/scope-and-refusals.md:942` · The IPSI workaround omits a horizon condition

With `horizons=(2,)` and restriction at 2, following the new advice to remove the restriction leaves no time-1 risk. Both revisions raise `ValueError` on that sum and give 1.802238 with all horizons. The advice is new. Specify an otherwise IPSI-eligible binned design and `horizons=None` or every earlier risk time. The table mentions missing risks separately. Confidence high.

`docs.py`

```python
import sys, warnings, cleverly as c
from pathlib import Path
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal import estimator as E
from sklearn.linear_model import LinearRegression, LogisticRegression
assert Path(c.__file__).parents[2].name == sys.argv[1]
warnings.simplefilter("ignore")
f,_=make_longitudinal_survival(n=140,seed=0)
cols=dict(outcome=("Y1","Y2"),treatment=("A1","A2"),baseline=("W1","W2"),
          time_varying=((),("L2",)),censoring=("C1","C2"))
opts=dict(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),
          n_folds=2,learner_folds=2,random_state=17,simultaneous=False)
plans={"always":1,"never":0}
s=c.CausalStudy(f,design=c.LongitudinalTreatment(**cols))
e=s.identify(c.RegimeMean(plans,horizons=(2,),restricted_horizons=(2,)))
row=next(x for x in e.available_methods() if x.name=="ipsi")
print(row.available,row.refusal.reason.value if row.refusal else None)
for h in [(2,),None]:
    e=s.identify(c.RegimeMean(plans,horizons=h))
    r=e.estimate(method="ipsi",**opts)
    try: print(h,r.rmst("never",2).psi)
    except Exception as ex: print(type(ex).__name__,str(ex).split(".")[0])
```

```text
Base
True None
ValueError RMST up to t=2 needs the risk at every horizon 1 to 1, and this fit reports [2]
None 1.8022381456387047
HEAD
False api_redirection
ValueError RMST up to t=2 needs the risk at every horizon 1 to 1, and this fit reports [2]
None 1.8022381456387047
```

### Checked and sound

**Known baseline tilt — no finding for valid binary plans.** Without censoring, write \(Y_t=1[T\le t,\text{event}]\), \(p=P(A=1\mid W)\), \(q=2p/(1+p)\), \(r=(1+A)/(1+p)\), and \(m_a=E(Y_t\mid A=a,W)\). The risk is \(\psi=E[M]\) for \(M=(1-q)m_0+qm_1\). Varying the outcome law and baseline distribution gives \(D=r(Y_t-m_A)+M-\psi\). Known \(p\) contributes no treatment score. Normalized IPW instead uses \(r(Y_t-\hat\psi)/\bar r\). For \(G\) equal clusters, sum curves within clusters to get \(S_g\). The variance is \(G\,s^2(S_g)/n^2\) with sample variance, including singleton clusters for independent rows.

- At three times with and without clusters, arm-balanced covariates gave maximum absolute point and curve errors below \(1.2\times10^{-14}\) for TMLE, IPW and parametric g-computation using their respective curves. G-computation uses empirical arm shares for its fitted regression. The base threw `IndexError` on the known binary policy.
- Seed 17, 100 samples per design, 600 rows, independent or 200 clusters of three with shared event noise, \(p=0.25,0.75\) equally likely. True risks were 0.2443, 0.4443 and 0.6443. Maximum absolute mean error was 0.0058. At time 3 the empirical SD and mean SE were 0.0190 and 0.0201 for independent IPW, 0.0192 and 0.0200 for independent TMLE, 0.0370 and 0.0312 for clustered IPW, 0.0366 and 0.0311 for clustered TMLE. Coverage ranged from 90% to 100%. SEs matched the formula within \(7\times10^{-18}\). Separate interval checks matched range-logit and clustered identity normal limits within \(2\times10^{-16}\). Support was experimental.
- **No finding** of a missing decision reaching a fit through the skip, or a denied method fitting in the cases tried. Weighted, clustered, partially known two-decision panels with Markov order zero and repeated outcomes distinguished sample-law declarations from fixed target-law probabilities.
- **No finding** on numerical results for full survival and competing-risks fits with one and two repeats. Estimates, SEs, intervals, inference statuses and curves agreed across revisions, including saved and loaded results and replays at 0.01 and 0.4. The only observed label changes there were on restored or replayed copies. HEAD had zero copy-to-level support mismatches when both were present. Exact duplicate regimen labels and repeated restriction times are rejected.
- **No finding** on the four intended listing repairs or `docs/user-guide/settings.md:104`. Removing each repair broke its relevant positive test. Binary mediation remained a passing control. All three mediation targets required continuous bounds in preview and fit with either split setting. Removing copy replacement, restoration or row lookup broke the one-repeat test. The two-repeat case passed each mutation.

### Limits

The short simulation cannot establish nominal coverage. I did not derive censoring corrections or independently verify the simulation-based g-formula variance. I stopped a slow mediation run and completed those checks with explicit GLMs. No suite or registered study ran. Frequency judgments describe triggering designs, without usage data.

### Commands and tools used

- PowerShell with `Get-Content`, `Select-Object`, `Select-String`, `Get-ChildItem`, `Get-Item`, `Get-Command`, `Get-Date`, `Set-Location`, `New-Item`, `Tee-Object`, `Get-Process`, `Stop-Process` for the slow review run, .NET file I/O and `rg`.
- `git -C tmle rev-parse HEAD`, `git -C tmle --no-optional-locks status --short`, `git -C tmle diff 3e2fe8ff...HEAD`, `git -C tmle diff --stat` on the reviewed range, `git -C tmle archive -o <archive> <revision> src tests/unit`, `tar -xf <archive> -C <copy>`.
- Python 3.13 with bytecode disabled and the selected source and repository roots first on `PYTHONPATH`. Ran `python -u <script>.py <tree>` and `python -u batch.py <tree> <scripts>` with NumPy, pandas, SciPy, scikit-learn, cleverly and individual test functions using pytest monkeypatches.


## Answers, 2026-12-30

All eight findings were reproduced with the review's scripts at `df3c1b3d`. Seven are adopted in cleverly-tmle #1369, one has a row of its own.

| finding | answer |
| --- | --- |
| blocker, replay loses sparse support | adopted. `_refit_bound` labels the levels that a contrast holds and the report drops, then removes them again. `_fitted_replay_matches` compares the name, label and evidence of each copy. `loss.py` gives equal labels for the fit and the replay |
| blocker, a contrast overwrites a level | confirmed, older. [X394](../X394/scope.md), because it changes which fits are admitted |
| major, replay keys of dropped contrasts | adopted. The study report drops them with the estimates. `dangling.py` passes |
| major, g-formula with incomplete declarations | adopted. The list and the fit call one check, `_check_gformula_plans` |
| major, g-formula with a three-arm tilt | adopted, by the same check. The mixed visit, which the fit also always refuses, is added |
| major, the test misses the report and the hidden rows | adopted. The test reads the report, and a second test replays study reports that drop the levels |
| minor, a later tilt on a held design | adopted. Identification refuses the plan. With one cause, `available_methods()` itself stopped on it before |
| minor, the IPSI advice on horizons | adopted in the refusal and on the page |
