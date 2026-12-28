# X351 independent plan review

# Verdict — Reject rev 3

**4 blockers · 4 major findings · 1 minor finding**

The information-metric walk is feasible and fixes the original example. The proposed repair nevertheless fails its own stopping criterion in §2a.4. I found converged, full-rank fits that move substantially more than \(10^{-6}\) standard errors under invertible recodings. None requires a rounding tie.

## Findings

### B1 — Blocker · The default stopping test still depends on the coding

**Location** — §2, “The default test”; §3.3–4; `evidence/prototype.py:42–46`.

The information norm is invariant, but the additional requirement that every *raw* relative score pass is not. Taking the conjunction preserves that dependence.

**Input.** In-sample difference-scale effect modification, 300 observations, five carrying a binary modifier, `one_step`, `tol=0.005`. Change the modifier from \(V\) to \(V+2\). Both designs have an intercept and span exactly the same space.

I ran the information prototype.

| Coding | Slope | SE | Accepted steps | Converged |
|---|---:|---:|---:|---|
| \(V\) | 1.03593776 | 1.487578 | 4 | Yes |
| \(V+2\) | \(1.52\times10^{-14}\) | 1.598612 | 0 | Yes |

The difference is **0.696 SE**. With `tol=1e-10`, both estimates are approximately 1.19618744, although the iteration counts are 15 and 13.

The raw scale is \(P_n|wH_j|\). Adding an intercept can make that denominator large enough to hide the score of a rare feature. The information norm need not prevent that at the user's tolerance.

**Confidence — high.**

**Smallest fix.** Use a coding-independent convergence criterion for these walks. If the raw score table must remain authoritative for convergence, derive an invariant sufficient condition for all its columns, or explicitly separate its diagnostic from the solver verdict. Test a loose tolerance under **relative** stopping, which the proposed loose-tolerance tests omit.

---

### B2 — Blocker · `target_weights=True` breaks the transformation assumed by the proof

**Location** — §§2, 2a.2, 3.1–2; `fluctuation/submodel.py:1609–1640`.

This is a missing route. The general weighted fluctuation is different from the continuous-dose fitting form addressed in the plan.

For a disjoint MSM design, `weighted_form` moves the magnitude of each clever covariate into the fitting weights and keeps its sign as the fitting covariate. Scaling a column by ten therefore changes the fitting weights on its support by ten. The resulting information is not the congruence transform assumed in §2.

**Input.** In-sample identity-link MSM, 300 rows, four disjoint cell indicators for treatment and binary modifier, `target_weights=True`, `targeting="one_step"`, `stopping="scaled_var"`. Multiply only the fourth indicator by ten and back-transform its coefficient.

| Fourth-column multiplier | Estimate | SE | Steps | Converged |
|---|---:|---:|---:|---|
| 1 | 7.21938682 | 0.177764 | 12 | Yes |
| 10 | 7.22345307 | 0.177760 | 26 | Yes |

The difference is **0.0229 SE**. Both inputs are accepted by the library and use the actual prototype.

This also undermines the new interpretation of `step_size=` and `step_bound=`. At the same fitted-logit displacement on that cell, the proposed squared metric length increases tenfold solely because the column was rescaled.

**Confidence — high.**

**Smallest fix.** Refuse the affected projection options with the general `target_weights=True` form until it has a coding-independent metric and update map. Keep the separate dose fitting form. Add a positive-scale recoding test on disjoint columns.

---

### B3 — Blocker · The hazard walk's existing metric is not invariant

**Location** — §§1, 2a.2, 3.6; `longitudinal/hazard.py:371,4323–4342,4444–4446`.

The plan leaves the hazard path untouched because it uses a full covariance. The existing implementation floors its diagonal and then adds \(10^{-12}I\).

For a scalar recoding \(B=bI\), the desired transformation of the ridge is \(b^2 10^{-12}I\). The actual ridge stays \(10^{-12}I\).

I replaced just the hazard stopping calculation with the plan's direct joint covariance statistic. This isolates the retained walk from the shipped per-column stopping rule.

**Input.** `evidence/routes.py` longitudinal example, seed 0, 1,500 rows, hazard MSM, `one_step`, `scaled_var`. Multiply the entire working-model design by \(b\), then multiply the reported coefficient and SE by \(b\).

| \(b\) | Estimate | SE | Final joint ratio |
|---:|---:|---:|---:|
| 1 | 0.36110436 | 0.117808 | 0.87985 |
| \(10^{-5}\) | 0.36049332 | 0.117763 | 0.95673 |
| \(10^{-6}\) | 0.35858108 | 0.118146 | 0.87076 |

