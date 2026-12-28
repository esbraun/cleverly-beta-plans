# X339 independent review

**Verdict — changes required.** The new rule works on ordinary designs, but accepted models can still receive an unsupported measured floor. The sparse-warning repair is incomplete.

**2 blockers · 3 major · 1 minor**

## Findings

### B1 — Blocker · A shift can hide a site-level term

`src/cleverly/_model_scope.py:76–78`  
`src/cleverly/estimators/_estimand_kinds.py:343`

**Input.** In-sample logit MSM, 32 clusters of 40 rows, with independent row covariates \(W,V\), balanced site sign \(S\), and terms

\[
(1,a,U,V),\qquad
U=\begin{cases}
c+10^{-10}S & a=0\\
W & a=1.
\end{cases}
\]

Both models fit successfully.

| Shift \(c\) | Gram condition number | Floor of all four terms | Status |
|---:|---:|---:|---|
| 0 | 6.86 | 40 | `unmeasured_estimand_plugin` |
| 1 | 16.22 | 30 | `influence_curve` |

The site variation is representable and unchanged by the shift. At \(c=1\), the spread is approximately \(10^{-10}\), below the filter's \(10^{-9}\) cutoff. The site column disappears before the SVD.

This contradicts the whole-model condition in `docs/technical-reference/inference.md:2229–2232`. It also defeats the shift-invariance objective in plan test 12. The fit itself is well conditioned.

**Confidence — high.**

**Smallest fix.** Remove exact constants explicitly, center relative to a reference observation, and use a floating-point precision-based criterion for unresolved variation. Add this fitted pair to the shift tests.

### B2 — Blocker · The joint-arm SVD can discard a genuine site contrast

`src/cleverly/_model_scope.py:83–84`  
`src/cleverly/estimators/_estimand_kinds.py:343`

**Input.** The plan's own cross-arm construction, with terms \((1,a,U,aU)\) and \(U=W+b\,aS\).

| \(b\) | Gram condition number | Floor of all four terms | Status |
|---:|---:|---:|---|
| \(10^{-6}\) | 7.0762 | 40 | `unmeasured_estimand_plugin` |
| \(10^{-10}\) | 7.0762 | 30 | `influence_curve` |
| \(10^{-12}\) | 7.0762 | 30 | `influence_curve` |

The difference \(U_1-U_0=bS\) is a pure site direction in every case.

The justification for `_COPY = 1e-8` uses the condition number of the fitted design. That bound does not transfer to the matrix obtained by putting the arms side by side. Its two modifier columns can be arbitrarily close while the fitted model remains well conditioned.

The revision correctly handles the plan's \(b=0.1\) example, but its stated guarantee is wider.

**Confidence — high.**

**Smallest fix.** Use a numerical-rank tolerance appropriate to the actual joint matrix, with stable centering and explicit handling of redundant columns. Include a cross-arm regression test well below `1e-8`, alongside the exact-copy controls. If a larger tolerance is intentional, the published scope must acknowledge it.

### M1 — Major · A shifted affine copy creates a fictitious site direction

`src/cleverly/_model_scope.py:76–88`

**Input.** Let \(W\) alternate between −1 and +1 within each of 32 sites. Fit \((1,a,U,V)\), where \(U_0=c+2^{-25}W\), \(U_1=W\), and \(V\) varies independently by row.

| \(c\) | Centering error in \(U_0\) | Minimum coefficient share | Floor |
|---:|---:|---:|---:|
| 1.0 | 0 | 0.93821 | 30 |
| 1.1 | −1.33227 × 10⁻¹⁴ | 0.93821 | 40 |

The two columns span one varying direction. Scaling the residual centering error by the tiny spread creates another numerically detectable direction that is effectively constant within sites.

I also reproduced the helper's false positive with shifts 1.3 and 1.7, and scales \(2^{-27}\) and \(2^{-29}\).

This is an erroneous withdrawal of an entry. It matters separately from B1 because lowering the rank tolerance alone can make this failure worse.

**Confidence — high.**

**Smallest fix.** Subtract a reference row before calculating the mean, then center the differences. Test affine copies across arms, including non-binary-exact shifts such as 1.1.

### M2 — Major · A zero-weight observation changes the cluster share

`src/cleverly/_model_scope.py:100–104`  
`src/cleverly/_model_scope.py:164–174`

**Input.** CATE projection on \((1,V)\), 32 clusters of 40 rows, \(V=\exp(Z)\) with NumPy seed 3. Give observation zero weight and change only its \(V\) value.

