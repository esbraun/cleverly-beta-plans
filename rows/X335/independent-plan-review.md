# X335 independent plan review

**Verdict — Revise before implementation.** The correction is feasible and worth pursuing under an `experimental` label. The exact identity survives review. The justification of the shipped correction and the study's release decisions need work.

**Findings — 3 blockers, 6 major, 2 minor.**

## Blockers

### B1. The known-mechanism rare-arm pilot estimates a procedure the package refuses

**Location:** §§0.12, 2a.3, 5 S7; `evidence/regimen_copy.py:148–152`; `longitudinal/estimator.py:9158–9160`; `longitudinal/sequential.py:2804–2838`.

**Input:** The specified rare-arm law, 2,000 observations, ten folds, seed 335, with all four true mechanism factors supplied.

**Evidence:** Four observed, uncensored `(1,1)` paths had cumulative probabilities below .01. The smallest was .00591250. X332 raised `CapabilityError` before fitting a learner.

With `g_bounds=(.00001,1)` the same sample ran, returning an estimate of .553247 and SE .087914.

The pilot replaces the fitted probabilities with the true probabilities and then clips their product at .01. The library explicitly refuses that operation on a declared mechanism. This is frequent enough to matter. Integrating just the region \(W_2=1,\ -1\le W_1\le-.6,\ -1\le L_2\le0\), with both treatments and retentions equal to one, gives a probability of .000191894 per observation of such a refusal. That region alone gives a **31.9% lower bound** on the probability of refusal at \(n=2000\).

Consequently, .855→.923 is useful evidence about the numerical copy. It is unsupported as coverage of the advertised package route.

**Confidence:** High.

**Smallest fix:** Specify an admissible known-mechanism experiment, including its bounds and handling of refusals. Repeat that pilot before fixing S7's declaration or publishing .923 as a package limitation. Report the refusal rate separately.

### B2. The claim about the mean of the uncentred correction is false

**Location:** §2, “Why not centred,” “Where C goes to 0,” and “At a law where rules do not settle.”

**Input:** First, the plan's own enumerated law. Second, an unsettled, perfectly observed two-node policy problem.

**Evidence:** Running the supplied enumeration gave

```text
E[FuFv]        0.190265067412
E[TuvTvu]      0.190265067412
difference     1.1e-15
uncentred      0.209375362
```

The uncentred answer is already **10.0% larger** on this example.

There is a stronger counterexample to the unrestricted unsettled-law claim. Let independent baseline signs be equally likely, let treatment be randomized at both nodes, let \(Y=A_1\), and use the true outcome regressions. Choose treatment 1 for everyone exactly when the product of the training sample's signs is positive. Use any fixed second rule.

For each learned policy, \(D=d_1\) is constant over validation observations. Every centred fold error is zero. The actual covariance is zero. The uncentred move is the change in the constant policy value. Enumerating the independent fold parities gives

| Folds | Actual covariance contribution | Expected raw C |
|---:|---:|---:|
| 3 | 0 | .166667 |
| 5 | 0 | .200000 |

This persists as fold sizes grow. Clipping cannot cure it.

The plan correctly identifies the unknown-sign cross terms earlier in §2, then contradicts that qualification. Also, the mean-square argument for the two drift factors needs exchangeable learning procedures across folds, including their randomness. Equal sizes alone do not establish it.

**Confidence:** High.

**Smallest fix:** Remove the general mean-correctness claim. State the centred identity separately, give sufficient conditions for the omitted means and cross terms to be negligible, and describe the shipped term as an empirical approximation outside those conditions. Add the counterexample as a permanent theory test.

### B3. Several gated outcomes cannot stop an arbitrarily bad implementation

**Location:** §§2a.4, 5, red-cell table.

**Input:** A defect confined to a rare arm, a known mechanism, an uncensored panel, a continuous outcome, or the small-sample route.

**Evidence:** The stated decision table permits all of the following.

| Observed result | Declared decision |
|---|---|
| R1 coverage .863, SE ratio .80 | Ship |
| R1 coverage .999, SE ratio 3 | Ship |
| U8 coverage .80 | Ship |
| O2 coverage .85 with an otherwise passing SE ratio | Ship |
| O1 coverage below its floor and SE interval wholly below .93 | Both ship and wait/fallback, under different rows |

R1 has no lower limit on improvement, no upper limit on inflation and no mandatory defect investigation. Its justification assumes the proposed implementation achieves the improvement that the experiment is supposed to establish.