All three pass. The last differs from the first by **0.0214 SE**. The preceding joint ratios were 1.13473, 1.21060 and 1.00837 respectively. These are genuine crossings, not rounding ties.

A uniform rescaling even preserves the condition number of the design.

**Confidence — high.**

**Smallest fix.** Apply the covariance floor and ridge in a design-whitened basis on affected hazard projections. Specify singular handling there. Preserve the shipped path only on the explicitly grandfathered default route. Include uniform downscaling in the hazard tests.

---

### B4 — Blocker · Newton's internal absolute tests survive the repair

**Location** — §§2, 2a.1, 3.4; `fluctuation/iterative.py:1470,1502`.

The assertion that Newton lands on the solution overlooks two coding-dependent exits inside `_newton_logistic`. One reads the maximum absolute gradient divided by total weight. The other reads the largest absolute coefficient increment. Section 3 changes the outer stall test only.

**Input.** Pooled identity-link MSM from `probe.py`, seed 7, 300 binary-modifier rows, iterative targeting, `scaled_var`. Scale the entire design by \(b\). I substituted the direct joint covariance rule for `_rule_state`, retaining the Newton implementation as proposed.

| \(b\) | Back-transformed slope | Final joint ratio | Converged |
|---:|---:|---:|---|
| 1 | 0.69821501 | \(1.62\times10^{-14}\) | Yes |
| \(10^{-8}\) | 0.69794903 | 0.01843 | Yes |
| \(10^{-11}\) | −0.00573000 | 16.32023 | No |

The first two differ by **0.00105 SE**. At the last coding Newton returns without reducing the initial joint ratio of 16.32023.

The repaired outer stall check cannot rescue a zero Newton increment. This example also invalidates the unrestricted use of Newton as the coding-independent oracle.

**Confidence — high.**

**Smallest fix.** For the affected iterative projection routes, run the inner Newton solve in the whitened coordinates or replace both internal tests with invariant criteria. Leave the existing default solver path separate to meet the bitwise requirement. Test both directions of global scaling.

---

### M1 — Major · The hazard rule does not use the reported coefficient's whole influence curve

**Location** — §2, “The hazard walk”; §4, joint-rule tests; `longitudinal/hazard.py:3183–3215,3965–3989,5254–5259`.

The proposed covariance combines cell influence curves centered at their marginal levels. The reported coefficient influence curve instead uses each unit's plug-in value minus its fitted working-model value, followed by the inverse projection Jacobian.

With a baseline-dependent working-model design, these covariance matrices need not coincide.

**Input.** The same hazard fit as B3 at the original coding, with `step_size=0.0009986`.

I evaluated both covariances at the first crossing of the proposed rule.

| Quantity | Value |
|---|---:|
| Joint ratio immediately before crossing | 1.239946 |
| Proposed joint ratio | **0.984974** |
| Joint ratio using the actual projection contributions | **1.022179** |

For example, the first contribution's SD was 1.482730 under the proposed calculation and 1.438580 under the projection calculation.

Consequently, the rule passes even though some linear combination exceeds the stated whole-curve bound. The inverse Jacobian does not resolve this discrepancy, since an invertible change of coordinates preserves the joint statistic.

**Confidence — high.**

**Smallest fix.** Construct the covariance from the same projection contributions used for the reported curves, or narrow the claim to the particular combined cell curves used by the rule. Add an independent test against the actual projection contributions.

---

### M2 — Major · The fold bound needs conditions on the folds and units

**Location** — §2, `scaled_var`; §4, joint-rule test.

The stated \(\sqrt K/\min(\log(n/K),10)\) is a useful balanced-fold approximation. It is not a general upper bound for the fold test proposed in §4.

**Input.** Two folds with 2 and 98 independent units. For one score combination, use contributions \((0.9,0.1)\) in the first and zeros in the second.

| Quantity | Value |
|---|---:|
| First-fold residual / SE | 1.2500 |
| First-fold allowed ratio | \(1/\log 2=1.4427\) |
| Second-fold residual | 0 |
| Whole-sample residual / SE | **1.1055** |
| Plan's approximate fold bound | **0.3615** |

Both folds meet their rules. The pooled residual exceeds the proposed test bound by a factor of 3.06.

The issue matters for clusters because a fold balanced by rows can have an unequal count of independent units. The per-unit aggregation in `unit_influence` itself is appropriate.

