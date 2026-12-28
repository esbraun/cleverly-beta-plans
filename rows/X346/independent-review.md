# X346 independent review, part A

**Verdict — Request changes.** The ordinary numeric construction paths I probed are fixed, and the unedited estimates agree. The ownership guarantee still has exceptions, and the new score-column copying introduces two regressions.

**1 blocker · 2 major · 2 minor**

## Findings

### 1. Blocker — A prepared study can still follow changes to a caller's array

`src/cleverly/utils/frames.py:214–218`, `src/cleverly/data/causal_data.py:597–598`, `src/cleverly/study.py:7203–7205`

**Input.** Build a `CausalData`, use `dataclasses.replace` to supply a fresh outcome array, and pass that prepared container to `CausalStudy`. Change the original array after constructing the study.

| Measurement | Base | Change |
|---|---:|---:|
| Original ATE | 0.0035715255998381617 | 0.0035715255998381617 |
| ATE after setting treated outcomes to zero | 0.07257456056765113 | 0.07257456056765113 |
| Stored outcome writable | True | False |

The read-only view still shares the caller's storage. The same problem occurs with a directly constructed `KnownMechanism(g, "array")`. Changing `g[0]` from `[0.6, 0.4]` to `[1, 0]` changed the record. `np.shares_memory` returned `True`.

This is a pre-existing escape through prepared data that the new implementation leaves open. It matters because `CausalStudy` explicitly accepts prepared containers and the new architecture invariant promises ownership.

**Confidence — High** for the behavior. The plan explicitly prescribes views in step 5, so the implementation follows that particular instruction. The broader ownership claim is what fails.

**Smallest fix.** Establish an ownership boundary for externally prepared containers, including their nested records, before retaining them in a study. Preserve the cheap view path for internally owned arrays. If direct construction and `dataclasses.replace` are intentionally unsupported, explicitly narrow the guarantee and document that boundary.

### 2. Major — An unrelated Arrow-backed pandas column can prevent study construction

`src/cleverly/utils/frames.py:248–252,265–266`

**Input.** A valid pandas frame with numeric study columns, an unused `float64[pyarrow]` score column and `frame.attrs["fn"] = lambda: 1`.

- Base constructed the study and retained score `0.4253944258208237`.
- Change raised `_pickle.PicklingError: Can't pickle <function <lambda> ...>`.

The code pickles a pandas Series, which carries frame metadata. Consequently, the ability to build a study now depends on whether unrelated metadata can be pickled.

**Confidence — High.**

**Smallest fix.** Copy the Arrow extension array's storage independently of the pandas Series metadata. Add a construction regression test with unpickleable `attrs`.

### 3. Major — A tiny Arrow slice can copy its entire parent buffer

`src/cleverly/utils/frames.py:262,265–266`, `src/cleverly/study.py:9832–9836`

**Input.** A 120-row Arrow table whose unused score is `pa.array(np.arange(2_000_000, dtype=float)).slice(0, 120)`.

The logical score occupies **960 bytes**.

| Measurement | Base | Change |
|---|---:|---:|
| Retained score buffer | 16,000,000 B | 16,000,000 B |
| Peak traced allocation during construction | 14,598 B | 56,014,850 B |
| Construction time | 3.23 ms | 189.44 ms |

The change successfully detaches the score from its caller, but serializes and retains the full underlying buffer. The new study documentation's statement about avoiding retention of the whole block is misleading for sliced Arrow inputs. Memory cost can depend on the size of the originating dataset even when the selected study is tiny.

**Confidence — High.** The timing is a single observation. The buffer sizes are directly measured.

**Smallest fix.** Materialize the logical Arrow slice into compact independent buffers before retaining it. Add a regression that checks the resulting buffer size for a small slice of a large numeric column.

### 4. Minor — The writing-learner regression test passes without the fix

`tests/unit/test_data_ownership.py:409–431`

**Input.** The added `_Centres` outcome learner, with the test's logistic treatment learner and `cross_fit=False`.

| Maximum absolute change in study covariates | Base | Change |
|---|---:|---:|
| Added outcome-learner probe | 0.0 | 0.0 |
| Treatment learner modifying `predict_proba` input | 1.0000000000000002 | 0.0 |

The outcome learner receives a separately assembled design. The new test does not exercise the old writable-covariate failure. A modifying treatment learner does. Its prediction input shared the study's covariates on the base and ceased sharing on the change.

