# X337 independent review of the merge with X351

**Verdict — Block the merge.** The automatic floor can undo recoding invariance, and the finite-root check can accept a separated score after an otherwise valid recoding.

**2 blockers · 0 major · 1 minor**

## (1) Do both rules hold together?

### Blocker 1 — Mixing basis columns changes the automatic floor

**Location:** `src/cleverly/estimators/_outcome_floor.py:199,247–255`, `src/cleverly/longitudinal/msm.py:733–739`, `src/cleverly/fluctuation/one_step.py:434–436`.

The automatic floor searches the declared design for discrete columns. An invertible mixing of a binary modifier with a continuous modifier hides the binary groups from that search. The resulting starting predictions differ before whitening even begins.

This happens with ordinary observation weights, a well-conditioned design and no separation. Both fits converge.

I used the same working model twice, changing `[1,A,V,W]` to `[1,A,V+W,W]`. The treatment coefficient has exactly the same interpretation in both models.

| Fit | Original floor | Mixed floor | Original treatment coefficient | Mixed coefficient |
|---|---:|---:|---:|---:|
| One-step, sample size | 0.0000182363 | 0.0003260414 | 0.07200414 | 0.07198857 |
| Bounded, scaled variance | 0.0000182363 | 0.0003260414 | 0.07062357 | 0.07059802 |
| Newton, best | 0.0000182363 | 0.0003260414 | 0.07060264 | 0.07060129 |
| One-step, five folds | 0.0000445299 | 0.0005000000 | 0.06910526 | 0.06907599 |

The fold fit also changes `few_events` from `True` to `False`.

With explicit `alpha=.9995`, both one-step fits instead give `0.07190529` in 176 steps. That isolates the interaction with the new floor.

**Probe.** The scripts below use the repository's existing fixture helpers. `P` denotes `tests.unit.test_projection_basis`.

```python
import numpy as np
import tests.unit.test_projection_basis as P

d = P.frame("binary", 400)
d.Y = np.where(d.V == 1, .001, .3) * np.exp(.35*d.W + .3*d.A)

for opts in [
    dict(targeting="one_step", stopping="sample_size"),
    dict(step_bound=.05, stopping="scaled_var"),
    dict(iterate="best"),
    dict(targeting="one_step", stopping="sample_size",
         targeting_scheme="fold"),
    dict(targeting="one_step", stopping="sample_size", alpha=.9995),
]:
    for k in (0, 1):
        def design(arm, data):
            x = P.design(arm, data)
            x[:, 3] = data["W"]
            x[:, 2] += k*x[:, 3]
            return x

        m = P.MSM(design=design, terms=("one","a","v","w"),
                  link="identity", design_kind="known")
        r = P.fit(d, msm=m, q_bounds=(0., 2.), **opts)
        f = next(iter(r.fluctuations.values()))
        print(k, f.outcome_floor, f.converged, f.n_iter,
              list(r.estimates.values())[1].psi)
```

I reproduced the same defect at both longitudinal nodes.

| Node, in stored order | Original floor | Mixed floor |
|---|---:|---:|
| First | 0.0000193163 | 0.0004437488 |
| Second | 0.0000303238 | 0.0002386407 |

All four node solves converged. The regimen coefficient changed from `0.0657270955` to `0.0657075279`.

```python
import tests.unit.test_working_model_constant_cells as L
from sklearn.linear_model import LinearRegression

d, c = L._panel("end", silent=False)
d.Y = np.where(d.Y.isna(), np.nan,
               np.where(d.V == 1, .001, .3)
               * np.exp(.35*d.W + .3*d.A1))

for k in (0, 1):
    def design(label, horizon, frame):
        v, w = np.asarray(frame["V"]), np.asarray(frame["W"])
        return np.c_[np.ones_like(v),
                     np.full_like(v, float(label != "never")),
                     v+k*w, w]

    m = L.MSM(design=design, terms=("1","a","v","w"),
              design_kind="known", link="identity")
    r = L._fit(L.LTMLE, d, c, msm=m, regimens=L.REGIMENS,
               step_bound=.05, stopping="sample_size",
               q_bounds=(0., 2.), outcome_learner=LinearRegression())
    print(r.estimates["msm_regimen[a]"].psi,
          [(f.outcome_floor.lower, f.converged)
           for f in r.msm_fits[0].nodes])
```

