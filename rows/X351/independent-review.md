X351 independent review of the finished change

# Verdict — Request changes

**2 blockers · 1 major · 3 minors**

The new metric fixes the original coding problem on the ordinary fits I tried. Two counterexamples remain inside the plan’s stated range. A hazard fit can change from unconverged to converged when a binary modifier is shifted by one. A converged Newton projection can exceed the plan’s numerical acceptance criterion under a change of units.

The second difference is small in practical terms. The first changes what the library tells the user about whether targeting succeeded.

## Findings

### 1. Blocker — A shifted modifier can hide an unsolved hazard equation

`src/cleverly/longitudinal/hazard.py:4517-4521`, `:4549-4553`

**Input.** `LTMLE(msm=)`, hazard one-step, `scaled_var`, 120 subjects, two event times, four working-model terms. Eight subjects have a binary feature, four in each treatment arm. None experiences the event. Their weights are 0.001, against 1 elsewhere. A decision tree fits the initial hazards. Set `alpha=0.9999995`, `step_size=0.02`.

The combination of a small weighted subgroup and a tight hazard clip is a deliberately difficult case. Both designs pass the library’s checks. The recoding is simply `W → W + 1`.

| Modifier | Accepted steps | Final relative score | `rule_ratio` | `converged` |
|---|---:|---:|---:|---|
| 0/1 | 20,000 | 6.495e-7 | 6494.55 | False |
| 1/2 | 0 | 8.738e-11 | 0.873824 | True |

The shifted fit accepts its **initial hazards**. In the original coding, their relative score is `5.000e-7`. The rare group has no events and positive fitted hazards at the clip. Its equation is unsolved.

The joint covariance rule is bypassed by

```python
min(ratio, relative_score(flat, bar) / self._solved)
```

The denominator of that second test reads the raw columns. Adding the intercept hides the rare direction.

I also reproduced this dependence without the small weights or separated subgroup. With the longitudinal test law, 120 subjects, three clusters, `tol=4e-11`, and a recoding from `W` to `50 + 10W`, the rule gives `1.297669` and `0.800747` at accepted step 63. The ordinary fit takes 64 and 63 steps respectively. The singular cluster covariance makes the fallback decisive.

**Confidence — high.**

**Smallest fix.** For declared hazard projections, replace the raw relative-score fallback with a coding-invariant solved test. A leverage bound constructed from the current scored covariate is one candidate. Keep the initial Gram matrix for the `sample_size` rule and the walk metric. Add the separated-cell regression test, asserting both verdicts and the stopping step.

Rev 5 explicitly retains the raw hazard test. This is a defect in that decision as well as in the implementation.

### 2. Blocker — Newton moves a converged estimate beyond the plan’s acceptance criterion

`src/cleverly/fluctuation/iterative.py:927-934`, `:1545`, `:1577`

**Input.** One-column identity-link MSM, 200 rows, the new point-treatment fixture at seed 0 with `Y += 4*A`, constant outcome learner, and a dose column `u*A`. Both declared rules reproduce it.

| Column multiplier | Estimate in original units | SE | Lower CI | `scaled_var` ratio |
|---|---:|---:|---:|---:|
| 1 | 9.8539641790 | 0.1807417481 | 9.49594768 | 5.27e-13 |
| 0.001 | 9.8539641790 | 0.1807417481 | 9.49594768 | 4.60e-13 |
| 0.00001 | 9.8539627371 | 0.1807417483 | 9.49594480 | 4.23e-5 |

All three fits report convergence. The estimate moves by **7.978e-6 SE**, and the lower interval endpoint by approximately **1.6e-5 SE**. Under `sample_size`, the smallest coding reports a ratio of `0.00021585` and gives the same changed estimate.

A one-column recoding is a realistic change of dose units. The particular scale and outcome law were chosen to expose the numerical boundary. The design is ten times larger than the plan’s lower limit and has condition number one.

This is the original Newton gradient exit reading the units. I changed only its internal tolerance in memory, multiplying it by `u`. At `u=1e-5` the estimate returned to `9.853964179022874`.

I also found a four-column example at the plan’s tested multiplier of `1e-4`. With `frame(seed=2)`, the modifier coefficient moves by `1.741e-6 SE`, and the largest interval-endpoint change is `3.109e-6 SE`.

**Confidence — high.**

