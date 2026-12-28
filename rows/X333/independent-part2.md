# X333 independent review, second part

**Verdict: Request changes.** The ordinary missing-feature case works, but the coding-invariance claim fails on two identifiable designs. Both failures can pass the convergence checks.

**2 blockers · 2 majors · 1 minor**

I reviewed R1 and R4 only. The two blockers use deliberately ill-conditioned inputs. The first also isolates a regression introduced by the last commit.

## (1) Does the singular solver solve the right equation?

### Blocker 1 — The solver can silently discard an identifiable direction

**Location:** `src/cleverly/fluctuation/iterative.py:1516,1530–1538`, `src/cleverly/estimators/tmle.py:10912–10917`  
**Confidence:** High.

The scaled pseudoinverse is mathematically appropriate for an exactly dependent design when it discards only the null space.

Writing \(D=\operatorname{diag}(H)^{1/2}\), the implemented step is

\[
D^{-1}(D^{-1}HD^{-1})^+D^{-1}g.
\]

It solves \(H\epsilon=g\) when the scaled gradient belongs to the retained eigenspace. The implementation never checks that condition.

A genuinely absent feature activates the singular branch. That branch then discards **every** direction below its Hessian cutoff, including identifiable directions belonging to other modifiers.

I constructed a fold missing binary `V`, with continuous `U` narrowly distributed there. The outcome depends on the standardized variation of `U`. I used a constant outcome learner and constant propensity learner, one split, continuous outcomes and iterative logistic targeting.

Adding one to `U` must leave its slope unchanged.

| Coding of `U` in fold 0 | Slope | Plug-in SE | Score along standardized `U` | Converged |
|---|---:|---:|---:|---|
| \(10^{-6}z\) | −0.0317605384 | 0.1499347850 | \(1.35\times10^{-15}\) | Yes |
| \(1+10^{-6}z\) | −0.0317735527 | 0.1498812874 | **0.07745757** | Yes |
| Shifted, previous cutoff `1e-14` | −0.0317605384 | 0.1499347850 | \(9.56\times10^{-13}\) | Yes |

Here `tol=1e-7`. The shifted fit's reported relative score is `1.92349e-8`. The only warning concerns the missing `V`.

At the **default** tolerance `1e-10`, using a narrower spread of `1e-9`, the same failure occurs. The reported relative score is `1.92349e-11`, while the standardized score is `0.07745759`.

The reported variance is computed from a different targeted regression after recoding. The claimed justification that every identifiable direction has been targeted therefore fails. These examples receive `few_deciding_units_plugin`, which withholds ordinary inference but still exposes the affected estimate and plug-in SE.

**Smallest fix:** Determine the estimable subspace from the weighted design itself. Solve there using QR or SVD, avoiding a second, substantially coarser rank decision on the normal equations. Check convergence in that subspace. At minimum, explicitly flag a discarded direction with a material score.

### Reproduction

The following common setup uses the permitted test file's data and model constructors. All later probes use these imports.

```python
from test_projection_fold_rank import *
from test_projection_fold_rank import _beside_a_continuous_modifier as both
from sklearn.dummy import DummyRegressor
from cleverly.estimators.serialize import dumps, loads
from cleverly.estimators._projection_rank import (
    independent_columns, dependent_columns
)

def run(d, **kw):
    return fit(d, targeting_scheme="fold", **kw).single()

def fl(r):
    return next(iter(r.fluctuations.values()))

i = FOLDS[0]
z = np.random.default_rng(3).normal(size=N)

def narrow(link, delta, shift, tol=1e-10):
    d = frame(np.concatenate([t[:30] for t in FOLDS[1:]]))
    d = d.assign(U=z + shift)
    d.loc[i, "U"] = shift + delta*z[i]
    d.loc[i, "Y"] += 2*z[i]*d.A[i]
    r = run(d, outcome_learner=DummyRegressor(),
            tol=tol, **both(link))
    f = fl(r)
    e = list(r.estimates.values())[-1]
    a = d.A.values[i]
    p = r.nuisance.propensity.arm(1.)[i]
    g = np.where(a, p, 1-p)
    score = z[i]*(2*a-1)*(d.Y.values[i]/20-f.targeted.observed[i])/g
    print(e.psi, e.plugin_std_error, f.converged,
          f.folds[0].trace[-1], score.mean())
    return r

for s in (0, 1):
    narrow("difference", 1e-6, s, 1e-7)
    narrow("difference", 1e-9, s)
```

