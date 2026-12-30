# X369 independent review of the change

Scripts and outputs: [independent-review](independent-review/). The report calls that folder `scratch`.

**Revise `9f9899c20fc67cab74916b63016d79e35bb51b4d` · 5 blockers, 1 major, 2 minor**

The requested tests passed first. T8 and T9 gave 11 passed and 24 deselected. The replicate-weight selection gave 1 passed and 60 deselected. I found no wrong cluster-jackknife deletion. One pre-existing replicate-weight route still changes the target, and the new positive control endorses it.

### Blocker · One supplied split still lets replicate refits change the target

`src/cleverly/longitudinal/estimator.py:8161,8340–8345,10120–10126` checks configured `n_folds` for replicate refitting and counts supplied splits, but misses cross-fitting inside one supplied split. With `n_folds=1` and one five-fold partition, a fitted policy runs 105 times for 20 JK1 replicates. Changing only calls after the first five moves the SE from 0.066553 to 0.078391 (+17.8%) at the same estimate. This hole predates the change. It matters here because the new test endorses this route and the plan assumes replicate refitting cannot reach a fitted policy.

Rare in ordinary fits. It takes a manual split overriding in-sample configuration and a step that can change on another call. Confidence high. Apply the existing cross-fit refusal to the realized split on the replicate route before policy resolution. Keep the several-split refusal and use `Folds.single(data.n)` as the positive control.

`randomstep.py` prints the name, calls, arm-1 calls, estimate, SE and status.

```python
from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
from tests.unit.test_replicate_weights_longitudinal import _jk1_frame, _glm_ltmle, KW
from cleverly.longitudinal.data import LongitudinalData
from cleverly.learners.crossfit import Folds
import warnings
warnings.simplefilter("ignore")
frame, design = _jk1_frame(J=20, seed=3)
data = LongitudinalData.from_frame(frame, replicates=design, **KW)
p = frame.psu.to_numpy()
from cleverly.interventions import ModifiedPolicy, FittedPolicy
from cleverly.longitudinal import DynamicRegimen
import numpy as np
for switch in (False,True):
    rng = np.random.default_rng(42)
    calls = []
    def step(rows):
        arm = int(switch and len(calls)>=5 and rng.integers(2))
        calls.append(arm)
        return ModifiedPolicy("arm",apply=lambda a,h: np.full(len(a),float(arm)),policy_kind="known")
    from cleverly.longitudinal import LTMLE
    template = _glm_ltmle()
    plans = [DynamicRegimen("p",(1,FittedPolicy("f",fit=step,target="fold_average")))]
    est = LTMLE(plans,n_folds=1,random_state=0,replicate_variance="refit",
        outcome_learner=template.outcome_learner,treatment_learner=template.treatment_learner)
    r = est.refit(data, frozen_folds=(Folds(p%5,5),))
    x = next(iter(r.estimates.values()))
    print(x.name,len(calls),sum(calls),x.psi,x.std_error,x.inference)
```

```text
tmle
ey_regimen[p, fold average] 105 0 0.5550177867119732 0.06655273681642476 influence_curve
ey_regimen[p, fold average] 105 52 0.5550177867119732 0.0783907504772944 influence_curve
base
ey_regimen[p, fold average] 105 0 0.5550177867119732 0.06655273681642476 influence_curve
ey_regimen[p, fold average] 105 52 0.5550177867119732 0.0783907504772944 influence_curve
```

### Blocker · The replicate test's one-split control passes only under a lowered floor

`tests/unit/test_replicate_weights_longitudinal.py:488–489` asserts that one three-fold split runs. The autouse fixture at `tests/conftest.py:72–79` lowers the minimum for this module (`tests/few-fold-modules.txt:257`). Ordinary callers always hit the five-fold floor on that input in both versions. The two-split negative check is genuine. Confidence high. Use an in-sample positive control (verified to return one draw) and check the realized cross-fit refusal separately.

`rep.py` prints split count, folds per split and outcome.

```python
from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
from tests.unit.test_replicate_weights_longitudinal import _jk1_frame, _glm_ltmle, KW
from cleverly.longitudinal.data import LongitudinalData
from cleverly.learners.crossfit import Folds
import warnings
warnings.simplefilter("ignore")
frame, design = _jk1_frame(seed=3)
data = LongitudinalData.from_frame(frame, replicates=design, **KW)
p = frame.psu.to_numpy()
for splits in [(Folds(p%3,3), Folds(p//3,3)), (Folds(p%3,3),), (Folds(p%5,5),)]:
    try:
        r = _glm_ltmle(replicate_variance="refit").refit(data, frozen_folds=splits)
        print(len(splits), splits[0].n_folds, "returned", len(r.repeats))
    except Exception as ex:
        print(len(splits), splits[0].n_folds, type(ex).__name__, str(ex)[:75])
```

