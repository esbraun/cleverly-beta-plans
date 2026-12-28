# cleverly-tmle PR 1338 independent review

**Verdict — Request changes.** A real regimen Riesz fit loses a previously successful sensitivity analysis. The stated scope also misses changes to other outcome constructors.

**Counts — 1 blocker, 1 major, 3 minor.**

## Findings

### 1. Blocker — A successful sensitivity analysis becomes unavailable

`src/cleverly/sensitivity/simulated_confounding.py:2188`

**Input.** A two-node binary-treatment panel, Gaussian outcome, no later covariates, `riesz_tmle`, `AnalyticRepresenter()`, weighted submodel, two folds, and declared outcome bounds. The reproduction is below.

The fitted object reports `fitted_method="riesz_tmle"`, `config.estimator="tmle"` and stores a `RieszLTMLE` estimator.

| Result | Merge base | Head |
|---|---|---|
| Original estimate | −2.000484219230214 | −2.000484219230214 |
| 95% interval | [−2.297100, −1.701439] | Identical |
| Support | experimental | experimental |
| Sensitivity surface | Four successful cells | `CapabilityError` |

The base returned these four estimates:

```text
-2.000484219230214
-1.0320372775814013
-1.511796584393783
-0.7931449361689968
```

Head raises:

```text
simulated confounding perturbs the treatment and outcome laws a TMLE
or LTMLE fit replays, and its adapter to a Riesz fit is not built.
```

Moving `Z` from baseline to the second visit also demonstrates the precedence change. The base gives the specific later-covariate refusal. Head gives the generic Riesz refusal.

The capability check already returned `IMPLEMENTATION_GAP` on both commits. The old execution path disagreed with it. Successful execution alone does not establish that the old surface was statistically valid.

**Confidence — High.**

**Smallest fix.** If refusing all Riesz replays is intentional, retain the guard, explicitly document the loss of previously executable surfaces, and add a regression test using a real successful base fit. Resolve the claim that only refusal wording changes before merging. If preserving execution is required, establish the validity of the replay before exempting it.

### 2. Major — The Gaussian validation change reaches unrelated outcome models

`src/cleverly/validation/outcome_processes.py:792`

**Input.** `effect=np.array([1.])` passed to either `BernoulliAdjustmentOutcome` or `LogisticHazardOutcome`.

| Constructor | Merge base | Head |
|---|---|---|
| `BernoulliAdjustmentOutcome` | Accepted `[1.]` | `TypeError` |
| `LogisticHazardOutcome` | Accepted `[1.]` | `TypeError` |

For a two-element array, both constructors change from `ValueError` to `TypeError`.

The new condition lives in shared `_finite`. It also reaches other parameters, including intercepts, adjustment scales and history effects. The stated Gaussian-only change understates its scope.

These inputs violate the declared scalar type, so I found no evidence of a changed valid numerical estimate. The additional public behavior changes are independently reproducible.

**Confidence — High.**

**Smallest fix.** Put the new scalar check in `GaussianAdjustmentOutcome.__post_init__` and leave shared `_finite` unchanged. Alternatively, declare the broader validation change and cover every affected constructor.

### 3. Minor — A zero-dimensional array bypasses the new refusal

`src/cleverly/validation/outcome_processes.py:792`

**Input.**

```python
v = np.array(1.)
model = GaussianAdjustmentOutcome(effect=v)
print(model.known_effect)
v[...] = np.nan
print(model.known_effect)
```

Both commits print:

```text
1.0
nan
```

`np.ndim(v) == 0` admits a mutable ndarray. It can therefore invalidate the finite-effect check after construction.

**Confidence — High.**

**Smallest fix.** Reject `isinstance(value, np.ndarray)` explicitly if all arrays must be refused. If zero-dimensional arrays are intended scalar inputs, convert them to an immutable float and document that exception.

### 4. Minor — Equal folds can hold out different rows

`src/cleverly/learners/crossfit.py:427`

**Input.**