| Ignored observation's \(V\) | Intercept share | Slope share | Slope floor |
|---:|---:|---:|---:|
| 1 | 0.92160061 | 0.53599015 | 40 |
| \(10^9\) | 1 | 1 | 30 |

The slope estimate was exactly `-0.01899900364055119` in both fits.

`_loadings` scales each column using the maximum over **all** observations. The zero-weight extreme changes the scaling enough that `pinv` discards a direction in the weighted Gram matrix. The resulting shares no longer describe the informative observations.

The extreme fit already withholds inference through `few_deciding_units_plugin` on both commits. That limits the immediate harm, but the new floor record is wrong. The calculation was inherited from the longitudinal implementation.

**Confidence — high.**

**Smallest fix.** Compute the scaling maxima over positive-weight observations, and exclude zero-weight rows from the weighted linear algebra. Add a test asserting identical shares and floor records before and after changing an ignored row.

### M3 — Major · E1 still loses the sparse-arm sentence when both conditions apply

`src/cleverly/_summary/_estimates.py:230–237`  
`tests/unit/test_estimand_floors.py:2067–2077`

**Input.** The new test's weighted logit MSM with `weights=exp(W)`, taking the first **eight** observations per site instead of ten.

Every one of the four coefficients had both conditions recorded in `support.reason`.

| Reader | Few-rows sentence | Sparse-arm sentence | Unmeasured floor |
|---|---|---|---|
| Plain coefficient explanation | Present | Missing | Present |
| Text summary | Present | Missing | Present |
| HTML summary | Present | Missing | Present |

The text summary groups all four coefficients under “Few rows decide this coefficient.” The inverse-propensity warning disappears entirely.

At ten observations per site the test passes because `msm[a]` separately triggers the sparse-arm sentence. The other three coefficients still have both conditions and receive only the few-rows explanation. The test explicitly expects that behavior.

The early return at line 232 prevents the second warning from being accumulated. The original status also prioritized one warning, so this is an incomplete E1 repair.

I additionally observed that the ten-row retarget's `msm[a]` plain explanation begins “No validation study sets…” with no sparse-arm sentence. Its floor and status were correct.

**Confidence — high** for the combined-condition failure. **Medium** for the retarget warning's cause.

**Smallest fix.** Accumulate the few-rows and sparse-arm explanations independently, retaining the distinction between an unavailable arm count and an observed sparse arm. Test each coefficient's explanation and the rendered text and HTML when every coefficient satisfies both conditions. Verify the retarget carries the necessary support information.

### m1 — Minor · The inclusive 0.75 boundary is not inclusive in arithmetic

`src/cleverly/estimators/_estimand_kinds.py:349`  
`tests/unit/test_estimand_floors.py:1891–1913`

**Input.** Equal-size clusters with a balanced ±1 modifier in exactly three quarters of them, and zero elsewhere. Forty rows per cluster.

| Clusters | Informative clusters | Mathematical share | Computed share |
|---:|---:|---:|---:|
| 4 | 3 | 0.75 | 0.7499999999999999 |
| 12 | 9 | 0.75 | 0.7499999999999999 |
| 32 | 24 | 0.75 | 0.7499999999999999 |

The actual 32-cluster CATE fit gave the intercept floor 30 and the slope floor 40 with `unmeasured_estimand_plugin`.

The new test checks the calculated share approximately, then replaces `cluster_shares` with a mock returning exactly 0.75 before testing the decision. That bypasses this failure.

**Confidence — high.**

**Smallest fix.** Allow a few floating-point units of rounding at the inclusive boundary in both estimators. Exercise the real calculation through the scope builder, retaining the tests immediately above and below the threshold.

## What I checked and found sound

