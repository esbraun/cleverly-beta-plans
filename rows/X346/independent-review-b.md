# X346 independent review, part B

**Verdict — request changes.** Part B closes the ordinary ownership paths, but the claim that a fitted result owns every cloneable learner is false. I reproduced a changed refit and a changed refutation using standard scikit-learn classes.

**Counts — 1 blocker, 3 major, 3 minor.**

## Findings

### 1. Blocker · (1), (3) · Frozen learners can remain shared inside a cloneable learner

`src/cleverly/learners/_settled.py:74–80,165–188`  
`docs/technical-reference/collaborative-tmle.md:433–434`

`_thawed` descends into lists, tuples, sets and estimator attributes. It misses dictionaries. Scikit-learn's clone descends into dictionaries but returns a `FrozenEstimator` unchanged.

I used a fitted `LinearRegression` inside a `FrozenEstimator`, as a candidate in `GridSearchCV(TransformedTargetRegressor(), {"regressor": [frozen]}, cv=2)`. The search is a standard scikit-learn learner. The single candidate makes the reproduction deterministic.

After fitting TMLE, I retrained the original regression on 60 observations with doubled outcomes.

| Reading | Before edit | After edit |
|---|---:|---:|
| Stored ATE | −1.534326 | −1.534326 |
| Refit ATE | −1.534326 | **−2.094870** |
| Subset refutation mean | −2.43 | **−2.35** |
| Subset refutation SD | 0.67 | **1.74** |

The retained search's `param_grid["regressor"][0] is frozen` was `True`.

Saving before the edit preserved −1.534326. Saving after the edit preserved the wrong refit, −2.094870. Serialization cannot repair a result that already references the changed learner.

There is a second failure at the same boundary. Adding a `threading.Lock` as fitted state to the wrapped regression makes `deepcopy` fail. The exception handler returns the original `FrozenEstimator` silently. Scikit-learn can clone this learner, and TMLE accepts it. The same numerical change occurs. The lock is a constructed example of fitted state containing a noncopyable resource.

The module's exception list and the assertion that the fit will refuse such a learner are therefore inaccurate.

**Confidence — high.**

**Smallest fix.** Traverse dictionary values in `_thawed`. Separate ordinary clone failure from failure to isolate a frozen model. For the latter, report a specific error when the learner is used, or explicitly narrow the ownership guarantee and warn. Add both regression tests, including saving after the edit.

### 2. Major · (1) · Object-valued arrays and Series retain mutable regimen elements

`src/cleverly/learners/_settled.py:81–85,120–124`  
`src/cleverly/utils/frames.py:250–256,289–291`

A NumPy object array's `.copy()` copies its references. Making the new array read-only does not protect the referenced objects. Pandas' normal deep copy has the same limitation.

I declared a longitudinal `RegimeMean` with an object array containing two zero-dimensional NumPy arrays, each holding `1`. I changed the second element's contents to `0` after fitting. A pandas object Series produced the same result.

| Reading | Before | After |
|---|---:|---:|
| Next estimate from the same effect | 0.790000472459 | **0.777664376206** |
| Refit of the first result | 0.790000472459 | **0.777664376206** |
| Refit contrast | −0.324914462135 | **−0.312578365882** |

The zero-dimensional elements are a deliberately difficult input. Ordinary integer arrays and integer Series passed. The failing input nevertheless uses only types the plan explicitly promises to copy.

I also reproduced the same movement with `array.array("i", [1,1])` and `bytearray([1,1])`. Those fall under the broad external-class exception, although the user guide gives little indication that an accepted numeric sequence can behave this way.

**Confidence — high.**

**Smallest fix.** Recursively own object-dtype array elements before freezing the array, and handle object Series equivalently. Alternatively, normalize accepted static regimen values into immutable scalar tuples at identification. Add a mutation test of the element itself.

### 3. Major · (2) · Identical fits now receive different learner labels when seeded by `RandomState`

`src/cleverly/learners/_settled.py:78`  
`src/cleverly/validation/_interpretation.py:196,503`

`learner_fingerprint` formats parameter values with `repr`. NumPy includes the object's memory address in the representation of a `RandomState`.

I fitted the same supplied seven-tree outcome and treatment forests twice, with both sharing `RandomState(7)`. I kept both results alive.

| Check | 23f9b92d | 002977eb |
|---|---|---|
| Equal `FitConfiguration` objects | `True` | **`False`** |
| Equal outcome learner labels | `True` | **`False`** |
| Label equals caller's fingerprint | `True` | **`False`** |
| ATE | 1.814119233529 | 1.814119233529 |

The labels contain `random_state=RandomState(MT19937) at <address>`. Their address changes with the independently cloned state.

The numerical fit is sound. This is a metadata regression in the exact reader the change was intended to stabilize. Save/load already changed these labels on the base.

**Confidence — high.**

**Smallest fix.** Give random-state objects a deterministic fingerprint based on their algorithm and state. Do the same for `Generator`. Test repeated fits and serialization with equal and advanced states.