For the previous-cutoff comparison, change only `_SINGULAR_RCOND` to `1e-14` in a copy of the head source.

**What is sound here:** For an exactly absent column with otherwise well-conditioned supported directions, the gradient's null component is zero. Dropping that component is correct. A redundant nonzero constant column works too. The ordinary singular-fold examples support retaining the whole-sample headline and its existing variance calculation.

## (2) Can the rank rules disagree?

### Blocker 2 — Log-ratio targeting discards a real direction before Newton even starts

**Location:** `src/cleverly/estimators/_projection_rank.py:142–163`, `src/cleverly/estimators/targeting.py:1005–1009,1033–1047`, `docs/technical-reference/msm-projections.md:564–570`  
**Confidence:** High.

The log-ratio alternation uses `independent_columns` to decide which coefficients to fit. This uses the reporting threshold on the Gram matrix. A column can fail that threshold without being a linear combination of the retained columns.

I used the same construction as finding 1, with `delta=1e-5` and the default tolerance. This is less extreme than the first example and is close to the near-collinearity already tested in the change.

| Coding | Columns retained | `U` slope | Plug-in SE |
|---|---|---:|---:|
| \(10^{-5}z\) | Intercept, `U` | −0.0015429910 | 0.0290241322 |
| \(1+10^{-5}z\) | Intercept only | −0.0032313138 | 0.0290004852 |

Both the fluctuation and projection report convergence. The slope moves by **0.058 standard errors**, over twice its original magnitude. The projected log-ratio moment along the omitted standardized direction is `−0.03502473` in the shifted fit.

The two nonzero singular values of the normalized intercept and shifted `U` are `1.41421356` and `6.10693e-6`. Their ratio is approximately `4.32e-6`. The direction is well above the design SVD cutoff. Squaring the ratio puts it below the reporting cutoff.

This is a separate failure from finding 1. Changing the Newton cutoff alone cannot restore a direction already omitted when constructing the log-ratio projection.

**Smallest fix:** Separate the decision to suppress coefficients from the numerical basis used for the alternation. Construct the latter from the weighted design's supported column space, and verify the original projection moments before declaring convergence.

```python
for s in (0, 1):
    r = narrow("log_ratio", 1e-5, s)
    f = fl(r)
    x = r.nuisance.effect_modification.design[i]
    print(independent_columns(x.T @ x))
    print(f.projection.folds[0].converged)
    q0, q1 = [f.targeted.arms[j][i] for j in (0, 1)]
    v = q1.sum() / (q0 + q1).sum()
    print(np.mean(z[i] * ((q0 + q1)*v - q1)))
```

The last calculation checks the intercept-only projection used in the shifted case.

### The actual rank rules

There are three relevant numerical decisions, plus the existing MSM constructor check.

| Decision | Matrix | Relative cutoff |
|---|---|---:|
| Omit a fold's projection | Unit-diagonal Gram | `1e-10` |
| Mark an update dependent | Column-normalized weighted design | `1e-10` |
| Discard Newton directions when marked dependent | Unit-diagonal Hessian | `1e-12` |
| Existing MSM subset check | Unscaled Gram | `1e-10` |

For otherwise identical matrices, the first corresponds to a design singular-value ratio around `1e-5`, and the third around `1e-6`. The second operates directly at `1e-10`. Logistic curvature and the clever covariate can further separate them.

**Scale:** Pure nonzero rescaling is handled well by the normalized tests away from their boundaries. The unscaled MSM constructor still changes the reporting verdict.

**Coding:** Translation changes normalized column angles. Findings 1 and 2 demonstrate the consequence.

