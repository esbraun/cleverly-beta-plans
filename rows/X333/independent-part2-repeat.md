# X333 independent repeat, second part

**Verdict — Request changes.** Both original counterexamples are fixed, but a related log-ratio fit still silently violates the coding-invariance claim.

**1 blocker · 0 major · 1 minor**

## (1) Are both main findings closed?

**No finding on the original probes.** Both failures reproduced on the parent and disappeared on `41be5c57`.

I used the first report’s data construction, learners, folds and tolerances.

| Probe | Parent, unshifted | Parent, shifted | Fix, unshifted | Fix, shifted |
|---|---:|---:|---:|---:|
| Difference, spread `1e-6` | −0.0317605384 | −0.0317735527 | −0.0317605384 | −0.0317605384 |
| Difference, spread `1e-9` | −0.0317609057 | −0.0317735374 | −0.0317609057 | −0.0317609054 |
| Log ratio, spread `1e-5`, missing `V` | −0.0015429910 | −0.0032313138 | −0.0015429910 | −0.0015429910 |
| Log ratio, spread `1e-5`, present `V` | −0.0061209017 | −0.0070778767 | −0.0061209017 | −0.0061209017 |

The standardized difference scores for the shifted fits fell from `0.07745757` and `0.07745759` to `3.07e-12` and `−1.28e-9`.

I also captured the actual coefficient vector passed to the log-ratio covariate. The shifted projection moment with missing `V` fell from `−0.03502473` to `−5.67e-12`. With `V` present it fell from `−0.03737238` to `1.68e-12`.

### Common probe setup

The scripts below use the changed test file for its data constructors. I put that file on `PYTHONPATH` for both revisions.

```python
from test_projection_fold_rank import *
from test_projection_fold_rank import _beside_a_continuous_modifier as both
from cleverly.estimators._projection_rank import dependent_columns
from sklearn.dummy import DummyRegressor
from scipy.special import expit

i = FOLDS[0]
z = np.random.default_rng(3).normal(size=N)

def run(d, **kw):
    return fit(d, targeting_scheme="fold", **kw).single()

def fl(r):
    return next(iter(r.fluctuations.values()))

def data(start, delta, s):
    d = frame(np.concatenate([t[:30] for t in FOLDS[start:]]))
    d = d.assign(U=z+s)
    d.loc[i, "U"] = s + delta*z[i]
    d.loc[i, "Y"] += 2*z[i]*d.A[i]
    return d
```

Original probes, abbreviated:

```python
import cleverly.estimators.targeting as tg

original = tg._projection_submodel
def capture(*args, **kw):
    if np.array_equal(args[6], i):
        capture.beta = args[5]
    return original(*args, **kw)

tg._projection_submodel = capture

for link, delta, tol, start in [
    ("difference", 1e-6, 1e-7, 1),
    ("difference", 1e-9, 1e-10, 1),
    ("log_ratio", 1e-5, 1e-10, 1),
    ("log_ratio", 1e-5, 1e-10, 0),
]:
    for s in (0, 1):
        d = data(start, delta, s)
        r = run(d, outcome_learner=DummyRegressor(),
                tol=tol, **both(link))
        f = fl(r)
        e = list(r.estimates.values())[-1]
        a = d.A.values[i]
        p = r.nuisance.propensity.arm(1.)[i]
        g = np.where(a, p, 1-p)
        if link == "difference":
            residual = d.Y.values[i]/20-f.targeted.observed[i]
            score = z[i]*(2*a-1)*residual/g
        else:
            x = r.nuisance.effect_modification.design[i]
            q0, q1 = [f.targeted.arms[j][i] for j in (0, 1)]
            score = z[i]*((q0+q1)*expit(x@capture.beta)-q1)
        print(e.psi, e.plugin_std_error, f.converged, score.mean())
```

### Blocker — A Gram-rejected log-ratio fold can still silently miss an identifiable update