**Confidence:** High.

**Smallest fix:** Resolve floor groups independently of the supplied coordinates. Preserve discrete groups using the underlying modifier information where available. For arbitrary user designs, define a grouping rule invariant to a change of basis. Add the mixed discrete/continuous example to both point and longitudinal integration tests.

This issue falls within X351's stated full-mixing claim.

## (2) Is the separation check correct in the whitened basis?

### Blocker 2 — The certificate loses a separated direction after a shift

**Location:** `src/cleverly/fluctuation/_score.py:204–209`, `src/cleverly/fluctuation/iterative.py:1061,1449,1581`, `src/cleverly/fluctuation/one_step.py:468`.

The distinction between fitting columns and whitened columns matters here. `FreeBasis.submodel` contains the walk's fitting form. The whitening transform is applied separately at `_basis.py:187–190`. The certificate receives the former.

In exact arithmetic, an invertible basis change preserves the existence of a separating direction. In the implementation, the certificate solves normal equations with a relative singular-value cutoff. After shifting the modifier, that cutoff can discard the separated direction while the residual check still passes.

I constructed a deliberately difficult weighted example with 600 observations. Twenty-four treated observations have a positive modifier, zero outcome, initial prediction `1e-7` and weight `0.0005`. The remaining observations have modifier zero and interior outcomes.

The modifier alone separates those 24 observations. After shifting it by 10, the separating direction is `(-10,1)`.

The example is contrived, but within the stated numerical range. Its shifted weighted Gram reciprocal condition number is `1.195e-9`, above the library's `1e-10` cutoff. The automatic floor resolves to `1.01222e-8`, with `few_events=False`.

| Check | `V` | `V+10` |
|---|---:|---:|
| `certified_root`, fitting columns | False | **True** |
| `certified_root`, whitened columns | False | False |
| LP separated row count | 24 | 24 |
| One-step converged | False | **True** |
| Bounded Newton converged | False | **True** |
| Ruled Newton converged | False | **True** |

The error survives `tol=1e-10`. One-step then takes 835 versus 815 steps. The shifted solve reports no failure, despite the separating direction.

```python
from cleverly.utils.bounds import resolve_outcome_floor
from cleverly.fluctuation import _score
from cleverly.fluctuation._basis import Whitening

n = 600
a = P.law("lone", n=n)
a.g[:] = .5
a.basis = a.basis[:, [0, 2]]
a.a[:] = np.arange(n) % 2
a.q[:] = np.where(a.a, .45, .200001)
a.y[:] = np.where(a.a, .5, .2)

ix = np.arange(1, 49, 2)
a.basis[:, 1] = 0
a.basis[ix, 1] = np.linspace(.5, 1, 24)
a.q[ix] = 1e-7
a.y[ix] = 0
a.weights[ix] = .0005

floor = resolve_outcome_floor(
    "auto", a.y, a.q, a.weights, groups=[a.a, 1-a.a])
print(floor)

for k in (0, 10):
    B = np.array([[1., k], [0., 1.]])
    x = a.covariate(B)
    w = a.weights
    h = x @ Whitening.of(x, w*a.q*(1-a.q), n).transform
    print(1/np.linalg.cond(x.T @ (w[:, None]*x)),
          _score.certified_root(x, a.y, w, a.q),
          _score.certified_root(h, a.y, w, a.q),
          _score.separated_rows(x, a.y, w).sum())

    for fun, opts in [
        (P.walk, dict(step_size=.05)),
        (P.bounded, {}),
        (P.newton, dict(stopping="sample_size",
            stop=P.StopContext(np.arange(n), 1.))),
    ]:
        f = fun(a, B, floor=floor, tol=1e-10, **opts)
        print(fun.__name__, f.converged, f.failure, f.n_iter)
```

**Confidence:** High for the false convergence. I verified the solver result directly. I did not construct a public learner that produces these exact nuisance predictions.

**Smallest fix:** Refuse the fast certificate whenever its solve discards a direction retained by the walk. Fall through to `separated_rows` in that case. Alternatively, perform the certificate in the retained whitened space. Continue computing the coefficient mask in the declared coordinates.

