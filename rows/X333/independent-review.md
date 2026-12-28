# X333 independent review, first part

**Verdict — Hold for corrections to R5.** The bootstrap can both publish an interval that should be withheld and withhold one for failures outside the specified rule.

**1 blocker · 1 major · 3 minor findings**

## Findings

### 1. Blocker — Stratified conditional effects undercount unidentified bootstrap replicates

**Location** — `src/cleverly/estimators/_strata.py:563–566`, `src/cleverly/inference/bootstrap.py:941–944`

**Input** — A realistic small subgroup example. Take 300 observations, two baseline strata, one person with a rare binary modifier in each stratum, and a difference-scale conditional effect. Fit in sample with 60 bootstrap replicates.

The within-stratum Gram check still raises ordinary `DataError`. The new `type(error).from_refusal(...)` preserves that ordinary type. Consequently, the bootstrap treats these rank failures like unrelated learner failures.

| Observed result | Head | With the exception type corrected |
|---|---:|---:|
| Requested | 60 | 60 |
| Failed | 37 | 37 |
| `n_unidentified` | 12 | 37 |
| Usable | 23 | 23 |
| Marginal intercept CI | [1.015388, 1.487973] | [NaN, NaN] |

I traced all 25 additional failures to `check_stratified_projection_rank`. Changing only their exception type withheld all six coefficients' bootstrap intervals.

The original marginal intercept supplies inference. Its identity contrast also returned **[1.015388, 1.487973]**. Thus this affects an actual reported interval and a derived estimate, beyond the diagnostic ranges of thin coefficients.

The bootstrap summary gave no withholding reason. The exported results likewise had no R5 reason.

This also contradicts `progress.md:23–25`, which says the within-stratum Gram check counts toward R5.

**Confidence — High.**

**Smallest fix** — Pass `error=_UnidentifiedProjectionError` to `check_projection_rank` at `_strata.py:563`. Add this stratified regression case, including the marginal intercept, its contrast and the exported reason.

### 2. Major — A singular fold diagnostic is counted as an unidentified targeting update

**Location** — `src/cleverly/msm.py:1331–1338,1684–1703`, `src/cleverly/estimators/tmle.py:9872,11189`, `src/cleverly/inference/bootstrap.py:941–960`

**Input** — An additive MSM with terms `(1, A, V)`, 300 observations, five folds, one row with the binary feature in each original fold, fold targeting, 60 bootstrap replicates. This is a plausible rare-feature analysis. No unusual scaling is involved.

| Observed output | Value |
|---|---:|
| Failed replicates | 53/60 |
| `n_unidentified` | 53 |
| Failures from `MSMSet.subset` during fold estimation | 53 |
| Failures from R2 or R3 | 0 |
| Feature rows in each failed full resample | 2–10 |
| Feature rows in the failing diagnostic fold | 0 |
| Bootstrap CI for `msm[one]` | [NaN, NaN] |

The additive update in a fold with `V=0` throughout has unique predictions on that fold. Its own projection coefficient is singular. The replicate passed the targeting preflight and failed later while computing the fold report.

`MSMSet._check_rank()` now raises the counted exception for **every** constructed MSM set, including these diagnostic subsets. R5 consequently attributes the losses to unidentified working-model estimates and withholds the interval.

Rev 6 specifies R2, R3 and the shipped **whole-sample** rank check as the counted failures.

I am not asking for R1 or R4 here. Leaving these replicates failed is consistent with the unfinished work. Classifying those failures as R5 losses is the separate defect.

**Confidence — High.**

**Smallest fix** — Limit the counted exception to the intended projection prechecks, or translate it back to ordinary `DataError` specifically at the diagnostic fold-subset boundary. Preserve the existing failure until R4 is implemented. Add an additive-model regression test distinguishing these counts.

### 3. Minor — The documentation overstates coding invariance

**Location** — `docs/technical-reference/msm-projections.md:530–538`, `tests/unit/test_projection_fold_rank.py:246–255`

**Input** — The new test's own three-arm example, with 24 rare-feature rows distributed equally over all three arms. Fit `DRTMLE` with the difference projection comparing arms 1 and 0.

