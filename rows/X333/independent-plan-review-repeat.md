# X333 independent plan review, repeat

## Verdict

**Blocker — no finding. Major — two findings, both in R5. Minor — three findings.**

Rev 5 repairs the main coding defect in the cases I tested. The bootstrap amendment still needs work before implementation. I leave the report-or-refuse direction to the owner.

I reviewed the amendments against the pinned, pre-change library. The proposed stopping rules and fold omission were simulated in memory. No implementation of rev 5 exists to test directly.

## Major findings

### 1. R5 misses identification failures that precede R2 and R3

**Location** — Plan §§1 R5, 3.2, 3.5. `msm.py:225–232,1319–1323`, `estimators/tmle.py:11695–11707`, `inference/bootstrap.py:900–919`.

**Input** — Pooled identity MSM with columns `(1,A,V,A×V)`, 300 rows, two rare observations, one in each arm. Ordinary IID bootstrap, 200 replicates, seed 0.

The original fit runs. Its treatment coefficient is 0.977014 and supplies inference.

| Resampled rare observations represented | Draws | Consequence |
|---|---:|---|
| Neither | 26 | Existing whole-sample rank refusal |
| Only one arm | 99 | R2 refusal |
| Both arms | 75 | Passes this identification check |

I reproduced the first refusal through `_bootstrap_point_estimates` on a resample without either rare observation. The existing constructor raises ordinary `DataError`, reciprocal condition number 0.

Under the amended ordering, the new counter can therefore read **99/200**, while identification has eliminated **125/200**. R5 permits the interval.

The corresponding exact loss probabilities are 0.134432 and 0.465667, totaling 0.600099. This is a predictable discrepancy.

**Confidence** — High. The counts are a direct calculation using the library's bootstrap index generation. I did not refit all 200 draws.

**Smallest fix** — Classify the existing whole-sample projection-rank refusal as an identification failure for bootstrap accounting, preserving its public error text. Count each replicate once. Keep unrelated learner and convergence failures separate. Add this mixed-failure fixture to R5.

### 2. A derived estimate can recover the withheld bootstrap interval

**Location** — Plan §3.5. `inference/results.py:2280–2304,2325–2358,2678–2688`.

`derived_bootstrap` constructs another `BootstrapResult` from the surviving draws. The constructor currently passes the requested count and failed count. Rev 5 does not specify propagation of `n_unidentified`.

**Input** — 200 requested replicates, 161 identification failures, surviving values `0,…,38`, identity transformation.

I simulated the proposed interval gate on the original result and called the shipped derived-bootstrap routine.

| Result | 95% percentile interval | SE |
|---|---|---:|
| Original, gated | NaN, NaN | NaN |
| Derived identity | 0.95, 37.05 | 11.401754 |

The attachment path also replaces the summary's support and `withheld` flag using the ordinary inference status. A reason supplied only by `interval()` can consequently disappear.

**Confidence** — High for the reconstruction path. This is an in-memory mutation probe, so the actual outcome depends on how the new field is implemented.

**Smallest fix** — Carry `n_unidentified` through every derived `BootstrapResult`. Preserve the R5 withholding reason and status through `_finalize_bootstrap`, `attach_bootstrap` and derived summaries. Test an identity contrast, including a coefficient that otherwise supplies inference.

## Minor findings

### 3. Half is a defensible temporary reporting policy, with limited evidence

**Location** — Plan §§1 R5, 2a, 4. `inference/bootstrap.py:339–353,919–925`.

The existing evidence establishes trouble at approximately 80% loss. It does not establish a safe boundary at 50%.

- At 38% average loss, coverage was 0.920 with Monte Carlo error 0.017.
- At 80%, coverage was 0.825 with error 0.028.
- For the treatment coefficient at high loss, random deletion produced the same 0.868 coverage as the identification rule.
- The visible interaction intervals below half covered 0.918 with error 0.039.

The evidence supports a precaution. It cannot distinguish 49% from 51%, and the fraction alone does not control the number of usable tail observations. With 200 requested and 100 remaining, each 2.5% tail represents only 2.5 draws.

There is also an uncovered endpoint. With 200 identification failures, `_run_draws` currently raises before returning any bootstrap result. Rev 5 promises to retain the estimate and counts.

**Confidence** — High.

**Smallest fix** — Retain the explicit policy qualification. Specify the all-identification-failed result, including empty draw arrays, and test 99, 100, 101 and 200 losses out of 200. Document that intervals below the threshold can still be selected. I would not substitute another numerical threshold on this evidence.