**Confidence — High.**

**Smallest fix.** Use a treatment learner that modifies its prediction input. Keep the existing assertion that the study covariates are unchanged.

The polars object-column compatibility test at lines 400–406 also passes on both versions, appropriately for a compatibility guard.

### 5. Minor — An object-valued survival treatment still contains mutable caller objects

`src/cleverly/survival/data.py:131`, `src/cleverly/survival/engine.py:1100`, `src/cleverly/utils/frames.py:215–218`

**Input.** A pandas treatment column containing zero-dimensional NumPy arrays, constructed with `[np.array(t) for t in A]`. Build `ContinuousSurvivalData.from_frame`, then assign `frame.A.iloc[0][...] = 9`.

The changed container reports:

```text
treatment.flags.writeable = False
treatment[0] = 9.0
```

An object-array copy duplicates the references. The nested arrays remain mutable. The new ownership walker also stops when it encounters an ndarray, so it cannot see these elements.

**Confidence — High** for the container behavior. I did not establish that a complete survival fit accepts these unusual treatment labels, hence the low severity.

**Smallest fix.** Reject mutable, nonscalar treatment labels during construction, or normalize them to independent scalar values.

## What I checked and found sound

| Check | Result |
|---|---|
| Ordinary numeric frame and array ownership | **No finding.** The probed construction paths detached caller storage. |
| Direct writes to ordinary container fields | **No finding.** Item assignment raised `ValueError: assignment destination is read-only`. |
| Replicate records and longitudinal censoring mapping | **No finding.** The tested arrays became read-only and the mapping stopped sharing storage. |
| Library writes broken by the new flags | **No finding** in the inspected changed code and fits. |
| Unedited point and longitudinal estimates | **No finding.** The compared values agreed exactly. |
| Score retention for ordinary numeric layouts | **No finding.** All six tested layouts retained the original score. |

### Estimate comparison

Using the added test's deterministic 120-row fixture, linear outcome regression, logistic treatment regression and seed zero:

| Probe | Base | Change |
|---|---:|---:|
| Original point ATE | 0.0035715255998381617 | 0.0035715255998381617 |
| Second ATE after caller edit | 0.07257456056765113 | 0.0035715255998381617 |
| Refit after caller edit | 0.07257456056765113 | 0.0035715255998381617 |
| Original longitudinal contrast | −0.38961183098822105 | −0.38961183098822105 |
| Longitudinal contrast after caller edit | 49.8273262021992 | −0.38961183098822105 |

Point results were consistent across pandas, single-block pandas, nullable pandas, Arrow-backed pandas, polars and Arrow.

The frame-edit and refit assertions genuinely distinguish the commits. So do the ordinary write-refusal checks, direct array alias checks, longitudinal censoring mapping check and Arrow/polars score-copy checks. The base already copied the ordinary pandas score and the tested covariate matrix.

### Large-\(n\) cost

`CausalData.from_arrays` with 20 float64 covariates, float64 treatment and outcome, single-threaded OpenBLAS:

| Rows | Base time | Change time | Base peak | Change peak | Additional peak |
|---:|---:|---:|---:|---:|---:|
| 100,000 | 37.6 ms | 40.0 ms | 16.91 MB | 18.51 MB | 1.60 MB |
| 500,000 | 185.4 ms | 189.4 ms | 84.51 MB | 92.51 MB | 8.00 MB |

The extra traced allocation is almost exactly **16 bytes per row**, consistent with copying two float64 vectors. The covariate matrix was already independent on the base.

A separate five-repeat matrix-copy probe measured the following medians on the changed checkout:

| Rows × columns | Copy time | Peak allocation |
|---|---:|---:|
| 100,000 × 20 | 1.15 ms | 16.00 MB |
| 500,000 × 20 | 14.85 ms | 80.00 MB |

The plan's estimate of a few milliseconds for a 100,000 × 20 copy is plausible. These are allocation measurements and short timings, not whole-fit resident-memory measurements. The Arrow slice finding is the exception to the otherwise predictable scaling.

## Limits

- I did not run test suites or studies, as requested. I reproduced selected assertions independently. I cannot certify every parameterized test or every capability row.
- I did not verify the largest point-memory-guard cell or its full peak RSS. The diff contains no change to that model.
- I did not establish numerical equivalence for every estimator, survival fit, variance estimator or refutation. My numerical comparisons cover the point and longitudinal examples above.
- I reviewed Part A steps 1–6 only. Learner ownership, design copying and Part B were excluded.
- I treated ordinary writes as the relevant guarantee. Deliberately resetting NumPy write flags was not counted as a defect.