**Smallest fix.** Apply normalized inner Newton stopping tests to free-basis projections taking the new declared-rule or best-iterate route. Preserve the default solver’s existing path. Add a one-column regression case and check every coefficient in the multicolumn case.

This is an inherited numerical property. The blocker is the new claim that the specified range satisfies §2a.4. The evidence above crosses that criterion without a rounding tie.

### 3. Major — An equation solved under default Newton can fail a declared rule

`src/cleverly/fluctuation/iterative.py:944-959`, `src/cleverly/fluctuation/_basis.py:235-260`

**Input.** The new test helper `law("lone", seed=4)`, with all three design columns multiplied by `1e-4`, and two clusters alternating across 300 rows.

| Newton rule | Relative score | `rule_ratio` | `converged` |
|---|---:|---:|---|
| Default | 7.0970e-11 | — | True |
| `scaled_var` | 7.0970e-11 | 9.83087 | False |

Seed 15 gives the same discrepancy, with relative score `5.6821e-11` and rule ratio `2.79475`.

A simpler, contrived example uses an intercept and a one-row indicator, both multiplied by `0.01`, with `Q=0.5` and `Y=0.5+2e-11` on 300 rows. Default Newton converges. Declared Newton stops after one iteration with ratio `3.4641019` and reports failure.

The code uses the new leverage statistic as the solved fallback for Newton. Default Newton still uses the raw relative score. Rev 5 distinguishes the two tests.

**Confidence — high.**

**Smallest fix.** Let the declared Newton route continue until it meets the invariant solved criterion when the joint rule is singular. Normalize the inner Newton exits so that this is achievable. Add an assertion covering default-solved Newton and singular declared covariance together.

Simply switching the fallback back to raw columns would reintroduce the issue in finding 1.

### 4. Minor — The documented standard-error bound omits the solved exception

`docs/technical-reference/point-treatment-tmle.md:1019`, `:1333-1345`, `docs/technical-reference/longitudinal-tmle.md:1560`

**Input.** `walk(law("lone"), stopping="scaled_var", stop=StopContext(None, 1.0))`.

The fit converges with `rule_ratio=0.5390593`. For its one-row feature:

- Mean score is `−3.34858434e-14`.
- Standard error of that score is `3.34858434e-14`.
- Their absolute ratio is `1.0`.
- The stated bound is `1/log(300) = 0.1753223`.

The absolute residual is negligible. The mathematical bound is nevertheless false for a fit accepted through the solved exception. Rev 5 acknowledges this explicitly.

**Confidence — high.**

**Smallest fix.** Qualify the bound wherever it is stated. It applies when the joint covariance inequality itself holds. The solved fallback supplies an absolute numerical tolerance instead.

### 5. Minor — Public docstrings still describe the old stopping and ranking rules

`src/cleverly/methods.py:860-866`, `:890-899`, `src/cleverly/fluctuation/iterative.py:382-383`, `:454-461`, `src/cleverly/longitudinal/hazard.py:1445-1446`

**Input.** `law("binary")`, `MIXED`, one-step, stopped one accepted step before meeting each declared rule.

| Rule | Largest displayed column ratio | Joint `rule_ratio` | Verdict |
|---|---:|---:|---|
| `scaled_var`, step 243 | 0.573352 | 1.090314 | False |
| `sample_size`, step 246 | 0.600395 | 1.083201 | False |

The `Fluctuation.thresholds` description says the rule is met when every column is within its threshold. Both examples contradict that statement. The public `Targeting` docstring also describes a flat `1/n_u` threshold and raw-score ranking without the projection exceptions.

The warning describing `rule_ratio` as the largest score over its threshold can also misdescribe the value when the solved fallback wins.

**Confidence — high.**

**Smallest fix.** Describe the per-column thresholds as diagnostic bounds and make `rule_ratio` authoritative. Document the joint statistic, solved fallback, and whitened ranking in `Targeting`. Call the reported warning quantity the stopping-rule ratio.

### 6. Minor — The new best-iterate tests can accept an implementation that always returns the last iterate

`tests/unit/test_projection_basis.py:315-333`, `:714-755`, `tests/unit/test_projection_basis_longitudinal.py:77-110`

**Input.** Fixed bounded walk, `step_bound=0.05`, `step_search=False`, `iterate="best"`, `law("binary", seed=0)`.