**Weights:** Zero-weight rows are excluded. Very small positive weights can move only the update across its threshold, as in finding 3.

**Clusters:** No finding. The rank functions do not use cluster identifiers directly. Clustering changes the folds and potentially which independent units carry the feature. I found no basis for requiring a separate cluster-rank test for the algebraic projection.

## (3) Can a fit without such a fold change?

### Major 1 — A full-rank fold report does not guarantee an unchanged fit

**Location:** `src/cleverly/estimators/tmle.py:10910–10917`, `src/cleverly/estimators/_projection_rank.py:118–139`  
**Confidence:** High.

The new singular solver is selected from the observed update design independently of the fold projection's rank.

I constructed an additive MSM where `V` equals treatment in one fold except for one observation with positive weight `1e-20`. Both treatment levels and both modifier levels are present. The full counterfactual projection is well conditioned. The update is mathematically identified by the exceptional observation.

This is a **contrived extreme-weight example**. It matters to the absolute bit-for-bit claim.

With linear fluctuation and the original coding, the base and head treatment coefficients are `1.687939032182286` and `1.6879390321822842`. Both publish every fold's coefficients.

Adding one to `V` produces a much larger difference.

| Linear fluctuation | Treatment coefficient | `V` coefficient |
|---|---:|---:|
| Base, shifted | 3.440693 | −0.761300 |
| Head, shifted | 1.872610 | 0.803285 |
| Head, unshifted | 1.687939 | 0.987544 |

The head's default logistic treatment coefficient also changes from `1.688948` to `1.874118` under the shift. All these head fits report convergence and retain their fold reports.

The base is already numerically unreliable on this input. The issue is the unrestricted invariance claim and the head's silent treatment of a practically unsupported direction.

**Smallest fix:** Narrow the unchanged-fit guarantee to designs whose update remains numerically full rank. When the solver drops a direction that the prediction design reads, issue an explicit numerical-identification failure instead of silently selecting a coding-dependent solution.

```python
d = frame(np.arange(150)).assign(wt=1.)
d.loc[i, "V"] = d.loc[i, "A"]
d.loc[i[0], "V"] = 1 - d.A[i[0]]
d.loc[i[0], "wt"] = 1e-20

for s in (0, 1):
    for kind in ("linear", "logistic"):
        r = run(d.assign(V=d.V+s), **msm(additive=True),
                outcome_learner=DummyRegressor(),
                columns={"weights":"wt"}, fluctuation=kind)
        print(bool(r.cv_targeting.fold_evaluated),
              fl(r).folds[0].converged,
              [(e.psi, e.plugin_std_error)
               for e in r.estimates.values()])
```

Run with the base and head source directories separately.

### Ordinary comparisons — no finding

I compared **56 configurations** across the two revisions, including ordinary arm effects, both effect-modification scales, identity and log MSM, linear and logistic fluctuations, declared stopping rules, weights, clusters, repeats, pooled targeting, in-sample fits, one-step targeting and bootstrap fits.

All compared numerical byte fingerprints matched. The comparison included estimates, plug-in SEs, variances, influence curves, targeting coefficients, scores, targeted predictions, fold estimates, fold-evaluated curves, bootstrap draws and replicate standard errors.

The comparison did not cover every possible serialized field.

```python
import hashlib

d = frame(np.arange(0, N, 2)).assign(
    wt=np.linspace(.2, 2, N), id=np.arange(N)//3)

cases = [
    {}, dict(fluctuation="linear"),
    dict(stopping="scaled_var"), dict(stopping="sample_size"),
    dict(columns={"weights":"wt"}), dict(columns={"id":"id"}),
    dict(repeats=2), dict(targeting="one_step"),
    dict(targeting_scheme="pooled"),
    dict(cross_fit=False, targeting_scheme="pooled"),
    dict(n_bootstrap=6), dict(cv_evaluation=True, n_bootstrap=6)
]

for name, axis in dict(plain={}, **AXES).items():
    for j, opts in enumerate(cases):
        if j == 11 and axis:
            continue
        r = fit(d, **({"targeting_scheme":"fold"} |
                      axis | opts)).single()
        a = []
        for e in r.estimates.values():
            a.extend([e.psi, e.variance, e.plugin_std_error,
                      *e.influence_curve])
        for f in r.fluctuations.values():
            a.extend([*f.epsilon, *f.score, *f.targeted.observed])
            for v in f.targeted.arms.values():
                a.extend(v)
        if r.cv_targeting:
            for e in r.cv_targeting.fold_evaluated.values():
                a.extend([e.psi, e.variance, *e.influence_curve])
            for v in r.cv_targeting.fold_estimates.values():
                a.extend(v)
        if r.bootstrap:
            for k, v in r.bootstrap.draws.items():
                a.extend(v)
                a.extend(r.bootstrap.std_errors[k])
        print(name, j, hashlib.sha256(
            np.asarray(a, float).tobytes()).hexdigest()[:16])
```