There is a practical example of weak discrimination. The pilot using the fold's own mechanism instead of the pair's gives R1 coverage .9321 and ratio .9467. At 32,000 draws, the plan's approximate 99% ratio interval is [.9371,.9563]. Its expected coverage interval also clears .92. The wrong mechanism can pass this cell numerically.

The longhand mutation test is therefore essential. The study cannot replace it.

**Confidence:** High.

**Smallest fix:** Give the red table explicit precedence. Require diagnosis of every failed gated route before shipping. Separate tolerated, measured undercoverage from substantial deterioration, absent correction and implementation defects. Give R1 a paired improvement or non-deterioration criterion and an inflation limit. State the decision when several legs fail together.

## Major findings

### M1. The feasibility oracle is misidentified

**Location:** §§0.1, 0.12, 2a.1; `evidence/run_copy.py:55–66`.

**Input:** Draws with varying estimated variance, especially rare-arm draws.

**Evidence:** The column called `true_sd` is calculated using

```python
d["var"] * mse / d["var"].mean()
```

That preserves the estimated variance's draw-to-draw variation and its association with estimation error.

An oracle using the true unconditional MSE would use a constant `mse` on every draw. A true variance oracle would additionally distinguish variance from squared bias.

For example, for reported variances 1 and 9 and MSE 5, the implemented transformation produces 1 and 9. The constant oracle produces 5 and 5.

The .9496 null and .9402 rare-arm readings consequently do not establish the proposed oracle claim. In particular, .9402 does not establish a ceiling on repair at the rare law.

**Confidence:** High.

**Smallest fix:** Rename the existing column `globally_rescaled`. Compute constant-MSE and constant-error-SD coverage separately, preferably using independent pilot estimates of their scales. Retain all three readings.

### M2. The existing truth harness rejects a correct positive correction

**Location:** §§4–5; `tests/studies/_learned_regimen_law.py:741–797`; `_learned_regimen_k3_law.py:876–879`.

**Input:** The null law, 2,000 rows, ten folds, seed 335.

**Evidence:** My independent package-based calculation gave

```text
Rebuilt curve variance       .0006691919066231
Raw C                        .0006597020174553
Corrected variance           .0013288939240784
```

Both existing harnesses compare the rebuilt curve variance directly with the reported variance, at relative tolerance \(10^{-8}\). This example would fail by approximately 49.6% of the corrected variance.

The plan mentions changing tests that pin SEs, but these are runtime harness assertions. They affect the proposed study and rechecking committed draws.

**Confidence:** High.

**Smallest fix:** Change both harness comparisons to `curve_std_error**2`. Independently assert that the reported variance equals the reconstructed curve variance plus the clipped transfer. Exercise the harness with a positive correction before the sizing pilot.

### M3. The study does not define its population when fits refuse, withhold inference or fall back

**Location:** §§1, 2a.2, 5; `longitudinal/estimator.py:5937–5986`; `evidence/run_copy.py:43–53,75–87`.

**Input:** Known probabilities outside the bounds, a binding estimated cumulative bound, an empty pair stratum, a constant node, or an estimated rare path at larger \(n\).

**Evidence:**

- At the rare law with `g_bounds=(.2,1)`, I obtained `truncated_cumulative_plugin`. Reading `.std_error` raised `CapabilityError`.
- At \(n=8000\), the package resolved its default lower bound to **.0062201486**. The numerical copy always uses .01. The package also has an additional sparse-influence withholding rule at the smaller automatic bound.
- The copy catches a linear algebra failure and removes that draw. Its summary CSV does not preserve attempted counts.
- The copy has no implementation of the proposed all-pairs fallback.

A coverage computed after silently removing difficult draws can pass while the end-user procedure performs poorly. Counting every unavailable interval as a miss answers a different question. The plan leaves that choice open.

**Confidence:** High.

**Smallest fix:** Require counts of attempts, successful corrections, fallback intervals, withheld intervals and refusals by cause. Predeclare denominators and maximum permissible loss rates. Report both unconditional availability and coverage conditional on an interval being supplied. Include fallback intervals in the evaluation of the shipped procedure.

### M4. The failure contract is incomplete for ensemble learners and parallel failures

**Location:** §§2a.2, 3.6, 4; `estimators/_nuisance.py:4495–4519`; `learners/super_learner.py:433,592–605`.

**Input:** A pair that leaves 167 training rows, a 230-neighbour treatment learner, and a learner that fails inside a Super Learner candidate.

**Evidence:** The following actual exception paths agreed at one and two workers.