**Confidence — high** for the inequality; **medium** for which public fold constructors can produce the most extreme allocation.

**Smallest fix.** State the equal-unit-count conditions for the approximation. For general folds, derive the bound from their actual counts, weighting factors and contribution variances. Test an unbalanced cluster allocation and distinguish an approximate diagnostic from a guaranteed gate.

---

### M3 — Major · Numerical rank selection is not invariant, and the singular inverse identity is false

**Location** — §§2, 3.2, 4; `evidence/prototype.py:11–17`.

There are two different questions here. The exact singular update on the scored span is well defined. The particular numerical rank selection and inverse identity in the plan need more qualification.

**Input.** Let \(v\) alternate between zero and one over 100 rows. Set

\[
H=[1,\;10^{-11}v],\qquad
B=\begin{pmatrix}1&1\\0&1\end{pmatrix}.
\]

The prototype's column-scaled SVD returns rank **2** on \(H\) and rank **1** on \(HB\). The recoding matrix is nonsingular and moderately conditioned.

For an exactly singular example \(H=[v,2v]\), the measured Frobenius difference between \(TT^\top\) and the Moore–Penrose inverse of \(H^\top H/n\) is **0.480234**.

Column scaling followed by inversion on the retained span generally gives a generalized inverse, not necessarily the Moore–Penrose inverse in the original coordinates. For an exact singular block, their difference is harmless for compatible scores and identified predictions. Dropping different numerical directions is a separate issue.

The first example is a solver-level rank probe. I have not established that both representations pass the future X333 identification check.

**Confidence — high** for the numerical and algebraic results; **medium** for the end-to-end exposure.

**Smallest fix.** Express the proof through the fitted projection on the scored span. Require agreement with X333 on the retained numerical subspace, including its weighting and tolerance. Add near-rank-boundary tests and specify refusal behavior when numerical identification changes. Avoid claiming invariance under every invertible transformation in floating-point arithmetic.

---

### M4 — Major · The prototype does not implement the planned singular covariance rule

**Location** — §2, “Rank”; §§2a.3, 4; `evidence/prototype.py:22–29`.

The plan drops covariance eigenvalues below \(10^{-10}\) of the largest. The prototype drops singular values of the centered contribution matrix below \(10^{-10}\) of the largest. Those are different policies.

**Input.** Centered, whitened contributions with singular values \(1,10^{-7}\).

- The covariance eigenvalue ratio is \(10^{-14}\). The plan drops the second direction.
- The prototype retains it.
- For a nonzero score wholly in that direction, the plan returns infinity while the prototype produces a finite statistic.

The prototype additionally uses an absolute `1e-14` outside-span check rather than the plan's relative criterion. With fewer units than columns, its reduced SVD can omit right-null-space directions altogether.

For example, with two units and three columns, an orthogonal component outside the two returned right singular vectors is never examined by `z[~k]`.

**Confidence — high.**

**Smallest fix.** Make the prototype implement the actual eigenvalue cutoff, use an explicit residual projection onto the retained span, and exercise \(n_u<p\), near-singular covariance and tiny scores. Repeat the feasibility evidence for the declared rules with that implementation before relying on it.

---

### m1 — Minor · The comparison with empirical covariance needs weight conditions

**Location** — §2, “Why the information and not Remark 3's covariance”.

For a correctly specified binary outcome,

\[
E[(wH(Y-q))(wH(Y-q))^\top\mid H,w]
=w^2HH^\top q(1-q).
\]

The proposed information uses one power of \(w\).

**Input.** With \(H=1,\ q=0.5,\ w=2\), the conditional score second moment is 1 and the information contribution is 0.5.

This does not defeat the proposed design metric. It does invalidate the unqualified equality in expectation for weighted fits.

**Confidence — high.**

**Smallest fix.** Restrict the equality to unit weights or specify the sampling/loss convention under which both matrices use the same weight.

## Checks with no finding