### Coefficient attribution when separation is detected — no finding

The declared-coordinate mapping worked in the examples I checked. A particular coordinate can become separated after recoding even though the existence of separation is invariant.

I isolated a separated cell in just one validation fold, then reversed the binary modifier.

| Coding | Separated folds | Coefficients receiving `separated_score_plugin` |
|---|---|---|
| `V` | 1 of 5 | `a:V` |
| `1-V` | 1 of 5 | `a`, `a:V` |

The longitudinal working model gave the same attribution. Both results agree with the algebra of the recoding.

```python
d = P.frame("binary", 400)
opts = dict(q_bounds=(0.,20.), targeting="one_step",
            targeting_scheme="fold", stopping="sample_size")
r = P.fit(d, **P.axis("identity"), **opts)
i = next(iter(r.fluctuations.values())).folds[0].index
d.loc[d.index.isin(i) & (d.V == 1) & (d.A == 1), "Y"] = 0.

for k in (0, 1):
    x = d.copy()
    x.V = abs(k-x.V)
    r = P.fit(x, **P.axis("identity"), **opts)
    f = next(iter(r.fluctuations.values()))
    print([z.separation is not None for z in f.folds],
          [(n,e.inference) for n,e in r.estimates.items()])

    x, c = L._panel("end", silent=True)
    x.V = abs(k-x.V)
    r = L._fit(L.LTMLE, x, c, msm=L._model("logit"),
               regimens=L.REGIMENS, step_bound=.05,
               stopping="sample_size")
    print([(n,e.inference) for n,e in r.estimates.items()])
```

The corresponding implementation at `estimators/tmle.py:12534–12550` recomputes the mask on each affected fold. `longitudinal/estimator.py:6833–6844` takes the union over nodes.

## (3) Do unaffected fits keep every bit?

**No finding in the comparisons run.**

I compared the merge with both parent worktrees using identical arrays, checking the bytes of the targeted observed values, carried arm predictions, epsilon, score and trace, plus convergence, failure and iteration count.

| Parent | Comparisons | Result |
|---|---:|---|
| X337, non-free solves and default Newton | 5 | Identical |
| X351, explicit fixed floor, ordinary and free bases | 8 | Identical |

The inputs included an initial prediction of zero, nonuniform weights and two columns. This checks the actual clipping path.

Short form of the comparison script, called `bits` below:

```python
import sys, numpy as np
from cleverly.fluctuation.iterative import InitialFit, solve_fluctuation
from cleverly.fluctuation.one_step import solve_one_step
from cleverly.fluctuation.submodel import Submodel
from cleverly.fluctuation._score import StopContext

p = sys.argv[1]
rng = np.random.default_rng(3)
n = 100
y = rng.binomial(1,.35,n).astype(float)
q = rng.uniform(.1,.8,n)
q[0] = 0.
w = rng.uniform(.2,2,n)
x = np.c_[np.ones(n), rng.normal(size=n)]

if p == "2":
    opts = dict(alpha=.9995)
else:
    from cleverly.utils.bounds import OutcomeFloor
    opts = dict(floor=OutcomeFloor.fixed(.9995) if p == "m2"
                else OutcomeFloor(.00001,.9998))

for free in (False, True):
    h = Submodel(x, {1.:x}, ("a","b"), "msm",
                 **({} if p == "1" else dict(free_basis=free)))
    for fun, kw in [
        (solve_fluctuation, {}),
        (solve_one_step, {}),
        (solve_fluctuation, dict(step_bound=.05)),
        (solve_fluctuation, dict(stopping="sample_size",
             stop=StopContext(np.arange(n),1.))),
    ]:
        if free and p.endswith("1") and (kw or fun == solve_one_step):
            continue
        f = fun(y, InitialFit(q,{1.:q}), h, w,
                warn=False, **opts, **kw)
        print(f.converged, f.failure, f.n_iter,
              *[np.asarray(v).tobytes().hex() for v in
                (f.targeted.observed, f.targeted.arms[1.],
                 f.epsilon, f.score, f.trace)])
```

These are representative bitwise checks. They do not establish universal bitwise equality across all estimator routes.

## (4) Did the merge drop anything?

### Minor — A correctly rejected separated fit gives a mathematically false warning