| Failure | X332 output |
|---|---|
| Learned pair has no followers at node 2 | `LongitudinalError` |
| Treatment KNN requires 230 rows, has 167 | `PairFitError` |
| Direct learner raises `RuntimeError` | `RuntimeError` |
| Code raises `ValueError("wrong matrix shape")` inside the wrapper | `PairFitError` |

The planned longitudinal addition correctly addresses the first row. The fourth demonstrates that wrapping the entire pair job can turn an implementation defect into a seemingly routine fallback.

There is a further route. Super Learner catches ordinary candidate exceptions, including `RuntimeError`, and drops the failing candidate. If every candidate fails, it raises `DataError`. Thus the statement that any other exception propagates holds only for exceptions that escape the learner.

Parallel exception propagation also means that simultaneous errors can select different first failures. A fallback-producing error can obscure a defect in another job.

**Confidence:** High on the individual routes, medium on simultaneous-failure behaviour in the future implementation.

**Smallest fix:** Restrict translation to the expected fit, predict and support operations. Keep transfer assembly and validation outside the wrapper. Specify the contract at the learner boundary. Add candidate-drop, all-candidates-fail, mechanism-prediction, recursion and mixed parallel failure witnesses. Make unexpected errors take precedence.

### M5. Several planned witnesses cannot establish their stated property

**Location:** §4; `tests/unit/test_longitudinal_learned_regimen.py:252–287`.

**Input:** Fixed rule assignments with refitted nuisance models, negative C, or a nonbinding trim.

**Evidence:**

1. **Fixed rules:** The existing stub replaces `learn_fold_rules`. The new pair path calls `_learn_in_fold` directly. The stub does not fix the pair rules. Even if both sets of rules are fixed, constant outcome regressions do not make a changing mechanism disappear. With \(Q_1=Q_2=.5,\ Y=1\), a follower's final residual contribution is 2 at cumulative probability .25 and 1 at .5.
2. **Clip:** At 503 observations, three unequal folds and seed 10, my calculation gave \(C=-.00253413136\). The original SE was .06038321679. The correct new SE is identical. A positive-C witness cannot detect deletion of the clip.
3. **Identity:** An enumeration of centred errors can pass even when production computes biased uncentred moves. The plan's own enumeration demonstrates the distinction.

**Confidence:** High.

**Smallest fix:** Freeze the entire curve, including the mechanism and pair-learning path, for the zero witness. Separately test changing nuisances with fixed rules. Require explicit positive and negative raw-C fixtures, and assert the uncentred enumeration's numerical result as well as the centred identity.

### M6. The peak-memory design omits retained parallel outputs and high-fold fan-out

**Location:** §§1, 3.1–3.2, 3.8; `utils/parallel.py:172–214`; `longitudinal/_memory_guard.py:2097–2109`.

**Input:** Large \(n\), many folds, and `n_jobs` greater than the fold count.

**Evidence:** `map_parallel` materializes its inputs and retains its results before returning them. Returning both held-out curves for every unordered pair retains exactly \(n(V-1)\) floating-point entries across the jobs, assuming each job returns only the requested rows.

For one million observations and 20 folds:

| Storage | Decimal MB |
|---|---:|
| Moves array | 160 |
| Returned pair curves | 152 |
| Both together | 312 |
| Additional full-length Boolean masks if built for every pair in advance | 190 |

This precedes the workers' own mechanism, outcome, branch and design arrays. The existing fold fan-out calculation uses `min(jobs, folds)`. With ten folds and 32 jobs, 32 pair jobs can run concurrently against ten ordinary fold jobs.

The cache rationale also needs correction. `_fit_cache.py` uses weak references. A cached value is released when its last reader releases it. Cache use alone does not retain 45 completed pair fits.

**Confidence:** High on allocation arithmetic, medium on the future peak because the implementation does not exist.

**Smallest fix:** Generate masks inside workers from pair indices. Prefer returning two weighted sums per pair when rowwise moves are unnecessary. Otherwise stream results into their destinations or budget both arrays. Model the pair job count explicitly and disable these additional allowances for two folds and opt-out fits. Add a measured peak-memory witness.

## Minor findings

### m1. `ratio_trim=` does not always suppress inference

**Location:** §§1, 2a.2, 4; `longitudinal/estimator.py:5740–5762`.

**Input:** Constant declared treatment probability .5 and retention .9 at both nodes, with `ratio_trim=.99`.

**Evidence:** The trim did not move a positive ratio. Both the trimmed and untrimmed fits returned