```text
tmle
2 3 CapabilityError replicate_variance='refit' refits every nuisance under each replicate weigh
1 3 MethodConfigurationError LTMLE cross-fits one split of 3 folds. The standard error of one split cann
1 5 returned 1
base
2 3 returned 2
1 3 MethodConfigurationError LTMLE cross-fits one split of 3 folds. The standard error of one split cann
1 5 returned 1
```

### Blocker · Thread and study comparisons pass with every refit failed

`tests/unit/test_cluster_jackknife_fitted.py:348,370` uses `assert_array_equal`, which treats corresponding NaNs as equal. Removing the held argument makes both tests pass with 15 failed deletions and zero finite values out of 45, just like the base. This is deterministic for the seed-3 scripts when both paths rerun the step. Other tests catch a global loss of holding. These two comparisons alone cannot establish successful refits. Confidence high. Assert empty failures and finite values on both sides before comparing.

`patch.py` creates the copy. `mut.py` runs the two comparisons on the copy, base and change. The final row counts failed clusters, finite entries and total entries.

```python
from pathlib import Path
import shutil
out = Path("scratch/mutant/src/cleverly")
shutil.copytree("tmle/src/cleverly",out)
p=out/"longitudinal/estimator.py"
s=p.read_text().replace("tuned_folds, self._held_policies","tuned_folds, None")
p.write_text(s,newline="\n")
```

```python
from pathlib import Path
import sys, cleverly, warnings
t = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (t/'src/cleverly/__init__.py').resolve()
src = Path('tmle/tests/unit/test_cluster_jackknife_fitted.py').read_text()
exec(src.replace('from cleverly._support import POLICY_TIE',
    'POLICY_TIE="absent!"' if t.name=='base' else 'from cleverly._support import POLICY_TIE'))
warnings.simplefilter("ignore")
print(t.name)
if t.name=='base':
    estimator_module._SequentialEstimator._held_policies = None
for method in ('test_threads_give_the_serial_fit','test_a_study_gives_the_fit_of_the_estimator'):
    getattr(TestAFittedPolicy(),method)()
    print(method,"PASS")
m = record_of(fitted_policy_fit(scripted_regimens())).covariance
print(len(m.failures), np.isfinite(m.leave_one_out).sum(), m.leave_one_out.size)
```

```text
mutant
test_threads_give_the_serial_fit PASS
test_a_study_gives_the_fit_of_the_estimator PASS
15 0 45
base
test_threads_give_the_serial_fit PASS
test_a_study_gives_the_fit_of_the_estimator PASS
15 0 45
tmle
test_threads_give_the_serial_fit PASS
test_a_study_gives_the_fit_of_the_estimator PASS
0 45 45
```

### Blocker · T1 accepts a fourfold covariance error

`tests/unit/test_cluster_jackknife_fitted.py:197,287` uses the production covariance formula for the expected matrix and contrast variance. The hand deletions are independent of holding, but a common factor error survives the covariance and SE checks. Multiplying the formula by four gives 0.1844371 instead of 0.0461093, with zero failed deletions. This is an evidence gap on every such comparison. The shipped formula itself checked out. Confidence high. Use `(J-1)*np.cov(values.T, ddof=0)` and `(J-1)*spread.var()` for the expected values.

`matrix.py` mutates both references to the same function. On the base only, it permits the old refits to repeat the script so both sides reach the matrix assertion.

```python
from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
src = Path('tmle/tests/unit/test_cluster_jackknife_fitted.py').read_text()
exec(src.split('class TestAFittedPolicy')[0].replace('from cleverly._support import POLICY_TIE',
    'from cleverly._support import POLICY_TIE' if tree.name != 'base' else 'POLICY_TIE="absent!"'))
warnings.simplefilter('ignore')
normal=cluster_jackknife.jackknife_covariance
def wrong(x):
    return 4*normal(x)
jackknife_covariance=cluster_jackknife.jackknife_covariance=wrong
def fresh(refits):
    return scripted_regimens(refits=refits or tree.name=="base")
r=assert_held(fresh)
m=record_of(r).covariance
v=m.leave_one_out[:,0]
print("assert_held passed",len(m.failures),round(float(m.matrix[0,0]),7),
      round(float((len(v)-1)*v.var()),7))
```