## Reproduction record

**Commits read**

- Library base — `581e1a3acf893c2df80c077c036cae12568ee152`
- Library change — `d28908bc0499f379e84a13eb352cf4df9046b46d`
- Plan and scope — `a4bdad1d1cd570861096f13cd2c362f4eda7b5d7`

**Tools used:** one persistent Bash shell through shell execution and standard-input calls, Git, Python, pip, `cat`, `cd`, `cut`, `df`, `grep`, `head`, `ls`, `nl`, `printf`, `pwd`, `sed`, `stty`, `tail` and shell built-ins. No app, connector, browser or `gh`. No push or post. All working files and downloaded dependencies were under `/dev/shm`.

Python packages used included NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, Narwhals 2.31.0, polars 2.2.0, PyArrow 27.0.0 and cloudpickle.

### Commands, in short form

Repeated inspections and import retries are consolidated below.

```bash
cd /dev/shm
export HOME=/dev/shm TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1
export GIT_TERMINAL_PROMPT=0 HISTFILE=/dev/null
exec bash --norc --noprofile
stty -echo
export GIT_PAGER=cat OPENBLAS_NUM_THREADS=1

b=581e1a3acf893c2df80c077c036cae12568ee152
h=d28908bc0499f379e84a13eb352cf4df9046b46d

git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin claude/project-thread-1csfm8
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q "$h"
git worktree add -q ../base "$b"

cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q a4bdad1d1cd570861096f13cd2c362f4eda7b5d7 \
  -- rows/X346/plan.md rows/X346/scope.md
df -h /dev/shm
pwd
ls

cd /dev/shm/tmle
p=../plans/rows/X346
grep -n '^#' "$p/plan.md"
cat "$p/scope.md"
sed -n '140,166p' "$p/plan.md"

git diff --stat "$b...$h"
git diff -U1 "$b...$h" -- docs src
git diff "$b...$h" -- tests | grep '^+' | grep -v '^+++'
git diff "$b...$h" -- tests/unit/test_{continuous_survival_refute,covariate_frame}.py
git diff --check "$b...$h"
git rev-parse HEAD
git -C ../base rev-parse HEAD

python -c 'import numpy, scipy, pandas, sklearn'
python -m pip list | grep -Ei 'numpy|pandas|arrow|polars|scikit|scipy|pytest'
python -m pip install -q --target ../deps narwhals
python -m pip install -q --target ../deps --no-deps \
  pyarrow polars polars-runtime-32
python -m pip install -q --target /dev/shm/deps cloudpickle
export PYTHONPATH=$PWD/src:/dev/shm/deps
python -c 'import cleverly,polars,pyarrow'
python -c 'import narwhals,polars,pyarrow;print(
 narwhals.__version__,polars.__version__,pyarrow.__version__)'
```

Changed-file inspections, with related `grep` expressions consolidated:

```bash
cd /dev/shm/tmle/src/cleverly
grep -nE 'def |class |np.asarray|np.array|copy\(|to_numpy|cached_property|Record\(|rscales=|groups=|known_mechanism=|replicates=|values|array|levels|treatment' \
  data/{causal_data,known_mechanism,replicates,mediation_data}.py \
  longitudinal/data.py estimators/two_phase.py \
  survival/{data,_longitudinal_data}.py study.py

sed -n '1123,1147p;1190,1215p;2116,2177p;2280,2327p;2370,2422p;2584,2615p;2792,2818p' data/causal_data.py
sed -n '610,632p;650,673p;905,935p;965,980p' data/known_mechanism.py
sed -n '288,351p;890,920p;1060,1088p' data/replicates.py
sed -n '3010,3032p;3098,3111p;3150,3183p;3233,3254p' longitudinal/data.py
sed -n '480,536p;970,1005p' estimators/two_phase.py
sed -n '7150,7210p;7512,7550p' study.py
sed -n '115,154p' survival/data.py
sed -n '1084,1109p;2980,2994p' survival/engine.py
nl -ba utils/frames.py | sed -n '213,230p;244,267p;287,345p'
sed -n '345,358p;383,412p' utils/frames.py

cd /dev/shm/tmle
nl -ba tests/unit/test_data_ownership.py | tail -52
grep -nE 'treatment\[|\.time\[|\.weights\[|\.outcome\[|\.covariates\[' \
  $(git diff --name-only "$b...$h" -- src) |
  grep -E '\] *[-+*/]?=[^=]' | head -40
```