The slopes converted back to the original feature increment were:

| Coding | Base | Head |
|---|---:|---:|
| 0/1 | 1.2468766508 | 1.2468766508 |
| 1/0 | 1.2468766508 | 1.2468766508 |
| 37.2/41.9 | 1.2469127305 | 1.2469127305 |

The relative difference is approximately **2.89 × 10⁻⁵**. The test deliberately excludes the third coding for DRTMLE and performs no coding comparison for CTMLE.

The new documentation says the tests establish that admitted fits do not depend on modifier coding. The actual test and `progress.md:43–45` acknowledge a narrower result.

I also found a more extreme numerical limitation with a deliberately contrived weight. With 20 rare controls, one rare treated observation of weight `10⁻¹²`, all other weights one, and constant initial outcome predictions, the admitted MSM interaction was −0.111777 at coding 0/1 and −0.472864 at 37.2/41.9. The estimate already carried `few_deciding_units_plugin`. This is a conditioning limitation of the existing solver, not evidence of a new ordinary-scale regression.

**Confidence — High.**

**Smallest fix** — State that the check excludes structurally unidentified updates, subject to its numerical tolerances. Qualify the coding comparisons by estimator and solver. Retain the acknowledged DRTMLE limitation in the public documentation.

### 4. Minor — Any string returned by a bootstrap callback counts as a rank failure

**Location** — `src/cleverly/inference/bootstrap.py:110–112,936–960`

**Input** — A custom `run_bootstrap` callback accidentally returns `"oops"` on three draws and valid estimate/error mappings on two.

Observed output:

```text
3 of 5 bootstrap replicates failed and were dropped;
in 3 of them the resample did not identify the working model's terms
n_unidentified = 3
ci = (nan, nan)
```

No rank check ran. The callback violated the return contract. The new `isinstance(row, str)` handling silently turned that programming error into a statistical explanation and triggered R5.

The nearby comment explicitly says contract violations should remain programming errors.

**Confidence — High.**

**Smallest fix** — Return a private, serialization-safe sentinel type for the caught exception. Reject other non-mapping callback results through the normal contract error.

### 5. Minor — The span refusal can name an empty list of terms

**Location** — `src/cleverly/estimators/_projection_rank.py:104–108,323–326`

**Input** — A deliberately near-boundary numerical example. Fit thirty identical rows `[1, 1]`, then predict `[1, 1.0000023]`.

```text
unidentified_update(...) = (0, ())
```

The residual's Euclidean norm exceeds `10⁻⁶`, while each individual coordinate is below `10⁻⁶`. The refusal therefore reports `do not identify the terms []`.

For comparison, a difference of `1.8 × 10⁻⁶` passed and one of `3 × 10⁻⁶` named both terms.

This requires contrived proximity to the tolerance. The refusal itself follows the documented norm rule.

**Confidence — High.**

**Smallest fix** — Normalize the failing residual direction before selecting its contributing terms, or always include its largest absolute coordinate.

## Checks with no finding

| Check | Result |
|---|---|
| Exactly 100 unidentified of 200 | **No finding.** SE 29.011492 and CI [2.475, 96.525] on the artificial sequence 0–99. |
| Exactly 101 unidentified of 200 | **No finding.** NaN SE and both NaN limits. |
| Mixed ordinary failures | **No finding.** Two rank errors and three learner errors in seven draws gave `n_failed=5`, `n_unidentified=2`, with no R5 withholding. |
| Every draw unidentified | **No finding.** Raised an error explicitly stating that no resample identified the terms. |
| Correctly counted rare interaction | **No finding.** Head counted 37/60 and withheld all four coefficients. Base lost 12 and returned [0.956584, 1.431564] for `msm[a]`. |
| Summary and frame when correctly withheld | **No finding.** The fitted summary and identity contrast explained withholding. `to_frame()` contained missing bootstrap SE and limits, including diagnostic range columns. |
| Derived bootstrap after correct withholding | **No finding.** The derived summary retained the missing limits and reason. Finding 1 occurs upstream of this propagation. |
| Bands and bootstrap plots | **No finding.** `bootstrap_band` raised `DataError` and the plot raised `ValueError`, both with the withholding explanation. |
| Descriptive bootstrap SD | **No finding.** The replicate table intentionally describes surviving draws. Its SD is distinct from the withheld inferential SE. |
| Ordinary-scale span rule | **No finding.** The row-space criterion is mathematically appropriate for the stated finite-minimizer problem. I found no ordinary-scale counterexample to the criterion itself. |
| R3 | **No finding.** All three codings of a modifier supported only by zero-weight rows were refused. Base produced two singular-matrix errors and an arbitrary numeric coefficient of 0.0264191. |
| Replicate weights and jackknife | **No finding.** A joint working-model refit cannot supply its coefficient vector when a required update fails identification. Failing the refit as a whole is consistent with this policy. |
| R6 | **No finding.** Both alternations changed their convergence calculation as intended. |