| Check | Result |
|---|---|
| Ordinary site covariates, MSM and both projections | **No finding.** All coefficients moved to 40 as intended. |
| Row-level modifiers and ordinary exact copies | **No finding.** Ordinary designs retained their entries. |
| Joint arm check at ordinary scales | **No finding.** It detects site-only differences that separate arm checks miss. |
| Unequal projection weights by row and by arm | **No finding.** Both moved the whole model to 40. |
| Treatment arm count and term-count loophole | **No finding.** Three arms and the one-term, three-stratum construction were rejected. |
| Coefficient-specific share away from the boundary | **No finding.** The skewed CATE slope lost its entry while the intercept retained it. |
| In-sample and stacked TMLE, foldwise known-mechanism DR-TMLE | **No finding** in the exercised fits. |
| Repeats, missing outcomes, stacked jackknife | **No finding** in the exercised fits. Repeats retained the existing family behavior. |
| Saved result and retarget floor | **No finding.** The weighted fit, loaded copy and retarget all read 40. |
| Bootstrap | **No finding.** The affected coefficient changed from `below_floor=False` to `True`, with floor 40. All four coefficients' 20 draws and bootstrap intervals matched exactly across commits. |
| Numerical results and support labels | **No finding.** The 46 paired estimates produced identical comparison files for estimate, standard error, interval, p-value, reference and deciding degrees of freedom, support label and available bootstrap standard error. |
| Documentation on the share as a screen and extrapolation to other terms | **No finding.** Those qualifications are present. The unconditional site-check description is undermined by B1 and B2. |

### LTMLE numerical change

**No finding on the intended near-collinear correction.**

I compared the original longitudinal helper directly with the new shared helper using balanced within-site signs \(W\), site signs \(S\), and columns \(W,W+bS\).

| \(b\) | Relative singular value | Gram condition number | Base detects site direction | Head detects it |
|---:|---:|---:|---|---|
| \(10^{-4}\) | \(5.0×10^{-5}\) | \(4.00×10^8\) | Yes | Yes |
| \(3×10^{-5}\) | \(1.5×10^{-5}\) | \(4.44×10^9\) | No | Yes |
| \(10^{-8}\) | \(5.0×10^{-9}\) | \(2.18×10^{17}\) | No | No |

The middle case is correctly changed. Its site direction is exact and its condition number is within the specified fitting limit.

The old rank cutoff corresponds to a relative singular value of approximately \(3.1623×10^{-5}\). The new cutoff is \(10^{-8}\). The interval between them explains the intended additional detections.

There is also a change outside that near-collinear case. A single unshifted site column \(10^{-10}S\) is ignored by the old spread filter and detected by the new one. The new reading is correct at that scale. Consequently, the plan's assertion that only near-collinear terms can newly lose a longitudinal entry is too narrow at the helper level.

### Do the tests distinguish the change?

The paired fits establish that the principal negative cases genuinely distinguish the revisions.

| Case | Base | Head |
|---|---|---|
| Weighted in-sample MSM | 30 | 40 |
| Weighted stacked MSM | 15 | 40 |
| Site MSM | 30 | 40 |
| Site CATE | 30 | 40 |
| Site log-CRR | 9 | 40 |
| One-term MSM with three strata, whole-sample coefficient | 30 | 40 |
| Skewed CATE slope | 30 | 40 |

The old source also lacks the newly imported scope API, so transplanting the complete new test module would fail at import. The paired fits establish behavioral differences independently of that import failure.

The E1 and exact-boundary tests have the evidence gaps described above. Test 10 compares bootstrap summaries without directly comparing draws. My separate saved-result probe compared the draws themselves.

## Limits of the review

I did not run a test suite or a study. I did not independently reproduce the coverage claims, the 1,000-draw retention test, or the documentation's upper bound of 8%.

I checked LTMLE through the old and new numerical helpers and the changed call site. I did not run a complete longitudinal fit. I did not independently execute every dose, missing-treatment, replicate-weight, refutation, truncation, sensitivity, plotting or report route. I cannot certify every reader from the exercised subset.

The DR-TMLE probe used scikit-learn's `LogisticRegression` as the reduced treatment learner because the test-only helper's import required an unavailable study dependency.

## Commits read

- Library base `581e1a3acf893c2df80c077c036cae12568ee152`
- Library head `555522f075b9611a779ac0c23e0f30bd01718413`
- Plan revision 4 `7add03ad0c837fc92c113657373121e863bff5b2`

I read the requested library diff, relevant surrounding lines in its changed files, `plan.md`, `scope.md`, and the E1 material in `independent-plan-review-check.md`.

## Commands and tools

**Tools used:** one persistent Bash shell through `exec_command` and `write_stdin`, Git, Python, pip, and the shell utilities listed below. **No app, connector, browser, `gh`, agent, push or post.** All working files and downloaded dependencies were under `/dev/shm`.

Below is the command list in short form. The two URL variables denote the public clone URLs supplied in the request. Repeated polling and output inspection are consolidated.