The correct best iterate is 5 of 300. Its predictions differ from the last iterate by as much as `0.0346670`.

I replaced the projection ranking with `-iterations`, so each successive iterate wins. The coding comparison still passes:

| Law | Mutated winning steps, plain/mixed | Largest prediction difference across codings |
|---|---|---:|
| Binary | 300 / 300 | 2.89e-15 |
| Rare | 300 / 300 | 1.33e-15 |
| Lone row | 300 / 300 | 6.99e-15 |

Replacing the whitened norm with the raw norm **is** caught on the binary fixture. It selects steps 9 and 11, with a prediction difference of `0.0013772`.

The existing prefix-replay tests establish that the result corresponds to the recorded winning step. They do not independently establish that the winning step minimizes the new metric.

**Confidence — high for the tested comparisons.**

**Smallest fix.** Replay the prefixes of one oscillating projection, compute `sqrt(s.T @ solve(A,s))` independently, and assert the first minimizing index and its predictions. Assert that it precedes the last step.

## What I checked and found sound

| Check | Result |
|---|---|
| Whitening of a single column, an absent feature, zero weights, mixed zero weights and nearly collinear columns | **No finding.** The largest measured identity error in the nearly collinear probe was `4.21e-11`. |
| Information metric, first two steps and bounded length | **No finding.** Removing the variance factor fails the reference check. |
| Point one-step recoding | **No finding.** Both conditional scales and both MSM links passed at 0/1, 1/0 and 37.2/41.9, under pooled, fold and in-sample targeting. |
| Additional point routes | **No finding.** Clusters, zero weights, strata, three arms, intermediate, missing outcomes, repeats, continuous dose and per-arm CTMLE agreed. Largest observed headline difference was `3.56e-13`. |
| Refits | **No finding** in the five-replicate bootstrap probe. Recoded headlines differed by `2.55e-14`. |
| `target_weights=True` | **No finding.** One column at multipliers 0.001, 1 and 1000 took 197 steps under `scaled_var` and 200 under `sample_size`, with matching predictions. The four-cell control detected removal of the scaling. |
| Longitudinal iterated means | **No finding.** Reversing column order preserved the interaction, SE and CI for searched bounded, declared Newton and fixed best-iterate fits. |
| Ordinary hazard rule | **No finding.** The independent covariance calculation yielded `0.9245166447423627` against `0.924516644742363`. Initial-design `sample_size` yielded `0.9694125119933679` against `0.9694125119933674`. Using the final design instead gave `1.06212863748`. |
| Unchanged routes | **No finding** in 31 successful base/head numerical comparisons. These covered the 12 default point projection combinations, arm means, ATT, policy, DRTMLE, CTMLE, continuous dose, longitudinal MSM and non-MSM survival fits. |
| Saved results | **No finding.** A base default projection serialized with the library’s `dumps` loaded at head with the compared numerical fields unchanged. |

For the bit comparisons I hashed the numerical bytes of estimates, available SEs and intervals, influence curves, and available fluctuation coefficients, scores, traces, predictions, iteration counts and verdicts. I compared the hashes exactly.

### Mutation results

I used isolated in-memory substitutions. I did not run pytest or a test suite.

| Removed or replaced | Outcome |
|---|---|
| Whitening transform replaced by identity | Detected |
| SVD rotation removed | Detected |
| `q(1-q)` removed from information | Detected |
| Information substituted for Gram in `sample_size` | Detected |
| Raw acceptance norm restored | Detected |
| Raw column thresholds substituted for joint rule | Detected under both rules |
| Weighted-form normalization removed | Detected |
| Loose user tolerance admitted into solved fallback | Detected |
| Loose user tolerance admitted into fixed-step stall exit | Detected |
| Solved fallback removed | Lone-row convergence lost |
| Raw ranking restored | Detected on the fixed binary walk |
| Always-last ranking substituted | Survived the coding comparisons in finding 6 |
| Hazard covariance replaced by the cell-centred reference | Reference changes from `0.924517` to `0.682658` |
| Hazard initial Gram replaced by the final Gram | Reference changes from `0.969413` to `1.062129` |

## Limits of the review