## (4) Bootstrap headlines, seeds and intervals

**No finding in the report-skipping change itself.** Its effect needs distinguishing from the effect of retaining previously lost replicates.

`src/cleverly/estimators/tmle.py:10138–10145,12249–12263` correctly preserves the fold report when it supplies the headline.

For a rare-feature difference projection with 16 bootstrap draws:

| Version | Failed draws | Percentile limits |
|---|---:|---|
| Base | 14 | `[0.660549, 0.814530]` |
| Head | 0 | `[0.063476, 1.903677]` |
| Head forced to build fold reports | 0 | `[0.063476, 1.903677]` |

The two surviving base values occur in the head at the same positions in the resampling sequence. The head and forced-report output matched. The changed interval versus base is expected from retaining 14 additional draws. Sixteen draws are sufficient for this software check, not for inference.

I also compared a weighted ATE with `cv_evaluation=True`. The six recorded bootstrap seeds matched exactly, as did the draws and interval `[1.513061, 1.904293]`.

A replicate with an ordinary missing-feature fold follows the main fit's targeting behavior. The same numerical vulnerabilities described in (1) and (2) are inherited by refits.

```python
d = frame([t[0] for t in FOLDS], treated=[0,1,0,1,0])

def bootstrap_probe():
    r = run(d, n_bootstrap=16, **contrast())
    b = r.bootstrap
    k = list(b.draws)[-1]
    print(b.n_failed, b.n_unidentified, b.interval(k).ci, b.draws[k])

bootstrap_probe()

# Head only, in a fresh process for the comparison
old = TMLE._retarget_detailed
def force(*a, **kw):
    kw["fold_report"] = True
    return old(*a, **kw)
TMLE._retarget_detailed = force
bootstrap_probe()
```

Seed and CV headline control:

```python
import cleverly.inference.bootstrap as B
old = B._bootstrap_design
def record(*a, **kw):
    b = old(*a, **kw)
    print([d.seed for d in b.draws])
    return b
B._bootstrap_design = record

d = frame(np.arange(0,N,2)).assign(wt=np.linspace(.2,2,N))
r = run(d, columns={"weights":"wt"}, estimands=("ate",),
        cv_evaluation=True, n_bootstrap=6)
print(r.bootstrap.draws["ate"], r.bootstrap.interval("ate").ci)
```

## (5) Warnings, reports, saved results and tests

### Major 2 — The tests miss consequential solver and bootstrap mutations

**Location:** `tests/unit/test_projection_fold_rank.py:711–780,985–1011`  
**Confidence:** High.

The unmodified test file passed all 96 tests. I then ran that same file against separate source copies with individual changes removed or altered.

| Mutation | Failures |
|---|---:|
| Remove singular handling from ordinary logistic solve | 4 |
| Remove singular handling from linear solve | 3 |
| Disable log-ratio singular marking | 2 |
| Build fold reports in bootstrap replicates | 1 |
| Remove singular handling from declared-stopping solve | **0** |
| Revert final cutoff to `1e-14` | **0** |
| Change cutoff to `1e-10` | **0** |
| Change cutoff to `1e-16` | **0** |
| Remove singular reset when stitching | **0** |
| Remove both `cv_evaluation=True` exceptions to skipping | **0** |