### Replicate refits and jackknife

I used 40 clusters of ten observations, with eight clusters carrying the modifier and only cluster 0 carrying rare controls. The original sample was identifiable. Removing cluster 0 emptied the rare-control cell.

For the intercept and treatment coefficient, the head returned `replicate_refit_plugin` under JK1 refitting and `jackknife_refit_plugin` under cluster deletion. The base returned `sparse_arm_plugin` and `unmeasured_estimand_plugin`, respectively. Coefficients already subject to a stronger thin-unit status retained that status.

The all-coefficient consequence is explicit in `docs/technical-reference/replicate-weights.md:68–73` and `pr-body.md`. The MSM reference includes the jackknife among the affected refits. The jackknife section of `inference.md:2445–2449` describes the general consequence of a raised refit. I would make the all-coefficient consequence explicit there too, but found no contradictory rule.

### Numerical preservation and test sensitivity

On the same identified 300-row sample, these slopes and their plug-in SEs were identical across the two commits.

| Model | Targeting | Slope | Plug-in SE |
|---|---|---:|---:|
| Interaction MSM | Fold | 0.1812009723 | 0.2598048336 |
| Interaction MSM | Pooled | 0.1915390783 | 0.2981930850 |
| Additive MSM | Fold | 1.0173742669 | 0.1288790381 |
| Additive MSM | Pooled | 1.0149367552 | 0.1120411774 |
| Difference projection | Fold | 0.1857085158 | 0.3018773345 |
| Difference projection | Pooled | 0.1899907312 | 0.2836356997 |

For the fold-targeted log ratio, recoding from 0/1 to 0/250,000 changed the original-unit slope by approximately `6.91 × 10⁻⁹` on base and `2.27 × 10⁻¹⁴` on head. The pooled difference similarly fell from `1.68 × 10⁻⁹` to approximately `4 × 10⁻¹⁶`. The fixed-score calibration probe made six projection calls on base and five on head.

The three-arm R2 examples also distinguished the commits. Base DRTMLE returned −0.04595, 0.19753 and 0.06701 when all rare rows received the third arm. Head refused all three codings. CTMLE likewise returned three differing numbers on base and refused them on head.

These are behavioral checks of the new tests' intended assertions. The new test module itself cannot collect unchanged on base because it imports the new private module and exception. Several positive-control assertions appropriately pass on both revisions.

## What I could not establish

- I ran no test suite or study, as requested. I did not independently reproduce the large simulation, coverage or registered-study claims.
- I did not execute every combination of continuous dose, intermediate level, missingness, repeats, link and estimator. I inspected their changed paths and exercised selected cases.
- Numerical preservation is established for the reported comparisons, not all possible user fits.
- The extreme small-weight and near-tolerance examples do not establish ordinary-scale structural failures.
- R1 and R4 remain deliberately outside this review. Finding 2 concerns the accounting introduced by R5 while those rules remain unfinished.

## Revisions reviewed

| Material | Commit |
|---|---|
| Library head | `e10062d36b0366dc707580dcc1d7b4aa39a127ad` |
| Library comparison worktree | `e5b8b2c150a38a60751e254287242d42d00a8319` |
| Plan rev 6 and permitted supporting material | `5cd91e8cd18bc15c7c64b390d23f07630ab0e8a1` |