```text
inference    influence_curve
estimate     .4155377319605781
SE           .0235770132215560
CI           (.370193069216462, .462359107842167)
```

A binding estimated trim on the same null law did return `trimmed_ratio_plugin`.

Also, the uncached `_cumulative_with_unbounded` is explicitly the pre-trim method. A pair needing a cap must go through the trim-aware computation with pair-specific entries.

**Confidence:** High.

**Smallest fix:** Distinguish declared and binding trims. Test both, including a nonbinding original trim whose threshold binds for a pair. Preserve the original fit's inference status.

### m2. The runtime and length descriptions mix different quantities

**Location:** §§0, 1, 5, 6; `evidence/run_copy.py:66`.

**Input:** Ten-fold two-node fits and five-fold boosting.

**Evidence:** The plan's own .45→2.3 seconds implies 5.1 times the original time. Section 6 says approximately three times. My ten-fold null probe took .519 seconds plus 1.592 seconds for the independent pair computation, about 4.1 times in that run. Boosting took .887 plus 1.603 seconds.

The reported `exactg_len` is the mean ratio of SEs. It does not reconstruct interval lengths. The distinction matters for logit intervals near outcome boundaries.

**Confidence:** High.

**Smallest fix:** Give separate measured timings for the representative learner configurations. Label the existing length statistic as an SE multiplier or calculate the actual interval width ratio.

## Study and stopping assessment

The rare-arm repair is **material but incomplete**. Using the archived draw counts and rounded coverage values, the approximate 99% exact binomial intervals are

| Pilot | Draws | Coverage after | 99% interval |
|---|---:|---:|---:|
| Null, ten folds | 7,680 | .9486 | [.9417, .9548] |
| Rare, estimated | 4,480 | .9348 | [.9247, .9440] |
| Rare, known, clipped copy | 2,368 | .9231 | [.9080, .9366] |
| Rare, 8,000 observations, fixed-bound copy | 1,216 | .9383 | [.9184, .9548] |

The estimated-mechanism pilot is inconsistent with nominal .95 coverage at this confidence level. Its average SE ratio is .9609. The proposed `experimental` label is warranted. The summary and documentation should explicitly mention rare treatment histories and residual undercoverage. X332's generic reason discusses small effects, and its covariance note appears only when the added contribution is positive.

**Gate feasibility — no finding on the basic arithmetic.** The 99% coverage floor of .92 requires at least 7,423 hits in 8,000 draws, 14,809 in 16,000, and 29,565 in 32,000. At true coverage .9348, the R1 coverage leg is virtually certain to pass. At true coverage .927, the respective failure probabilities are about .608, .237 and .0167. Sizing matters considerably near the boundary.

The provisional .057 sum of misses is a forecast with explicit assumptions. It does not establish the final joint pass probability. In particular, O1–O3 borrow the null pilot in `chances.py`, and the actual study uses bootstrap ratio intervals. The planned independent sizing pilot and measured ratio dispersion are appropriate.

**End of row — partly sound.** The core coverage stop and dependency on X332 are clear. The conflicting red-cell decisions require the fix in B3. I would move the known-mechanism admission check, corrected harness check, negative-C witness and failure-path probes ahead of the large sizing pilot. They are inexpensive and already expose problems.

## What I checked and found sound

| Check | Result |
|---|---|
| Centred identity | **No finding.** The conditioning proof works for fixed finite K, independent identically distributed rows, independent splits, suitable integrability and training-only fitted functions, conditioning also on independent learner randomness. |
| Pair mechanism lookup | **No finding.** The label-keyed lookup is real. Using a newly fitted mechanism containing the pair plan is correct. |
| Feasibility of the package computation | **No finding.** My independent implementation reproduced the prototype's C of .0006597020174553 exactly on the null example. |
| Targeted curve reconstruction | **No finding.** Maximum absolute discrepancy was \(1.78\times10^{-15}\) across four probes. |
| Positive-C containment | **No finding.** The null example widened from [.372867, .473933] to [.353209, .495166]. The point estimate remained .42259033932819. |
| Unequal-fold weighting | **No finding.** Summing each held-out contribution divided by the full sample size implements the required fold weights. |
| Before/after numerical stability | **No finding in the available comparison.** Main and X332 returned identical displayed estimates, SEs and interval endpoints on null and rare seed 335. Running the separate pair computation preserved the original estimate, SE, CI and influence-curve bytes. |
| Ordinary refusal routes | **No finding.** I checked the learned-regimen restrictions, including repeats, other estimators, survival, repeated outcomes, weights, clusters, replicate designs, Markov order, working models, selector pseudo-learners, joint learners and companion regimens. |
| Treatment-prefix and learned-follower errors | **No finding in the proposed distinction.** Checking branches before pair learning and checking learned followers during recursion are both necessary. |
| Regression counts | **No finding.** The 360 and 765 extra outcome regressions at ten folds and the maximum 180 and 270 mechanism regressions are correct for the stated fixed learners. |
| Main study budget | **No finding in the stated arithmetic.** The fifteen cells total 184 CPU-hours under the declared times, with 92 more for half-size sizing. |
| Label | **No finding.** The unconditional `experimental` choice is justified. |