The surviving mutations are not equally consequential. Two have readily demonstrated effects.

- With declared stopping and a missing feature beside a continuous modifier, removing the fix at `iterative.py:898` changes a log-ratio slope from `0.172934` to `0.136253` and loses convergence.
- Removing the CV exception changes the weighted ATE bootstrap interval from `[1.513061, 1.904293]` to `[1.519378, 1.907833]`, with identical seeds.

The existing near-collinearity test checks convergence without checking the score along the weak direction. It also lacks an additional exactly absent column, which is what activates the singular branch in finding 1.

**Smallest fix:** Add the two blocker probes as regression tests, the following declared-stopping example, and a weighted CV bootstrap comparison. Assert standardized score residuals and numerical results alongside convergence.

```python
z = np.random.default_rng(104).normal(size=N)
d = missing_fold().assign(U=z)
d.Y += z*d.A

for stop in ("sample_size", "scaled_var"):
    for s in (0, 60):
        r = run(coded(d, (s, s+1)), stopping=stop,
                **both("log_ratio"))
        e = list(r.estimates.values())[-1]
        print(e.psi, e.plugin_std_error, fl(r).converged)
```

Run against head and a copy with `singular=False` at `iterative.py:898`. For the CV mutation, use the seed probe in (4).

### Minor 1 — The warning overstates numerical rank failure

**Location:** `src/cleverly/estimators/_projection_rank.py:472–488`, `src/cleverly/estimators/tmle.py:12972–12980`  
**Confidence:** High.

The warning concludes that the projection has no unique solution even when the reason is the existing unscaled MSM conditioning threshold.

I reproduced this with a continuous modifier measured in different units.

| Multiplier | Normalized Gram unidentified terms | Dependent design | Fold report |
|---|---|---|---|
| `1` | `()` | False | Present |
| `5000` | `()` | False | Absent |
| `1e-5` | `()` | False | Absent |

The model is algebraically full rank. Suppressing an unreliable numerical calculation is reasonable. Telling the user there is no unique solution misdiagnoses it.

**Smallest fix:** Give the unscaled-conditioning refusal its own warning ending, explaining that the coefficient calculation is numerically unreliable in those units. Reserve the non-uniqueness explanation for actual rank loss.

```python
for scale in (1., 5000., 1e-5):
    v = np.random.default_rng(0).normal(size=N)*scale
    v[FOLDS[0]] *= 10
    x = np.c_[np.ones(N), v][FOLDS[0]]
    r = run(frame([0]).assign(V=v), **msm(additive=True))
    print(scale, unidentified_terms(x.T@x),
          dependent_columns(x), bool(r.cv_targeting.fold_evaluated))
    r.estimator.retarget(r.data, r.nuisance,
                         estimands=tuple(r.config.estimands))
```

### Report and serialization — no finding

For the ordinary missing-feature examples, the headline survives, `fold_evaluated`, `fold_estimates` and the fold variance mapping are empty, and the singular log-ratio fold carries `NaN` coefficients. Whole-sample coefficients remain finite.

The serialization round trip preserved the omission and `NaN` marker.

```python
r = run(missing_fold(), **contrast("log_ratio"))
s = loads(dumps(r))
for x in (r, s):
    print(x.cv_targeting.fold_evaluated,
          x.cv_targeting.fold_estimates,
          x.cv_targeting.variance,
          fl(x).projection.folds[0].beta,
          fl(x).projection.beta)
```

The first-draw behavior of `fold_estimates` under repeats agrees with the new documentation. The combined fold-evaluated report uses the intersection across repeats.

## What I checked and found sound