**Locations:** `src/cleverly/estimators/targeting.py:1019–1023,1071`, `src/cleverly/fluctuation/iterative.py:692,1559–1565`, `docs/technical-reference/msm-projections.md:569–574`.

**Confidence:** High.

**Input:** Contrived. Every fold contains `V`. Fold 0 has a continuous modifier with spread `1e-9`, and a small treatment interaction orthogonal to the ordinary intercept, treatment and binary-modifier columns. I used constant learners, one split, continuous outcomes and default iterative logistic targeting.

The shifted fold’s normalized design has singular-value ratio `3.76689e-10`. That exceeds the prescribed `1e-10` cutoff. The direction is retained by the projection whitening. The outcome update nevertheless runs in raw coordinates because `dependent` is false.

I removed the input-rounding explanation by using exactly the same rounded deviations in both codings.

| Quantity | Centred | Shifted |
|---|---:|---:|
| `U` slope | −0.00611460932524 | −0.00611704994279 |
| Plug-in SE | 0.02724696510 | 0.02724699165 |
| Standardized outcome score | `7.64e-14` | **`−0.00108267848`** |
| Reported fold relative score | `1.16e-13` | `5.38e-13` |
| Projection shift | `6.42e-13` | `7.17e-12` |
| Fluctuation converged | True | True |
| Projection converged | True | True |

The shifted alternation stops after one round. The range of its targeted arm difference is `2.15e-12`, compared with `0.0129603` under the centred coding.

The slope movement is small, approximately `0.000090` standard errors. The missed score and silent convergence are decisive. The plan’s section 2a explicitly treats coding dependence beyond solver tolerance in an R1 fit satisfying R2 as grounds for withholding the result.

This defect **already exists in the parent**. The fix repairs the projection half of the alternation, but its new documentation claims that the barely visible direction is solved. That claim remains unsupported.

**Smallest fix:** At `targeting.py:1071`, also select the whitened outcome solve when the fold projection failed its Gram rule.

```python
return replace(built, singular=dependent or not identified)
```

In a source copy, that reduced the shifted standardized score to `−9.13e-12` and the slope discrepancy to `4.65e-12`. The projection then conservatively reported nonconvergence, with final shift `6.90e-10`. I would retain that indication and add a regression test for the standardized score.

Reproduction using the common setup:

```python
from scipy.optimize import root

for s in (0, 1):
    d = frame(np.concatenate([t[:30] for t in FOLDS]))
    d = d.assign(U=z+s)
    d.loc[i, "U"] = s + ((1+1e-9*z[i])-1)

    a, v = d.A.values[i], d.V.values[i]
    b = np.c_[np.ones(len(i)), a, v, a*v]
    u = z[i] - b @ np.linalg.lstsq(b, z[i], rcond=None)[0]
    d.loc[i, "Y"] = d.Y.drop(i).mean() + .03*u*(2*a-1)

    r = run(d, outcome_learner=DummyRegressor(),
            **both("log_ratio"))
    f = fl(r)
    x = r.nuisance.effect_modification.design[i]
    sv = np.linalg.svd(x/np.linalg.norm(x, axis=0),
                       compute_uv=False)

    # Independently solve the projection in stable coordinates.
    X = np.c_[np.ones(len(i)), v, (x[:, -1]-s)/1e-9]
    q0, q1 = [f.targeted.arms[j][i] for j in (0, 1)]
    h = lambda c: expit(X@c)
    c = root(lambda c: X.T@((q0+q1)*h(c)-q1),
             np.zeros(3)).x
    p = r.nuisance.propensity.arm(1.)[i]
    residual = d.Y.values[i]/20-f.targeted.observed[i]
    score = X[:, -1]*(h(c)-a)*residual/np.where(a, p, 1-p)

    print(s, sv[-1]/sv[0], dependent_columns(x),
          list(r.estimates.values())[-1].psi,
          f.converged, f.projection.folds[0].converged,
          f.projection.folds[0].trace[-1],
          score.mean(), np.ptp(q1-q0))
```