### 4. R6 needs a separate score-assessment regression test

**Location** — Plan §§3.3, 4. `effect_curves.py:2188–2201`.

The stratified test cannot detect omission of the independent stopping loop in `effect_curves.py`.

On an actual fitted ATE result with 300 observations, I assessed the score `10W` on the log-ratio scale.

| Rule | Projection calls | Calibration slope × 10 |
|---|---:|---:|
| Shipped | 5 | 0.001876773382 |
| Predictor | 6 | 0.001876773254 |

The change is small but reproducible. At `0.01W` and `W`, both rules took four and five calls respectively in this fixture.

Changing a score also changes its risk numerators. Equality of calibration results across arbitrarily rescaled scores is therefore an unsuitable test here.

**Confidence** — High for this fixture.

**Smallest fix** — Add a fixed-score test that checks the stopping decision against the predictor shift and fails when the coefficient shift is restored. Specify the aggregation across two scores explicitly.

### 5. M5's three-link commitment is incomplete in the amendments

**Location** — Plan §4, amended lines 246–255. Independent check, M5.

The check accepts testing all three MSM links. The amendment explicitly adds a zero-weight logit case, but does not explicitly require R3's identification refusal and admitted control across identity, log and logit.

Those exercise different conditions.

**Confidence** — Medium-high, limited to the requested amendment diff.

**Smallest fix** — Parameterize the R3 refusal and admitted-control tests over all three links. Assert the refusal occurs before learner invocation.

## Checks with no further finding

### R6 — stratified log-ratio targeting

I ran real fits with 300 observations, two baseline strata, five folds, and 30 rare observations balanced between strata. The learner normalized the modifier before regression. The reported quantity below is the slope multiplied by the coding range.

| Coding | Shipped, stratum 0 | Predictor, stratum 0 | Shipped, stratum 1 | Predictor, stratum 1 |
|---|---:|---:|---:|---:|
| 0/1 | 0.608119944 | 0.608119944 | 0.350460771 | 0.350460771 |
| 0/50,000 | 0.608117432 | 0.608119944 | 0.350460758 | 0.350460771 |
| 0/250,000 | 0.608102582 | 0.608119944 | 0.350460580 | 0.350460771 |

The stratified outer iteration counts changed from **24, 13, 11** to **24, 24, 24**. The largest repaired discrepancy was below \(10^{-15}\).

I used the maximum of the individual stratum-relative predictor shifts. The named stratified R6 test would fail with the shipped rule.

A practical fixture detail matters. My first stratum assignment made the 250,000 coding fail the existing rank check at \(8.83\times10^{-11}\). Balancing the rare observations fixed the fixture.

**Confidence — high. No finding on the proposed repair.**

### R2 — per-arm C-TMLE and DR-TMLE

I reran the supplied three-arm fixture, 600 observations, treatment 1 against reference 0. Values are changes to the rare feature level.

| Estimator | 0/1 | 1/0 | 37.2/41.9 | −1.1/2.3 |
|---|---:|---:|---:|---:|
| DR-TMLE, rare only in third arm | −0.18101 | −0.49465 | −0.30529 | 33.88736 |
| DR-TMLE, rare in every arm | 0.07234 | 0.07234 | 0.07234 | 0.07234 |
| Per-arm C-TMLE, rare only in third arm | −0.00045 | −0.02471 | −0.00014 | 0.63540 |
| Per-arm C-TMLE, rare in every arm | 0.30863 | 0.30863 | 0.30863 | 0.30863 |

The DR-TMLE result of 33.88736 has plug-in SE 0.217.

R2 is necessary on both inherited routes. `CTMLE._repeat_draws` at `ctmle.py:3110–3138` must accept and forward the new argument. The admitted controls and ordinary C-TMLE smoke test are appropriate.

**Confidence — high. No finding on the proposed repair.** The refusal tests should count learner calls as well as checking the exception.

### Fold passing scaled rank and failing unscaled rank

I constructed an additive identity MSM with 300 observations, five folds, modifier scale 22,000 and a 2.5-fold increase in modifier dispersion in the first fold.

- Whole-sample unscaled Gram reciprocal condition number — \(1.524\times10^{-10}\).
- First fold — \(4.267\times10^{-11}\).
- Other four folds — \(4.19\) to \(4.34\times10^{-10}\).
- The first fold has full scaled rank.

The shipped fold constructor raised precisely the expected rank error. I simulated omission of that fold's diagnostic estimates and compared against the unit-scale fit.

