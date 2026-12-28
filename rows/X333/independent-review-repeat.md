# X333 independent review, first part, repeat

**Verdict — Keep the hold.** The fix handles singular fold reports correctly, but also excludes some genuine stratum rank refusals from R5. I reproduced an interval that should have been withheld.

**1 blocker · 0 major · 0 minor**

## Finding 1 — Blocker — A stratum rank refusal is mistaken for a fold report failure

**Location:** `src/cleverly/estimators/tmle.py:11281–11286`, called from `tmle.py:11622–11634`. Related checks in `estimators/_projection_rank.py:54–63,294–301` and `msm.py:1331–1338`.

**Confidence:** High.

The new exception handler assumes that slicing an MSM means reporting one validation fold. `_stratum_estimates` uses the same method to compute the actual stratum estimates.

The earlier stratum check scales the Gram matrix to unit diagonal. `MSMSet.subset` reconstructs the model and applies the shipped **unscaled** rank check. A stratum can pass the first check and fail the second. The new handler converts that second refusal into an ordinary `DataError`, removing it from `n_unidentified`.

### Reproduction

300 observations, two equally sized strata, additive MSM with terms `one`, `a`, `V`, no cross-fitting, 60 bootstrap replicates, seed 0.

- Stratum 0 has 148 observations at 100 and two at 101.
- Stratum 1 has 148 observations at 120 and two at 121.4.
- Treatment and outcome come from the existing test fixture.

This is a deliberately constructed boundary case. A rounded measurement with little variation within groups is plausible. The particular values were chosen to cross the library's numerical rank threshold.

| Version | Failed | `n_unidentified` | Intercept bootstrap CI |
|---|---:|---:|---|
| `7a19cda9` | 42 | 42 | Withheld |
| `99c12bd2` | 42 | **18** | **4.289787–6.124678** |
| `99c12bd2` with guard below | 42 | 42 | Withheld |

The derived identity contrast of the intercept gave exactly the same three results.

Of the 42 failures, 18 were caught by the scaled preflight and 24 by the stratum MSM constructor. At the new commit, all 24 constructor failures became ordinary `DataError`s.

The distinction is visible by hand for the first stratum, summing the design over both treatment arms.

| Exceptional observations out of 150 | Raw reciprocal condition number | Scaled reciprocal condition number |
|---|---:|---:|
| 1 | 6.619 × 10⁻¹¹ | 1.265 × 10⁻⁷ |
| 2 | 1.315 × 10⁻¹⁰ | 2.512 × 10⁻⁷ |

The cutoff is `1e-10`. One exceptional observation therefore passes the scaled check and fails the shipped check. This is numerical nonidentification under the library's existing rule. The matrix still has full rank in exact arithmetic.

I also reproduced the same 42-to-18 change with a second coding, using stratum centers of 100 and −100 and a rare increment of 0.95.

**Why blocker:** R5 changes from withholding to displaying an interval based on 18 surviving draws. Neither the failed draws nor the underlying rank decisions changed. Only the classification changed. This is a regression in the same reporting decision that made the original finding 1 a blocker.

**Smallest fix:** Preserve the counted exception for actual stratum estimates.

```python
except _UnidentifiedProjectionError as error:
    if cell_rows is not None:
        raise
    raise DataError.from_refusal(error.refusal) from error
```

I tested this guard in a scratch copy. It restored the 42 counts and withholding, while retaining zero counted failures in the original 34-failure fold example. An explicit fold-report flag would also make the distinction clear.

Add a regression test using the positive-valued example above. Assert that all 42 failures count, that the intercept interval is withheld, and that its derived contrast is withheld. The existing stratum bootstrap test at `tests/unit/test_projection_fold_rank.py:436–444` exercises the two contrast scales. It cannot catch this MSM-specific regression. An ordinary 0/1 additive MSM example also misses it because the earlier scaled check catches the loss.

## Checks with no finding

### 1. Fold-only failures

**No finding** on the routes examined.

| Probe | Requested | Failed | Counted before | Counted after |
|---|---:|---:|---:|---:|
| Fold targeting, additive MSM | 40 | 34 | 34 | **0** |
| Fold targeting, difference projection | 40 | 34 | 0 | **0** |
| Fold targeting, interaction MSM, genuine R2 losses | 16 | 10 | 10 | **10** |

The additive intercept interval returned to `4.688099–4.974105`. The derived identity contrast agreed. The difference projection continued to fail with an ordinary singular-matrix exception.

The contrast subset at `effect_modification.py:685–701` slices the evaluated design without invoking the counted constructor check.