## What I could not check

- X335 has no implementation. I could not verify its actual opt-out, fallback warning, qualifier propagation, serialization, transformed contrasts, memory guard or final diagnostic output.
- I did not run a test suite, a simulation study, or the proposed sizing pilot. The archived aggregate coverage figures cannot establish complete-case selection rates, paired uncertainty or the distribution of C.
- I did not independently establish a limit theorem for unsettled policies. The exact centred identity supplies no such theorem.
- I did not read the cited papers. I checked the mathematical statements against the supplied material and the library's technical reference.
- I did not measure a production parallel-process memory peak. The memory finding uses the actual allocation and collection paths and their dimensions.

## Revisions read

| Material | Commit |
|---|---|
| Library main | `0c2e4d0b10d18cfe5c62e57d4531848690a5d936` |
| X332 worktree | `8fead5c7d0c83aca7aa859b014e9497c1c6b6fbb` |
| X335 rev 3 plan, scope and evidence | `1fc6be628dc46af5670722ccef65ef388fec02c5` |

I verified both library HEADs and the selected plan files against the requested commit.

## Probe scripts, short form

These are condensed reproductions of the probes. The package prototype is imported for its capture hooks and learner definitions. Its time-limited study entry point was never invoked.

### 1. Common fit and unchanged-number check

```python
import package_prototype as P
import run_copy as R
import numpy as np, time

L = P.L

def fit(law="null", n=2000, V=10, i=335, extra={}, **kw):
    P.R.set_law(**R.LAWS[law])
    x = L.draw(n, i)
    t = time.perf_counter()
    r = P.LTMLE(
        P.LearnedRegimen(), n_folds=V, random_state=i,
        outcome_learner=L.outcome_learner(),
        pseudo_learner=L.declared_node1(),
        treatment_learner=L.nuisance_learner(),
        censoring_learner=L.nuisance_learner(), **kw
    ).fit(x, **L.COLUMNS, **extra)
    e = r.estimates[L.ESTIMAND]
    print(time.perf_counter()-t, r.config.g_bounds,
          e.psi, e.plugin_std_error, e.plugin_interval, e.inference)
    return x, e, r

for law in ("null", "rare"):
    x,e,r = fit(law)
    a = P.HOLD["fit"][3].folds.assignment
    snapshot = lambda: (e.psi, e.std_error, e.ci,
                        e.influence_curve.tobytes())
    before = snapshot()
    print(P.term(), before == snapshot())
    print(P.R.fit(x, a, 10, forms=("exactg",)))
```

I also ran the common fit with the main source directory first on `PYTHONPATH`.

### 2. Independent pair calculation

```python
from itertools import combinations
from cleverly.inference.fold_covariance import FoldTransfer
from scipy.special import expit, logit

def moves():
    d,p,g,r,k,o = P.HOLD["fit"]
    a,V = r.folds.assignment, r.folds.n_folds
    y = P.LR.seed_carried(d, k["scaler"], horizon=2)

    def score(plan, mech, q):
        b = mech.cumulative(d, plan, k["g_bounds"])
        m = plan.masks(d)
        return (q[1] + m.following(1)*(q[2]-q[1])/b[:,0]
                + m.following(2)*(y-q[2])/b[:,1])

    own = score(p,g,{s.time:s.initial for s in o.steps})
    target = score(p,g,{s.time:s.targeted for s in o.steps})
    print(abs(target-o.psi_scaled-o.influence_curve_scaled).max())
    M = np.zeros((V,V))
    opts = {j:k[j] for j in
            ("scaler","outcome_learner","pseudo_learner")}

    for u,v in combinations(range(V),2):
        train = (a!=u) & (a!=v)
        codes = P.LR._learn_in_fold(
            d,p,train=train,fold=None,bounds=None,**opts)[0]
        pp = p.with_assignment(codes)
        gg = P.fit_mechanism(
            d,[pp],folds=P.Folds.single(d.n),fit_rows=train,
            treatment_learner=L.nuisance_learner(),
            censoring_learner=L.nuisance_learner())
        q = P.untargeted_recursion(
            d,pp,masks=pp.masks(d),horizon=2,cause=None,
            fit_rows=train,**opts)
        delta = own-score(pp,gg,{2:q[0].initial,1:q[1].initial})
        for i,j in ((u,v),(v,u)):
            M[i,j] = delta[a==i].sum()/d.n
    return FoldTransfer((M,), (a,))

for n,V,i in [(2000,10,335),(503,3,10),(503,3,11),(503,3,12)]:
    x,e,r = fit(n=n,V=V,i=i)
    f = moves().at(e.std_error**2)
    se = np.sqrt(f.variance)
    print(f.covariance, se,
          expit(logit(e.psi)+np.array([-1,1])*1.959964*se/
                (e.psi*(1-e.psi))))
    if V == 10:
        print(L.curve_variance(r), f.variance, r.simultaneous)
```