## Commands and probes

I used one persistent Bash shell through the shell execution and terminal-input tools. No app, connector, browser, `gh`, external review, test runner or study runner was used. All generated files and installed dependencies were under `/dev/shm`. Nothing was pushed or posted.

The following is the compact command record. Repeated inspection commands are consolidated by file and subject. Repository URL owner components are omitted to comply with the request to exclude account details. The two URL variables below stand for the public clone URLs supplied in the question.

### Setup and inspection

```bash
HISTFILE=/dev/null bash --norc --noprofile -i
export HOME=/dev/shm TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 GIT_PAGER=cat
cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$TMLE_URL" tmle
df -h .
ls
python -V
pip list | grep -Ei 'numpy|scipy|pandas|statsmodels|scikit|formulaic'
python -m pip list | grep -Ei 'numpy|scipy|pandas|statsmodels|scikit|formulaic'

b=e5b8b2c150a38a60751e254287242d42d00a8319
h=e10062d36b0366dc707580dcc1d7b4aa39a127ad
cd tmle
git fetch -q origin claude/project-thread-mb414w
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q "$h"
git worktree add -q ../base "$b"
git diff --stat "$b...$h"
cd ..
git clone -q --filter=blob:none --no-checkout "$PLANS_URL" plans
cd plans
git checkout -q 5cd91e8cd18bc15c7c64b390d23f07630ab0e8a1 -- \
  rows/X333/{plan.md,scope.md,progress.md,pr-body.md,evidence-build}
cd ../tmle
git rev-parse HEAD
git -C ../base rev-parse HEAD

p=../plans/rows/X333
d=src/cleverly
e=$d/estimators
i=$d/inference
t=tests/unit/test_projection_fold_rank.py
u=tests/unit/test_replicate_projection_fits.py
wc -l "$p"/*.md
ls "$p/evidence-build"
cat "$p"/{scope,progress,pr-body}.md
grep -nE '^#|R[2356]|rank|withhold' "$p/plan.md"
sed -n '15,85p;126,175p;186,215p;243,265p;287,304p' "$p/plan.md"
head -65 "$p/evidence-build/stopping_rule.py"
head -35 "$p/evidence-build/registered_cell_move.py"

grep -A16 '^dependencies' pyproject.toml
PYTHONPATH=src python -c 'import cleverly'
python -m pip install --target ../deps narwhals cloudpickle -q
export PYTHONPATH=/dev/shm/deps
PYTHONPATH=src:$PYTHONPATH python -c 'import cleverly'

git diff "$b...$h" -- docs
git diff "$b...$h" -- "$i" "$d/_summary" "$d/plotting"
git diff -U2 "$b...$h" -- \
  "$e"/{tmle,ctmle,targeting,_strata}.py \
  "$d"/{msm,effect_modification,effect_curves}.py
git diff -U1 "$b...$h" -- "$e/tmle.py"
git diff "$b...$h" -- "$d"/{methods,exceptions}.py
git diff "$b...$h" -- tests/docs_map.py \
  tests/unit/test_{projection_deciding_units,replicate_projection_fits,msm_deferred_arrays}.py

cat "$e/_projection_rank.py"
grep -rnE 'check_projection_rank|BootstrapResult\(|BootstrapSummary\(|derived_bootstrap|bootstrap\.draws|replicates\.draws|\.draws\b' "$d"
grep -nE 'rank|gram|subset|_MIN_RCOND' "$d/msm.py"
grep -nE 'bootstrap|refit|_repeat_draws|preflight|subset|strata|fold_estimates' "$e/tmle.py"
grep -nE 'rank|collinear|constant' "$d/bases.py"
grep -nE 'rank|rcond|lstsq|solve|singular|scale|ridge' "$d"/fluctuation/*.py
grep -nE 'bootstrap_interval|bca' "$d"/{methods,study}.py
grep -nE 'draws|bootstrap|withheld' "$i"/{sparse,_summaries,influence,bootstrap}.py
grep -n 'bootstrap' "$d/plotting/_diagnostics.py"
grep -nE 'rank|identify|refit|jackknife|withhold|requested replicates' \
  docs/technical-reference/{inference,msm-projections,replicate-weights}.md
grep -nE 'def |bootstrap|contrast' "$t" "$u"
grep -n 'def _jk1' -A6 tests/unit/test_replicate_weights.py

sed -n '463,575p' "$e/_strata.py"
sed -n '5967,6127p;8295,8406p;8600,8650p;9848,9904p;10092,10150p;11742,11828p' "$e/tmle.py"
sed -n '1684,1714p' "$d/msm.py"
sed -n '118,137p' "$d/exceptions.py"
sed -n '1476,1493p' "$d/methods.py"
sed -n '72,101p' "$d/fluctuation/iterative.py"
sed -n '210,258p;301,335p;665,700p;919,960p' "$i/bootstrap.py"
sed -n '535,618p' "$i/_summaries.py"
sed -n '3700,3735p;3848,3898p' "$i/influence.py"
sed -n '2200,2330p;2620,2720p' "$i/results.py"
sed -n '368,419p' "$i/sparse.py"
sed -n '8,536p' "$t"
sed -n '12,125p;335,425p' "$u"
sed -n '2445,2451p;2510,2546p' docs/technical-reference/inference.md
sed -n '62,83p' docs/technical-reference/replicate-weights.md
sed -n '337,367p;503,540p' docs/technical-reference/msm-projections.md
```