- **Feasibility.** My independent seed-7 pooled probe reproduced the original problem and the intended repair. The shipped one-step slope moved from 0.69712710 to 0.03788040 and hit 20,000 steps at the shifted coding. The information prototype returned 0.697127096772 and 0.697127096771, both in 20 accepted steps. Newton returned approximately 0.69712709.
- **Ordinary full-rank information walk.** The direction, metric norm and acceptance test have the claimed transformation law when the fitting design transforms linearly, the fitting weights stay fixed and the information is nonsingular.
- **Exact singular blocks.** Compatible scores yield unique fitted changes on the scored span. Predictions outside that span need the identification condition the plan acknowledges.
- **Step-length interpretation on ordinary fitting forms.** The quadratic length has the stated weighted-logit RMS interpretation. The illustrative calculation \(0.05/\sqrt{0.001(0.999)}\approx1.58\) is correct. It is an aggregate bound, not a bound on each individual's logit change.
- **Single-block joint rule.** The covariance dual-norm argument is correct for the stated score contributions, subject to the span condition and excluding the solved-is-met exception. The sample-size inequality follows by Cauchy–Schwarz with the same qualification.
- **Bitwise control.** On the seed-7 default pooled projection I compared the bytes of the scores, epsilon, targeted observed predictions, trace, estimates, standard errors and intervals before and after installing the prototype. The comparison returned `True`.
- **End of row.** Section 2a.4 gives a clear falsification threshold and consequence. B1 and B2 already cross it using the supplied prototype. B3 and B4 cross it with the proposed joint rule substituted into the retained solvers. These are inexpensive tests suitable for the first implementation stage.

## Tests, studies and remaining uncertainty

The proposed mutation controls and independent metric calculations are useful. The current test matrix would nevertheless miss the most consequential inputs above. I would move **rare-feature relative stopping, disjoint weighted MSMs, uniform hazard downscaling and inner Newton scaling** ahead of the larger route matrix.

The claim in §5 that no new study is needed depends partly on equivalence to Newton. That justification is unsupported for early-stopped fits, clipping-dependent endpoints and the failures above. I would first repair or refuse those routes, then reassess which changed results actually inherit existing evidence. The stated study counter is a reasonable unchanged-route gate, provided it counts executions of changed solver behavior and excludes flag propagation alone.

I could not verify a finished implementation, the future X333 rules, the complete bitwise replay, every refitting route, the alternation warning, or the study-registration assertions. No revised library code exists at these commits. I did not run test suites or studies. I did not inspect X333, any review, or any progress file.

## Reproduction record

### Commits

- Library — `581e1a3acf893c2df80c077c036cae12568ee152`
- Plans — `d877f3e730fb1bc58d65a337f3b5373c8ce813ef`, X351 rev 3
- Verified plan blob — `d3fcc608dbd95e892aee87ceba1830a6006b7d07`

### Probe scripts

These are shortened reproductions of the scripts I ran. They use the pinned evidence helpers. Each independent script starts in a fresh Python process.

**Feasibility and shipped hazard comparison — `p.py`**

```python
import probe as p, prototype as t, routes as r

for installed in (False, True):
    if installed:
        t.install("info")
    for method in ("iterative", "one_step"):
        for code in ((0, 1), (37.2, 41.9)):
            print(p.job(("binary", 300, "difference", "pooled",
                         "relative", method, 7, code)))

d = r.ldesign
for b in (1, 1e-5, 1e-6):
    r.ldesign = lambda *args: b*d(*args)
    print(r.job(("ltmle", dict(survival_model="hazard",
                 targeting="one_step", stopping="scaled_var"), (0, 1))))
```

**Rare-feature stopping — `a.py`**

```python
from probe import *
import prototype as t
t.install("info")

for tol in (.005, 1e-10):
    for shift in (0, 2):
        f = frame(7, 300, "binary")
        f.V = 0.
        f.loc[:4, "V"] = 1.
        f.Y += 3*f.V*f.A
        f.V += shift
        z = TMLE(
            outcome_learner=LinearRegression(),
            treatment_learner=DummyClassifier(),
            cross_fit=False, simultaneous=False, random_state=7,
            targeting="one_step", tol=tol, q_bounds=(-10., 25.),
            **axis("difference")
        ).fit(f, outcome="Y", treatment="A",
              covariates=["V", "W"]).single()
        e = list(z.estimates.values())[-1]
        print(tol, shift, e.psi, e.plugin_std_error, t.LOG[-1])
```

**General weighted form — `w.py`, `w2.py`**

```python
from probe import *
import prototype as t
t.install("info")

for b in (1, 10):
    def d(a, x):
        return design(a, x) @ np.array([
            [1, 0, 0, 0], [-1, 1, 0, 0],
            [-1, 0, 1, 0], [1, -1, -1, b]])

    z = TMLE(
        outcome_learner=LinearRegression(),
        treatment_learner=DummyClassifier(),
        cross_fit=False, random_state=7, simultaneous=False,
        target_weights=True, targeting="one_step",
        stopping="scaled_var", q_bounds=(-10., 25.),
        msm=MSM(design=d, terms=("i", "a", "v", "av"),
                link="identity", design_kind="known")
    ).fit(frame(7, 300, "binary"), outcome="Y", treatment="A",
          covariates=["V", "W"]).single()
    e = list(z.estimates.values())[-1]
    print(b, b*e.psi, b*e.plugin_std_error, t.LOG[-1])
```