| Scheme | Modifier coefficient, original units | Plug-in SE | Reported 95% interval |
|---|---:|---:|---|
| Pooled, either coding | 0.37409468 | 0.06744381 | [0.22784166, 0.51208674] |
| Fold, either coding | 0.38017942 | 0.06754013 | [0.23454549, 0.51791980] |

The fold-targeted SE differed by approximately \(1.7\times10^{-14}\).

`tmle.py:9810–9843` retains the pooled estimate when fold evaluation is disabled. Lines 4666–4686 already refuse fold evaluation for these projections. The missing diagnostic does not enter this estimate or its interval.

**Confidence — high for the tested case and the assembly path. No finding.** The omission must remain confined to fold reporting. Do not remove the fold's observations from targeting, the stitched fit or its influence curve. Add equality of the estimate, curve and interval to the named warning test.

## Disposition of every confirmed finding

| Finding | Closed by rev 5? | Repair | Would a named test fail without it? |
|---|---|---|---|
| B1 — coding-dependent stopping | Mostly | Correct, including strata and score assessment | Yes for pooled, fold and strata. No explicit score-assessment test. |
| B2 — coordinatewise median | Yes, as a qualification | Correct. The slope may rescale while the mixed intercept moves. | The slope test detects slope drift. It cannot enforce the intercept qualification. |
| M1 — R2 can reject an unmoving fit | Yes | Correct design-based qualification | No dedicated test for an already-solved regression. |
| M2 — pooled and in-sample study exclusion | Substantially | Corrected rationale. The supplied audit covers the ten thin cells. I did not rerun it. | No named regression test. The audit is evidence. |
| M3 — selected bootstrap intervals | **Partial** | Precaution justified. Accounting and propagation incomplete. | Yes for straightforward above-half loss. No for mixed identification losses, derived results or complete loss. |
| M4 — inherited and diagnostic routes | Mostly | Correct inherited-route coverage, NaN fold coefficients, common zero-weight handling and changed-level preflight | Yes for both inherited estimators and zero-weight links. No explicit changed-level or NaN-record assertion in the amendments. |
| M5 — insufficient tests | Partial | Improved coding, survival-set and fold-rank controls | Yes for the principal witnesses. Three-link R3 coverage remains unclear. |
| m1 — sampling assumptions | Yes | Correct qualification concerning independent units, feature counts and update-specific uniqueness | No. This is an argument and documentation correction. |

For M2, the amended assertion that R6 can *only* move study numbers within solver tolerance is stronger than the evidence. A stopping tolerance alone does not bound the final coefficient difference. The proposed registered-cell comparison should supply the measured statement.

## Reproduction record

All work used one persistent Bash shell. Python probes ran against the pinned library with the supplied evidence helpers. No test suite or study was run. No repository changes were published.

### Short probe scripts

The following are condensed versions of the executed probes, with exploratory failures omitted from their bodies.

**P1 — inherited estimators.** I executed `evidence-review/m4_ok.py`. Its essential calculation was:

```python
from checklib import *
from cleverly.estimators import CTMLE, DRTMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear, Modifiers
from cleverly.learners import GLM

for cls in (TMLE, DRTMLE, CTMLE):
    for third in (True, False):
        for lo, hi in [(0,1),(1,0),(37.2,41.9),(-1.1,2.3)]:
            r = np.random.default_rng(3)
            n = 600
            a = r.integers(0,3,n)
            w = r.normal(size=n)
            v = np.zeros(n)
            v[r.choice(np.flatnonzero(a==2) if third else n,
                       24 if third else 60, False)] = 1
            f = pd.DataFrame(dict(
                Y=5+w+(a==1)*(1+w)+r.normal(size=n),
                A=a,V=lo+(hi-lo)*v,W=w))
            kw = dict(strategy="oat",oat_design="per_arm") if cls is CTMLE else {}
            m = cls(outcome_learner=LinearRegression(),
                treatment_learner=GLM() if cls is CTMLE else DummyClassifier(),
                n_folds=5,random_state=0,simultaneous=False,
                q_bounds=(-10.,25.),
                effect_modification=EffectModification(
                    Linear(["V"]),Modifiers(["V"]),"difference",
                    treatment=1,reference=0),**kw)
            e = last(m.fit(f,outcome="Y",treatment="A",
                           covariates=["V","W"]).single())
            print(e.psi*(hi-lo),e.plugin_std_error*abs(hi-lo))
```