The standalone `pip` launcher was unavailable. `python -m pip` worked. I used `head`, `tail`, `grep`, `sed`, `awk`, `cat`, `wc`, shell redirection, background jobs and `wait` to select output and compare probe results.

### Common probe setup

I extracted only the fixture and fitting helpers from the new test file. No test functions were invoked.

```bash
{
  echo 'from typing import Any
import numpy as np, pandas as pd, warnings'
  sed -n '18,25p;33,104p' "$t"
} > ../common.py

runprobe() {
  PYTHONPATH=$1/src:$PYTHONPATH python ../$2.py
}
```

All scripts below use `from common import *`. The common helper generates 300 rows with seed zero, a linear outcome learner, dummy treatment learner, five folds and fixed outcome bounds. `CODINGS` contains `(0,1)`, `(1,0)` and `(37.2,41.9)`. `slope` converts the final coefficient back to the original feature increment.

### Bootstrap reporting and comparison

```python
# baseline.py and boot.py, combined
from common import *

x = frame([0, 1], treated=[0., 1.])
r = fit(x, cross_fit=False, n_bootstrap=60, **msm()).single()
b = r.bootstrap
print(b.n_failed, getattr(b, "n_unidentified", None))
print(r.to_frame().filter(regex="bootstrap.*(lower|upper|err)"))

a = r.contrast(lambda t: t[0], ["msm[a]"])
for obj in [r, b, a]:
    print(str(obj.summary()))
for obj in [r.estimates["msm[a]"], a]:
    s = obj.bootstrap
    print(s.std_error, s.ci, getattr(s, "withheld_reason", None))
    print(s.support.reason, obj.to_frame("pandas"))
    print(s.summary())
```

```bash
runprobe . boot
runprobe . baseline
runprobe ../base baseline
```

I corrected an initial positional `to_frame("pandas")` call on the fitted result to `to_frame()`. I also tried the direct `bootstrap_interval` constructor argument, which this estimator does not accept, and checked the point-treatment BCa refusal in `methods.py`.

### Stratified undercount and fold overcount