CTMLE rejects fold targeting, and the longitudinal MSM has no corresponding fold coefficient report. I found no additional route that turns a fold-only report failure into a counted loss.

### 2. Genuine rank losses

**No finding** for the original finding 1 example, either contrast scale, the ordinary additive MSM example, or the interaction and CTMLE probes.

| Input | Requested | Failed | Counted at `99c12bd2` |
|---|---:|---:|---:|
| One rare row per stratum, difference | 60 | 37 | 37 |
| Same, log ratio | 60 | 37 | 37 |
| Same, additive MSM | 60 | 37 | 37 |
| Per-arm OAT CTMLE, difference | 12 | 2 | 2 |

All three 37-loss intervals were withheld. Their derived identity contrasts were withheld too.

Removing `error=_UnidentifiedProjectionError` at `_strata.py:568` in the scratch copy reduced both contrast counts to 12 of 37 failures. The difference interval reappeared at `1.015388–1.487973`. That confirms the original finding 1 test is sensitive to its fix.

There is one scope qualification. `longitudinal/msm.py:278` calls the shared rank checker with its default `DataError`, so the longitudinal constructor does not supply the point-treatment R5 classification. Plan rev 6 explicitly excludes this route from the change. I would limit the claim about counting genuine rank losses accordingly. I found no newly introduced longitudinal regression.

### 3. Tests that distinguish the changes

**No finding** for the three new tests individually. The missing stratum MSM regression test is part of the blocker above.

| Test in `tests/unit/test_projection_fold_rank.py` | Before | After |
|---|---|---|
| `:629–635`, returned text | Counted 1 loss | `AttributeError` |
| `:638–641`, near-threshold term names | `(0, ())` | `(0, (0, 1))` |
| `:644–651`, singular fold report | 34 counted | 0 counted |

I reproduced their distinguishing inputs directly, without running pytest.

The new private outcome type also survived process boundaries. One and two workers both produced seven counted losses in ten draws, with identical surviving values `[1.99203073, 4.56593394, 3.02739760]`.

The smaller `_projection_rank.py` change between `f7f3e0af` and `7a19cda9` defers formatting the stratum label until a refusal occurs. I found no change to the rank decision or exception class there. Existing tests check the label on refusal. I did not establish a test that specifically requires lazy formatting on successful inputs.

## Review limits

I inspected the relevant call paths and ran short targeted fits. I did not run a test suite, a simulation study, a longitudinal fit, or an exhaustive combination of links, sampling schemes, continuous doses and repeated folds. The CTMLE evidence is one short fit. The worker probe uses an intentionally artificial refusal.

The blocker does not depend on those untested combinations.

## Commits and materials read

- Library `7a19cda9` → `99c12bd271e9b8c6d68354ca36a3870538db978d`, complete requested diff.
- Library `f7f3e0af` → `7a19cda9`, restricted to `src/cleverly/estimators/_projection_rank.py`.
- Plans `158dee1a9d2874f42489aa62260d7fe05a4a9048`, relevant sections of X333 plan rev 6 and `independent-review-check.md`.
- Relevant implementation call sites and unit-test definitions at the requested library checkout.

No other review was opened.

## Probe scripts

These are the short forms of the scripts I ran. They reuse only fixture definitions from the test module. No test function is executed.

### Common setup and fit probes

```bash
sed -n '1,98p' tests/unit/test_projection_fold_rank.py |
    sed '/import pytest/d' > ../probe.py
```

Appended Python follows.

```python
from collections import Counter

errors = Counter()
old = TMLE._bootstrap_point_estimates

def spy(*args, **kw):
    try:
        return old(*args, **kw)
    except Exception as e:
        errors[type(e).__name__, str(e)[:65]] += 1
        raise

TMLE._bootstrap_point_estimates = spy

def run(tag, d, b=40, **k):
    errors.clear()
    try:
        r = fit(d, n_bootstrap=b, **k).single()
        z = r.bootstrap
        n = next(iter(r.estimates))
        print(tag, z.n_failed, z.n_unidentified, n,
              r.estimates[n].bootstrap.ci,
              r.contrast(lambda x: x[0], [n]).bootstrap.ci,
              errors)
    except Exception as e:
        print(tag, type(e), str(e)[:230], errors)

s = np.arange(N) % 2
def strata(d):
    return d.assign(S=s)

a = msm(additive=True)
st = dict(columns=dict(strata="S"), cross_fit=False)
d = strata(frame([0, 1, 2, 3]))

run("scaled", d.assign(V=100*(1-2*s)+.95*d.V),
    60, **st, **a)

for k in (a, contrast(), contrast("log_ratio")):
    run("stratum", strata(frame([0, 1], treated=[0., 1.])),
        60, **st, **k)

for k in (a, contrast()):
    run("fold", frame([f[0] for f in FOLDS]),
        targeting_scheme="fold", **k)

run("ct", frame([0, 1], treated=[0., 1.]), 12,
    estimator=CTMLE, strategy="oat",
    oat_design="per_arm", **contrast())
```