- I did not run a suite, a registered study, or the study replay mentioned in `progress.md`.
- I did not exhaustively replay every refit mechanism, every combination of learner and targeting options, competing risks, multinode hazard policies, or every historical saved-result format.
- DRTMLE refused the one-step projection combinations I attempted on both commits. I compared its supported default, bounded and declared-rule routes.
- I exercised selected test helpers and independent versions of their assertions. Pytest was absent, so I extracted fixture functions into temporary Python modules and supplied the small numerical comparison operation they needed. I did not install a test runner.
- I did not execute every source mutation listed in the plan. In particular, I did not independently replay all constructor-flag, raw-summation, warning-placement and hazard-ridge mutations.
- The near-collinear probe verified whitening arithmetic. It does not establish uniform numerical accuracy for every accepted near-singular design.

## Commits read

| Repository | Commit |
|---|---|
| `cleverly-tmle`, base | `56342e9b77fa106f598d1be0f2eda56983245d65` |
| `cleverly-tmle`, reviewed change | `52d55c52100adde098370ab4eda20973cc2dbb54` |
| `cleverly-beta-plans`, X351 rev 5 | `a79d30971751cb2b3ce72a5e5a78ad04e730554b` |

I used the specified base throughout. I opened only `plan.md`, `progress.md`, `scope.md` and `independent-plan-review-check.md` in the plan folder.

## Reproduction record

The following are the short forms of the commands and probes. Repeated inspections, intermediate corrections to temporary scripts and output redirections are consolidated.

### Shell and setup

One persistent Bash shell, through the shell execution and standard-input tools. **No app, connector, browser, `gh`, agent or other repository access tool.** Nothing pushed or posted.

```bash
cd /dev/shm
HISTFILE=/dev/null bash --noprofile --norc -i
stty -echo
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1

git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin claude/project-thread-w2yxc7 \
  claude/project-thread-mb414w main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 52d55c52100adde098370ab4eda20973cc2dbb54

b=56342e9b77fa106f598d1be0f2eda56983245d65
git worktree add -q ../base "$b"

cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q a79d30971751cb2b3ce72a5e5a78ad04e730554b -- \
  rows/X351/{plan,progress,scope,independent-plan-review-check}.md

cd /dev/shm/tmle
export PYTHONPATH=..:.:$PWD/src:/dev/shm/lib
python -m pip install -q --target ../lib --no-deps narwhals
python -m pip install -q --target ../lib --no-deps cloudpickle
python -c 'import cleverly,sklearn;print(sklearn.__version__)'

git diff --stat "$b" HEAD
git diff "$b" HEAD > ../diff
git diff --check "$b" HEAD
git diff --numstat "$b" HEAD -- src
git rev-parse HEAD
git -C ../base rev-parse HEAD
git status --short
git status --porcelain --untracked-files=no
```

### Reading and inspection commands

```bash
p=../plans/rows/X351
c=src/cleverly
t=tests/unit/test_projection_basis

wc -l "$p"/{plan,progress,scope,independent-plan-review-check}.md
cat "$p"/{plan,progress,scope,independent-plan-review-check}.md
sed -n '98,235p' "$p/plan.md"

git diff -U0 "$b" HEAD -- "$c/estimators" "$c/fluctuation"
git diff -U0 "$b" HEAD -- "$c/longitudinal/hazard.py"
git diff "$b" HEAD -- "$c/longitudinal/msm.py" "$c/methods.py" docs
git diff "$b" HEAD -- tests/unit/test_{best_iterate,step_bound,stopping_rule*,rule_widened_interval}.py
nl -ba "$c/fluctuation/_basis.py"
nl -ba "$c/fluctuation/iterative.py"
grep -A18 '^dependencies' pyproject.toml
```

I used `cat`, `sed -n`, `grep -n/-E`, `head`, `tail`, `cut`, `nl -ba` and `wc -l` to inspect the relevant ranges and definitions in:

```text
src/cleverly/estimators/{_projection_rank,targeting,tmle,drtmle,serialize}.py
src/cleverly/fluctuation/{_basis,_score,iterative,one_step,submodel}.py
src/cleverly/longitudinal/{hazard,msm,estimator}.py
src/cleverly/{methods,msm}.py
src/cleverly/validation/score.py
docs/technical-reference/{point-treatment-tmle,longitudinal-tmle}.md
tests/conftest.py
tests/unit/test_projection_basis{,_longitudinal}.py
tests/unit/test_best_iterate.py
tests/unit/test_arm_leverage_compositions.py
tests/unit/test*policy*.py
tests/unit/test*py                    # policy-constructor search
```