```python
# real.py, count.py and last.py, combined
from common import *
import cleverly.msm as M
from cleverly.exceptions import _UnidentifiedProjectionError as U
import traceback
from collections import Counter

calls = Counter()
orig = M.check_projection_rank
correct = False  # Repeat with True for the exception-only control.

def check(*a, **kw):
    try:
        return orig(*a, **kw)
    except Exception as err:
        calls[tuple(f.name for f in traceback.extract_stack()[-7:-1])] += 1
        if correct:
            raise U.from_refusal(err.refusal)
        raise

M.check_projection_rank = check
lost = Counter()
original_subset = M.MSMSet.subset

def subset(self, index):
    try:
        return original_subset(self, index)
    except Exception:
        v = self.design[:, 0, 2]
        lost[int(v.sum()), int(v[index].sum())] += 1
        raise

M.MSMSet.subset = subset

for stratified in [True, False]:
    if stratified:
        x = frame([0, 1], treated=[0., 1.]).assign(S=np.arange(N) % 2)
        opts = dict(columns={"strata": "S"}, cross_fit=False, **contrast())
    else:
        x = frame([f[0] for f in FOLDS])
        opts = dict(targeting_scheme="fold", **msm(additive=True))
    r = fit(x, n_bootstrap=60, **opts).single()
    b = r.bootstrap
    print(b.n_failed, b.n_unidentified, calls, lost)
    for n, a in r.estimates.items():
        print(n, a.bootstrap.ci, a.supplies_inference)
    a = r.contrast(lambda t: t[0], [next(iter(r.estimates))])
    print(a.bootstrap.ci, a.supplies_inference)
    calls.clear()
```

```bash
runprobe . real
runprobe . count
runprobe . last
```

### Thresholds, other failures, plot, band and span boundaries

```python
# edge.py and callback portion of last.py
from common import *
from cleverly.data import CausalData
from cleverly.exceptions import _UnidentifiedProjectionError as U
from cleverly.estimators._projection_rank import unidentified_update

for n in (100, 101):
    b = BootstrapResult({"m": np.arange(200.-n)}, 200, n, "iid",
                        n_unidentified=n)
    s = b.interval("m")
    print(n, s.std_error, s.ci)
    if n == 101:
        for f in [lambda: b.plot("m"),
                  lambda: bootstrap_band(b, {"m": 1.}, {"m": 1.}, alpha=.05)]:
            try:
                f()
            except Exception as e:
                print(type(e), str(e))

x = CausalData.from_frame(frame([]), outcome="Y",
                          treatment="A", covariates=["W"])
for errors in [[U("rank")]*2 + [ValueError("learner")]*3 + [None]*2,
               [U("rank")]*3]:
    it = iter(errors)
    def cb(_):
        e = next(it)
        if e:
            raise e
        return {"m": (1., 1.)}
    try:
        b = run_bootstrap(x, cb, n_replicates=len(errors), random_state=0)
        print(b.n_failed, b.n_unidentified, b.withheld_reason)
    except Exception as e:
        print(e)

it = iter(["oops"]*3 + [{"m": (1., 1.)}, {"m": (2., 1.)}])
b = run_bootstrap(x, lambda _: next(it), n_replicates=5, random_state=0)
print(b.n_unidentified, b.interval("m").ci)

for g in (1.8e-6, 2.3e-6, 3e-6):
    print(g, unidentified_update(
        np.array([[1., 1.]]*30),
        lambda: iter([np.array([[1., 1.+g]])])))
```

```bash
runprobe . edge
runprobe . last
```

### Admitted fits, R2, R3 and R6

```python
# compare.py
from common import *

x = frame(np.concatenate([f[:2] for f in FOLDS]),
          treated=np.tile([0., 1.], 5))
for opts in [msm(), msm(additive=True), contrast(), contrast("log_ratio")]:
    for sch in ("fold", "pooled"):
        em = opts.get("effect_modification")
        units = [1., 50000., 250000.] if em and em.scale == "log_ratio" else [1.]
        for u in units:
            r = fit(coded(x, (0, u)), targeting_scheme=sch, **opts).single()
            a = list(r.estimates.values())[-1]
            print(sch, slope(r, (0, u)), a.plugin_std_error*u)

for x, opts in [
    (frame(np.arange(20), treated=0.), {}),
    (frame(np.arange(20)).assign(wt=lambda x: 1-x.V),
     dict(columns={"weights": "wt"}))
]:
    for c in CODINGS:
        try:
            print(c, slope(fit(coded(x, c), cross_fit=False,
                               **opts, **msm()).single(), c))
        except Exception as e:
            print(type(e).__name__, str(e)[:90])
```