```bash
cd /dev/shm
HISTFILE=/dev/null bash --norc -i
export HOME=/dev/shm TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 GIT_PAGER=cat

git clone -q --filter=blob:none --no-checkout "$LIB_URL" tmle
cd tmle
git fetch -q origin claude/project-thread-dc656r
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 555522f075b9611a779ac0c23e0f30bd01718413
b=581e1a3acf893c2df80c077c036cae12568ee152
git worktree add -q ../base "$b"
git diff --stat "$b"...HEAD

cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$PLAN_URL" plans
cd plans
git checkout -q 7add03ad0c837fc92c113657373121e863bff5b2 -- \
  rows/X339/{plan,scope,independent-plan-review,independent-plan-review-check}.md
cd /dev/shm/tmle
p=../plans/rows/X339
wc -l "$p"/{plan,scope}.md
cat "$p"/{scope,plan}.md
grep -A10 E1 "$p"/independent-plan-review-check.md
pwd
df -h /dev/shm
git diff "$b"...HEAD -- src
git diff "$b"...HEAD -- docs tests

PYTHONPATH=src python -c 'import cleverly'
export PYTHONPATH=/dev/shm/lib:src
python -m pip install -q -t ../lib --no-deps narwhals
python -m pip install -q -t ../lib --no-deps cloudpickle
python -c 'import cleverly'
python -c 'import cleverly;import pandas'
python -c 'import sklearn,pandas,cleverly'

f=tests/unit/test_estimand_floors.py
sed -n '1297,1317p;1430,1650p' "$f"
sed -n '1374,1405p;1653,1836p' "$f"
grep -nE 'collinear|def _model|class TestThePointModel' "$f"
grep -nE 'def (frame|fit|reads|check|by_row)' "$f" | tail -10
grep -nE 'plain_status_reason|SPARSE_' src/cleverly/_summary/_estimates.py
nl -ba src/cleverly/_model_scope.py | sed -n '73,105p'
grep -n 'warned\|def test_the_label\|bootstrap.std_error\|assert len(result.diagnostics' "$f"
grep -n 'def _n_arms\|inside =' src/cleverly/estimators/_estimand_kinds.py
sed -n '61,92p' src/cleverly/estimators/_estimand_kinds.py
sed -n '654,703p' src/cleverly/_summary/_estimates.py
grep -n 'between_cluster_direction(design\|share <' \
  src/cleverly/estimators/_estimand_kinds.py
grep -n 'exact = np.array\|test_the_share_bound\|share <' \
  "$f" src/cleverly/longitudinal/_estimand_kinds.py
sed -n '250,264p' src/cleverly/longitudinal/_estimand_kinds.py
```

### Probe scripts

These are the short forms of the scripts written with shell heredocs. They use the revision's data and model construction helpers without running its tests.

**Shared setup — `h.py`**

```bash
cat > ../h.py <<'PY'
from typing import Any
import warnings, numpy as np, pandas as pd
from scipy.special import expit
from cleverly.estimators import TMLE
PY
sed -n '1625,1653p;1661p;1676,1762p;1972,1974p' "$f" >> ../h.py
echo 't=TestThePointModelScope(); t.CLUSTERS=32; d=t.frame()' >> ../h.py
sed -n '30,36p' ../h.py
export PYTHONPATH=/dev/shm/lib:src:.:..
python -c 'from h import *; print(t.reads(t.fit(_model(),d)))'
sed -i '/from tests.studies/d' ../h.py
```

The initial wildcard-import smoke check omitted `_model`. The probes below import it explicitly. The test-only study import was removed after it failed on `pyarrow`.

**Joint arms, shifts and sparse explanations — `a.py`**

```python
from h import *
from h import _model
from cleverly._summary._estimates import plain_status_reason as plain
from cleverly._summary import vocabulary as v

for x in (1e-6, 1e-10, 1e-12):
    for k in range(3):
        def cols(a,w):
            u = w.W + x*a*w.S
            if k == 0:
                return 1,a,u,a*u
            return 1,a,w.W if a else k-1+x*w.S,w.V
        r = t.fit(_model(cols), d, covariates=('W','V','S'))
        z = r.nuisance.msm.design.reshape(-1,4)
        print(x,k,np.linalg.cond(z.T@z),t.reads(r))

for n in (40,10):
    r = t.fit(_model(weights=t.by_row),d.groupby('id').head(n))
    for i,e in r.estimates.items():
        print(i,e.inference,plain(e),e.support.reason)
    s = r.summary()
    for a in (str(s),repr(s),str(r),repr(r)):
        print([b in ' '.join(a.split())
               for b in (v.SPARSE_ROWS,v.SPARSE_ARM_PROJECTION)])
```