Other shell commands used were `pwd`, `cd`, `ls`, `df -h`, `export`, `printf`, `echo`, `stty`, `cat` with here-documents, `sed -i`, `grep -vE`, `python -m ast`, `python -c`, `python`, `diff`, `jobs`, `ps`, `wait` and `exit`. Temporary modules, scripts, dependency downloads, captured outputs and the saved result were under `/dev/shm`.

### Probe scripts, short form

The fixture names below refer to functions from the two new test files at the reviewed commit. `P` denotes point fixtures, `L` longitudinal fixtures and `A` array-level fixtures. I extracted their definitions with `sed` and `grep`, omitting pytest imports, decorators and test entry points. For the base comparison I omitted imports of the new basis implementation.

```bash
sed -n '12,140p;620,732p;759,771p;819,839p' "$t.py" \
  | grep -vE 'import pytest|import mutate|^@|_basis|joint_rule_ratio' > ../p.py
echo 'TERMS=("one","a","V","a:V")' >> ../p.py

sed -n '8,76p;127p' "${t}_longitudinal.py" \
  | grep -vE 'import pytest|import mutate|_basis' > ../l.py

sed -n '12,183p;196,234p;336,342p;384,413p;432,453p;494,503p;573,601p' \
  "$t.py" | grep -vE 'import pytest|import mutate|^@pytest' > ../a.py
```

The temporary array module retained `@dataclasses.dataclass` on `Law`. I replaced `pytest.approx` in its extracted helper checks with `abs(actual-expected) <= max(1e-12, rel*abs(expected))`.

**Hazard probes — `haz.py`, `h2.py`, `h3.py`, `hm.py`, `rare.py`, `tree.py`, `full.py`.** I extended the extracted `L.fit` to forward `id` and `weights` when present, and to accept an outcome learner instead of its default dummy classifier.

```python
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from cleverly.longitudinal import hazard

original = hazard.walk_curve
seen = []

def spy(*args, **kw):
    state, f = original(*args, **kw)
    seen.append((args, kw, state, f))
    print(f.n_iter, f.converged, f.relative_score,
          f.rule_ratio, f.score, f.thresholds)
    return state, f

hazard.walk_curve = spy
for shift in (0, 1):
    d = L.frame(n=120)
    d.W = (np.arange(120) < 8).astype(float) + shift
    d["wt"] = np.where(np.arange(120) < 8, .001, 1.)
    d.loc[:7, "A"] = np.arange(8) % 2
    d.loc[:7, ["Y1", "Y2"]] = 0
    L.fit(d, **L.HAZARD, stopping="scaled_var",
          step_size=.02, alpha=.9999995,
          outcome_learner=DecisionTreeClassifier(random_state=0))
```

The exploratory variants used weights `1e-5`, `1e-6`, `3e-7` and 1, dummy and tree learners, and clips `0.9995` and `0.9999999995`. I first limited the tree comparison to one step, then ran the decisive pair at the full cap.

```python
for seed in range(6):
    for shift in (False, True):
        d = L.frame(n=120, seed=seed)
        d["id"] = np.arange(120) % 3
        if shift:
            d.W = 50 + 10*d.W
        L.fit(d, **L.HAZARD, stopping="scaled_var",
              step_size=.01, tol=4e-11)

args, kw, state, f = seen[-1]
original(*args, **(kw | dict(max_steps=63, warn=False)))
```

For the ordinary hazard ratio checks I used `L.frame(n=120, effect=1.5)` and retained the arguments through the same spy.

```python
start, inputs, horizons = args[:3]
comb = kw["combination"]
n, s = inputs.n, f.score
x = comb.covariate(start, inputs, horizons)(
    np.arange(n)).reshape(-1, 4)
size = n*np.sqrt(s @ np.linalg.solve(x.T @ x/n, s))

terms = hazard._score_terms(state, inputs, horizons)[0]
z = comb.reported_contributions(
    terms, *comb.project(state, inputs, horizons, 0),
    0, inputs.weights)
scaled = np.sqrt(n*s @ np.linalg.solve(np.cov(z.T), s))*np.log(n)
```

I substituted the final state for `start`, then the combined cell-centred influence curves for `z`, separately. I also replayed the clustered walk with a disabled fallback. The ordinary weighted checks used weights `linspace(.1,2,120)` and the longitudinal fixture’s 1,000-SD change of basis.