I extracted fixture definitions from the added test diff, without running the test module or importing pytest:

```bash
git diff "$b...$h" -- tests/unit/test_data_ownership.py |
  grep '^+' | grep -v '^+++' | cut -c2- |
  sed -n '
    1,/^def _snapshot/{
      /^def _snapshot/d
      /pytest\|tests.unit/d
      p
    }
    /^LEARNERS/,/^def test_a_second/{
      /^def test_a_second/d
      p
    }
    /^class _Centres/,/^def test_a_learner/{
      /^def test_a_learner/d
      p
    }' > ../fixtures.py

both() {
  for tree in base tmle; do
    echo "$tree"
    PYTHONPATH=/dev/shm/$tree/src:/dev/shm/deps \
      python -Wignore ../"$1".py
  done
}
```

### Probe scripts, in short form

Each script was written with `cat > ../NAME.py <<'PY'` and run with `both NAME`. The fixture extraction above supplies the exact data generators, design, learners and container constructors.

**`check.py` — estimates, edits, learner, pandas metadata and construction cost**

```python
from fixtures import *
from fixtures import _columns, _study, _ate, _Centres
import time, tracemalloc

c = _columns()
def psi(r):
    return [e.psi for e in r.estimates.values()]

for layout, (make, edit) in LAYOUTS.items():
    d = {k:c[k].copy() for k in ("Y","A","W1","W2","M")}
    f = make(d)
    s = _study(f)
    r = _ate(s)
    if layout.startswith("pandas") and layout != "pandas-arrow":
        f.loc[f.A == 1, "Y"] = 0.
        f.loc[:, "M"] = 7.
    else:
        d["Y"][d["A"] == 1] = 0.
        d["M"][:] = 7.
    print(layout, psi(r), psi(_ate(s)),
          psi(r.estimator.refit(r.data)), s._source["M"].to_numpy()[0])

f = pd.DataFrame(c)
x = CONTAINERS["longitudinal-binary"](f)
e = LTMLE(regimens={"always":[1,1],"never":[0,0]},
          reference="never", outcome_learner=LinearRegression(),
          treatment_learner=LogisticRegression(),
          n_folds=1, random_state=0)
print(psi(e.fit(x)))
f.loc[f.A1 == 1, "Y"] = 50.
print(psi(e.fit(x)))

s = _study(pd.DataFrame(c))
w = s.data.covariates.copy()
s.identify(ATE()).estimate(outcome_learner=_Centres(),
    treatment_learner=LogisticRegression(), cross_fit=False, random_state=0)
print(np.max(abs(w-s.data.covariates)))

f = pd.DataFrame(c)
f["M"] = pd.Series(c["M"], dtype="float64[pyarrow]")
f.attrs["fn"] = lambda: 1
try:
    print(_study(f)._source.M.iloc[0])
except Exception as ex:
    print(type(ex), ex)

for n in (100000,500000):
    g = np.random.default_rng(5)
    w = g.normal(size=(n,20))
    a = g.integers(2,size=n).astype(float)
    y = g.normal(size=n)
    tracemalloc.start()
    t = time.perf_counter()
    x = CausalData.from_arrays(y,a,w)
    print(n,time.perf_counter()-t,tracemalloc.get_traced_memory(),
          np.shares_memory(x.covariates,w))
    tracemalloc.stop()
```

The initial `both check` used the fixture's `edit(f,d)` on every column. That produced the expected base failure `KeyError: arm 7.0 is not one of [0.0, 1.0]`. I replaced that edit with the outcome-and-score-only edit above using `sed -i` and repeated `both check` to obtain comparable estimates.

**`extra.py` — modifying treatment learner, aliases, Arrow slice and mutable labels**