```text
tmle
assert_held passed 0 0.1844371 0.0461093
base
assert_held passed 0 0.1844371 0.0461093
```

### Blocker · Two first-order claims are too strong

`docs/technical-reference/inference.md:2829–2836` says a wrong outcome regression makes the variances differ and a whole-group switch ties the folds' errors together. Both are possibilities. Neither is necessary.

* Take equally likely independent W in {−1,0,1} and binary A, Y = W², a linear outcome fit, a logistic propensity on (1,W), and a fitted step always setting A to 1. The outcome fit 2/3 is wrong. The curve is orthogonal to both propensity scores, so subtracting its projection leaves variance 4/9 unchanged.
* Let two folds have independent fair signs u,v for selection and x,y for estimation. Each selects between opposite, equal-value arms using the other fold's selection sign. The resulting errors vx and uy are independent. All four joint outcomes occur 4 times each. The same argument works for any fold count by conditioning on all selection signs.

These exceptions arise with orthogonal scores or independent selection, including the independent choice design in plan §2a.3. Their prevalence in applications is unknown. Confidence high. Say “can differ” and “can be dependent”, and qualify the loss of coverage by persistent switching linked to estimation errors. Also state the inverse-derivative bound and the two remainder rates from §2.3 instead of “smaller order” without a comparison at lines 2820–2825.

`claims.py` checks which text was added and enumerates both laws exactly.

```python
from pathlib import Path
import numpy as np
from itertools import product
for t in ("base","tmle"):
    doc=(Path(t)/"docs/technical-reference/inference.md").read_text()
    print(t,"variance differs from the jackknife" in doc,
          "errors of the folds are then tied" in doc)
rng=np.random.default_rng(369)
w,a=rng.permutation(list(product((-1,0,1),(0,1)))).T
s=(a-.5)[:,None]*np.column_stack((np.ones(len(w)),w))
phi=2*a*(w*w-2/3)
proj=s@np.linalg.lstsq(s,phi,rcond=None)[0]
print(np.round([phi.var(),(phi-proj).var()],8))
u,v,x,y=rng.permutation(list(product((-1,1),repeat=4))).T
e,f=v*x,u*y
print([int(((e==i)&(f==j)).sum()) for i,j in product((-1,1),repeat=2)])
```

```text
base False False
tmle True True
[0.44444444 0.44444444]
[4, 4, 4, 4]
```

### Major · A later policy qualifies earlier intervals

`src/cleverly/longitudinal/estimator.py:5632–5646` selects whole regimen labels. With a fixed first visit and only visit 2 fitted, the warning reaches the visit 1 risk, difference and ratio, and RMST and RMTL through time 2, which use only the first risk. The visit 2 choice moves the LTMLE risk from 0.604931 to 0.701569 while the earlier risk stays 0.346383. Both receive the same warning. This occurs systematically when reporting a curve before the first fitted categorical decision. Confidence high.

Keep the fitted visit numbers per label and check the contributing fit's visits through its horizon. Let derived means and ratios inherit the corrected inputs. Test both sides of that horizon.

`early.py` uses the change's seed-3 data helpers in both trees. Columns are risk 1, risk 2, ratio 1 and RMST 2, followed by warning counts. Expected counts are `[0, 1, 0, 0]`.

```python
from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
src = Path('tmle/tests/unit/test_cluster_jackknife_fitted.py').read_text()
exec(src.split('class TestAFittedPolicy')[0].replace('from cleverly._support import POLICY_TIE',
    'from cleverly._support import POLICY_TIE' if tree.name != 'base' else 'POLICY_TIE="absent!"'))
warnings.simplefilter('ignore')
from cleverly.longitudinal import SDR
for engine in (LTMLE, SDR):
 for arm in (0,1):
    frame = fitted_frame(60)
    frame = frame.assign(A2=frame.A2.where(frame.E1==0))
    nodes = scripted_regimens({'p':(1,(arm,)*5),'a':(0,0)})
    r = engine(nodes, reference='a', n_folds=5, random_state=0, simultaneous=False,
        restricted_horizons=[2], outcome_learner=LogisticRegression(),
        treatment_learner=LogisticRegression(), pseudo_learner=LinearRegression()
        ).fit(frame, **(FITTED_COLUMNS | {'outcome':['E1','E2']}))
    risks = [[n for n in r.estimates if n.startswith("risk_") and n.endswith(f"t={t}]")]
             for t in (1,2)]
    items = [r[x[0]] for x in risks] + [r.ratio(*risks[0]), r.rmst("p, fold average",2)]
    print(engine.__name__, arm, [round(float(x.psi),6) for x in items],
          [x.support.reason.count(POLICY_TIE) for x in items])
```