**Newton probes — `newt.py`, `pub.py`, `pub2.py`, `one.py`, `one2.py`, `one3.py`, `one4.py`, `move.py`, `finalp.py`.**

```python
from sklearn.dummy import DummyRegressor
from cleverly.msm import MSM

d = P.frame(seed=0)
d.Y += 4*d.A
for rule in ("scaled_var", "sample_size"):
    for u in (1., .001, .0001, 1e-5, 1e-6):
        m = MSM(
            design=lambda arm, data: np.full(
                (len(data["V"]), 1), arm*u),
            terms=("dose",), link="identity", design_kind="known")
        r = P.fit(d, msm=m, outcome_learner=DummyRegressor(),
                  stopping=rule)
        e = list(r.estimates.values())[-1]
        f = r.fluctuations["msm"]
        print(u, e.psi*u, e.plugin_std_error*u,
              np.array(e.ci)*u, f.converged, f.rule_ratio)
```

Variants used outcome increments 0, 2 and 5, and seeds 0–11. For the four-column case I replaced the design with `P.design(arm,data)*u`, terms with `P.TERMS`, and used the fixture’s ordinary learners, seeds 0–7. The clustered search used three clusters and 80 or 200 rows.

```python
from unittest.mock import patch
from cleverly.fluctuation import iterative

original = iterative._newton_logistic
def tighter(*args, **kw):
    return original(*args, **(kw | {"tol": kw["tol"]*u}))

with patch.object(iterative, "_newton_logistic", tighter):
    # Repeat the one-column fit above.
    ...
```

```python
from cleverly.fluctuation._score import StopContext

for seed in (4, 15):
    z = A.law("lone", seed)
    B = 1e-4*np.eye(3)
    plain = A.newton(z, B)
    ruled = A.newton(z, B, stopping="scaled_var",
                     stop=StopContext(np.arange(300)%2, 1.))
    print(plain.converged, ruled.converged,
          ruled.relative_score_norm, ruled.rule_ratio)
```

The constant-residual variant used `Submodel(.01*X, {0.:.01*X}, ("x","v"), "msm", free_basis=True)`, with `X=[1, 1(i=0)]`, unit weights and `InitialFit(q,{0.:q})`.

**Rank, threshold, weighted-form and best-iterate probes — `more.py`, `finalp.py`, `extra.py`.**

```python
from cleverly.fluctuation._basis import Whitening
from cleverly.estimators._projection_rank import unidentified_update

for x in (np.ones((10,1)),
          np.c_[np.ones(10), np.zeros(10)],
          np.c_[np.ones(10), 1+np.arange(10)*1e-6]):
    for w in (np.ones(10), np.zeros(10), np.arange(10)%2):
        T = Whitening.of(x, w, 10).transform
        z = x @ T
        print(T.shape, (z.T*w)@z/10-np.eye(T.shape[1]))
        print(unidentified_update(x, lambda: iter([x])))
```

```python
stop = StopContext(None, 1.)
z = A.law("lone")
f = A.walk(z, stopping="scaled_var", stop=stop)
c = z.covariate()[:,2]*(z.y-f.targeted.observed)
print(c.mean(), c.std(ddof=1)/np.sqrt(z.n), 1/np.log(z.n))

z = A.law("binary")
for rule in A.RULES:
    f = A.walk(z, A.MIXED, stopping=rule, stop=stop)
    g = A.walk(z, A.MIXED, stopping=rule, stop=stop,
               max_steps=f.n_iter-1)
    print(g.rule_ratio, max(abs(g.score)/g.thresholds))
```

For one-column weighted targeting I used constant covariates `u` at `1`, `.001` and `1000`, the array law’s initial predictions, and `solve_one_step(..., target_weights=True)`. The four-cell probe used `A.cells(u)`.

**Mutation probes — `mut.py`, `extra.py`.**

```python
import inspect, textwrap
from unittest.mock import patch

def swap(owner, name, old, new):
    f = getattr(owner, name)
    src = textwrap.dedent(inspect.getsource(f))
    assert old in src
    ns = f.__globals__.copy()
    exec("from __future__ import annotations\n"
         + src.replace(old, new), ns)
    return patch.object(owner, name, ns[name])

# Run each control before its single substitution.
control()
with swap(owner, name, old, new):
    control()
```