```python
# more.py
from common import *

for E in (DRTMLE, CTMLE):
    opts = contrast(treatment=1., reference=0.)
    if E == CTMLE:
        opts.update(strategy="oat", oat_design="per_arm")
    for a in (2., np.tile([0., 1., 2.], 8)):
        x = frame(np.arange(24), treated=a, arms=3)
        for c in CODINGS:
            try:
                print(E.__name__, c, slope(fit(coded(x, c), E, **opts).single(), c))
            except Exception as e:
                print(type(e).__name__, str(e)[:65])
```

```python
# score.py
from common import *

x = frame(np.arange(60), treated=np.tile([0., 1.], 30))
r = fit(x, **contrast("log_ratio")).single()
s = 3. + .002*x.W.to_numpy()
orig = effect_curves._log_ratio_projection

def spy(*a, **kw):
    v = orig(*a, **kw)
    print(v)
    return v

effect_curves._log_ratio_projection = spy
effect_curves._alternate_log_ratio(r, r.data, [s], (1., 0.))
```

```bash
runprobe . compare > ../h &
runprobe ../base compare > ../b &
wait
cat ../{b,h}
runprobe . more > ../moreh &
runprobe ../base more > ../moreb &
wait
cat ../more{b,h}
runprobe . score > ../sh &
runprobe ../base score > ../sb &
wait
wc -l ../s{h,b}
tail -3 ../sh
tail -3 ../sb
```

I changed the initial comparison from `.std_error` to `.plugin_std_error` after the library correctly refused the ordinary SE of a thin coefficient.

### Numerical stress probes

```python
# Additional edge.py probe
from common import *

for eps in (1e-5, 1e-7, 1e-9):
    x = frame(np.arange(20), treated=0.)
    x.loc[x.A == 1, "V"] = (
        np.random.default_rng(3).normal(size=(x.A == 1).sum()) * eps
    )
    for c in CODINGS:
        try:
            r = fit(coded(x, c), cross_fit=False, **msm()).single()
            print(eps, c, slope(r, c), list(r.estimates.values())[-1].inference)
        except Exception as e:
            print(str(e)[:90])
```

```python
# tiny.py and dummy.py
from common import *
from sklearn.dummy import DummyRegressor

for learner, weights in [
    (LinearRegression(), [1e-6, 1e-10, 1e-14]),
    (DummyRegressor(), [1e-8, 1e-10, 1e-12])
]:
    for w in weights:
        x = frame(np.arange(21), treated=[0.]*20+[1.])
        x["wt"] = 1.
        x.loc[20, "wt"] = w
        for c in CODINGS:
            try:
                r = fit(coded(x, c), outcome_learner=learner,
                        columns={"weights": "wt"},
                        cross_fit=False, **msm()).single()
                print(w, c, slope(r, c), list(r.estimates.values())[-1].inference)
            except Exception as e:
                print(str(e)[:90])
```

```bash
runprobe . tiny
runprobe . dummy
```

### Replicate-weight and jackknife probe

I reused the existing data-generation and fitting helpers, without invoking their tests.

```bash
{
  echo 'from common import *
from collections.abc import Callable
from cleverly import ReplicateDesign
from cleverly.data import CausalData'
  sed -n '150,152p' tests/unit/test_replicate_weights.py
  sed -n '45,120p;335,339p' "$u"
} > ../ref.py
```

```python
# Appended to ref.py
for mode in ["refit", "jackknife"]:
    x, rep = design(units(), "JK1")
    x.loc[(x.V == 1) & (x.psu != 0), "A"] = 1.
    r = point(x, rep if mode == "refit" else None,
              msm=MSM.linear(modifiers=("V", "X")),
              estimands=["msm"], **VARIANCES[mode])
    for n, a in r.estimates.items():
        print(mode, n, a.inference)
```

```bash
runprobe . ref &
runprobe ../base ref &
wait
```

All probe scripts were created with shell heredocs or `sed` under `/dev/shm`. No repository source was edited.