### 4. Major · (5) · The refute parity test cannot detect changed numerical answers

`tests/unit/test_settings_ownership.py:487–506`  
`src/cleverly/validation/refute.py:912–915`  
`src/cleverly/validation/_refute_summary.py:493–506`

The test compares `str(answer)`, which is a short representation containing the estimand, test count and verdict.

The two actually different reports in finding 1 both printed:

```text
RefutationResult(ate, 1 test, no pass or fail)
```

I also changed every placebo draw in a three-test report by exactly `+1`. The comparison still returned `True`.

```text
Before  (-0.09984245, -0.05720537, 0.04931951)
After   ( 0.90015755,  0.94279463, 1.04931951)
str(before) == str(after)    True
```

In my independent comparison of the unmodified implementation against one copy per refit, all three tests' actual values and standard errors matched. The defect is in the evidence.

The design test has a related weakness at `test_settings_ownership.py:408–413`. It calls `own_copy` directly without constructing a study. Removing the study's ownership step leaves that test passing. With an actual two-outcome study, the mutation changed the retained design from `["Y1","Y"]` to `["Y1"]`. The sweep walker explicitly skips `CausalStudy` at `_settings_ownership_support.py:60–63`.

**Confidence — high.**

**Smallest fix.** Compare the numerical and categorical fields of each `RefutationTest`, including failures and seeds where recorded. Construct the actual study in the design test and inspect its design after mutation. Add a save-after-edit case.

### 5. Minor · (3) · Unrelated pandas metadata can make a previously valid question fail

`src/cleverly/utils/frames.py:290`

I supplied a numeric regimen Series with a lock in `Series.attrs`. This is a constructed example of noncopyable application metadata.

```text
23f9b92d  ATE-like regimen mean 0.790000472458988
002977eb  TypeError: cannot pickle '_thread.lock' object
```

Pandas 2.2.3 deep-copies `attrs` inside `Series.to_frame`. The failure occurs before the regimen is evaluated. Its actual values are ordinary integers.

**Confidence — high.**

**Smallest fix.** Construct the owned column from its values, dtype, index and name without transferring unrelated `attrs`. Retain the existing Arrow buffer isolation.

### 6. Minor · (4) · A longitudinal bootstrap repeatedly deep-copies a frozen learner

`src/cleverly/longitudinal/estimator.py:10970–10987,11339–11344`  
`src/cleverly/learners/_settled.py:175,291–299`

The materialized longitudinal bootstrap builds a shallow replica and calls its decorated `fit`. Its identity differs from `_RUNNING`, so every replicate settles all its settings again.

I supplied a fitted `FrozenEstimator` around a `DummyRegressor` subclass carrying a 32 MiB fitted cache. The cache is synthetic, modeling a large fitted learner. I counted state-copy operations.

| Four-replicate longitudinal bootstrap | Base | Head |
|---|---:|---:|
| Frozen model copies | 0 | **5** |
| Additional traced peak memory | 0.49 MiB | **64.50 MiB** |
| Additional retained memory | 0.28 MiB | **32.28 MiB** |

The four-replicate fit copies 160 MiB cumulatively. The peak reflects the parent and one live replica. A separate counted-array probe produced the same five copies.

The numerical estimates matched. This does not violate the plan's specific refute timing threshold. It is a scaling cost that matters for large prefitted models.

**Confidence — high.**

**Smallest fix.** Let disposable longitudinal bootstrap replicas reuse the parent's already-owned settings through a scoped memo. Continue isolating settings created by each replicate. Add a copy-count test.

### 7. Minor · (1), (3), (5) · The compatibility notes are incomplete

`docs/user-guide/results-assessment.md:82–101`  
`src/cleverly/study.py:8885–8890`

The plan calls for release notes covering changed equality behavior, shared objects and subclass records. No release-note file changed between the specified base and head.

I confirmed that comparing `result.identified_effect == effect` on a question containing a multi-element NumPy regimen raises:

```text
ValueError: The truth value of an array with more than one element is ambiguous.
```

A list regimen returned `True`. The guide also omits the explicit exceptions for added mutable attributes of container and hazard-learner subclasses.

**Confidence — high.**

**Smallest fix.** Add the planned compatibility note and make the guide's exceptions agree with the corrected implementation.

## Answers and checks that passed

### (1) Ownership, replay and later edits

**No finding** for ordinary numeric arrays, ordinary pandas Series, direct frozen models with copyable state, frozen models in a pipeline, ordinary learner parameter edits, or replacement of a point estimator's learner.

A longitudinal fit retained its contrast of `0.3249144621346792` and an exactly equal truncation replay table after changing the caller's logistic regression. The point result retained its original five-tree label, adaptive classification and estimate after the original forest was edited and replaced.

The shared-object list is incomplete for the reasons in findings 1 and 2. Its function exception is real. A known `DynamicRegimen` using `functools.partial` changed its refit from `0.767485` to `0.768626` when I edited the partial's threshold. This is outside the promised callable guarantee.