```text
tmle
LTMLE 0 [0.346383, 0.604931, 1.053141, 1.653617] [1, 1, 1, 1]
LTMLE 1 [0.346383, 0.701569, 1.053141, 1.653617] [1, 1, 1, 1]
SDR 0 [0.347539, 0.607179, 1.056657, 1.652461] [1, 1, 1, 1]
SDR 1 [0.347539, 0.691898, 1.056657, 1.652461] [1, 1, 1, 1]
base
LTMLE 0 [0.346383, 0.604931, 1.053141, 1.653617] [0, 0, 0, 0]
LTMLE 1 [0.346383, 0.701569, 1.053141, 1.653617] [0, 0, 0, 0]
SDR 0 [0.347539, 0.607179, 1.056657, 1.652461] [0, 0, 0, 0]
SDR 1 [0.347539, 0.691898, 1.056657, 1.652461] [0, 0, 0, 0]
```

### Minor · Truncation replay keeps the original interval's warning state

`src/cleverly/longitudinal/estimator.py:16265–16278` copies support even when replay changes eligibility. With lower bound 0.25 relaxed to 0.01 the restored interval lacks the warning. Reversing the bounds leaves it on a withheld estimate. Confidence high. Recompute the condition from replay contributors and the replay's own status. I found this on internal estimates only. The public curve returns a table without those support records.

`replay.py` prints the original lower bound, status, inference availability and warning count for each fit and replay.

```python
from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
src = Path('tmle/tests/unit/test_cluster_jackknife_fitted.py').read_text()
exec(src.split('class TestAFittedPolicy')[0].replace('from cleverly._support import POLICY_TIE',
    'from cleverly._support import POLICY_TIE' if tree.name != 'base' else 'POLICY_TIE="absent!"'))
warnings.simplefilter('ignore')
for lower, other in [(.25,.01),(.01,.25)]:
    r=fitted_policy_fit(scripted_regimens({"p":(1,(1,0,2,1,0))}),g_bounds=(lower,1.),
                        cluster_variance="influence_curve")
    mod=estimator_module
    curve=mod.longitudinal_truncation_curve(r,[lower,other])
    replay=mod._refit_bound(r,r.repeats[0],(other,1.))
    for z in [r,replay]:
        x=next(iter(z.estimates.values()))
        print(lower,x.inference,x.supplies_inference,x.support.reason.count(POLICY_TIE))
```

```text
tmle
0.25 truncated_cumulative_plugin False 0
0.25 unmeasured_estimand_plugin True 0
0.01 unmeasured_estimand_plugin True 1
0.01 truncated_cumulative_plugin False 1
base
0.25 truncated_cumulative_plugin False 0
0.25 unmeasured_estimand_plugin True 0
0.01 unmeasured_estimand_plugin True 0
0.01 truncated_cumulative_plugin False 0
```

### Minor · The guide leaves out where the jackknife is available

`docs/user-guide/longitudinal-plans.md:217–222` introduces the option immediately after SDR and a dose example. `docs/technical-reference/inference.md:2853–2855` groups mixed visits under “both variances”. A mixed visit gets the warning with the default, but the jackknife refuses continuous components and SDR has no such option. Confidence high. Say “For eligible clustered LTMLE fits with categorical treatments only” and describe the mixed-visit warning under the default.

`mixed.py` prints engine, whether jackknife was requested, then interval availability and warning count or exception and whether it names continuous treatment.