A less specially constructed version, using the original probe with `V` present and spread `1e-8`, also moved the slope from `−0.00612153` to `−0.00650095`. That fit correctly indicated nonconvergence.

## (2) Can `dependent` be true while `identified` is true and the result wrong?

**No finding.** The condition at `targeting.py:1021` is sound for the supported folds I examined.

For complete outcomes, both decisions use the same positive-weight design, up to column normalization. If its normalized singular-value ratio is at most `1e-10`, its normalized Gram reciprocal condition number is at most approximately `1e-20` in exact arithmetic. The Gram acceptance threshold is `1e-10`.

Ordinary floating-point error cannot plausibly bridge that gap here. Missing outcomes would separate the row sets, but fold targeting with missing outcomes is refused.

I checked the decisions directly:

```python
from cleverly.estimators._projection_rank import unidentified_terms

for start in (0, 1):
    for delta in (1e-5, 1e-7, 1e-8, 1e-9):
        for s in (0, 1):
            d = data(start, delta, s)
            x = np.c_[np.ones(N), d.V, d.U][i]
            print(dependent_columns(x),
                  not bool(unidentified_terms(x.T@x)))
```

The problematic case in (1) is the **reverse combination**. `dependent=False` and `identified=False`. The checker’s proposed change to the projection condition alone would leave that case unchanged.

## (3) Does anything change in a bit without a dependent fold?

**Yes, under the literal dependency predicate. No finding for ordinary well-identified fits.**

The log-ratio example with `V` in every fold and spread `1e-5` has `dependent_columns=False` in all five folds. Its shifted slope changes from `−0.00707787672522` to `−0.00612090168434`. This is the intended correction.

The normalized Gram reciprocal condition numbers for those five folds were approximately:

```text
1.419e-11  0.07324  0.08797  0.09229  0.08047
```

Thus an unchanged-fit guarantee needs both an independent update and a passing projection rule.

For ordinary inputs, **40 of 40 comparisons matched byte for byte**. I compared an ATE, both contrast scales and both MSM links under eight settings, including weights, pooled targeting, repeats, one-step, linear, logistic and both declared stopping rules.

The comparison included estimates, plug-in SEs, influence curves, targeted predictions, scores and epsilon.

```python
import hashlib

d = frame(np.arange(0, N, 2)).assign(wt=np.linspace(.2, 2, N))
settings = [
    *SOLVES.values(),
    dict(targeting="one_step"),
    dict(targeting_scheme="pooled"),
    dict(columns={"weights": "wt"}),
    dict(repeats=2),
]

for j, axis in enumerate([dict(estimands=("ate",)), *AXES.values()]):
    for k, opt in enumerate(settings):
        r = fit(d, **({"targeting_scheme": "fold"} | axis | opt)).single()
        h = hashlib.sha256()
        for e in r.estimates.values():
            h.update(np.r_[e.psi, e.plugin_std_error,
                           e.influence_curve].tobytes())
        for f in r.fluctuations.values():
            for a in (f.targeted.observed, *f.targeted.arms.values(),
                      f.score, f.epsilon):
                h.update(np.asarray(a).tobytes())
        print(j, k, h.hexdigest())
```

I ran this separately against each worktree and compared the output with `cmp`.

## (4) Do the tests catch each fix, and is the warning true?

### Numerical tests

**No finding on detection of the original failures.** The changed test file passed all 126 tests on the finished commit.

| Mutation | Failures |
|---|---:|
| Restore parent logistic solver, preserve new linear solve | 4 |
| Restore parent linear solver, preserve new logistic solve | 4 |
| Restore parent log-ratio projection and column selection | 8 |
| Remove routing of singular logistic fits to the ruled solver | 8 |
| Remove whitening from the singular linear branch | 7 |
| Remove both bootstrap CV report exceptions | 2 |
| Restore old warning | 0 |
| Remove `or submodel.singular` from the ruled basis selection | 0 |