### (2) Numerical compatibility and seed streams

**No finding** for the numerical comparisons below. I compared hexadecimal floating-point values, all four bootstrap draws per case, repeat seeds, fold fingerprints and family labels against the requested base.

| Learners | ATE on both commits | Bootstrap draws matching bitwise |
|---|---|---:|
| Forest with `RandomState(7)` and logistic treatment | `0x1.6961c8cadd568p+0` | 4/4 |
| Two forests sharing one `RandomState(7)` | `0x1.4bf6088371150p+0` | 4/4 |
| One classifier in both roles, binary outcome | `0x1.0b4079578dae1p-2` | 4/4 |

All three used repeat seed `0` and fold fingerprint `d9f1da2dfc27533c`. The caller's next random draw was `0.07630828937395717` on both commits. The single learner remained shared between its two retained roles.

Drawing 100 numbers from the caller's state subsequently changed the base refit from `1.814119` to `1.718995`. The head refit stayed at `1.814119`.

The configuration label regression is finding 3.

### (3) Learner compatibility

**No finding** for an ordinary prefitted regression, direct and pipeline-wrapped copyable frozen regressions, a Ridge carrying a lock outside its constructor parameters, unused unclonable learners, or the named refusal of used unclonable learners.

A recording `TMLE` subclass produced the documented behavior:

| Location of fit record | Base | Head |
|---|---|---|
| Caller | `[1]` | `[]` |
| Result estimator | `[1]` | `[1]` |

The frozen-model fallback and pandas exception are findings 1 and 5.

### (4) Cost

My independent reproduction of the specified stop-rule workload passed. I timed settlement inside actual refutations, with 600 observations, in-sample Ridge and logistic regression, one thread, five batches of 40 refits.

| Refutation | Median settlement | Median refit | Ratio |
|---|---:|---:|---:|
| Placebo | 0.0627 ms | 20.64 ms | 0.304% |
| Random common cause | 0.0564 ms | 17.80 ms | 0.317% |
| Subset | 0.0605 ms | 18.49 ms | 0.327% |

**No finding** against the 1% stop rule.

Additional exploratory measurements used 300 observations, five timed runs after warmup and a separately traced run. The 32 MiB input was a synthetic extra estimator setting. Memory excludes the pre-existing input.

| Operation | Base ms | Head ms | Base / head traced peak MiB |
|---|---:|---:|---:|
| Point fit | 13.91 | 19.65 | 0.14 / 0.14 |
| Point bootstrap, 5 draws | 60.89 | 58.69 | 0.24 / 0.24 |
| Refute, 3 draws per test | 125.34 | 123.48 | 0.17 / 0.18 |
| Point fit, 32 MiB | 13.66 | 21.43 | 0.14 / 32.14 |
| Point bootstrap, 32 MiB | 51.82 | 67.55 | 0.22 / 32.23 |
| Refute, 32 MiB | 119.61 | 133.10 | 0.17 / 32.18 |

These small wall-time samples are noisy. The copy counts and memory differences are stronger evidence. The point bootstrap and refute loop each paid for one large copy. The longitudinal bootstrap behaved differently, as described in finding 6.

### (5) Removing individual parts

I used isolated runtime mutations and the relevant test predicates, without running a test suite.

| Removed or bypassed | Observation |
|---|---|
| Each of the 15 `fits_a_copy` decorators individually | 14 failed the entry predicate. `IPSI.fit` survived through the decorated parent, as allowed. |
| Point fit ownership | Retained the caller's learner. |
| Study design copying | Dedicated design test survived. Actual study retained the edited outcome list. |
| Identification copying | Effect retained the caller's regimen list. |
| Checked-method copying | Result method retained the caller's outcome learner. |
| Effect copying | Learned-rule identity broke. Simulated confounding raised `CapabilityError`. |
| Memo handoff to the fit | Same refusal. Unmodified fit returned four cells. |
| Frozen-learner isolation | Refit moved from −1.534326 to −2.094870. |
| `frozen_folds` ownership | Fold mutation assertion failed. |
| `_frozen_folds` ownership | Fold mutation test survived. The engine separately copies its outer labels. |
| `frozen_seeds` ownership | Fold mutation test survived. The point engine converts them to a tuple. |
| `_frozen_plan` ownership | Fold mutation test survived. A separate probe exposed the caller's exact plan by identity. |
| Memo isolation between refits | Shared memo grew from 14 to 20 entries. Normal execution stayed at 14. |
| `settles_once` | Three subset refits cloned six learners instead of two. |
| Memo reuse inside `settles_once` | Eight clones instead of two, including prefill. |
| `_RUNNING` shortcut | IPSI cloned eight learners instead of four. Estimates matched. |

The test module does not independently establish every optimization or every claimed ownership path.

## Limits