### 3. Known mechanism, bounds and trimming

```python
P.R.set_law(**R.LAWS["rare"])
x = L.draw(2000,335)
a,b = L.g1(x.W1,x.W2), L.g2(x.L2,x.A1)
c,d = L.c1(x.W1), L.c2(x.L2)
z = np.where(x.A1,a,1-a)*np.where(x.A2,b,1-b)*c*d
print(z[x.C2==1].min(), (z[x.C2==1]<.01).sum())
arg = dict(treatment_probabilities=np.c_[a,b],
           censoring_probabilities=np.c_[c,d])

for kw in ({}, {"g_bounds":(.00001,1)}):
    try:
        fit("rare",extra=arg,**kw)
    except Exception as err:
        print(type(err), str(err)[:330])

for q in (None,.99):
    fit(extra=dict(
        treatment_probabilities=np.full((2000,2),.5),
        censoring_probabilities=np.full((2000,2),.9)),
        ratio_trim=q)

fit("rare",8000)
fit("rare",g_bounds=(.2,1))
fit(ratio_trim=.99)
```

### 4. Known-mechanism refusal probability by quadrature

```python
from numpy.polynomial.legendre import leggauss
from scipy.special import expit

for n in (100,300):
    x,w = leggauss(n)
    a = .2*x-.8
    l = (x[:,None]-1)/2
    q = (expit(.8*a-2.5)*expit(-1.6+.3*l)*
         expit(2.5+.3*a)*expit(2.5-.2*l))
    mass = (w*w[:,None]*.025*q*
            np.exp(-.5*(l-.5*a-.2)**2)/np.sqrt(2*np.pi)).sum()
    print(mass, 1-(1-mass)**2000)
```

### 5. Uncentred counterexample

```python
import itertools, numpy as np

for V in (3,5):
    def product_move(z):
        d = lambda s: (1+np.prod(s))/2
        return ((d(z[1:])-d(z[2:]))*
                (d(z[:1]+z[2:])-d(z[2:])))
    terms = [product_move(z)
             for z in itertools.product((-1,1),repeat=V)]
    print(V, np.mean(terms)*(1-1/V))
```

### 6. Failure paths at one and two workers

```python
from sklearn.neighbors import KNeighborsClassifier
from cleverly.estimators._nuisance import pair_errors
from cleverly.utils.parallel import map_parallel

x,e,r = fit(n=503,V=3,i=10)
d,p,g,z,k,o = P.HOLD["fit"]
t = z.folds.assignment == 2
print(t.sum(), x[t & (x.C2==1)].groupby(["A1","A2"]).size())

def task(i):
    with pair_errors(0,[1]):
        if i == 0:
            q = p.with_assignment(
                np.c_[np.zeros(len(x)),1-x.A2.fillna(0)])
            P.untargeted_recursion(
                d,q,masks=q.masks(d),horizon=2,cause=None,
                fit_rows=t,**{j:k[j] for j in
                ("scaler","outcome_learner","pseudo_learner")})
        elif i == 1:
            P.fit_mechanism(
                d,[p],treatment_learner=KNeighborsClassifier(230),
                censoring_learner=L.nuisance_learner(),
                folds=P.Folds.single(d.n),fit_rows=t)
        elif i == 2:
            raise RuntimeError("probe")
        else:
            raise ValueError("wrong matrix shape")

for j in (1,2):
    for i in range(4):
        try:
            map_parallel(task,[i,i],n_jobs=j)
        except Exception as err:
            print(j,i,type(err).__name__,str(err)[:155])
```