The delayed assertions were the extracted `check_first_steps`, `check_ratio`, `check_recoding`, `check_units_of_the_weighted_form`, `check_tolerance_is_not_read`, and `same_fit` helpers. The substitutions correspond to the mutation table above. For ranking I replaced the free-basis `state.norm` selection in `_solve_fluctuation_bounded` with `iterate_norm(score)` and `-iterations` separately.

```python
for kind in ("binary", "rare", "overlap", "weights", "lone"):
    z = A.law(kind)
    solve = A.SOLVERS["fixed"]
    f = solve(z, iterate="best")
    g = solve(z)
    print(f.best_iterate, g.n_iter,
          max(abs(f.targeted.observed-g.targeted.observed)))
    A.same_fit(g, solve(z, A.MIXED))
```

**Route and refit probes — `routes.py`, `boot.py`, `extra.py`.**

```python
for scale in ("difference", "log_ratio", "identity", "log"):
    for scheme in P.SCHEMES.values():
        P.check_codings(P.frame("feature"),
            [(0,1), (1,0), (37.2,41.9)], 5,
            **scheme, **P.axis(scale), targeting="one_step")

for route in ("clusters", "weights", "strata", "arms",
              "intermediate", "missing"):
    d, columns, extra = P.varied(route)
    model = P.axis("identity" if route in
                   ("arms","weights","missing") else "difference")
    for offset, unit in ((0,1), (50,10)):
        r = P.fit(d.assign(V=offset+unit*d.V),
                  columns=columns, **extra, **model,
                  targeting="one_step", stopping="scaled_var")
        print(P.headline(r, offset, offset+unit))
```

Additional settings were `repeats=2`, `n_bootstrap=5` with relative stopping, `P.dose_axis()` with continuous treatment, CTMLE OAT per-arm with unpenalized logistic treatment regression, and fold targeting with `step_bound=.05, stopping="sample_size", iterate="best"`.

```python
for opt in (dict(step_bound=.05), dict(stopping="scaled_var"),
            dict(step_bound=.05, step_search=False, iterate="best")):
    for B in (np.eye(4), np.eye(4)[::-1]):
        r = L.fit(L.frame(), basis=B, **opt)
        e = list(r.estimates.values())[np.argmax(B[-1])]
        print(e.psi, e.plugin_std_error, e.ci)
```

**Base comparison and serialization — `bits.py`, `bits3.py`, `dr.py`.**

```python
import hashlib
from cleverly.estimators.serialize import dumps, loads

def bits(r):
    h = hashlib.sha256()
    def add(x):
        if x is not None:
            h.update(np.asarray(x, float).tobytes())
    for e in r.estimates.values():
        add(e.psi)
        add(e.plugin_std_error)
        # Skip unavailable CIs for CTMLE and DRTMLE.
        if has_interval:
            add(e.ci)
        add(e.influence_curve)
    for f in getattr(r, "fluctuations", {}).values():
        for x in (f.epsilon, f.score, f.converged,
                  f.n_iter, f.trace, f.targeted.observed):
            add(x)
    return h.hexdigest()

# Base process
open("../saved", "wb").write(dumps(default_projection))
# Head process
assert bits(loads(open("../saved","rb").read())) == bits(default_projection)
```

I generated both sets of hashes with the same extracted frame and learner helpers. The policy was `RiskRatioTilt(2., name="tilt")`. The non-MSM survival helper was the longitudinal fixture with the `msm=` argument omitted.

```bash
for i in base tmle; do
  PYTHONPATH=../$i/src:../lib python ../bits.py "$i" > ../$i.2
  PYTHONPATH=../$i/src:../lib python ../bits3.py "$i" > ../$i.3
  PYTHONPATH=../$i/src:../lib python ../dr.py "$i" > ../$i.dr
done
diff ../{base,tmle}.2
diff ../{base,tmle}.3
diff ../{base,tmle}.dr

# Other temporary probes, run separately in that same shell.
for script in newt pub pub2 one one2 one3 one4 move \
              haz h2 h3 hm rare tree full mut more \
              finalp routes boot extra; do
  python "../$script.py"
done
wait
exit
```

The comparison produced no numerical hash differences on the successful unchanged-route fits. The two blocking findings concern routes for which the change claims coding independence.