```python
a = Folds(np.array([0, 1, 0]), 2)
b = Folds(np.ma.array([0, 1, 0], mask=[1, 0, 0]), 2)
```

Both constructors accept their assignments.

| Probe | Merge base | Head |
|---|---|---|
| `a == b` | `ValueError` | `True` |
| `a.test_index(0)` | `[0 2]` | `[0 2]` |
| `b.test_index(0)` | `[2]` | `[2]` |

`np.array_equal` discards the mask for this comparison. Fold iteration and `test_index` retain its effect.

A Python list likewise passes construction and compares equal to the corresponding ndarray on head, while `test_index(0)` returns `[]`. Lists are outside the annotated ndarray contract, so the masked-array example is the stronger witness.

**Confidence — High.**

**Smallest fix.** Reject masked assignments containing masked entries, then store the validated ordinary integer ndarray in `__post_init__`. Equality and iteration should operate on the same representation.

### 5. Minor — Direct warning helpers still miss the caller

`src/cleverly/data/weighting.py:477,587,606`

**Input.** A 400-row weight vector with ten weights of 30 and the remaining 390 weights of 1. Call the exported `warn_if_counts(w, "w")` and `warn_if_concentrated(w, "w")` directly.

Both commits report:

```text
WeightingWarning sys 1
WeightingWarning sys 1
```

The improved constructor routes all worked. The direct helpers retain their fixed default `stacklevel=3`. The concentration-warning docstring also still says `_prepare_weights` passes `4`.

This is a pre-existing limitation of the direct route, relevant to the claim that every route names the user's line.

**Confidence — High.**

**Smallest fix.** Resolve the default stack level dynamically inside both emitters when the caller supplies no explicit level. Update the stale docstring.

## What passed

- **Ordinary longitudinal fits — no finding.** The new fit-wide function stops after the longitudinal rule. The previous validator already performed that same rule before request-specific validation. I found no additional non-Riesz refusal.
- **Ordinary fold equality, hashing, caching and pickling — no finding.** Equal copied assignments, different integer dtypes, unequal values, unequal lengths, ignored origins, and pickle round trips behaved correctly on head. `hash` and `functools.cache` still raise `TypeError: unhashable type: 'numpy.ndarray'` on both. The assessment cache independently distinguishes origins and preserves exact keys across pickle round trips. It already refuses masked arrays.
- **Constructor and fit warning locations — no finding.** Both warning categories identified the correct external line through `from_arrays`, point and longitudinal `from_frame`, `from_long_panel`, `from_time_to_event`, `TMLE.fit`, `LTMLE.fit` and longitudinal `CausalStudy`.
- **Removed helpers on head — no finding.** The base did use `_bound_label` in `tests/unit/test_cde_diagnostics.py:385` and `tests/unit/test_sensitivity_multi_arm.py:783`. Both head tests now check the public full summary, including the factor-specific bounds. I found no remaining repository caller of either removed helper in the searched source, tests, studies or documentation. `describe` was explicitly exported on the base, so external use cannot be ruled out.

The ordinary longitudinal comparison returned exactly the same four cells on both commits:

```text
-1.9845768410195652
-1.0928335400589966
-1.5027461377679432
-0.8594812454125951
```

Its original interval was `[-2.2664872792857245, -1.7004946569189128]`, with support `experimental` on both.

## Limits

I did not run suites or studies, independently validate the statistical interpretation of the old Riesz sensitivity surface, or exhaust every possible wrapper and third-party array subclass.

The unrestricted `git grep` was still downloading compressed study artifacts after several gigabytes. I stopped that redundant search after completing the searches over all tracked files excluding `.gz` and `.parquet`, including the omitted study code and documentation. I did not inspect compressed data payloads for references.

## Commits

- Base `e5b8b2c150a38a60751e254287242d42d00a8319`
- Head `686cc56a1106ef8a4b5fec9048459832761c1201`

## Reproduction

These are shortened versions of the probes I ran against both worktrees. The shared setup below replaces repeated imports and file-loading boilerplate.

### Fold and outcome probes