```python
from fixtures import *
from fixtures import _columns, _study
from cleverly.data.known_mechanism import KnownMechanism
import time, tracemalloc

c = _columns()
class Changes(LogisticRegression):
    def fit(self,X,y,**kw):
        print(X.flags.writeable,np.shares_memory(X,s.data.covariates))
        X -= 1
        return super().fit(X,y,**kw)
    def predict_proba(self,X):
        print(X.flags.writeable,np.shares_memory(X,s.data.covariates))
        X -= 1
        return super().predict_proba(X)

s = _study(pd.DataFrame(c))
w = s.data.covariates.copy()
s.identify(ATE()).estimate(outcome_learner=LinearRegression(),
    treatment_learner=Changes(),cross_fit=False,random_state=0)
print(np.max(abs(w-s.data.covariates)))

g = np.column_stack((c["g0"],c["g1"]))
k = KnownMechanism(g,"array")
g[0] = [1,0]
print(k.values[0],np.shares_memory(k.values,g))
a = c["Y"].copy()
x = dataclasses.replace(s.data,outcome=a)
a[:] = 1
print(x.outcome[0],x.outcome.flags.writeable)

for size in (120,2000000):
    f = pa.table({**{k:c[k] for k in ("Y","A","W1","W2")},
        "M":pa.array(np.arange(size,dtype=float)).slice(0,120)})
    tracemalloc.start()
    t = time.perf_counter()
    s = _study(f)
    print(size,time.perf_counter()-t,tracemalloc.get_traced_memory(),
          s._source["M"].chunk(0).buffers()[1].size)
    tracemalloc.stop()

f = pd.DataFrame(c)
f["A"] = [np.array(t) for t in c["A"]]
x = CONTAINERS["exact-times"](f)
f.A.iloc[0][...] = 9
print(x.treatment[0],x.treatment.flags.writeable)
```

**`last.py` — prepared-data estimate, write refusal and copy cost**

```python
from fixtures import *
from fixtures import _columns, _study, _ate
import time, tracemalloc

c = _columns()
f = pd.DataFrame(c)
y = c["Y"].copy()
x = dataclasses.replace(_study(f).data,outcome=y)
s = _study(x)
print(_ate(s).estimates["ate"].psi)
y[c["A"] == 1] = 0.
print(_ate(s).estimates["ate"].psi)

w = np.column_stack([c["W1"],c["W2"]])
d = CausalData.from_arrays(c["Y"],c["A"],w)
for a,b in [(c["Y"],d.outcome),(c["A"],d.treatment),(w,d.covariates)]:
    print(np.shares_memory(a,b),b.flags.writeable)
    try:
        b[...] = b
    except ValueError as ex:
        print(ex)

for n in (100000,500000):
    w = np.random.default_rng(1).normal(size=(n,20))
    w.flags.writeable = False
    times = []
    for i in range(5):
        tracemalloc.start()
        t = time.perf_counter()
        v = w.copy()
        times.append(time.perf_counter()-t)
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        del v
    print(n,np.median(times),peak)
```

**`roles.py` — container fields, censoring, replicates and polars compatibility**

```python
from fixtures import *
from fixtures import _study, _columns

c = _columns()
f = pd.DataFrame(c)
label = object()
p = pl.DataFrame({k:c[k] for k in ("Y","A","W1","W2")}).with_columns(
    pl.Series("label",[label]*120,dtype=pl.Object))
print(_study(p)._source["label"][0] is label)

for name in ("point-plain","mediation","longitudinal",
             "exact-times","exact-times-longitudinal"):
    x = CONTAINERS[name](f)
    print(name,[k for k,v in vars(x).items()
                if isinstance(v,np.ndarray) and v.flags.writeable])

x = dataclasses.replace(CONTAINERS["longitudinal"](f),
                        known_mechanisms=None,weights=np.ones(120))
k = x.with_known_mechanisms(
    treatment_probabilities={"A1":{1:c["g1"],0:c["g0"]}},
    censoring_probabilities={"C1":c["r1"]}).known_mechanisms
print(np.shares_memory(c["r1"],k.censoring[0]),
      k.censoring[0].flags.writeable)

for r in range(3):
    f["rep"+str(r)] = np.where(c["id"]%3 == r,0.,1.5)
rw = CausalData.from_frame(f,outcome="Y",treatment="A",
    covariates=["W1"],weights="wt",
    replicates=ReplicateDesign(columns=("rep0","rep1","rep2"),
                               type="JK1",combined=False)).replicates
print(rw.multipliers.flags.writeable,rw.groups.flags.writeable,
      rw.rscales.flags.writeable)
```

Final execution sequence:

```bash
both check
# Narrowed the initial edit with sed -i, as described above.
both check
both extra
both last
both roles
exit
```