**Location:** `src/cleverly/fluctuation/one_step.py:472–491`, `src/cleverly/fluctuation/iterative.py:1075–1086,1460–1478`, `src/cleverly/fluctuation/_score.py:829`.

The new convergence decision requires both successful stopping and a finite root. The warning still assumes failure means the numerical stopping criterion was missed.

On the unshifted input of blocker 2, with `tol=.001`, I obtained:

```text
one-step targeting stopped after 6 step(s) with a relative
score of up to 0.000954 > 0.001 over the codings of the basis.
```

Bounded Newton reported that it failed to drive the score below `0.001` while printing `3.55e-08`. Newton with `iterate="best"` printed `2.53e-16` against that same threshold.

The warning recommends changing step size or iteration limits for a problem with no finite solution.

**Probe**, using `a` and `floor` from blocker 2:

```python
for fun, opts in [
    (P.walk, dict(step_size=.05)),
    (P.bounded, {}),
    (P.newton, dict(iterate="best")),
]:
    fun(a, np.eye(2), floor=floor, tol=.001, warn=True, **opts)
```

**Confidence:** High.

**Smallest fix:** Branch on `separation is not None` before constructing a stopping-failure warning. Report that the score has no finite solution. Only claim that a threshold was missed after checking the corresponding inequality.

### Parent lines, options, fields and tests — no additional finding

The manual conflict resolutions preserve the relevant floor arguments, start-only clipping, convergence veto, failure classification, stored separation and floor records, corrected longitudinal curves, coefficient-specific interval floors and hazard loss check.

Two first-parent test bodies are absent from the merge:

- `test_influence_gateaux_longitudinal_policy.py` — the no-policy fingerprint helper test.
- `test_survival_node_bounds_design.py` — the prose assertions about hazard exceedance versus clipping.

Both removals already appear in the second parent's changes against the merge base. The hazard test was replaced with a parameterized behavioral test. I found no evidence that the hand resolution accidentally deleted either test. The fingerprint implementation still returns the values digest for a plan without a policy.

## Review record

**Checked and sound:** Ordinary unweighted separation, a lone separated validation fold, coefficient attribution after reversing a modifier, longitudinal silent-cell attribution, fixed-floor recoding controls, representative bitwise comparisons, and the relevant manual merge resolutions.

**Limits:** I did not run a suite or a study. I did not exhaust every solver/weight combination, execute the full hazard estimator comparison, or verify every result field across every public estimator. The two blockers provide counterexamples to the joint claim without requiring exhaustive testing.

**Commits read**

| Repository | Commit |
|---|---|
| Library merge | `3267dcb48924` |
| X337 parent | `70b16911d306` |
| X351 parent | `ad1a0f39524f` |
| Merge base | `1cc77dbac7d8` |
| X337 plan | `580a20586c00` |
| X351 plan | `8712d5e0ff99` |

### Commands and tools

One persistent Bash shell. Shell commands, Git, Python, pip, NumPy, SciPy, pandas and scikit-learn. **No app, connector, `gh`, web search, agent, push or post.** All working files and downloaded dependencies were under `/dev/shm`. The final library `git status --short` was empty.

The following is the condensed command list, grouping repeated reads and probe variants. Remote URLs are represented by the two public URLs in the request.