The two exact solver reversions were run against the 36 relevant parameterized cases. Each failed the four corresponding new missing-feature tests.

The extra basis-selection condition at `iterative.py:909` appears redundant for these projection fits because their submodels already have `free_basis=True`. I found no numerical consequence from removing it.

The bootstrap test caught removal of both exceptions. Separately, losing the pooled fallback failed its pooled case. Removing only the first exception left both cases passing because the fallback still supplied the validation indices.

### Minor — The warning still calls a full-rank design collinear, and its correction is untested

**Locations:** `src/cleverly/estimators/_projection_rank.py:447–456`, `src/cleverly/estimators/tmle.py:13006–13011`, `tests/unit/test_projection_fold_rank.py:870–882`.

**Confidence:** High.

**Input:** The commit’s own all-feature log-ratio example with shifted `U` at spread `1e-5`.

The warning says:

> ['(intercept)', 'U'] are collinear in validation fold 0, so that fold gives no reliable coefficients.

That design has rank three out of three. Its normalized Gram reciprocal condition number is `1.419e-11`. The columns are nearly collinear and fail a numerical reporting threshold. They are mathematically independent.

The revised ending is an improvement for the unscaled MSM rule. I checked the other reasons as well.

| Reason | Assessment |
|---|---|
| Feature constant in a fold | Accurate |
| No positive-weight rows | Accurate about withholding coefficients |
| Exact collinearity | Accurate |
| Near collinearity | Overstates the mathematical condition |
| Unscaled MSM rule | Revised reliability wording is appropriate |

The final sentence about using every row is also imprecise for zero-weight rows. For log ratios, the headline indirectly uses fold-fitted linear predictors. It does avoid directly averaging fold coefficients.

Restoring the parent warning passed all **126 tests**, including the bad-scale test. Its regular expression ends before the changed wording.

**Smallest fix:** Say “are collinear or too nearly collinear for reliable reporting” and assert the warning’s ending in the scale test. Describe the headline as a whole-sample projection of stitched predictions.

```python
import warnings

def show(d, **opts):
    r = run(d, **opts)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        r.estimator.retarget(
            r.data, r.nuisance,
            estimands=tuple(r.config.estimands))
        for w in ws:
            if "omitted from" in str(w.message):
                print(w.message)

d = missing_fold().assign(wt=1.)
d.loc[FOLDS[1], "wt"] = 0
show(d, columns={"weights": "wt"}, **contrast())

v = 5000*np.random.default_rng(0).normal(size=N)
v[i] *= 10
show(frame([0]).assign(V=v), **msm(additive=True))

d = data(0, 1e-5, 1)
show(d, outcome_learner=DummyRegressor(), **both("log_ratio"))
x = np.c_[np.ones(N), d.V, d.U]
for t in FOLDS:
    b = x[t]/np.linalg.norm(x[t], axis=0)
    print(np.linalg.matrix_rank(b), dependent_columns(b),
          1/np.linalg.cond(b.T@b))
```

## What I checked and found sound

- Both original numerical reproductions and the additional all-feature log-ratio reproduction.
- The projection-whitening condition questioned in (2).
- Byte equality of the 40 ordinary comparisons.
- The new numerical regression tests against actual parent solver reversions.
- Bootstrap CV evaluation when the fold report is itself the estimate.
- The revised warning’s reliability conclusion for badly scaled MSMs.
- The seven-file diff and `git diff --check`.

## Limits

I did not run a study, another test suite, or establish coverage. I did not establish bitwise equality for every possible fit or every field of serialized results. The blocker is a deliberately constructed numerical counterexample, with a small observed headline effect. I have no evidence that it is common in practice.