**Hazard joint rule and actual influence contributions — `h.py`, `ic.py`, `ic2.py`**

```python
import routes as r, numpy as np
import cleverly.longitudinal.hazard as h

def rule(state, inputs, hor, s, stop, st, combination):
    c = combination
    n = inputs.n
    x = c.combine(h.influence(state, inputs, hor)[1]).reshape(-1, n)
    v = s.ravel()

    def ratio(x):
        return np.sqrt(n*(v @ np.linalg.solve(np.cov(x), v)))*np.log(n)

    rr = ratio(x)
    log.append(rr)
    if rr <= 1 and check_ic:
        plug, P = c.project(state, inputs, hor, 0)
        M = c.model
        terms = h._score_terms(state, inputs, hor)[0]
        u = terms[c.regimen, 0, c.horizon].T + plug - M.fitted(P.beta)
        a = np.einsum("ikp,ik->ip", M.weighted_design, u)
        print(x.std(1), a.std(0), ratio(a.T))
    return x.std(1, ddof=1)/np.sqrt(n)/np.log(n), rr

h._rule_state = rule
d = r.ldesign
for check_ic, dx, scales in [
    (False, .001, (1, 1e-5, 1e-6)),
    (True, .001, (1,)),
    (True, .0009986, (1,)),
]:
    for b in scales:
        log = []
        r.ldesign = lambda *args: b*d(*args)
        kw = dict(survival_model="hazard", targeting="one_step",
                  stopping="scaled_var", step_size=dx)
        print(b, r.job(("ltmle", kw, (0, 1))), len(log), log[-2:])
```

**Newton scaling — `n.py`, `j.py`**

```python
# n.py
import probe as p
d = p.design
for b in (1, 1e-8, 1e-11):
    p.design = lambda *args: b*d(*args)
    print(b, p.job(("binary", 300, "identity", "pooled",
                    "scaled_var", "iterative", 7, (0, 1))))
```

```python
# j.py
import cleverly.fluctuation.iterative as i
import numpy as np
old = i._rule_state

def rule(y, current, sm, w, m, s, stop, st):
    th, _ = old(y, current, sm, w, m, s, stop, st)
    c = sm.observed*(w*(y-current.observed))[:, None]
    rr = np.sqrt(len(y)*(s @ np.linalg.solve(np.cov(c.T), s)))
    rr *= np.log(len(y))
    print("ratio", rr)
    return th, rr

i._rule_state = rule
exec(open("n.py").read())
```

**Rank and fold arithmetic — inline probe**

```python
import numpy as np, prototype as p
v = np.array([0., 1.]*50)
H = np.c_[v*0+1, v*1e-11]

for X in (H, H @ [[1, 1], [0, 1]], np.c_[v, 2*v]):
    T = p.whiten(X, np.ones(100))
    print(T.shape, np.linalg.norm(
        T @ T.T - np.linalg.pinv(X.T @ X/100)))

a = np.r_[.5+.4, .5-.4]
for x in (a, np.r_[a, np.zeros(98)]):
    print(len(x), x.mean()*np.sqrt(len(x))/x.std(ddof=1))
```

**Bitwise control — `b.py`**

```python
from probe import *
import prototype as t

def run():
    z = TMLE(
        outcome_learner=LinearRegression(),
        treatment_learner=DummyClassifier(),
        n_folds=5, random_state=7, simultaneous=False,
        targeting_scheme="pooled", q_bounds=(-10., 25.),
        **axis("difference")
    ).fit(frame(7, 300, "binary"), outcome="Y", treatment="A",
          covariates=["V", "W"]).single()
    f = next(iter(z.fluctuations.values()))
    values = [f.score, f.epsilon, f.targeted.observed, f.trace]
    values += [a for e in z.estimates.values()
               for a in (e.psi, e.plugin_std_error, e.ci)]
    return [np.asarray(a).tobytes() for a in values]

x = run()
t.install("info")
print(x == run())
```

### Commands and tools

One persistent Bash shell, operated through `exec_command` and `write_stdin`. The following is the command list in short form, consolidating repeated source-inspection commands and the script bodies printed above.