**P2 — stratified targeting and score assessment.**

```python
import b1, inspect, sys
from checklib import *
import cleverly.effect_curves as ec
tm = sys.modules[TMLE._solve_by_fold.__module__]

def patch(m, fn, line, expr):
    src = inspect.getsource(fn).splitlines()
    i = line-inspect.getsourcelines(fn)[1]
    src[i] = src[i].split("shift =")[0]+expr
    exec("from __future__ import annotations\n"+"\n".join(src),
         m.__dict__)

def sh(x,b,c):
    return max(abs(x@(c-b)))/(1+max(abs(x@b)))

tg.sh = ec.sh = sh
f,_ = b1.frame(1,False)
f["S"] = f.groupby("V").cumcount()%2

def fit(h,**kw):
    return TMLE(outcome_learner=CodingFree(0,h),
        treatment_learner=DummyClassifier(),n_folds=5,
        random_state=1,simultaneous=False,q_bounds=(0.,20.),
        tol=1e-10,**kw).fit(f.assign(V=f.V*h),outcome="Y",
        treatment="A",covariates=["V","W","S"],
        strata=["S"] if kw else None).single()

for new in (False,True):
    if new:
        patch(tg,tg.solve_with_projection,1010,
          "shift = sh(contrast.design[w>0],beta,solved) "
          "if group!=STRATIFIED_RATIO_GROUP else "
          "max(sh(p.design[w[t]>0],b,c) for p,t,b,c in "
          "zip(parts,strata_rows,beta.reshape(len(parts),-1),"
          "solved.reshape(len(parts),-1)))")
        tm.solve_with_projection = tg.solve_with_projection
    for h in (1,50000,250000):
        z = fit(h,**axis("log_ratio"))
        print(h,[(k,e.psi*h) for k,e in z.estimates.items()
                 if "V" in k],
              [v.projection.n_outer for v in z.fluctuations.values()
               if v.projection])
    if new:
        patch(ec,ec._alternate_log_ratio,2192,
          "shift = max(sh(np.c_[np.ones(len(s)),s][w>0],b,c) "
          "for s,b,c in zip(scores,betas,solved))")
    z = fit(1)
    orig = ec._log_ratio_projection
    calls = []
    def count(*a):
        calls.append(1)
        return orig(*a)
    ec._log_ratio_projection = count
    for h in (.01,1,10):
        calls.clear()
        u = ec.score_assessment(z,z.data,{"S":h*f.W.to_numpy()},
                                scale="log_ratio")
        print(h,len(calls),u["calibration[S]"].psi*h)
    ec._log_ratio_projection = orig
```

The preliminary version used `S=np.arange(300)%2` and also tried 200,000. The final version balanced strata within modifier levels.

**P3 — fold-rank omission.**

```python
from checklib import *
from singular_fold import _orig
from cleverly.msm import MSM

def d(a,x):
    o = np.ones(len(x["V"]))
    return np.column_stack([o,o*float(a),x["V"]])

def spy(*a,**kw):
    try:
        return _orig(*a,**kw)
    except Exception as e:
        print(type(e).__name__,str(e)[:115])
        return {}

TMLE._fold_estimates = spy
for sd in (1.,22000.):
    r = np.random.default_rng(0)
    n = 300
    v = r.normal(size=n)*sd
    a = r.binomial(1,.5,n)
    w = r.normal(size=n)
    F = folds(n,0)
    v[F[0]] *= 2.5
    X = np.vstack([d(i,{"V":v}) for i in (0,1)])
    print([1/np.linalg.cond(x.T@x)
           for x in [X]+[X[np.r_[t,t+n]] for t in F]])
    f = pd.DataFrame(dict(Y=5+a*(1+v/sd)+w+r.normal(size=n),
                          A=a,V=v,W=w))
    for scheme in ("pooled","fold"):
        m = TMLE(outcome_learner=LinearRegression(),
            treatment_learner=DummyClassifier(),n_folds=5,
            random_state=0,simultaneous=False,
            targeting_scheme=scheme,q_bounds=(-20.,30.),
            msm=MSM(design=d,terms=("i","a","V"),
                    link="identity",design_kind="known"))
        z = m.fit(f,outcome="Y",treatment="A",
                  covariates=["V","W"]).single()
        e = last(z)
        print(sd,scheme,e.psi*sd,e.plugin_std_error*sd,
              np.array(e.ci)*sd)
```

The exploratory scale 32,000 failed the whole-sample rule. The broad exception handler was a diagnostic instrument, with the exception printed for verification.