### Positive-valued example, hand calculation and new-test probes

`more.py` reused the common setup through the assignment of `d`.

```python
run("positive", d.assign(V=100+20*s+(1+.4*s)*d.V),
    60, **st, **a)

for j in (1, 2):
    x = np.column_stack((
        np.ones(300), np.tile([0, 1], 150),
        100+(np.arange(300) < 2*j)))
    h = x.T @ x / 300
    scale = np.sqrt(np.outer(h.diagonal(), h.diagonal()))
    print(j, 1/np.linalg.cond(h), 1/np.linalg.cond(h/scale))

u = frame([f[i] for f in FOLDS for i in range(5)],
          treated=np.tile([0, 1, 0, 1, 0], 5))
run("interaction", u, 16, targeting_scheme="fold", **msm())

from cleverly.data import CausalData
c = CausalData.from_frame(frame([]), outcome="Y",
                          treatment="A", covariates=["W"])
it = iter(["oops", {"m": (1., 1.)}, {"m": (2., 1.)}])
try:
    print(run_bootstrap(c, lambda _: next(it),
                        n_replicates=3,
                        random_state=0).n_unidentified)
except Exception as e:
    print(type(e), e)

print(unidentified_update(
    np.ones((30, 2)),
    lambda: iter([np.array([[1., 1.0000023]])])))
```

### Guard and stratum mutation probes

`verify.py` used the common setup and the positive example, followed by the fold example. `check.py` used the common setup and the two contrast examples.

```python
# verify.py
run("positive", d.assign(V=100+20*s+(1+.4*s)*d.V),
    60, **st, **a)
run("fold", frame([f[0] for f in FOLDS]),
    targeting_scheme="fold", **a)

# check.py
for scale in ("difference", "log_ratio"):
    run(scale, strata(frame([0, 1], treated=[0., 1.])),
        60, **st, **contrast(scale))
```

### Worker probe

`worker.py` reused the common setup.

```python
from cleverly.data import CausalData
c = CausalData.from_frame(frame([]), outcome="Y",
                          treatment="A", covariates=["W"])

def refit(x):
    if x.outcome[0] > 5:
        raise _UnidentifiedProjectionError("rank")
    return {"m": (x.outcome[0], 1.)}

for j in (1, 2):
    z = run_bootstrap(c, refit, n_replicates=10,
                      random_state=0, n_jobs=j)
    print(j, z.n_failed, z.n_unidentified, z.draws["m"])
```

## Commands and tools

One persistent Bash shell, accessed through shell execution and session input/output polling. Tools used were Git, Python, pip, Bash built-ins, `cat`, `sed`, `grep`, `head`, `tail`, `cut`, `wc`, `ls`, `mkdir` and `cp`. **No app, connector, browser, `gh`, push or post.** All writable paths were under `/dev/shm`.

The command list below is condensed by grouping repeated reads and substituting the two public repository URLs supplied in the question.

