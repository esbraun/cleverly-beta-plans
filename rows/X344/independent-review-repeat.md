X344 independent review, repeat after the correction

**Verdict — No. Keep the hold.** Finding 3 remains open in both directions. The correction also withdraws a label from a fit that the parent handled correctly.

**2 blockers · 1 major · 2 minors**

## Findings

### 1. Blocker — An identity pipeline step still lets an over-cap model pass

`src/cleverly/_design_width.py:830–835`

**Input.** A panel with one binary treatment decision and seven covariates at its widest node. Use this censoring learner.

```python
make_pipeline(
    PolynomialFeatures(1, interaction_only=True, include_bias=False),
    PolynomialFeatures((2, 3), interaction_only=True, include_bias=False),
    LogisticRegression(max_iter=500),
)
```

The first step returns its input unchanged. `_leaves_out_lower_degrees` stops at that step, although the design calculation skips it.

| Measurement | Result |
|---|---:|
| Recorded by the fitted panel | 83 |
| Recorded after removing the identity step | 84 |
| Rank beyond intercept and treatment | 84 |
| Panel scope at 284,000 rows, recorded 83 | `True` |
| Same scope, corrected 84 | `False` |

The rank is also available by hand, \(\binom82+\binom83=84\). The cap is .0245. The two widths give .02426 and .02485.

I fitted the panel at 500 rows and evaluated its configuration at the larger size, following the configuration substitution used by the existing tests. I did not fit 284,000 rows.

The same defect occurs with two arms and three covariates, 9 recorded against rank 10, and four arms and three covariates, 19 against 22.

**Confidence — high.** Present in the parent and missed by the correction.

**Smallest fix.** Skip `_returns_its_input(step)` in `_leaves_out_lower_degrees`, just as `_fitted` does. Test invariance to inserting that step, including the panel verdict.

### 2. Blocker — Exact higher-degree dose products lose a valid label

`src/cleverly/_design_width.py:805–808,839–845`  
`tests/unit/test_model_columns.py:600–601`

**Input.** Four declared atoms `(0, 1, 2, 3)`, two independent continuous covariates, a main-terms treatment learner, density route, and an outcome learner with `interaction_only=True`, `include_bias=False`.

I made public TMLE fits on both revisions and evaluated the shift row at strength .2 and level .95.

| Exact degree | Rows | Parent count | New count | Rank beyond atoms | Parent covered | New covered | Covered at rank |
|---|---:|---:|---:|---:|---|---|---|
| 3 | 3,000 | 2 | 12 | 10 | Yes | No | Yes |
| 4 | 2,000 | 2 | 12 | 3 | Yes | No | Yes |

In both corrected fits the **only** scope mismatch was squared fitted columns per row.

The degree-four example is particularly clear. Every nonzero product must contain the dose, one atom indicator and both covariates. The zero atom contributes nothing. Only three independent columns remain, \(A I_j W_0 W_1\) for \(j=1,2,3\).

The correction instead counts every degree from one. With interaction-only products, an atom indicator cannot be used twice to recover arbitrarily low degrees. Even for degree three the new test explicitly permits an excess of two, enough to change the verdict.

**Confidence — high.** This is a regression in the label. The parent underestimated the width, but its acceptance agreed with the rank in these examples.

**Smallest fix.** For unscaled interaction-only atomic bases, count the covariate monomials that can actually occur with zero, one or two distinct treatment factors. Account for the zero atom when both treatment factors are required. Retain the existing lower-degree expansion for bases allowing repeated factors. Add exact-degree-three and four boundary tests that require the correct verdict.

### 3. Major — Nonlinear transformations after products can invalidate the new count

`src/cleverly/_design_width.py:805–808,890–895`

**Input.** Four atoms, two continuous covariates, and this pipeline.

```python
make_pipeline(
    StandardScaler(),
    PolynomialFeatures((2, 2), interaction_only=True, include_bias=False),
    QuantileTransformer(n_quantiles=100),
    LogisticRegression(max_iter=1000),
)
```

| Pipeline ending after products | Parent count | New count | Rank beyond atoms |
|---|---:|---:|---:|
| `QuantileTransformer` | 11 | 9 | 11 |
| `PowerTransformer` | 11 | 9 | 11 |
| `StandardScaler` | 11 | 9 | 7 |