**P4 — bootstrap accounting and rank refusal.**

```python
from checklib import *
n = 300
print((1-2/n)**n,2*((1-1/n)**n-(1-2/n)**n))
print(np.bincount([
    len(set(np.random.default_rng(s).integers(n,size=n)) & {0,1})
    for s in np.random.SeedSequence(0).spawn(200)]))

for k in (0,1,2):
    a = np.arange(n)%2
    v = np.arange(n)<k
    r = np.random.default_rng(4)
    f = pd.DataFrame(dict(A=a,V=v*1.,W=r.normal(size=n),
                          Y=5+a+r.normal(size=n)))
    m = TMLE(outcome_learner=LinearRegression(),
        treatment_learner=DummyClassifier(),random_state=0,
        n_folds=5,simultaneous=False,q_bounds=(-10.,25.),
        **axis("identity"))
    try:
        z = m.fit(f,outcome="Y",treatment="A",
                  covariates=["V","W"]).single()
        print(k,[(key,e.psi,e.supplies_inference)
                 for key,e in z.estimates.items()])
    except Exception as e:
        print(k,str(e)[:160])

m._bootstrap_point_estimates(
    z.data.subset(np.r_[2:300,2,3]),None,("msm",))
```

**P5 — derived-bootstrap mutation.**

```python
import numpy as np
from cleverly.inference.bootstrap import BootstrapResult as B
from cleverly.inference.results import derived_bootstrap
from types import SimpleNamespace as N
from dataclasses import replace

b = B({"a":np.arange(39.)},200,161,"iid")
old = B.interval
def gate(self,*a,**kw):
    s = old(self,*a,**kw)
    return (replace(s,std_error=np.nan,ci=(np.nan,np.nan))
            if self is b else s)

B.interval = gate
s = b.interval("a",.05)
x = N(n=300,n_clusters=300,bootstrap=s,support=s.support)
d = derived_bootstrap({"a":x},b,["a"],lambda r:r[0],alpha=.05)
print(s.ci,d.ci,d.std_error)
```

### Commits read

- Library `0c2e4d0b10d18cfe5c62e57d4531848690a5d936`
- Plan amendment base `cd4b7e3ca2106e69c57b52cd621bf16bd26d909b`
- Plan revision 5 `68f3a3bd2288de9337ac7dc5ce5dac29773c3f86`

### Commands and tools

Short-form command record below. Repeated source inspections are grouped by file and line range. The two supplied public clone URLs are abbreviated to omit account identifiers.