I did not run test suites, the study, the complete capability sweep, parallel-worker benchmarks, or every survival, mediation, trial and curve route. I did not exercise the optional Polars and Arrow backends. The available environment lacked Polars. Memory measurements use `tracemalloc`, not process-wide peak RSS.

I read the three requested changes at `3d4abc21fd4`, `f7d719a1b74` and `c257c67ae18`, with the resulting code at `002977eb`. I compared against `23f9b92d`, using a separate worktree. I excluded unrelated merge changes. In the plan repository I opened only `plan.md`, `progress.md` and `scope.md` at the requested revision.

## Reproduction and command log

**Tools used:** one persistent Bash shell through the shell execution and stdin tools. No app, connector, browser, `gh`, agent, push or post. All working files and downloaded packages were under `/dev/shm`.

The following is the short-form command log. Repeated reads and reruns are consolidated. The Python excerpts preserve the probe inputs and operations. They use the checked-out test module's fixture definitions to keep the scripts short.

### Setup

```bash
cd /dev/shm
HISTFILE=/dev/null bash --noprofile --norc
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 GIT_TERMINAL_PROMPT=0
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
ls -a
df -h .
python -V
which pip
stty -echo
cd tmle
git fetch -q origin claude/project-thread-uxahvn main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 002977eb07218ece0855df981df1dd6318e42575
git worktree add -q --detach ../base \
  23f9b92dfc77deaaee15b130bc808343b4811a0e
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q f162f1070d90c28bc4a776318bcf42e3e4bebe36 -- \
  rows/X346/plan.md rows/X346/progress.md rows/X346/scope.md
cd ../tmle
export PAGER=cat OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
c=src/cleverly
t=tests/unit/test_settings_ownership.py
p=../plans/rows/X346
PYTHONPATH=src python -c 'import cleverly'
pip list
python -m pip list
export PYTHONPATH=/dev/shm/deps:src
python -m pip install -q --target ../deps --no-deps narwhals cloudpickle
python -c 'import cleverly,polars,pyarrow'
```

The standalone `pip` launcher failed, so I used `python -m pip`. Python was 3.12.14, scikit-learn 1.8.0, NumPy 2.3.5 and pandas 2.2.3.

### Source inspection

```bash
nl -ba $c/learners/_settled.py
grep -A25 '^dependencies' pyproject.toml
cat $p/scope.md
grep -nE '^#|2026-12-28' $p/{progress,plan}.md
sed -n '22,26p' $p/progress.md
sed -n '12,140p;167,256p;266,281p' $p/plan.md
git show --stat --oneline 3d4abc21fd4 f7d719a1b74 c257c67ae18
git show -U0 c257c67ae18
git show 3d4abc21fd4 -- $c/utils/frames.py
git show f7d719a1b74 -- src
git log --oneline --first-parent 23f9b92d..HEAD
git diff 23f9b92d HEAD -- $c/learners/_fitting.py
git diff --stat 23f9b92d HEAD -- docs/development/'*release*'
git diff --stat 23f9b92d HEAD -- $c/learners/_settled.py $c/utils/frames.py
git ls-files '*release*' '*changelog*'
git grep -nE '@(fits_a_copy|settles_once)' -- src
git grep -nE 'class StudyProtocol|class FoldPlan|def __sklearn_clone__|def clone_learner|def replay\(|def learner_fingerprint|def fit_configuration' src
git grep -nE 'X346|identified_effect == effect' docs
git grep -nE 'learner_fingerprint|configuration\.learners|config\.learners' -- $c/validation
git grep -nE 'class .*Regime|def .*regime|def .*rule' -- $c/longitudinal
git grep -nE 'class .*Rule' -- $c/interventions
git grep -nE '_frozen_plan|_RUNNING|_INSTALLED|settles_once|test_a_design_edited' -- tests/unit/'*ownership*'
wc -l $t
nl -ba $t
cat tests/unit/_settings_ownership_support.py
head -40 tests/unit/_learned_rule_support.py
grep -nE 'def |class ' tests/unit/_planned_fits_support.py
grep -nE 'learners|_settled' tests/docs_map.py
sed -n '3099,3138p;7194,7233p;7320,7330p;8880,8908p' $c/study.py
sed -n '80,121p' $c/protocol.py
sed -n '234,303p' $c/utils/frames.py
sed -n '177,256p' $c/learners/_fitting.py
sed -n '4191,4217p;12019,12090p' $c/estimators/tmle.py
sed -n '1857,1905p;2659,2678p;2850,2874p;10730,10788p;10970,11000p;11167,11212p;11318,11359p;13230,13270p;13360,13410p;15599,15632p' $c/longitudinal/estimator.py
sed -n '205,319p;2107,2144p' $c/longitudinal/regimen.py
sed -n '1116,1156p' $c/survival/cox.py
sed -n '1128,1264p;1353,1382p;1430,1484p;2420,2459p;3174,3222p' $c/survival/engine.py
sed -n '148,210p;457,528p' $c/validation/_interpretation.py
sed -n '491,610p;899,926p;6525,6574p' $c/validation/refute.py
grep -A13 -n 'def report_repr' $c/validation/_refute_summary.py
grep -nE 'fit|refit|clone|regimen|bootstrap|replay|frozen|learner|class |def ' \
  $c/{study,methods}.py \
  $c/estimators/{tmle,serialize}.py \
  $c/learners/{_settled,_keeping,library,super_learner,crossfit}.py \
  $c/longitudinal/{estimator,regimen}.py \
  $c/survival/{cox,engine}.py \
  $c/validation/{refute,_interpretation}.py
python -c 'import sklearn.base as s,inspect;print(inspect.getsource(s._clone_parametrized))'
git status --short -uno
git -C ../base rev-parse HEAD
git rev-parse HEAD
```