The count treats the nonlinear transformations as standard scaling. The linear dependencies used to reduce the atomic products need not survive a nonlinear transformation of each column.

The public quantile-transform fit also recorded 11 on the parent and 9 on the correction. At 2,000 rows the width objection disappeared. The in-sample learner restriction still refused that fit, and the cross-fitted version was outside the shift row on folds. I therefore found a wrong count here, without establishing an incorrectly issued shift label.

**Confidence — high.**

**Smallest fix.** Preserve the distinction between affine and nonlinear transformations when unpacking pipelines. Where a nonlinear transformation follows an expansion, use an unreduced safe count or return infinity until its dependencies can be established.

### 4. Minor — Missing width evidence can pass the final decision

`tests/studies/calibration_columns.py:914–926`

**Input.** All published properties green, `primary_passed=True`, and otherwise correct planted records.

| Change to records | `STOP` rows |
|---|---|
| None | `set()` |
| Remove every K2 record | `set()` |
| Set K2 `survival_models` to `pd.NA` in a nullable integer column | `set()` |

K2 controls both path rows. The empty-group branch silently skips it. For the nullable count, the comparison yields a missing boolean and `.any()` skips it.

Ordinary wrong numeric values were detected correctly. I found no evidence that either missing-data representation is produced by a complete successful run. This is a gap in the final decision's ability to establish that its supporting evidence is present.

**Confidence — high** for the function behavior, **medium** for operational impact.

**Smallest fix.** Have `final_outcome` require evidence for each cited one-member cell and control. Treat missing required values as faults, for example with `.ne(value).fillna(True).any()`. Keep any intended partial-table behavior separate from the final decision.

### 5. Minor — Three independent width checks can be deleted undetected

`tests/unit/test_calibration_columns_design.py:106–155`

**Input.** Remove one field at a time from the dictionary in `width_faults` and repeat the planted assertions.

| Removed comparison | New planted assertions detect deletion |
|---|---|
| `columns_min` | Yes |
| `columns_max` | No |
| `models` | No |
| Expected member's model count | No |

The S5 example changes both widths together and both model counts together. The other planted examples change the minimum alone. Consequently, the tests still obtain the expected results after any of the latter three deletions.

**Confidence — high.** Checked with isolated in-memory mutations.

**Smallest fix.** Parameterize the four fields independently. Change one field on one key of one clock while another correct key remains, and assert both the fault name and the exact stopped rows.

## What checked out

- **Finding 1, complete numeric records — no finding.** All 128 independent changes across the 14 one-member cells, their clocks and four checked fields stopped exactly the rows citing the affected cell or control. Correct records passed. Both controls propagated to both of their rows.
- **Ordinary arm products — no finding.** Without the identity prefix, all six new interaction-only arm cases matched rank. The two-arm degree range with three covariates improved from 9 to 10, and the four-arm range from 19 to 22.
- **Ordinary atomic dose products — no finding for exact degree two and the degree-two-to-three range.** With seven atoms and two covariates, the interaction-only counts were 15 and 21, respectively. With squares they were 17 and 39. All four matched rank. The tested exact bases allowing squares also matched.
- **Doses without declared atoms — no finding on the public decision.** `model_columns` returns infinity for that route. The internal interaction-only range improved from 3 to 4 against rank 4. The public refusal prevents finite internal counts from licensing such a dose.
- **Several binary decisions, interaction-only — no finding for direct expansions.** Two decisions and two covariates gave 6, 4, 10 and 1 for exact degrees two, three, the range two to three and exact four. All matched rank.
- **New model-count tests against the parent — no finding on their basic sensitivity.** The six atomic cases and four of the six arm cases fail their rank assertions on the parent. The two already-correct two-arm exact-degree cases pass. These tests establish the original correction but leave the boundary and pipeline defects above uncovered.

## Limits of the review

I did not run a test suite or study. I used short fits, synthetic design matrices, planted records, in-memory mutations and registry configuration checks. I did not establish a coverage or rejection-rate consequence for the newly found count errors. The panel boundary was evaluated by configuration substitution. The two dose overcount verdicts came from fits at the stated sizes.

## Revisions read