```python
import numpy as np, pickle, functools
from cleverly.learners.crossfit import Folds, FoldOrigin
from cleverly._assessment_cache import exact_key
from cleverly.validation.outcome_processes import (
    GaussianAdjustmentOutcome as G,
    BernoulliAdjustmentOutcome as B,
    LogisticHazardOutcome as H,
)

def probe(fn):
    try:
        print(fn())
    except Exception as exc:
        print(type(exc).__name__, str(exc)[:100])

a = Folds(np.array([0, 1, 0]), 2)
for b in [
    Folds(np.array([0, 1, 0], dtype=np.int32), 2),
    Folds(np.array([1, 0, 1]), 2),
    Folds(np.array([0, 1]), 2),
    Folds(a.assignment.copy(), 2, FoldOrigin("g", "s", 2, 3)),
    pickle.loads(pickle.dumps(a)),
    Folds(np.ma.array([0, 1, 0], mask=[1, 0, 0]), 2),
    Folds([0, 1, 0], 2),
]:
    probe(lambda: (a == b, a != b))
    probe(lambda: exact_key(a) == exact_key(b))
    print(a.test_index(0), b.test_index(0))

probe(lambda: a == None)
probe(lambda: hash(a))
probe(lambda: functools.cache(id)(a))

for cls in G, B, H:
    for value in (lambda: 1, np.array(1.), np.array([1.]),
                  np.array([1., 2.]), np.nan, 1.):
        probe(lambda: cls(effect=value).effect)

v = np.array(1.)
model = G(effect=v)
print(model.known_effect)
v[...] = np.nan
print(model.known_effect)
```

### Shared fit setup

```python
import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast
from cleverly.estimators import TMLE
from cleverly.longitudinal import LTMLE
from cleverly.longitudinal.data import LongitudinalData
from cleverly.data.causal_data import CausalData
from cleverly.riesz import AnalyticRepresenter
from cleverly.sensitivity import simulated_confounding, ConfounderStrengthGrid
from cleverly.sensitivity._simulated_confounding_request import (
    simulated_confounding_refusal,
)

r = np.random.default_rng(7)
n = 400
x, z, e = r.normal(size=(3, n))
a, b = r.integers(2, size=(2, n))
w = np.ones(n)
w[:10] = 30
d = pd.DataFrame(dict(X=x, Z=z, A=a, B=b, Y=x+a+b+e, w=w))

p = dict(outcome="Y", treatment="A", covariates=["X"], weights="w")
l = dict(outcome="Y", treatment=["A", "B"],
         baseline=["X", "Z"], time_varying=[[], []])
later = dict(l, baseline=["X"], time_varying=[[], ["Z"]])
m = dict(always=1, never=0)
o = dict(n_folds=1, random_state=3, simultaneous=False,
         outcome_learner=LinearRegression(),
         treatment_learner=LogisticRegression())
k = "ate_regimen[never vs always]"
g = ConfounderStrengthGrid(
    treatment={"A": (0., .2), "B": (0., .3)}, outcome=(0.,))
```

### Sensitivity, interval and support probes

```python
def check(h):
    q = h[k]
    print(h.fitted_method, h.config.estimator, type(h.estimator).__name__)
    print(q.psi, q.ci, q.support.label)
    print(simulated_confounding_refusal(h, k))
    try:
        s = simulated_confounding(h, k, grid=g, random_state=4)
        print([c.estimate for c in s.cells])
    except Exception as exc:
        print(type(exc).__name__, str(exc)[:220])

for design in (l, later):
    check(LTMLE(m, **o).fit(d, **design))

ro = dict(o, n_folds=2, q_bounds=(-10, 10))
for design in (l, later):
    t = CausalStudy(d, design=LongitudinalTreatment(**design))
    t = t.identify(RegimeContrast(m, reference="always"))
    check(t.estimate("riesz_tmle", representer=AnalyticRepresenter(),
                     submodel="weighted", **ro))
```

### Warning and removal probes