- The scaled inverse solves the supported score equation for exact dependencies in otherwise well-conditioned designs.
- The whole-sample projection and variance machinery remain available when an individual fold's projection is undefined. The fold report is dispensable for these calculations.
- The zero-weight projection-fold path preserves initial predictions and records a zero update.
- The ordinary full-rank comparisons matched the base.
- The bootstrap report optimization preserved the tested headlines, seeds and intervals when the usable resamples were held fixed.
- The named tests cover ordinary singular folds, binary logit, dose, intermediate, clusters, repeats and several stopping rules.
- I also checked the log-ratio distinction between the stitched score and the score at the whole-sample coefficient. On `missing_fold()` the stitched residual score was approximately `[6.15e-13, −6.41e-15]`, whereas substituting the whole-sample coefficient gave `[−0.001562, −0.001137]`. This distinction exists with complete folds too. I would avoid interpreting the fold-targeting guarantee as exact solution of the latter equation.

Short form of that additional check:

```python
from scipy.special import expit
d = missing_fold()
r = run(d, **contrast("log_ratio"))
f = fl(r)
x = r.nuisance.effect_modification.design
a = d.A.values
p = r.nuisance.propensity.arm(1.)
g = np.where(a, p, 1-p)
res = d.Y.values - 20*f.targeted.observed
q0, q1 = [20*f.targeted.arms[j] for j in (0,1)]
e = expit(x @ f.projection.beta)
h = e.copy()
for j, b in zip(FOLDS, f.projection.folds):
    h[j] = (expit(x[j] @ b.beta) if np.isfinite(b.beta).all()
            else q1[j].sum()/(q1[j]+q0[j]).sum())
for v in (e, h):
    print(x.T @ ((v-a)*res/g) / N)
```

## Limits

I did not establish finite-sample coverage, run a study, independently derive the complete leverage-corrected variance, or test every estimator and serialization route. The plug-in SEs in the counterexamples are numerical diagnostics. I make no claim about the magnitude of population coverage error.

I did not review R2, R3, R5 or R6, or open any other file in the plan folder.

The initial shell exited when I interrupted a stalled clone. I used one replacement shell for the remaining review. The full-history clone was too slow, so I obtained the exact head and base through a six-commit shallow fetch, created the requested base worktree, and verified both hashes. The diff was exactly 15 files, 746 insertions and 68 deletions. The initial pytest invocation encountered an unavailable `pyarrow` dependency in the repository-wide conftest. I ran only the specified test file with that conftest disabled.

## Commits read

| Commit | Change |
|---|---|
| `df2ab600` | Comparison base |
| `9cb0e7e` | Fold projection omission |
| `ab25b78` | Bootstrap report suppression |
| `4d04558` | Singular solver and reporting adjustments |
| `1f93900` | Design-SVD dependence check |
| `390cb8f` | Final Hessian cutoff |

Plan revision 6 at `d2250a6a8200`, with `scope.md`.

## Commands and tools used

Shell only, through `exec_command` and `write_stdin`. **No app, connector, browser, `gh`, subagent, push or post.** All created files and source mutations were under `/dev/shm`.

Below is the command list in short form. Repeated inspections and polling are grouped. Repository URLs are represented by the supplied public repository names.

```bash
bash --noprofile --norc -i
cd /dev/shm
unset HISTFILE
export HOME=/dev/shm TMPDIR=/dev/shm
export GIT_TERMINAL_PROMPT=0 GIT_PAGER=cat
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
stty -echo

git clone -q --filter=blob:none --no-checkout "$TMLE_URL" tmle
git clone -q --filter=blob:none --no-checkout "$PLANS_URL" plans
# Interrupted stalled first shell, restarted and inspected /dev/shm.
ls -la
df -h .
timeout 150 git clone --progress --filter=blob:none --no-checkout \
    "$TMLE_URL" tmle
timeout 150 git clone --progress --filter=blob:none --no-checkout \
    "$PLANS_URL" plans
git -C plans fetch -q origin "$PLAN"
git -C plans checkout -q "$PLAN" -- rows/X333/{plan,scope}.md
git -C plans rev-parse :rows/X333/plan.md "$PLAN:rows/X333/plan.md"
git -C plans status --short -- rows/X333/{plan,scope}.md

git init -q shallow
git -C shallow remote add origin "$TMLE_URL"
cd shallow
git fetch --depth=6 --filter=blob:none origin "$HEAD"
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q "$HEAD"
git worktree add -q --detach ../base "$BASE"
git rev-parse HEAD
git -C ../base rev-parse HEAD
git log --oneline -6
git log --format='%h %b' "$BASE..HEAD"
git log --oneline --stat "$BASE..HEAD"
git diff --name-status "$BASE" HEAD
git diff --stat "$BASE" HEAD
git diff "$BASE" HEAD -- src docs tests/unit/test_projection_fold_rank.py
git diff -U0 "$BASE" HEAD -- tests/unit/test_projection_fold_rank.py
git diff HEAD~1 HEAD -- src/cleverly/fluctuation/iterative.py
git diff --check "$BASE" HEAD
git ls-tree -r --name-only HEAD src
git status --short
git -C ../base status --short
git worktree list

python -V
python -m pip --version
python -c 'import numpy, scipy, pandas, sklearn, pytest'
python -c 'import sklearn, narwhals, cloudpickle'
python -m pip install --no-cache-dir -q -t /dev/shm/deps \
    narwhals cloudpickle pytest
```