The first shell exited when I interrupted the stalled plans clone. Its `/dev/shm` contents were lost. I repeated setup in one replacement shell, using a shallow plans fetch and a narrower library sparse checkout, and verified the pinned revisions. All review work and mutations were under `/dev/shm`.

## Commits read

| Repository | Revision |
|---|---|
| Library, parent | `1c5290060b3fc30d45583d3354bd8077a79ee131` |
| Library, fix | `41be5c578656cec217a75f8187c93b4caa3868b4` |
| Plans | `1414e22dc8ced1d3f31848e8b800d7e83f89aa92` |

I read only the three permitted X333 context files. The library review was confined to the fix and its parent.

## Commands and tools used

Shell only, through `exec_command` and `write_stdin`. No app, connector, browser, `gh`, subagent, push or post.

The command list below groups repeated inspections, shell polling and source-copy variants. The probe scripts are printed above.

```bash
cd /dev/shm
HISTFILE=/dev/null bash --noprofile --norc -i
stty -echo
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 GIT_TERMINAL_PROMPT=0
export PAGER=cat OPENBLAS_NUM_THREADS=1

H=41be5c578656cec217a75f8187c93b4caa3868b4
P=1414e22dc8ced1d3f31848e8b800d7e83f89aa92

git init -q tmle
cd tmle
git remote add origin "$TMLE_URL"
git fetch -q --depth=6 --filter=blob:none origin "$H"
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q "$H"
git worktree add -q ../base 1c529006
cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$PLANS_URL" plans

# Interrupted stalled clone. Replacement shell, fresh /dev/shm.
cd /dev/shm
ls
HISTFILE=/dev/null bash --noprofile --norc -i
stty -echo
# Repeat environment exports above.
df -h .
python -V
python -c 'import numpy,scipy,pandas,sklearn,pytest'

git init -q plans
cd plans
git remote add origin "$PLANS_URL"
git fetch -q --depth=1 --filter=blob:none origin "$P"
git checkout -q "$P" -- \
  rows/X333/{plan,independent-part2,independent-part2-check}.md
cd ..

git init -q tmle
cd tmle
git remote add origin "$TMLE_URL"
git fetch -q --depth=6 --filter=blob:none origin "$H"
git sparse-checkout init --no-cone
printf '/src/\n/cleverly/\n/pyproject.toml\n/tests/conftest.py\n' \
  > .git/info/sparse-checkout
git checkout -q "$H"
git worktree add -q ../base 1c529006
git worktree list
git rev-parse HEAD HEAD^
git -C ../base rev-parse HEAD
git -C ../plans rev-parse HEAD
git -C ../plans rev-parse FETCH_HEAD
git diff --stat HEAD^ HEAD
git diff HEAD^ HEAD
git diff HEAD^ HEAD -- tests src/cleverly/fluctuation/submodel.py
git diff HEAD^ HEAD -- src/cleverly/fluctuation/iterative.py
git diff --check HEAD^ HEAD
git diff --stat 1c529006 41be5c57
git status --short
git -C ../base status --short

python -m pip install -q -t ../deps pytest
python -m pip install -q -t ../deps --no-deps narwhals cloudpickle

t=tests/unit/test_projection_fold_rank.py
git show HEAD:$t > ../test_projection_fold_rank.py
git show HEAD:docs/technical-reference/msm-projections.md
export PYTHONPATH=/dev/shm/deps:/dev/shm/tmle/src:/dev/shm
python -c 'import test_projection_fold_rank'
```

Reading and probe creation used `cat`, `sed`, `grep`, `head`, `tail`, `nl`, `wc`, here-documents and redirection on the three specified plan files, the changed test, the diff and these library sources:

```text
estimators/_projection_rank.py
estimators/targeting.py
estimators/tmle.py
fluctuation/_basis.py
fluctuation/iterative.py
fluctuation/submodel.py
effect_modification.py
docs/technical-reference/msm-projections.md
```