```bash
cd /dev/shm
HISTFILE=/dev/null bash --noprofile --norc
stty -echo
export GIT_TERMINAL_PROMPT=0 GIT_CONFIG_GLOBAL=/dev/null
export GIT_PAGER=cat TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1

git clone -q --filter=blob:none --no-checkout "$LIBRARY_URL" tmle
cd tmle
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 0c2e4d0b10d18cfe5c62e57d4531848690a5d936
cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$PLANS_URL" plans
cd plans
git checkout -q 68f3a3bd2288de9337ac7dc5ce5dac29773c3f86 \
  -- rows/X333/{plan.md,scope.md,evidence,independent-plan-review.md,independent-plan-review-check.md,evidence-review}
pwd
git diff -U0 cd4b7e3ca2106e69c57b52cd621bf16bd26d909b \
  68f3a3bd2288de9337ac7dc5ce5dac29773c3f86 \
  -- rows/X333/plan.md > ../d
wc -c ../d
tail -22 rows/X333/independent-plan-review-check.md
cd ../tmle
pwd; ls
python -c 'import cleverly'
export PYTHONPATH=$PWD/src
python -c 'import cleverly'
grep '^+' ../d
P=../plans/rows/X333
ls $P/evidence-review
grep -E '^#|^\|' $P/independent-plan-review-check.md
cd src/cleverly
ls
D=/dev/shm
E=/dev/shm/plans/rows/X333/evidence-review
grep -A14 '^dependencies' ../../pyproject.toml
python -V
python -c 'import numpy,scipy,pandas,sklearn;print(numpy.__version__)'
python -c 'import sklearn;print(sklearn.__version__)'
export PYTHONPATH=$PYTHONPATH:/dev/shm/deps
python -m pip install -q --no-cache-dir --target /dev/shm/deps \
  --no-deps narwhals cloudpickle
python -c 'import cleverly'
export PYTHONPATH=$PYTHONPATH:$E:$E/../evidence

# Amendment and permitted evidence inspection
grep '^-' $D/d
grep '^@@' $D/d
grep -nE 'R3|link|rank|bootstrap' $D/d
sed -n '74,89p' $D/d
cat $E/{b1_fix.py,fix-b1.patch,m4_ok.py,m5_subset.py,b1.py,checklib.py}
head -55 $E/../evidence/singular_fold.py
head -65 $E/m3.py
tail -45 $E/m2_sweep.py
grep -nE 'def |return |fold|boot' $E/{b2,m4,m2_rest,m5_subset}.py
grep -nE 'R3|rank|bootstrap' $E/../independent-plan-review.md
grep -nE 'M5|links|M1' $E/../independent-plan-review-check.md
sed -n '47,55p;61,75p;/## M3/,/## The direction/p' \
  $E/../independent-plan-review-check.md

# Source inspection, grouped by file
grep -nE 'shift|strat|solved|subset|solve_with_projection' estimators/targeting.py
sed -n '967,1010p' estimators/targeting.py
grep -nE 'ratio|score|shift|rounds|span' effect_curves.py
sed -n '2016,2062p;2140,2210p;2380,2407p' effect_curves.py
grep -nE 'collinear|matrix_rank|subset|gram|rank' msm.py effect_modification.py
sed -n '215,232p' msm.py
grep -nE 'strata:|_repeat_draws|solve_with_projection|cv_evaluation|subset|_fold_estimates|_average_over_folds|_solve_by_fold|bootstrap|interval|contrast' \
  estimators/{tmle,ctmle,drtmle}.py
grep -nE 'solve_with_projection|BootstrapResult|interval|cv_evaluation' estimators/*.py
grep -nE 'fold|cv_targeting' estimators/results.py
sed -n '4660,4686p;6119,6165p;9790,9848p;10050,10098p;10715,10790p;10836,10930p;11686,11726p;12300,12375p' estimators/tmle.py
grep -nE 'failed|except|interval|band|draws|resampl|default_rng|def |class ' inference/bootstrap.py
sed -n '129,139p;168,210p;327,355p;698,723p;743,759p;882,942p' inference/bootstrap.py
grep -rnE 'bootstrap\.interval|bootstrap\.draws|BootstrapResult\(|summary\.draws|bootstrap\.withheld|class BootstrapSummary' --include='*.py'
grep -nE 'contrast|bootstrap' inference/results.py
sed -n '2126,2211p;2255,2358p;2614,2724p' inference/results.py
sed -n '3820,4060p' inference/influence.py | grep -nE 'def |withheld|draws|percentile'
grep -nE 'strata=|log_ratio' ../../tests/*effect*py
grep -rn 'score_assessment(' ../../tests --include='*.py' | head
sed -n '794,819p' ../../tests/unit/test_score_assessment_tmle.py
grep -nE 'laws|msm_boot|bootstrap|refit_msm|variance' \
  ../../tests/studies/{replicate_thin_projections,replicate_thin_projections_law}.py

# Probes and scratch edits, bodies reproduced above
python $E/m4_ok.py
cat > $D/p                    # P2, exploratory version
python $D/p
sed -i ... $D/p               # add S to adjustments, fix patch namespace
python $D/p &
sed -i ... $D/p               # correct line 2192 and marginal branch
python $D/p &
sed ... $E/m5_subset.py > $D/q
cat $D/q
python $D/q &
sed -i ... $D/p               # resolve actual TMLE module
sed -i ... $D/q               # scale 22000, print interval
python $D/p &
python $D/q &
sed ... $D/p > $D/r           # balanced strata, scale 250000
python $D/r &
python - <<'PY'               # P4 index calculation
# P4 above
PY
sed ... $D/q > $D/s           # P3 diagnostic exception record
python $D/s &
cat > $D/t                    # P5
python $D/t
sed -i ... $D/t               # supply n and n_clusters
python $D/t &
cat > $D/u                    # P4 fits
python $D/u
cat >> $D/u                   # P4 resample refusal
python $D/u
jobs
history | cut -c1-85 | tail -60
git rev-parse HEAD
git -C $D/plans rev-parse 68f3a3bd^{commit} cd4b7e3c^{commit}
```

Tools used — shell execution and continuation of the same shell session, Bash built-ins, Git, Python, pip, `stty`, `ls`, `cat`, `printf`, `grep`, `sed`, `head`, `tail`, `cut`, `wc`. Source inspections used ordinary pipes and output redirection. No app, connector, browser, `gh`, external posting or push.