### 7. Gate calculations, aggregate checks and timing

```python
from scipy.stats import beta, binom
import pandas as pd, os

df = pd.read_csv(os.path.join(
    os.path.dirname(P.__file__),"summary.csv")).set_index("cell")

for cell in ("study study3 null_v10 weak const05 only1 only2 "
             "null3 null_v5 null_n500 const05_3 rare "
             "rare_known rare_n8000").split():
    d = df.loc[cell]
    n = int(d.draws)
    h = round(n*d.exactg_cov)
    print(cell,d.exact_cov,d.exact_ratio,d.exactg_cov,d.exactg_ratio,
          beta.ppf(.005,h,n-h+1),beta.ppf(.995,h+1,n-h))

for n,c in [(32000,.9348),(4000,.9231),(8000,.9486),(16000,.95)]:
    k = int(binom.ppf(.995,n,.92))+1
    h = round(c*n)
    print(n,k,beta.ppf(.005,h,n-h+1),
          beta.ppf(.995,h+1,n-h),binom.sf(k-1,n,c))
    print(binom.cdf(k-1,n,.927))

print((8*2.6*6+8*.6+16*(3*2.6+3*6.5+.8)+32*2.6)/3.6)

o,q = P.learners("boost")
L.outcome_learner = lambda:o
L.declared_node1 = lambda:q
fit(n=1000,V=5)
t = time.perf_counter()
print(P.term(),time.perf_counter()-t)
```

## Commands and tools used

One persistent Bash shell, accessed through `exec_command` and `write_stdin`. The following is the command list in short form, consolidating repeated file-range reads, searches and Python here-documents.