```bash
cd /dev/shm
HISTFILE=/dev/null bash --noprofile --norc
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export GIT_PAGER=cat

git clone -q --filter=blob:none --no-checkout "$LIBRARY_URL" tmle
cd tmle
git fetch -q origin claude/project-thread-mb414w
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 99c12bd271e9b8c6d68354ca36a3870538db978d
git worktree add -q /dev/shm/pre 7a19cda9

cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$PLANS_URL" plans
cd plans
git checkout -q 158dee1a9d2874f42489aa62260d7fe05a4a9048 -- \
  rows/X333/{plan.md,independent-review.md,independent-review-check.md,evidence-build,evidence-review}

cd /dev/shm/tmle
p=/dev/shm/plans/rows/X333
g=src/cleverly
m=$g/estimators/tmle.py
t=tests/unit/test_projection_fold_rank.py

git diff --stat 7a19cda9 99c12bd2
git diff 7a19cda9 99c12bd2
git diff f7f3e0af 7a19cda9 -- $g/estimators/_projection_rank.py
git diff f7f3e0af 7a19cda9 -- $g/estimators/_projection_rank.py | head -38
wc -l $p/*.md
ls $p/evidence-{build,review}
cat $p/independent-review-check.md
grep -inE 'R5|bootstrap|report|ltmle|ctmle|strat|longitudinal|rank' $p/plan.md
sed -n '26,53p;148,175p;178,196p;251,261p' $p/plan.md

grep -A15 '^dependencies' pyproject.toml
PYTHONPATH=src python -c 'import cleverly'
export PYTHONPATH=/dev/shm/deps:src
python -m pip install -q --target=/dev/shm/deps --no-deps narwhals
python -c 'import sklearn,numpy,pandas;print(sklearn.__version__,numpy.__version__,pandas.__version__)'
python -c 'import cleverly'
python -m pip install -q --target=/dev/shm/deps --no-deps cloudpickle
python -c 'import cleverly,pytest'

# Source and test searches, grouped by search terms.
grep -rnE 'msm\.subset\(|contrast\.subset\(|_UnidentifiedProjectionError|refuse_unidentified_projection\(' $g
grep -rn 'n_unidentified' $g
grep -rn 'n_unidentified' tests/unit | cut -c1-125 | head -40
grep -rnE 'refuse_unidentified_projection|_preflight_projection_rank' tests/unit | head -35
grep -rn 'stratum_label' tests/unit | head -18
grep -nE 'subset\(|full_rank|check_rank|_MIN_RCOND' $g/{msm,effect_modification}.py
grep -A55 'def check_projection_rank' $g/msm.py
grep -nE 'strat|_fold_estimates|index=|cell_rows=|_estimates_for|bootstrap' $m
grep -nE 'bootstrap|_repeat_draws' $g/estimators/ctmle.py | tail -32
grep -rnE 'check_projection_rank|MSMSet|BootstrapResult\(' $g/longitudinal | head -40
grep -nE 'bootstrap|refit' $g/longitudinal/estimator.py | tail -28
grep -nE 'def |class |rank|identif' $g/longitudinal/msm.py
grep -nE 'def |class |n_unidentified =' $g/inference/bootstrap.py
grep -nE 'def |stratum_label' $g/estimators/_projection_rank.py
grep -A38 'def projection_rows' $g/estimators/_projection_rank.py
grep -n 'def stratum_label' $g/data*.py $g/data/*.py
grep -nE 'bootstrap|unidentified|CTMLE|oat|stratum|strata' $t

# Source excerpts, with repeated and overlapping reads combined.
head -115 $t
head -34 $t
sed -n '32,46p;155,205p;256,277p;343,365p;385,407p;432,460p;506,537p' $t
sed -n '8448,8490p;9390,9428p;10158,10227p;11195,11223p;11240,11380p;11610,11640p;11726,11758p;11830,11920p' $m
sed -n '33,70p;125,208p;231,247p;274,310p' $g/estimators/_projection_rank.py
sed -n '535,580p' $g/estimators/_strata.py
sed -n '683,711p' $g/effect_modification.py
sed -n '1325,1340p;1684,1722p' $g/msm.py
sed -n '2255,2300p' $g/inference/results.py
sed -n '941,960p;807,824p' $g/inference/bootstrap.py
sed -n '1414,1438p' $g/data/causal_data.py

# Probe creation. The heredoc bodies are printed above.
sed -n '1,98p' $t | sed '/import pytest/d' > ../probe.py
tail -5 ../probe.py
cat >> ../probe.py <<'PY'
# Common setup and fit probes
PY
for v in tmle pre; do
  echo "$v"
  PYTHONPATH=../$v/src:../deps python -u ../probe.py
done

sed '/^run(.scaled/,$d' ../probe.py > ../more.py
cat >> ../more.py <<'PY'
# Positive-valued example, hand calculation and new-test probes
PY
for v in tmle pre; do
  echo "$v"
  PYTHONPATH=../$v/src:../deps python -u ../more.py
done

mkdir -p ../guard
cp -r src/cleverly ../guard/
sed -i '11283a\                if cell_rows is not None: raise' \
  ../guard/cleverly/estimators/tmle.py
sed '/^for j/,$d' ../more.py > ../verify.py
echo "run('fold',frame([f[0] for f in FOLDS]),targeting_scheme='fold',**a)" >> ../verify.py
PYTHONPATH=../guard:../deps python -u ../verify.py

sed -i '568d' ../guard/cleverly/estimators/_strata.py
sed '/^run(.scaled/,$d' ../probe.py > ../check.py
cat >> ../check.py <<'PY'
# Stratum mutation probe
PY
PYTHONPATH=../guard:../deps python -u ../check.py

sed '/^run(.scaled/,$d' ../probe.py > ../worker.py
cat >> ../worker.py <<'PY'
# Worker probe
PY
python ../worker.py
exit
```