**Affine copies — `b.py`**

```python
from h import *
from h import _model
from cleverly._model_scope import between_cluster_direction as C

g=d.id.to_numpy()
o=np.ones(len(g))
w=np.tile([-1.,1.],640)
for c in (1,1.1,1.3,1.7):
    for x in (2**-25,2**-27,2**-29):
        u=c+x*w
        if C(np.c_[w,u],g,o):
            print(c,x,np.unique(u),u.mean()-c)
            m=_model(lambda a,z:(1,a,z.W if a else c+x*z.W,z.V))
            print(t.reads(t.fit(m,d.assign(W=w))))
```

**Paired numerical and route comparison — `c.py`**

```python
from h import *
from h import _model
import pathlib, cleverly

root=pathlib.Path.cwd().name
out=open('../'+root+'.txt','w')
m=_model(weights=t.by_row)
s=d.assign(V=d.S)
stack=dict(family='tmle_stacked')
cases=[
 ('row',_model(),d,{}),
 ('weights',m,d,dict(n_bootstrap=20)),
 ('thin',m,d.groupby('id').head(10),{}),
 ('stack',m,d,stack),
 ('repeat',m,d,dict(**stack,repeats=2)),
 ('site',_model(),s,{}),
 ('cate','difference',s,{}),
 ('log','log_ratio',s,{}),
 ('strata',_model(lambda a,w:(1.,),terms=('1',)),
  d.assign(G=np.arange(len(d))%3),
  dict(covariates=('W','V','G'),roles={'strata':['G']})),
 ('arm',_model(weights=lambda a,w:np.full(len(w),1.+a)),d,{}),
 ('zero',_model(),d.assign(omega=np.r_[0,np.ones(len(d)-1)]),
  dict(roles={'weights':'omega'})),
 ('share','difference',
  d.assign(V=np.exp(np.random.default_rng(3).normal(size=len(d)))),{}),
 ('miss',m,d.assign(D=(d.index%10!=0)*1.,
                     Y=d.Y.where(d.index%10!=0)),dict(roles={'delta':'D'}))
]
for tag,model,frame,kw in cases:
    r=t.fit(model,frame,**kw)
    print(tag,t.reads(r))
    for i,e in r.estimates.items():
        print(tag,i,e.psi,e.std_error,e.ci,e.pvalue,e.reference_df,
              e.deciding_df,e.support.label,
              e.bootstrap.std_error if e.bootstrap else '-',file=out)
    if tag=='weights':
        path=pathlib.Path('..')/('save'+root)
        r.save(path)
        print(t.reads(cleverly.load(path)))
        a=r.estimator.retarget(r.data,r.nuisance,estimands=('msm',))[0]
        print([e.inference for e in a.values()])
        print(e.bootstrap.below_floor,e.bootstrap.cluster_floor)
```

**Warning overlap, ignored observations and centering — `e.py`**

```python
from h import *
from h import _model
from cleverly._summary import vocabulary as v
from cleverly._model_scope import cluster_shares as D

for n in (8,10):
    r=t.fit(_model(weights=t.by_row),d.groupby('id').head(n))
    for i,e in r.estimates.items():
        print(i,e.inference,
              'inverse-propensity weights' in e.support.reason,
              'Few rows decide' in e.support.reason)
    for a in (r.summary().as_text(),r.summary().as_html()):
        print([b in ' '.join(a.split())
               for b in (v.SPARSE_ROWS,v.SPARSE_ARM_PROJECTION)])

for x in (1,1e9):
    z=np.exp(np.random.default_rng(3).normal(size=len(d)))
    z[0]=x
    wt=np.asarray(d.index>0,float)
    r=t.fit('difference',d.assign(V=z,wt=wt),roles={'weights':'wt'})
    print(t.reads(r),r['cate_projection[V]'].psi)
    Z=np.c_[np.ones(len(z)),z][:,None,:]
    print(D(Z,np.ones((len(z),1)),d.id,wt))

for c in (1,1.1):
    w=np.tile([-1.,1.],640)
    m=_model(lambda a,z:(1,a,z.W if a else c+2**-25*z.W,z.V))
    r=t.fit(m,d.assign(W=w))
    Z=r.nuisance.msm.design
    print(t.reads(r),D(Z,np.ones(Z.shape[:2]),d.id,np.ones(len(d))),
          Z.reshape(len(w),-1).mean(axis=0)[2]-c)
```