```bash
cd /dev/shm
HISTFILE=/dev/null bash --noprofile --norc
stty -echo
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export GIT_TERMINAL_PROMPT=0

git init -q tmle
cd tmle
git remote add origin "$LIBRARY_URL"
git fetch -q --depth=2 --filter=blob:none origin \
  3267dcb48924510a75dac440df31892c5ac878b5
git fetch -q --depth=1 --filter=blob:none origin \
  1cc77dbac7d8075b1ac4386e1c419ca537dc165c
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' >.git/info/sparse-checkout
git checkout -q 3267dcb48924510a75dac440df31892c5ac878b5
git worktree add -q ../p1 HEAD^1
git worktree add -q ../p2 HEAD^2
git worktree list

cd /dev/shm
git init -q plans
cd plans
git remote add origin "$PLANS_URL"
git fetch -q --depth=1 --filter=blob:none origin \
  580a20586c005cd37ec02de626f92ffbed0ae276
git checkout -q 580a20586c005cd37ec02de626f92ffbed0ae276 \
  -- rows/X337/plan.md
git fetch -q --depth=1 --filter=blob:none origin \
  8712d5e0ff999da2b5a3d01e732b3c92b590b5fe
git checkout -q 8712d5e0ff999da2b5a3d01e732b3c92b590b5fe \
  -- rows/X351/plan.md
cd ../tmle

pwd
df -h /dev/shm
python -c 'import numpy,scipy,pandas,sklearn'
grep -A15 '^dependencies' pyproject.toml
python -m pip install -q --target ../deps --no-deps narwhals
python -m pip install -q --target ../deps --no-deps cloudpickle
export PYTHONPATH=.:src:../deps
python -c 'import cleverly,sklearn; print(sklearn.__version__)'

C=src/cleverly
F=$C/fluctuation
L=$C/longitudinal/estimator.py
T=tests/unit/test_projection_basis.py
U=tests/unit/test_working_model_constant_cells.py

git show --format=%P 3267dcb4 -- \
  $C/{fluctuation,estimators,longitudinal} >../show

files=$(echo $F/{iterative,one_step,_basis}.py \
  $C/estimators/{tmle,targeting}.py $L $C/longitudinal/hazard.py \
  tests/unit/{test_projection_basis,test_targeting_failures,test_influence_gateaux_longitudinal_policy,test_survival_node_bounds_design}.py)

for p in 1 2
do
  git diff -U0 HEAD^$p HEAD -- $files >../diff$p
done
for f in $files
do
  git show 1cc77dbac7d8:$f >../base 2>/dev/null
  git merge-file -p ../p1/$f ../base ../p2/$f >../auto
  diff -U0 ../auto "$f" >>../res
done

git diff HEAD^2 -- $F/_basis.py
git diff -U0 HEAD^2 HEAD -- $F/{one_step,iterative}.py
git diff -U0 HEAD^2 -- $L
git diff 1cc77dbac7d8 HEAD^2 -- \
  tests/unit/{test_influence_gateaux_longitudinal_policy,test_survival_node_bounds_design}.py

# Repeated source and plan inspection, grouped by command.
wc -l ../show ../plans/rows/*/*
cat ../show ../log ../cmp ../foldout
head -100 ../res
tail -105 ../res
sed -n '369,418p' ../res
head -55 ../plans/rows/X351/plan.md
sed -n '284,309p' ../plans/rows/X351/plan.md
grep -Ein 'separat|scope|claim|range|bit.for|rotation|recod|outside' \
  ../plans/rows/*/*
```

Additional `grep`, `git grep`, `sed -n`, `head`, `tail` and `cat` reads covered the seven listed source files, four listed test files, both parent versions, and these supporting files or symbols:

```text
fluctuation/{_score,submodel}.py
estimators/{_outcome_floor,_projection_rank}.py
longitudinal/{msm,sequential}.py
inference/_projection_leverage.py
utils/bounds.py
msm.py
_pooled_targeting.py
provenance.py
tests/unit/test_working_model_constant_cells.py
tests/unit/test_outcome_floor_witnesses.py
hazard_exceedance and the survival-node-bounds documentation
```

`pytest` was unavailable. I extracted the applicable fixture functions with `sed` into the temporary helper instead of installing a test runner. The short scripts above use the original fixture names for readability.

```bash
# Temporary fixture extraction and probe execution.
# cat heredocs and sed substitutions wrote the scripts above.
sed -n '17,135p;857,917p' "$T"
sed -n '269,338p' "$U"

python ../probe
python ../mix
python ../fold
python ../point
python ../lt
python ../sep
python ../cert
python ../cert2
python ../cert3
python ../tight
python ../ltmix
python ../single

for p in 1 2
do
  PYTHONPATH=../p$p/src:../deps python ../bits "$p" >../b$p
  python ../bits "m$p" >../bm$p
  wc -l ../b$p
  cmp ../b$p ../bm$p
done
git status --short
```

The preliminary separation probes varied the lone-row weight from `1` to `1e-6`, shifted the indicator by `0,1,10,30,50`, and then refined the example to the 24-row continuous-modifier case printed above. The preliminary point and longitudinal probes used the same fixture code with the silent cell applied to the whole sample before isolating one fold.