```python
from cleverly.data.weighting import warn_if_counts, warn_if_concentrated
from cleverly.estimators import direct_effect
from cleverly.sensitivity.positivity import PositivityReport

print(getattr(direct_effect, "describe", lambda *_: "absent")(1, "Z"))
print(hasattr(PositivityReport, "_bound_label"))

long = pd.concat([
    d.assign(i=np.arange(n), t=1, Y=np.nan),
    d.assign(i=np.arange(n), t=2, A=b)
], ignore_index=True)

with warnings.catch_warnings(record=True) as ws:
    warnings.simplefilter("always")
    CausalData.from_arrays(d.Y, a, x[:, None], weights=w)
    CausalData.from_frame(d, **p)
    LongitudinalData.from_frame(d, **l, weights="w")
    LTMLE(m, **o).fit(d, **l, weights="w")
    CausalStudy(d, design=LongitudinalTreatment(**l, weights="w")).identify(
        RegimeContrast(m, reference="always"))
    LongitudinalData.from_long_panel(
        long, unit="i", time="t", treatment="A",
        baseline=["X"], outcome="Y", weights="w")
    LongitudinalData.from_time_to_event(
        d.assign(T=a+b+1, E=b), time="T", event="E",
        treatment="A", baseline=["X"], weights="w")
    TMLE(cross_fit=False, outcome_learner=LinearRegression(),
         treatment_learner=LogisticRegression(), random_state=3).fit(d, **p)
    warn_if_counts(w, "w")
    warn_if_concentrated(w, "w")
    for i in ws:
        print(i.category.__name__, i.filename.split("/")[-1], i.lineno)
```

### Command and tool inventory

One persistent Bash shell, opened through the shell execution tool and continued through standard input. No apps, connectors, browser, `gh`, test runner or study runner. No pushes or posts.

The command list below consolidates repeated searches, output slicing and polling. All temporary scripts, dependencies, logs and worktrees were under `/dev/shm`.