- Library correction `848d8ce6bc5722b714d1ac3d508f949a0b946534`
- Library parent `d5b8dfbae3f34c8da54e024fb3a2f620db198103`
- Plans `a79d30971751cb2b3ce72a5e5a78ad04e730554b`, limited to `independent-review-check.md`, relevant parts of `plan.md`, and `evidence-review/change_counts.py`

## Commands and tools

One persistent Bash shell through the shell execution tool and its session-input operation. No app, connector, browser or `gh`. No push or post. All temporary files and dependencies were under `/dev/shm`.

The following is the short-form command and probe record. Repeated reads and equivalent shell redirections are consolidated.

```bash
cd /dev/shm
HISTFILE=/dev/null bash --norc -i
export HOME=/dev/shm TMPDIR=/dev/shm GIT_PAGER=cat
export PYTHONDONTWRITEBYTECODE=1
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin claude/project-thread-57b0wa main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 848d8ce6bc5722b714d1ac3d508f949a0b946534

cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q a79d30971751cb2b3ce72a5e5a78ad04e730554b -- \
  rows/X344/{plan.md,scope.md,independent-review.md,independent-review-check.md,evidence-review/change_counts.py}
cat rows/X344/independent-review-check.md

cd /dev/shm/tmle
git worktree add -q --detach ../parent 848d8ce6^
git show --format=%s 848d8ce6
git rev-parse 848d8ce6^
stty -echo
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH=src:tests:.:../deps
python -m pip install -q -t ../deps narwhals --no-deps
python -m pip install -q -t ../deps cloudpickle --no-deps
python -m pip install -q -t ../deps pyarrow --no-deps
python -c 'import sklearn,numpy,pandas;print(sklearn.__version__,numpy.__version__,pandas.__version__)'
python -c 'import cleverly'
python -c 'from tests.studies import calibration_columns'
```

The numerical environment reported scikit-learn 1.8.0, NumPy 2.3.5 and pandas 2.2.3.

```bash
f=src/cleverly/_design_width.py
c=tests/studies/calibration_columns.py
t=tests/unit/test_model_columns.py
u=tests/unit/test_calibration_columns_design.py
p=../plans/rows/X344/plan.md
cat ../plans/rows/X344/evidence-review/change_counts.py
cat ../log
grep -nE '^def |^class |indicator|_countable\(' "$f"
sed -n '474,535p;560,571p;624,648p;678,692p;716,731p;
749,780p;874,904p;995,1009p;1063,1086p;1148,1193p;1269,1288p' "$f"
nl -ba "$f" | sed -n '805,846p;884,899p'
grep -nA29 'def treatment_block(' src/cleverly/data/causal_data.py
grep -nE 'QuantileTransformer|PowerTransformer|StandardScaler' src/cleverly/_support.py
grep -nE 'ROWS|Support|models|record|Cell\(' "$c"
sed -n '216,252p;312,369p;394,404p;671,717p;812,837p' "$c"
head -42 "$u"
grep -A12 'def _published' "$u"
nl -ba "$u" | sed -n '142,160p'
grep -nE '_dose_fit|_rank_beyond|VERDICT_EVIDENCE|fit_configuration|panel|node_columns|folds=|^from|^import' "$t"
sed -n '17,58p;272,324p;372,403p;506,566p;650,704p' "$t"
grep -nE 'cap|products|rank|overcount' "$p" | head -24
sed -n '44,50p;106,160p' "$p"
ps -o etime,pcpu,comm -C python
```

### Probe 1 — Rank comparison

Short form of `rank.py`, run from each worktree. `P`, `S`, `L` and `pipe` denote sklearn's `PolynomialFeatures`, `StandardScaler`, `LinearRegression` and `make_pipeline`.