Numerical commands, abbreviated by script:

```bash
for d in base tmle; do
  PYTHONPATH=/dev/shm/$d/src:$PYTHONPATH python -Wignore ../probe.py
  PYTHONPATH=/dev/shm/$d/src:$PYTHONPATH python ../moment.py
  PYTHONPATH=/dev/shm/$d/src:$PYTHONPATH python ../bits.py > ../$d.bits
done
cmp ../base.bits ../tmle.bits

python ../near.py
python ../warn.py
python ../linprobe.py

for d in tmle both base; do
  PYTHONPATH=/dev/shm/$d/src:$PYTHONPATH python ../loose.py
  PYTHONPATH=/dev/shm/$d/src:$PYTHONPATH python ../silent.py
done
for d in tmle both; do
  PYTHONPATH=/dev/shm/$d/src:$PYTHONPATH python ../rounded.py
done
for s in near loose; do
  PYTHONPATH=/dev/shm/both/src:$PYTHONPATH python ../$s.py
done
```

`near.py` extended the original all-feature log-ratio probe to spreads `1e-7`, `1e-8` and `1e-9`, using the independent projection calculation printed above. `loose.py` used `tol=1e-7`. `linprobe.py` used linear fluctuation, also checking `3e-9`. `silent.py` used `s+1e-9*z[i]` before the rounded-deviation control in `rounded.py`.

Mutation commands, grouped by copy:

```bash
e=src/cleverly/estimators
f=src/cleverly/fluctuation
a=$f/iterative.py
T=../test_projection_fold_rank.py

# Each variant received its own copy.
mkdir ../$v
cp -r src ../$v/

sed -i '692s/ or (submodel.singular and kind == "logistic")//' \
  ../logistic/$a
sed -i '1637s/submodel.singular/False/' ../linear/$a
sed -i '909s/ or submodel.singular//' ../flag/$a
cp ../base/$e/{targeting,_projection_rank}.py ../ratio/$e/
cp ../base/$e/tmle.py ../warn/$e/
sed -i '10163s/ or self.cv_evaluation//;10164s/self.cv_evaluation/False/' \
  ../cv/$e/tmle.py
sed -i '10163s/ or self.cv_evaluation//' ../cv1/$e/tmle.py
sed -i '10164s/self.cv_evaluation/fold_report and self.cv_evaluation/' \
  ../cv2/$e/tmle.py
sed -i '1071s/singular=dependent/singular=dependent or not identified/' \
  ../both/$e/targeting.py

{ head -1643 ../base/$a; tail -n+1614 $a; } > ../oldlog/$a
sed -i 's/from ._basis import RULE_TOL, FreeBasis, WalkState$/&, Whitening/' \
  ../oldlog/$a
{ head -1602 $a; tail -n+1610 ../base/$a; } > ../oldlin/$a

for v in tmle logistic linear ratio cv warn flag; do
  PYTHONPATH=/dev/shm/$v/src:$PYTHONPATH \
    python -m pytest --noconftest -c /dev/null -q "$T"
done

for v in oldlog oldlin; do
  PYTHONPATH=/dev/shm/$v/src:$PYTHONPATH \
    python -m pytest --noconftest -c /dev/null -q "$T" \
    -k 'real_direction or reads_every_direction or continuous_modifier_beside'
done

for v in cv1 cv2; do
  PYTHONPATH=/dev/shm/$v/src:$PYTHONPATH \
    python -m pytest --noconftest -c /dev/null -q "$T" \
    -k 'replicate_of_a_fold_evaluated'
done
```

The first hybrid logistic copy lacked the new linear branch’s `Whitening` import. I corrected that copy and reran it. The reported four failures are from the corrected run. Shell housekeeping also used `pwd`, `echo`, `printf`, `export`, `jobs`, `wait`, `cut`, loops, background execution and output redirection. Both final library worktrees were clean.