```bash
bash --noprofile --norc
unset HISTFILE
cd /dev/shm
export HOME=$PWD TMPDIR=$PWD PYTHONDONTWRITEBYTECODE=1
export GIT_TERMINAL_PROMPT=0

# The two public repository URLs supplied in the request
git clone -q --filter=blob:none --no-checkout "$LIBRARY_URL" tmle
cd tmle
git fetch -q origin claude/project-thread-pzqu72
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 0c2e4d0b10d18cfe5c62e57d4531848690a5d936
git worktree add -q --detach /dev/shm/x \
  8fead5c7d0c83aca7aa859b014e9497c1c6b6fbb

cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$PLANS_URL" plans
cd plans
git checkout -q 1fc6be628dc46af5670722ccef65ef388fec02c5 -- \
  rows/X335/plan.md rows/X335/scope.md rows/X335/evidence

pwd
df -h /dev/shm
cd /dev/shm/plans/rows/X335
wc -l plan.md scope.md
du -ah evidence | tail -40
ls /dev/shm/x
cat scope.md plan.md
sed -n '99,148p' plan.md
cat evidence/{chances,package_prototype,enumerate_identity}.py
cat evidence/{summarize,run_copy}.py
head -55 evidence/null_law.py
sed -n '1,255p' evidence/regimen_copy.py
sed -n '1,148p' evidence/three_node.py
grep -E '^(cell|rare|null_v10|study|only|weak|const2)' evidence/summary.csv
python evidence/enumerate_identity.py

export PYTHONPATH=/dev/shm/x/src:/dev/shm/x:$PWD/evidence
export OPENBLAS_NUM_THREADS=1
python -V
python -m pip list | grep -Ei 'numpy|scipy|pandas|scikit|cloudpickle|joblib'
which rg
python -c 'import cleverly'
grep -A15 '^dependencies' /dev/shm/x/pyproject.toml
python -m pip install -q -t /dev/shm/deps --no-deps \
  narwhals cloudpickle 'scikit-learn>=1.8' joblib threadpoolctl
rm -rf /dev/shm/deps/{sklearn,scikit_learn*,joblib*,threadpoolctl*}
export PYTHONPATH=/dev/shm/deps:$PYTHONPATH
python -c 'import package_prototype'

p=$PWD
cd /dev/shm/x
git rev-parse HEAD
git -C ../tmle rev-parse HEAD
rg 'pyarrow' pyproject.toml
python -m pip install -q -t /dev/shm/deps --no-deps pyarrow
python -c 'import package_prototype'

l=src/cleverly/longitudinal
# Repeated rg -n, grep, head, tail, sed -n and cat reads
# of the following sources, grouped by subject.
rg -n 'learned|folds|bounds|raise|fit_rows|stop' "$l/learned.py"
rg -n 'known|learned|ratio_trim|variance|joint|score|fold|seed|simultaneous' \
  "$l/estimator.py"
rg -n 'fit_rows|constant_target|cumulative|preflight|cached|Error' \
  "$l/sequential.py"
rg -n 'trim|bound' "$l/ratio_trim.py"
rg -n 'cached|masks' "$l/regimen.py" "$l/_fit_cache.py"
rg -n 'learned|jobs|worker|count' "$l/_memory_guard.py"
rg -n 'score|std_error|learned' "$l/_summary.py"
rg -n 'learned' "$l"/*joint*.py "$l"/*variance*
rg -n 'PairFitError|pair_errors|LEARNED_RULE_REASON|fold_covariance' src
rg -n 'class .*Error|KeepingError|except' \
  src/cleverly/{exceptions.py,learners}
rg -n 'fold|status|curve_std_error|variance|rule_widened' \
  src/cleverly/inference/{influence,fold_covariance}.py
rg -n 'known|g_bounds|clip|fold|def |true_sd|_len' "$p"/evidence/*.py
rg -n 'curve_variance|reported|std_error|EXACTNESS_TOLERANCE|def ' \
  tests/studies/_learned_regimen*law.py
rg -n 'se_ratio|calibration' tests/studies/evidence
rg -n 'treatment_probabilities|censoring_probabilities|def test_' \
  tests/unit/*known* tests/unit/*longitudinal*
rg -n 'score|std_error|learned|fold_covariance' \
  src/cleverly/{validation,estimators,_support.py,_support_families}
rg -n 'learned|longitudinal' src/cleverly/_cost_check.py

# Focused source reads, consolidated ranges
sed -n '2184,2217p' ../tmle/docs/technical-reference/longitudinal-tmle.md
sed -n '400,1068p' "$l/learned.py"
sed -n '454,550p;1820,1860p;2676,2849p;3618,3826p;4090,4160p;4317,4390p;5271,5333p;5858,5890p' "$l/sequential.py"
sed -n '5740,5775p;5937,5993p;6105,6200p;6512,6576p;8154,8196p;8441,8509p;8985,9025p;9153,9242p;10325,10382p;10500,10555p;10742,10772p;12020,12052p;12120,12159p;12565,12615p' "$l/estimator.py"
sed -n '2045,2116p;2495,2520p' "$l/_memory_guard.py"
sed -n '924,965p' "$l/_summary.py"
sed -n '243,265p' "$l/ratio_trim.py"
head -140 "$l/_fit_cache.py"
sed -n '80,113p;200,229p' src/cleverly/inference/fold_covariance.py
sed -n '5123,5142p' src/cleverly/inference/influence.py
sed -n '2460,2480p' src/cleverly/_support.py
sed -n '4495,4521p' src/cleverly/estimators/_nuisance.py
sed -n '945,974p' src/cleverly/estimators/_point_summary.py
sed -n '1275,1298p' src/cleverly/interventions/learned.py
sed -n '143,221p' src/cleverly/utils/parallel.py
sed -n '216,255p' src/cleverly/utils/bounds.py
sed -n '463,487p;1340,1388p' src/cleverly/learners/crossfit.py
sed -n '586,643p' src/cleverly/learners/*super*.py
sed -n '81,161p;191,270p;413,451p;738,807p' \
  tests/studies/_learned_regimen_law.py
sed -n '150,205p' tests/studies/evidence/performance.py
sed -n '252,287p;1011,1038p' tests/unit/test_longitudinal_learned_regimen.py

export PYTHONPATH=/dev/shm:$PYTHONPATH
export JOBLIB_TEMP_FOLDER=/dev/shm
# cat with here-documents created the short probes printed above.
# sed -i corrected the status reader and added plug-in readers.
python /dev/shm/check.py
python ../known.py
python ../probe.py
python ../fail.py
PYTHONPATH=/dev/shm/tmle/src:$PYTHONPATH \
  python -c 'from check import *; fit(); fit("rare")'
# python - with here-documents ran the remaining arithmetic,
# quadrature, counterexample, aggregate and timing probes.

git -C ../plans diff --cached --quiet \
  1fc6be628dc46af5670722ccef65ef388fec02c5 -- \
  rows/X335/plan.md rows/X335/scope.md rows/X335/evidence
echo $?
pwd
exit
```

**Apps and connectors used:** None. No `gh`, browser, external service connector, delegation, push, post, test suite or study run. All created files and downloaded dependencies were confined to `/dev/shm`.