**Longitudinal helper comparison — `l.py`**

```python
import numpy as np
from types import SimpleNamespace as NS
from cleverly.longitudinal import _estimand_kinds as k

g=np.repeat(np.arange(32),40)
s=2*(g%2)-1
w=np.tile([-1.,1.],640)
o=np.ones(len(w))
for x in (1e-4,3e-5,1e-8):
    z=np.c_[w,w+x*s]
    q=np.linalg.svd(z/z.std(0),compute_uv=False)
    print(x,q[1]/q[0],np.linalg.cond(z.T@z))
    for a in (z,(x*1e-6*s)[:,None],(s+x*w)[:,None]):
        if hasattr(k,'between_cluster_direction'):
            print(k.between_cluster_direction(a,g,o))
        else:
            print(k._between_cluster_term(a[:,None,:],NS(cluster=g,weights=o)))
```

**Other routes and inclusive boundary — `more.py`**

```python
from h import *
from h import _model
from cleverly.learners import GLM
from cleverly._model_scope import cluster_shares as D
from cleverly._summary._estimates import plain_status_reason as plain

m=_model(weights=t.by_row)
for model,f,kw in [
 (m,d.groupby('id').head(10),{}),
 (_model(),t.frame(arms=3),dict(treatment_learner=GLM(family='multinomial'))),
 (m,d,dict(family='tmle_stacked',cluster_variance='jackknife'))]:
    r=t.fit(model,f,**kw)
    print(t.reads(r))
    if len(f)==320:
        a=r.estimator.retarget(r.data,r.nuisance,estimands=('msm',))[0]
        print([(i,plain(e)[:26],len(e.deciding)) for i,e in a.items()])

for n in (4,12,32):
    g=np.repeat(np.arange(n),40)
    w=np.tile([-1.,1.],len(g)//2)*(g<3*n//4)
    o=np.ones(len(g))
    print(n,D(np.c_[o,w][:,None,:],o[:,None],g,o)[1].item())
    if n==32:
        print(t.reads(t.fit('difference',d.assign(V=w))))
```

**DR-TMLE and bootstrap equality — `dr.py`**

```python
from h import *
import h, cleverly
from sklearn.linear_model import LogisticRegression

h.ColumnLogistic=LogisticRegression
for v in (d.V,d.S):
    print(t.reads(t.fit('difference',d.assign(V=v),
                        family='drtmle_cross_fitted_known_mechanism')))
for i,e in cleverly.load('../savetmle').estimates.items():
    b=cleverly.load('../savebase')[i].bootstrap
    print(i,np.array_equal(b.draws,e.bootstrap.draws),b.ci==e.bootstrap.ci)
```

**Withheld inference and summary comparison — `z.py`**

```python
from h import *
from h import _model

z=np.exp(np.random.default_rng(3).normal(size=len(d)))
z[0]=1e9
r=t.fit('difference',d.assign(V=z,wt=(d.index>0)*1.),
        roles={'weights':'wt'})
print(t.reads(r),[(e.psi,e.plugin_std_error,e.support.label)
                  for e in r.estimates.values()])
for n in (8,10):
    r=t.fit(_model(weights=t.by_row),d.groupby('id').head(n))
    print(n,[(i,e.inference) for i,e in r.estimates.items()])
    print(' '.join(str(r.summary()).split()).split('Notes:')[-1][:1050])
```

**Execution and comparison commands**

```bash
# Each script above was written using cat > ../NAME.py <<'PY'
python ../a.py
python ../b.py
sed -i '4iout=open("../"+pathlib.Path.cwd().name+".txt","w")' ../c.py
(python ../c.py > ../newlog; cd ../base; python ../c.py > ../oldlog)
cat ../newlog ../oldlog
wc -l ../*.txt
diff ../{base,tmle}.txt | head
python ../e.py
(python ../l.py; cd ../base; python ../l.py)
wc -l ../{base,tmle}.txt
python ../more.py
python ../dr.py
(python ../z.py; cd ../base; python ../z.py)
# Ordinary inference was withheld on both revisions.
sed -i 's/e.std_error,e.ci,e.pvalue,/e.plugin_std_error,/' ../z.py
(python ../z.py; cd ../base; python ../z.py)
jobs
history | tail -16
history | grep -E '^ +[0-9]+ ' | head -45
```

The short script forms incorporate the final edits. Some calls ran in the background of the same shell. No suite, study or external publishing command was executed.