I used `head`, `tail`, `awk`, `cut`, `grep`, `sed`, `nl` and shell pipelines to select the relevant excerpts. Two unsuccessful searches used the nonexistent plural `regimes.py` path and a misplaced `git grep -A10` option. I corrected both.

### Shared probe definitions

```bash
sed -n '9,21p;25,34p;39,53p;55,56p;58,61p;150,226p;637,661p' \
  "$t" > ../h.py
cat >> ../h.py <<'PY'
warnings.simplefilter("ignore")
X=np.column_stack([FRAME["A"],FRAME[list(W)]])
Y=FRAME.Y
def fit(m,**kw):
    return _point_fit(outcome_learner=m,**kw)[1]
PY

both() {
  for d in ../base .; do
    PYTHONPATH=../deps:$d/src python ../"$1".py
  done
}
```

Each following script starts with `exec(open("../h.py").read())`. I wrote them with shell heredocs under `/dev/shm`.

### Learner, seed and label probes

```python
# a.py
import threading
class Wrap(RegressorMixin,BaseEstimator):
    def __init__(self,models): self.models=models
    def fit(self,X,y): return self
    def predict(self,X): return self.models["a"].predict(X)

for case in ["dict","lock","plain","frozen","pipe"]:
    m=LinearRegression().fit(X,Y)
    f=FrozenEstimator(m)
    if case=="lock": m.lock_=threading.Lock()
    l=dict(dict=Wrap({"a":f}),lock=f,plain=m,
           frozen=f,pipe=make_pipeline(f))[case]
    r=fit(l)
    m.fit(X[:60],2*Y[:60])
    print(case,r.estimator.outcome_learner is l,
          _numbers(r),_refitted(r))
for l in [_NoParams(),_Uncloneable()]:
    l.alpha="x"
    try: fit(l)
    except Exception as e: print(type(e),str(e)[:180])
```

```python
# grid.py
from sklearn.compose import TransformedTargetRegressor as T
from sklearn.model_selection import GridSearchCV
m=LinearRegression().fit(X,Y)
f=FrozenEstimator(m)
l=GridSearchCV(T(),{"regressor":[f]},cv=2)
r=fit(l)
def report(r):
    return refute(r,tests=("subset",),n_replicates=3,random_state=2)
before=report(r)
saved=loads(dumps(r))
print(r.estimator.outcome_learner.param_grid["regressor"][0] is f)
m.fit(X[:60],2*Y[:60])
after=report(r)
print(_numbers(r),_refitted(r),_refitted(saved),
      _refitted(loads(dumps(r))),before.tests,after.tests)
```

An initial grid probe used a pipeline candidate. It refused `sample_weight`, so I replaced the pipeline with `TransformedTargetRegressor` and reran it.

```python
# bits.py
from sklearn.ensemble import RandomForestClassifier as C
from sklearn.ensemble import RandomForestRegressor as R
for i in range(3):
    s=np.random.RandomState(7)
    a,b=R(7,random_state=s),C(7,random_state=s)
    data=FRAME.copy()
    if i==2: data.Y=(data.Y>data.Y.median()).astype(int)
    e=TMLE(estimands=("ate",),**_point_settings(
        outcome_learner=b if i==2 else a,
        treatment_learner=b if i else LogisticRegression(),
        cross_fit=True,n_folds=2,n_bootstrap=4,
        q_bounds=None if i==2 else (-40.,40.)))
    r=e.fit(data,**ROLES).single()
    print(_numbers(r)["ate"].hex(),[x.seed for x in r.repeats],
          r.provenance.fold_fingerprint,r.config.family,s.rand(),
          r.estimator.outcome_learner is r.estimator.treatment_learner)
    print([x.hex() for x in r.bootstrap.draws["ate"]],r.estimates["ate"])
```

```python
# labels.py
from cleverly.validation._interpretation import (
    fit_configuration as cfg,learner_fingerprint as label)
s=np.random.RandomState(7)
a=RandomForestRegressor(7,random_state=s)
b=RandomForestClassifier(7,random_state=s)
x,y=[fit(a,treatment_learner=b) for _ in range(2)]
l,k=cfg(x,"ate"),cfg(y,"ate")
print(l==k,l.learners[0]==label(a,300),
      l.learners[0]==k.learners[0],l==cfg(loads(dumps(x)),"ate"))
print(_numbers(x),_refitted(x))
s.rand(100)
print(_refitted(x))
```