```python
import numpy as np
import cleverly._design_width as d
from sklearn.preprocessing import PolynomialFeatures as P, StandardScaler as S
from sklearn.linear_model import LinearRegression as L
from sklearn.pipeline import make_pipeline as pipe

rng = np.random.default_rng(344)
n = 1200
def basis(x, b=True):
    return P(x, interaction_only=b, include_bias=False)

for kind,k,q in [('dose',0,2), ('dose',4,2), ('dose',7,2),
                 ('arm',2,3), ('arm',4,3), ('panel',2,2)]:
    w = rng.normal(size=(n,q))
    i = np.eye(k)[np.arange(n)%k] if k else None
    if kind == 'dose':
        a = np.c_[i@np.linspace(0,3,k),i] if k else rng.normal(size=(n,1))
    else:
        a = i[:,1:] if kind=='arm' else rng.integers(2,size=(n,k))
    B = np.c_[np.ones(n),a]
    t = k-1 if kind=='dose' and k else a.shape[1]

    def count(*steps):
        z = pipe(*steps).fit_transform(np.c_[a,w])
        kw = dict(indicators=bool(k and kind!='panel'))
        if hasattr(d,'_from_degree_one'):
            kw['atoms'] = bool(k and kind=='dose')
        c = d._countable(pipe(*steps,L()),q+t,t,**kw)
        return c, np.linalg.matrix_rank(np.c_[B,z])-np.linalg.matrix_rank(B)

    for b in (True,False):
        print([count(basis(x,b)) for x in
               (2,(2,2),(3,3),(2,3),(4,4))])
    p = basis((2,3))
    print(count(basis(1),p),count(S(),p),count(p,S()),
          count(basis([2,3])))
```

### Probe 2 — Planted records and mutations

I extracted the `_keys` helper with `sed` and reconstructed `_published` directly from the study's property cells. Initial direct imports of the test modules failed because `pytest` was absent. I did not install it or run the tests.

```python
from tests.studies import calibration_columns as s
import pandas as pd, inspect

r = _keys()
p = pd.DataFrame(dict(cell=s.PROPERTY_CELLS[s.FAMILY], passed=True))

def stop(x):
    return {k for k,v in s.final_outcome(
        p,x,primary_passed=True).items() if v==s.STOP}

print(stop(r))
for a in r.group:
    c = s.CELLS[a]
    for h in c.clocks:
        for f in ['columns_min','columns_max','models',c.library+'_models']:
            x = r.copy()
            x.loc[x.group==a,h+'_'+f] -= 1
            assert stop(pd.concat([r,x])) == {
                k for k,v in s.ROWS.items() if a in (*v.cells,v.control)}
print(stop(r[r.group!='K2']))
x = r.convert_dtypes()
x.loc[x.group=='K2','survival_models'] = pd.NA
print(stop(x))

src = inspect.getsource(s.width_faults)
for field in ['columns_min','columns_max','models','{cell.library}_models']:
    exec('\n'.join(l for l in src.splitlines()
                   if '"'+field+'":' not in l), vars(s))
    for a in ('S5','P3','K2'):
        print(stop(_keys(**{a:8})))
    for w,m in [(32,10),(16,10),(32,9)]:
        z = r[r.group=='S5'].copy()
        for h in s.CURVES:
            z[h+'_columns_min'] = z[h+'_columns_max'] = w
            z[h+'_models'] = z[h+'_interaction_models'] = m
        print(bool(s.width_faults(z)))
exec(src,vars(s))
```

### Probe 3 — Dose fits, nonlinear pipelines and scope

I extracted `_logistic`, `_dose_frame` and `_dose_fit` from the changed test's helpers. The following abbreviates the separate scope, nonlinear-transform, public-fit and cross-fit scripts. The rank helper is the one above with four atoms and two covariates.