```python
from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
src = Path('tmle/tests/unit/test_cluster_jackknife_fitted.py').read_text()
exec(src.split('class TestAFittedPolicy')[0].replace('from cleverly._support import POLICY_TIE',
    'from cleverly._support import POLICY_TIE' if tree.name != 'base' else 'POLICY_TIE="absent!"'))
warnings.simplefilter('ignore')
from cleverly.longitudinal import SDR
for engine,jk in [(LTMLE,False),(LTMLE,True),(SDR,True)]:
    frame=fitted_frame().assign(D=np.random.default_rng(4).normal(size=300))
    def step(f):
        return JointPolicy("up",{"V1":to_arm(1),"D":Shift(.2,cap=None)},policy_kind="known")
    reg=[DynamicRegimen("p",(to_arm(1),FittedPolicy("p",fit=step,target="fold_average")))]
    try:
        opts={"cluster_variance":"jackknife"} if jk else {}
        est=engine(reg,**CONTINUOUS,**opts,treatment_learner=LogisticRegression(),
                   n_folds=5,random_state=0,simultaneous=False)
        r=est.fit(frame,**(FITTED_COLUMNS|dict(treatment=["A1",["V1","D"]],continuous_treatment=["D"])))
        x=next(iter(r.estimates.values()))
        print(engine.__name__,jk,x.supplies_inference,x.support.reason.count(POLICY_TIE))
    except Exception as ex:
        print(engine.__name__,jk,type(ex).__name__,"continuous treatment" in str(ex))
```

```text
tmle
LTMLE False True 1
LTMLE True CapabilityError True
SDR True TypeError False
base
LTMLE False True 0
LTMLE True CapabilityError True
SDR True TypeError False
```

### Checks with no finding

* Holding and indexing. The hand refits call the step afresh, use the kept assignment directly and check it against `refit_folds`. All four index mutations changed values without exceptions. Weights gave 14 deletions, and survival, competing risks, repeated outcomes, a held decision and a vector visit each gave 15. All matched the hand values and independent covariance. All 12 contrasts over both orders and three references matched, including post-fit contrasts.
* Isolation. Two threads and the study wrapper matched serial values on the change. With learners kept, the original, stored and reloaded estimators had no held override. Calls went from 5 to 10 on a later refit. The estimate stayed 0.77090306 and SE 0.06902763. The report and stored draw retained one warning each.
* Stability. Estimates, SEs, intervals, statuses and labels matched base for jackknives with a static plan or a step returning a constant policy, the default fitted example, a static two-repeat fit and the fit retaining learners. The ordinary repeated fit's random-common-cause refuter ran. The tuned dose cap beside a fitted categorical visit worked under the default, warned, and met the continuous-treatment refusal under the jackknife.
* The check for mixed visits and separate treatment of draws and contrast components are sound subject to the horizon and replay findings. The replicate extension correctly stops several splits. The separate five-fold, 15-cluster module is appropriate. Point TMLE already checks the supplied count against repeats. The quoted coverage numbers and rounding agree with plan §2a.3, including 0.893 and 0.877 over 300 fits.
* Mutation checks. Removing holding broke the exact comparison for T1, T2, all six route inputs and T4. The call-count and stored-estimator checks caught it too. The row-length refusal and serialization checks still passed, as both behaviors also work without holding. Removing the warning and split guards failed 11 of the 12 selected cases. The dose-only negative control failed when the warning was extended to doses.

### Limits

I compared the coverage text with the plan. I did not rerun studies or verify raw draws. The sparse checkout omits `replicates.parquet` and `property-replicates.parquet` under `tests/canonical/{few_cluster_floor_ltmle,mtp_tuning_extensions,replicate_weight_ltmle,replicate_weight_tmle}`, plus compressed pilots. The probes establish conditional behavior. I could not estimate prevalence across users.

### Commands and tools

* PowerShell with `Get-Content`, `Select-String`, `Compare-Object`, `Copy-Item`, .NET file I/O and `rg`. Git with `rev-parse HEAD`, `diff 3896fb6...9f9899c`, `ls-files -t` and `status --short -uno`.
* `python -m pytest -p no:cacheprovider -q tests/unit/test_cluster_jackknife_fitted.py -k "TestTheLimitNearATie or TestSeveralSuppliedSplits"`
* `python -m pytest -p no:cacheprovider -q tests/unit/test_replicate_weights_longitudinal.py -k test_several_supplied_splits_refuse_the_refit`
* Single-worker pytest selections in the patched copy. Python with bytecode off and one numerical thread, checking `cleverly.__file__` against the selected tree. Scripts run with `python scratch/<name>.py` and the tree argument where applicable were `horizon`, `early`, `rep`, `single`, `switch`, `randomstep`, `patch`, `mut`, `guards`, `broad`, `compare`, `routes`, `claims`, `matrix`, `replay`, `edges`, `saved`, `index`, `pairs`, `mixed` and `drop`.