```bash
bash --noprofile --norc -i
unset HISTFILE
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
cd /dev/shm
touch check
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 581e1a3acf893c2df80c077c036cae12568ee152

cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q d877f3e730fb1bc58d65a337f3b5373c8ce813ef \
  -- rows/X351/plan.md rows/X351/scope.md rows/X351/evidence
cd rows/X351
wc -l plan.md scope.md evidence/*
pwd
ls /dev/shm
df -h /dev/shm
python -c 'import numpy,scipy,pandas'
cat scope.md
grep -n '^#' plan.md
sed -n '1,160p' plan.md
sed -n '161,$p' plan.md
grep -n '%' plan.md
cat evidence/{prototype,hard,probe,routes,rare_rule,hard_bounded}.py
ls /dev/shm/tmle

export PYTHONPATH=$PWD/evidence:/dev/shm/tmle/src
python -c 'import probe,prototype'
D=/dev/shm/tmle/src/cleverly
cd "$D"
grep -A16 '^dependencies' ../../pyproject.toml
python -m pip install -q -t /dev/shm/lib narwhals
export PYTHONPATH=/dev/shm/lib:$PYTHONPATH
python -c 'import sklearn; print(sklearn.__version__);import probe,prototype'

# Source reads, grouped by file and line ranges
sed -n '3950,4030p;4323,4399p;4425,4489p' longitudinal/hazard.py
sed -n '3183,3218p;4093,4240p;735,767p' longitudinal/hazard.py
sed -n '3220,3285p;3300,3335p;5230,5264p' longitudinal/hazard.py
sed -n '433,464p;2950,3000p;5190,5226p;5640,5696p' longitudinal/hazard.py
sed -n '4780,4820p' longitudinal/estimator.py
sed -n '885,947p;1085,1145p;1245,1285p' fluctuation/iterative.py
sed -n '793,825p;1460,1510p' fluctuation/iterative.py
sed -n '1609,1640p;1709,1758p' fluctuation/submodel.py
sed -n '470,555p;1145,1245p' estimators/targeting.py
sed -n '6920,6937p;7170,7190p;10422,10499p' estimators/tmle.py
grep -nA19 'def score_scale' fluctuation/_score.py
grep -nA35 'def unit_influence' fluctuation/_score.py
grep -rnE 'build_submodel\(|solve_fluctuation\(|solve_one_step\(' \
  --include='*.py'
grep -nE 'SIGMA_FLOOR|sigma =|tol|relative|multinode|direction|curve|influence|class MSMTargets|def combine|def _score_parts' longitudinal/hazard.py
grep -nE 'tol|step_bound' fluctuation/iterative.py
grep -nE 'rule_ratio|thresholds|converged|target_weights' estimators/targeting.py
grep -nE 'relative_score|rule_ratio|converged' validation/score.py
grep -rnE 'target_weights|hazard_bounds|node_bounds' longitudinal/{estimator,hazard}.py
grep -rnE 'target_weights|weighted fluctuation|stitch\(' estimators/*.py
grep -rnE 'target_weights.*(msm|modification)|(msm|modification).*target_weights' --include='*.py'
grep -nE 'def |target_weights' fluctuation/submodel.py
grep -nE 'residual|margin' */effect_curves.py effect_curves.py

cd /dev/shm
# cat heredocs created p.py, h.py, a.py, n.py, j.py, b.py, w.py
python p.py
python -m pip install -q -t lib cloudpickle
python p.py
python h.py
python a.py
python n.py
python j.py
# sed inserted the projection-curve comparison into h.py,
# restricted its scale to 1 and wrote ic.py
python ic.py
sed "s/stopping='scaled_var'/stopping='scaled_var',step_size=.0009986/" \
  ic.py > ic2.py
python ic2.py
python -  # inline rank and fold probe printed above
python b.py
python w.py
sed 's/psi\*b,t.LOG/psi*b,list(z.estimates.values())[-1].plugin_std_error*b,t.LOG/' \
  w.py > w2.py
python w2.py
git -C tmle rev-parse HEAD
git -C plans rev-parse d877f3e730fb1bc58d65a337f3b5373c8ce813ef:rows/X351/plan.md
git hash-object plans/rows/X351/plan.md
history 80 | grep -E '^[ ]+[0-9]+ +[^ ]' | cut -c1-160
```

The source searches also used `head`, `tail` and `grep` pipelines to limit displayed matches. The two missing dependencies installed under `/dev/shm` were `narwhals` and `cloudpickle`.

**Apps, connectors, `gh`, pushes and posts — none.** All scratch files and repository checkouts were under `/dev/shm`.