### Regimen, replay and compatibility probes

```python
# b.py and edge.py, condensed
from array import array
import threading,functools
for v in [array("i",[1,1]),bytearray([1,1]),
          np.array([np.array(1),np.array(1)],dtype=object),
          pd.Series([np.array(1),np.array(1)],dtype=object),
          pd.Series([1,1]),np.array([1,1])]:
    e=CausalStudy(PANEL,design=LongitudinalTreatment(**NODES))
    e=e.identify(RegimeMean(dict(always=v,never=[0,0])))
    r=e.estimate(**_panel_settings())
    if getattr(v,"dtype",None)==object: v[1][...]=0
    else: v[1]=0
    print(type(v),_numbers(r),_numbers(e.estimate(**_panel_settings())),
          _refitted(r))
v=pd.Series([1,1])
v.attrs["lock"]=threading.Lock()
e=CausalStudy(PANEL,design=LongitudinalTreatment(**NODES))
print(e.identify(RegimeMean(dict(a=v,b=[0,0]))).estimate(**_panel_settings()))
```

```python
# check.py
from cleverly.longitudinal.estimator import longitudinal_truncation_curve as curve
from cleverly.validation._interpretation import fit_configuration
import threading
m=LogisticRegression()
r=_longitudinal_fit(outcome_learner=m)
def vals():
    return (r.contrast(lambda x:x[0]-x[1],list(r.estimates)[:2]).psi,
            curve(r,[.01,.02]))
a,b=vals()
m.C=1e-6
aa,bb=vals()
print(a,aa,b.equals(bb),_refitted(r))

class Log(TMLE):
    def _fit_single(self,*a,**kw):
        self.log.append(1)
        return super()._fit_single(*a,**kw)
e=Log(estimands=("ate",),**_point_settings())
e.log=[]
r=e.fit(FRAME,**ROLES).single()
print(e.log,r.estimator.log,fit_configuration(r,"ate"))
for obj in [Ridge(),_NoParams(),_Uncloneable()]:
    obj.alpha=1. if isinstance(obj,Ridge) else "bad"
    obj.lock_=threading.Lock()
    print(_numbers(fit(Ridge(),missingness_learner=obj)))
    if isinstance(obj,Ridge): print(_numbers(fit(obj)))
```

### Timing and memory probes

```python
# perf.py
import time,tracemalloc,statistics as st
for size in [0,32]:
    for kind in ["fit","boot","refute"]:
        e=TMLE(estimands=("ate",),**_point_settings(
            n_bootstrap=5 if kind=="boot" else 0))
        e.payload=np.ones(size*131072)
        def run(): return e.fit(FRAME,**ROLES).single()
        r=run()
        if kind=="refute":
            def run(): return refute(r,n_replicates=3,random_state=2)
        run()
        times=[]
        for j in range(5):
            t=time.perf_counter()
            run()
            times.append((time.perf_counter()-t)*1000)
        tracemalloc.start()
        o=run()
        print(size,kind,st.median(times),tracemalloc.get_traced_memory())
        tracemalloc.stop()
```

```python
# time.py
from time import perf_counter_ns as now
from statistics import median as med
import cleverly.learners._settled as s
FRAME,_=make_linear_ate(n=600,seed=3)
r=fit(Ridge())
def instrument(fn,log):
    def f(*a,**k):
        t=now()
        v=fn(*a,**k)
        log.append((now()-t)/1e6)
        return v
    return f
a,b=[],[]
s.settled=instrument(s.settled,a)
TMLE.refit=instrument(TMLE.refit,b)
for name in ("placebo","random_common_cause","subset"):
    x,y=[],[]
    for j in range(5):
        a.clear()
        b.clear()
        refute(r,tests=(name,),n_replicates=40,random_state=j)
        x.append(med(a[1:]))
        y.append(med(b))
    print(name,len(a),len(b),med(x),med(y),100*med(x)/med(y))
```

```python
# long.py
from cleverly.longitudinal.regimen import DynamicRegimen
import functools,time,tracemalloc
def rule(h,t): return h["L2"]>t
fn=functools.partial(rule,t=0)
e=LTMLE([DynamicRegimen("rule",(1,fn),rule_kind="known")],
        **_panel_settings())
r=e.fit(PANEL,**NODES)
fn.keywords["t"]=2
print(_numbers(r),_refitted(r))

class Payload(np.ndarray):
    count=0
    def copy(self,*a,**k):
        Payload.count+=1
        return super().copy(*a,**k)
for n in (0,4):
    for mb in (0,32):
        e=LTMLE(dict(a=[1,1],b=[0,0]),**_panel_settings(n_bootstrap=n))
        e.payload=np.ones(mb*131072).view(Payload)
        Payload.count=0
        tracemalloc.start()
        t=time.perf_counter()
        r=e.fit(PANEL,**NODES)
        print(n,mb,Payload.count,time.perf_counter()-t,
              tracemalloc.get_traced_memory())
        tracemalloc.stop()
```