```bash
bash --noprofile --norc
unset HISTFILE
export TMPDIR=/dev/shm HOME=/dev/shm PYTHONDONTWRITEBYTECODE=1
export GIT_PAGER=cat OPENBLAS_NUM_THREADS=1
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin refs/pull/1338/head
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 686cc56a1106ef8a4b5fec9048459832761c1201
B=e5b8b2c150a38a60751e254287242d42d00a8319
pwd
git rev-parse HEAD
git worktree add -q --detach ../base "$B"
git diff "$B"...HEAD -- src
git status --short

python -V
python -c 'import numpy, sklearn, pandas'
python -c 'import sklearn; print(sklearn.__version__); import cloudpickle'
PYTHONPATH=src python -c 'import cleverly'
grep -A16 '^dependencies' pyproject.toml
python -m pip install -q --target ../deps narwhals
python -m pip install -q --target ../deps cloudpickle
export PYTHONPATH=src:/dev/shm/deps
export RIPGREP_CONFIG_PATH=/dev/null
export PYTHONWARNINGS=ignore

C=src/cleverly
S=$C/sensitivity
R=$S/_simulated_confounding_request.py
L=$S/_simulated_confounding_longitudinal.py

rg -n '_fit_wide_refusal|_refuse_longitudinal|_refuse_riesz' "$R"
rg -n 'def |refusal|raise |refit|estimator' "$L"
rg -n 'simulated_confounding|riesz_tmle' tests/unit
rg -n 'simulated_refusal|is_riesz' "$C/riesz/assessment.py"
rg -n 'RieszLTMLE|refit|fitted_method' "$C/riesz/longitudinal.py"
rg -n 'folds|assignment|Folds|SplitPlan|random_partition' \
  "$C/learners/crossfit.py"
rg -n 'folds?\s*(!=|==)|(!=|==).*\.folds?\b|hash\(.*folds?' src
rg -n 'array_equal\(.*assignment|class .*\(Folds\)|folds: Folds' src
rg -n 'fold|hash|key|fingerprint' "$C/_assessment_cache.py"
rg -n '_finite\(|effect|class ' "$C/validation/outcome_processes.py"
rg -n 'warn_if_counts|warn_if_concentrated|_prepare_weights' src
rg -n 'stacklevel|def warn|warnings.warn' "$C/_warnings.py"
rg -n '_user_stacklevel' "$C/_cost_check.py"
rg -n 'from_frame|from_arrays|from_long_panel|from_time_to_event|_build' \
  "$C/data/causal_data.py" "$C/longitudinal/data.py"
rg -n 'refit|support|interval|ci_' "$C/longitudinal/estimator.py"
rg -n 'ParameterEstimate|ci_lower|ci_upper|def ci' "$C/inference/influence.py"
rg -n 'PointTreatment|prepare|adjustment|cached_property' "$C/study.py"
rg -n 'def fit|learner|cross_fit|describe' "$C/estimators/tmle.py"
rg -n 'direct_effect import|import direct_effect|_bound_label' src tests docs
rg -n 'factor by factor|_bound_label|nuisance_bound' \
  tests/unit/test_cde_diagnostics.py tests/unit/test_sensitivity_multi_arm.py

pattern='_bound_label|direct_effect import|import direct_effect|direct_effect.*describe|describe.*direct_effect'
git grep -nE '_bound_label|direct_effect.*describe|describe.*direct_effect|direct_effect import \*' \
  HEAD > ../hits 2> ../err &
git grep -nE "$pattern" HEAD -- '*.py' '*.md' '*.rst' '*.R' \
  '*.ipynb' '*.txt' '*.qmd' > ../textrefs
git grep -nE "$pattern" HEAD -- . ':!*.gz' ':!*.parquet' \
  ':!*.csv' ':!*.json*' ':!*.log' | diff - ../textrefs
git grep -nE "$pattern" HEAD -- . ':!*.gz' ':!*.parquet' \
  2> ../log | diff - ../textrefs
git grep -nE "$pattern" "$B" -- src tests/unit docs
git grep -nE 'direct_effect\.describe|_bound_label|direct_effect import describe' \
  "$B" -- '*.py' '*.md' '*.rst' '*.R' '*.ipynb' '*.txt' '*.qmd'
git grep -n 'direct_effect' HEAD -- 'tests/canonical/*.py' 'tests/canonical/*.md'
git grep -nE 'folds[ ]*(==|!=)|(==|!=) .*\.folds\b' HEAD -- 'tests/canonical/*.py'
git grep -nE '(^|[^[:alnum:]_])describe\(' HEAD -- '*.py'
git show "$B":tests/unit/test_cde_diagnostics.py
git show "$B":tests/unit/test_sensitivity_multi_arm.py
git ls-tree -r --name-only HEAD
git ls-tree -r --name-only HEAD tests/canonical

# Source excerpts and probe creation, with scripts reproduced above.
sed -n '...' <source-file>
cat > ../p.py
cat > ../fit.py
cat > ../extra.py
cat > ../routes.py
cat > ../ci.py
sed -i '...' ../fit.py
sed -i '...' ../extra.py
sed -i '...' ../routes.py

both() {
  for d in ../base .; do
    echo "$d"
    PYTHONPATH="$d/src:/dev/shm/deps" python "../$1.py"
  done
}
both p
both fit
both extra
both routes
both ci

# Shell inspection, formatting, resource checks and background-job cleanup.
which rg
stty -echo
df -h /dev/shm
du -sh .git/objects
git count-objects -v
jobs -l
ps -eo pid,ppid,comm
wc -l ../hits ../textrefs
cat ../textrefs
head ../hits
tail -c 300 ../err
# Additional output filters used: grep, head, tail, cut, awk, sort, uniq.
# Polling used kill -0 and sleep. Stopped only the unfinished full grep.
kill 887 856 855 854 840
wait 840
git status --short
```

The initial fit attempts also established that cross-fitted Gaussian LTMLE requires declared outcome bounds and that an enabled one-fold study fit is refused. The successful comparison uses in-sample ordinary LTMLE and two-fold Riesz with `q_bounds=(-10, 10)`, consistently across both commits.