```python
from dataclasses import replace
from sklearn.preprocessing import QuantileTransformer as Q, PowerTransformer as T
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.validation._interpretation import VERDICT_EVIDENCE, fit_configuration

row = next(v for v in VERDICT_EVIDENCE if v.rule=='shift')
fit = fit_configuration(_dose_fit(4,2,2,density_bins=4),'ey_policy[+1]')
for size in (2000,3000):
    for v in (3,9,10,11,12,13,15):
        g = replace(fit,n=size,covariates_per_row=2/size,
                    fitted_columns=v,strength=.2,level=.95)
        print(row.scope.covers(g),row.scope.mismatches(g))

for h in [Q(n_quantiles=100),T(),S()]:
    for pre in [[],[S()]]:
        print(count(*pre,basis((2,2)),h))

rng = np.random.default_rng(344)
for deg,size in [(2,2000),(3,3000),(4,2000)]:
    f = _dose_frame(4,size)
    f[['W0','W1']] = rng.normal(size=(size,2))
    steps = ([S(),basis((2,2)),Q(n_quantiles=100)]
             if deg==2 else [basis((deg,deg))])
    a = f.A.to_numpy()
    i = np.eye(4)[a.astype(int)]
    z = pipe(*steps).fit_transform(np.c_[a,i,f.W0,f.W1])
    rank = np.linalg.matrix_rank(np.c_[i,z])-4
    est = TMLE(outcome_learner=pipe(*steps,LogisticRegression(max_iter=1000)),
               treatment_learner=_logistic(),cross_fit=False,
               simultaneous=False,g_bounds=(.01,.99),random_state=0,
               policies=[Shift(0.,cap=3.,name='natural course'),
                         Shift(1.,cap=3.,name='+1')],density_bins=4)
    res = est.fit(f,outcome='Y',treatment='A',covariates=['W0','W1'],
                  dose_atoms=(0.,1.,2.,3.)).single()
    g = replace(fit_configuration(res,'ey_policy[+1]'),strength=.2,level=.95)
    print(g.fitted_columns,rank,row.scope.covers(g),row.scope.mismatches(g),
          row.scope.covers(replace(g,fitted_columns=rank)))
# Also repeated degree 2 with cross_fit=True.
```

### Probe 4 — Panel and identity prefix

```python
from tests.studies import longitudinal_calibration as s
from cleverly.survival import diagnostics as diag
from cleverly.validation._interpretation import path_calibration_configuration

x = s.draw('LD',500,23)
e = s.ltmle(s.CELLS['LF1'],3)
e.n_folds = 10
p = basis((2,3))
e.censoring_learner = pipe(basis(1),p,LogisticRegression(max_iter=500))
r = e.fit(x.frame,**x.columns)
print(r.config.censoring_columns,d.node_columns(pipe(p,L()),r.data))
a = r.data.history_design(r.data.n_times,include_current=True)
z = p.fit_transform(a)
print(a.shape,np.linalg.matrix_rank(np.c_[np.ones(len(a)),z]))
clock = diag._path_clocks(r)['censoring']
f = path_calibration_configuration(r,clock,step=False)
row = next(v for v in VERDICT_EVIDENCE
           if (v.instrument,v.rule)==('path_pit','censoring')
           and v.scope.methods=={'LTMLE'})
for v in (83,84):
    g = replace(f,n=284000,covariates_per_row=7/284000,fitted_columns=v)
    print(v,row.scope.covers(g),row.scope.mismatches(g))
# Repeated with two folds to check rank with each input appended.
print([np.linalg.matrix_rank(np.c_[np.ones(len(a)),a[:,j],z])
       for j in range(8)])
```

The shell invocations for those probes, including the unsuccessful preliminary imports and helper-extraction fallback, were as follows. Scripts were written with `cat` heredocs and assembled with `sed`, `tail` and `echo`.

```bash
python ../rank.py >../new &
(cd ../parent; python ../rank.py >../old) &
wait
paste ../old ../new

python ../gate.py &
python ../extra.py &
(cd ../parent; python ../extra.py) &
wait

sed -n '/^def _keys/,/^    return pd.DataFrame/p' "$u"
tail -n+2 ../gate.py
sed -n '/^def _logistic/,/^def _rank_beyond/{ /^def _rank_beyond/!p; }' "$t"
sed '3d' ../extra.py
python ../g.py &
python ../e.py &
(cd ../parent; python ../e.py) &
wait

sed '/^fit=fit_configuration/,$d' ../e.py >../real.py
# Append the public-fit probe.
python ../real.py &
(cd ../parent; python ../real.py) &
wait

sed -e 's/cross_fit=False/cross_fit=True/' \
    -e 's/\[(2,2000),(3,3000),(4,2000)\]/[(2,2000)]/' \
    ../real.py >../cf.py
python ../cf.py &
(cd ../parent; python ../cf.py) &
wait

python -W ignore ../panel.py
# Append the isolated mutations to the gate probe.
python ../g.py
sed -e 's/e.n_folds=10/e.n_folds=2/' \
    -e '/^clock=/,$d' ../panel.py >../check.py
# Append the augmented-rank check.
python -W ignore ../check.py
```

**Release decision — No.** The complete-record study gate behaves correctly on the planted numerical faults, but the prerequisite count correction still permits an unsupported verdict and independently suppresses valid ones. Both need correction before lifting the hold.