```python
# big.py
import time,tracemalloc
from sklearn.dummy import DummyRegressor
class M(DummyRegressor):
    count=0
    def __getstate__(self):
        M.count+=1
        return super().__getstate__()
for mb in (0,32):
    m=M().fit(X,Y)
    m.cache_=np.ones(mb*131072)
    e=LTMLE(dict(a=[1,1],b=[0,0]),**_panel_settings(
        n_bootstrap=4,pseudo_learner=FrozenEstimator(m)))
    M.count=0
    tracemalloc.start()
    t=time.perf_counter()
    r=e.fit(PANEL,**NODES)
    print(mb,M.count,time.perf_counter()-t,
          tracemalloc.get_traced_memory(),_numbers(r))
    tracemalloc.stop()
```

### Mutation probes

The mutation scripts used these common imports and helper definitions.

```python
import cleverly.learners._settled as s
import cleverly.study as u
import cleverly.survival.cox as c
from unittest.mock import patch
from contextlib import nullcontext
from cleverly.learners._settled import own_copy
from cleverly.learners.crossfit import Folds
from pathlib import Path
lines=Path("tests/unit/test_settings_ownership.py").read_text().splitlines()
def get(i,j): exec("\n".join(lines[i-1:j]),globals())
fake=type("Fake",(),dict(get=lambda:None,set=lambda x:None,
                         reset=lambda x:None))
```

```python
# mut.py
get(408,414)
with patch.object(u,"own_copy",lambda x,m:x):
    test_a_design_edited_after_the_study_is_built_leaves_the_study_alone()
    v=[1,1]
    e=CausalStudy(PANEL,design=LongitudinalTreatment(**NODES))
    e=e.identify(RegimeMean(dict(a=v,b=[0,0])))
    print(e.estimand.regimens["a"] is v)
with patch.object(TMLE,"fit",TMLE.fit.__wrapped__):
    m=Ridge()
    print(fit(m).estimator.outcome_learner is m)
get(321,338)
for k in s._INSTALLED:
    with patch.object(s,"_INSTALLED",s._INSTALLED-{k}):
        try:
            test_fold_labels_edited_after_a_refit_move_no_later_refit()
            print(k,"survived")
        except AssertionError: print(k,"caught")
with patch.object(s,"_thawed",lambda p,*a:p):
    m=LinearRegression().fit(X,Y)
    r=fit(FrozenEstimator(m))
    m.fit(X[:60],2*Y[:60])
    print(_refitted(r))
for mode in ["base","no reuse","no running","no loop"]:
    with patch.object(c,"_clone",wraps=c._clone) as cnt, \
         patch.object(s,"_RUNNING",fake if mode=="no running" else s._RUNNING), \
         patch.object(s,"already_settled",
             (lambda m:nullcontext()) if mode=="no reuse" else s.already_settled):
        r=fit(Ridge(),n_bootstrap=3)
        print(cnt.call_count)
        cnt.reset_mock()
        f=refute.__wrapped__ if mode=="no loop" else refute
        f(r,tests=("subset",),n_replicates=3,random_state=2)
        print(cnt.call_count)
```

```python
# drop.py
import ast,importlib,inspect
class Hit(Exception): pass
for p in Path("src/cleverly").rglob("*.py"):
    src=p.read_text()
    if "@fits_a_copy" not in src: continue
    mod=importlib.import_module(".".join(p.with_suffix("").parts[1:]))
    for cls in ast.parse(src).body:
        if not isinstance(cls,ast.ClassDef): continue
        for f in cls.body:
            if not isinstance(f,ast.FunctionDef) or not f.decorator_list:
                continue
            if ast.unparse(f.decorator_list[0])!="fits_a_copy": continue
            owner=getattr(mod,cls.name)
            entry=getattr(owner,f.name)
            def run(g):
                with patch.object(s,"settled",side_effect=Hit):
                    if f.name=="refit" and "fits_a_copy" not in g.__code__.co_qualname:
                        return bool({"fit","replay_refusal"} &
                                    set(inspect.unwrap(g).__code__.co_names))
                    try: g(object.__new__(owner),None)
                    except Hit: return True
                    except Exception: return False
                    return False
            print(cls.name,f.name,run(entry),run(entry.__wrapped__))
```