I used `curl` for the public Git upload-pack availability check and the pinned raw `pyproject.toml`, `_projection_rank.py` and `test_projection_fold_rank.py` while the clone was pending.

Source inspection used `cat`, `sed`, `grep`, `head`, `tail` and `wc` on the two permitted plan files, the diff, the changed files and these supporting library files:

```text
effect_modification.py
msm.py
estimators/{serialize,ctmle,two_phase}.py
fluctuation/_score.py
inference/{bootstrap,influence,_projection_leverage}.py
riesz/engine.py
```

Probe and comparison commands, with the scripts abbreviated above:

```bash
export PYTHONPATH=/dev/shm/deps:/dev/shm/shallow/src:/dev/shm/shallow/tests/unit

python -m pytest -q tests/unit/test_projection_fold_rank.py
python -m pytest --noconftest -c /dev/null -q \
    tests/unit/test_projection_fold_rank.py

python ../probe.py
python ../near.py
python ../near2.py
python ../tiny.py
python ../finalprobe.py
python ../final2.py
python ../ic.py
python ../scale.py
python ../boot.py force

for dir in base shallow; do
  for probe in compare extra weak weak2 boot plain ate cvtest; do
    PYTHONPATH=/dev/shm/$dir/src:$PYTHONPATH python ../$probe.py
  done
done
# Other source-copy comparisons
# rule.py against ruled and shallow
# boundary.py against old and shallow
# cvtest.py against cv

diff -u ../base.log ../shallow.log
cmp ../base.log ../shallow.log
cmp ../base.cv ../shallow.cv
cmp ../shallow.b ../force.b
```

The auxiliary `extra`, `plain` and `ate` probes set one fold's weights to zero and compared ordinary fits with `_bootstrap_point_estimates`. The ordinary all-target arm fit raised the same zero-weight error in both revisions. I did not count that pre-existing behavior as a finding.

Mutation commands, abbreviated by individual `sed` replacement:

```bash
mkdir -p /dev/shm/$variant
cp -r src /dev/shm/$variant/
# Apply one mutation per copy with sed -i:
# iterative.py:744,898,1573  submodel.singular -> False separately
# iterative.py:1516          1e-12 -> 1e-14, 1e-16, 1e-10 separately
# targeting.py:1008          dependent = False
# tmle.py:12255              fold_report=False -> True
# submodel.py:1774           remove singular=False
# tmle.py:10140-10141        require fold_report even for CV evaluation

PYTHONPATH=/dev/shm/$variant/src:$PYTHONPATH \
  python -m pytest --noconftest -c /dev/null -q \
  tests/unit/test_projection_fold_rank.py

wait
cd /dev/shm
mv shallow tmle
cd tmle
git worktree repair ../base
git worktree list
git status --short
git -C ../base status --short
```

Shell housekeeping and progress checks additionally used `pwd`, `ls`, `du`, `jobs`, `kill -0`, `sleep`, `tail`, `printf`, `echo`, `export`, `unset`, `timeout`, `wait`, shell loops, redirection and here-documents. Both final worktrees were clean.