```python
# more.py
import sys
sys.path.insert(0,"tests/unit")
import _learned_rule_support as rules
from cleverly.sensitivity import simulated_confounding,ConfounderStrengthGrid
from cleverly.longitudinal import IPSI
from cleverly.interventions import Incremental
get(374,388)
get(418,424)
for mode in ["ok","method","effect","handoff"]:
    orig=u.own_copy
    def change(x,m):
        if mode=="method" and isinstance(x,TMLEMethod): return x
        if mode=="effect" and isinstance(x,u.IdentifiedEffect): return x
        return orig(x,m)
    with patch.object(u,"own_copy",change),patch.object(
        u,"already_settled",
        (lambda m:nullcontext()) if mode=="handoff" else u.already_settled):
        st,q,kw=_rule_question(RandomForestRegressor(
            10,min_samples_leaf=20,random_state=0))
        e=st.identify(q)
        r=e.estimate(**kw)
        print(mode,r.identified_effect is e,
              r.estimator.learned_rule.learner is
              r.identified_effect.functional.interventions[0].learner,
              r.method.models.outcome_learner is kw["outcome_learner"])
        try:
            print(len(simulated_confounding(
                r,estimand=next(iter(r.estimates)),grid=GRID,random_state=3).cells))
        except Exception as exc: print(type(exc).__name__,str(exc)[:100])
for flag in [0,1]:
    with patch.object(s,"_RUNNING",fake if flag else s._RUNNING), \
         patch.object(c,"_clone",wraps=c._clone) as cnt:
        r=IPSI([Incremental(1.),Incremental(2.)],
               **_panel_settings()).fit(PANEL,**NODES)
        print(flag,cnt.call_count,_numbers(r))
```

```python
# last.py
for k in [False,True]:
    with patch.object(u,"own_copy",(lambda x,m:x) if k else u.own_copy):
        v=["Y1","Y"]
        d=LongitudinalTreatment(**(NODES|dict(outcome=v)))
        st=CausalStudy(PANEL.assign(Y1=np.where(PANEL.C1==1,0,np.nan)),design=d)
        v.pop()
        print(k,st.design.outcome)
r=fit(RandomForestRegressor(5,random_state=np.random.RandomState(4)))
def report(): return refute(r,n_replicates=3,random_state=2)
a=report()
with patch.object(s,"already_settled",lambda m:nullcontext()): b=report()
print([(x.name,x.values==y.values,x.standard_errors==y.standard_errors)
       for x,y in zip(a.tests,b.tests)])
r=_longitudinal_fit()
memo={}
s.settled(r.estimator,memo)
with s.already_settled(memo):
    for mode in ("normal","extend"):
        orig=s.settled
        with patch.object(s,"settled",
            (lambda e,m:orig(e,memo)) if mode=="extend" else orig):
            n=len(memo)
            r.estimator.refit(r.data,random_state=1,
                              frozen_folds=[Folds(np.arange(300)%2,2)])
            print(mode,n,len(memo))
data=_survival_data()
sur=_survival_estimator([CoxHazard("main")])
sur.cross_fit=True
sur.n_folds=2
p=sur.fit_data(data).estimator._fold_plan
for k in [False,True]:
    with patch.object(s,"_INSTALLED",
                      s._INSTALLED-{"_frozen_plan"} if k else s._INSTALLED):
        kept=sur.refit(data,random_state=0,_frozen_plan=p)
        print(k,kept.estimator._plan_override is p)
```

```python
# final.py
from dataclasses import replace
from cleverly.validation._interpretation import fit_configuration as cfg
r=fit(RandomForestRegressor(5,random_state=np.random.RandomState(4)))
a=refute(r,n_replicates=3,random_state=2)
b=replace(a,tests=(replace(a.tests[0],
    values=tuple(x+1 for x in a.tests[0].values)),*a.tests[1:]))
print(str(a)==str(b),a.tests[0].values,b.tests[0].values)
for mode in [False,True]:
    with patch.object(s,"own_copy",(lambda x,m:x) if mode else s.own_copy):
        l=RandomForestRegressor(5,random_state=1)
        e,r=_point_fit(outcome_learner=l)
        orig=cfg(r,"ate")
        l.set_params(n_estimators=8)
        e.outcome_learner=Ridge()
        print(orig.learners,cfg(r,"ate").learners,
              orig.in_sample_adaptive,cfg(r,"ate").in_sample_adaptive,
              _numbers(r),_refitted(r),_refitted(loads(dumps(r))))
for v in [[1,1],np.array([1,1])]:
    e=CausalStudy(PANEL,design=LongitudinalTreatment(**NODES))
    e=e.identify(RegimeMean(dict(a=v,b=[0,0])))
    r=e.estimate(**_panel_settings())
    try: print(r.identified_effect==e)
    except Exception as x: print(type(x).__name__,str(x))
```

### Execution commands

```bash
both a
python ../b.py
both perf
both bits
python ../grid.py
python ../mut.py
both check
python ../more.py
python ../time.py
both edge
python ../drop.py
both long
both big
both labels
python ../last.py
python ../final.py
exit
```

I used `cat >`, `cat >>`, `sed -i`, `echo >>` and `sed ... | python` for the temporary scripts and their corrected reruns. The corrections included printing bootstrap draws in hexadecimal, inspecting refutation fields directly, using the compatible grid-search wrapper and respecting censoring when constructing the repeated-outcome fixture. No library source was edited.