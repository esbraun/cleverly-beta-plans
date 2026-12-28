# X343 independent repeat, the netting

**Verdict — Amend before accepting the repair.**

**0 blockers · 2 major · 1 minor**

The repair closes the original B1 example. A close variant still loses the entire silent contribution through netting, including on samples where the unnetted rule would withhold the interval. I also found a residual-pooling inconsistency in iterated survival fits.

## (1) Is the netting valid in theory?

**No finding in the implementation of the proposed arithmetic.** The statistical justification is heuristic. The smaller reading is a defensible precaution, but it does not establish how much variance chance explains.

### What the two readings measure

Write \(w_i=\eta_i^2\), let \(G\) be the varying leading set, and let \(T\) be its block. For either reading the code computes

\[
E=\sum_{i\in G}w_i(d_i^2-v_T),\qquad
D^2=\sum_{i\in G}w_i^2d_i^4,
\]

and subtracts \(B=\max(0,\min(E,D)+D)\).

**Outcome reading.** Here \(d_i=Y_i-\bar Y_G\), and \(v_T\) is the empirical block variance. With fixed membership, independent observations, conditional means \(\mu_i\), and variances \(\sigma_i^2\),

\[
\mathbb E[(Y_i-\bar Y_G)^2]
=(\mu_i-\bar\mu_G)^2+
(1-2/|G|)\sigma_i^2+
|G|^{-2}\sum_{j\in G}\sigma_j^2.
\]

Thus the excess includes differences between fitted levels, differences in conditional variance, and finite-sample centring effects. Even a perfectly fitted difference between cells can generate a large credit.

**Residual reading.** For an independently fitted prediction \(q_i\),

\[
\mathbb E[(Y_i-q_i)^2\mid X_i,q_i]
=\sigma_i^2+(\mu_i-q_i)^2.
\]

This compares prediction errors in the leading set with the block's mean prediction error. It removes correctly fitted differences in means. It retains genuine heteroskedasticity and prediction error. In-sample fitting can further shrink the residuals through leverage. Earlier survival nodes can have different pseudo-outcomes for different horizons.

**Neither reading identifies chance variation.** With fixed, independent summands and a fixed reference level, the raw fourth moment gives a conservative second-moment proxy for the variance of the sum. The estimated reference level, outcome-dependent selection, fitted residuals, repeated observations and clustering complicate that interpretation. \(D\) is not a calibrated confidence bound.

Taking the smaller \(B\) makes the estimated silent share weakly larger than under the base rule. It cannot restore an interval withheld by the old arithmetic. It can remove a good one.

### How often are good intervals lost?

I used balanced difference projections with no population cell of constant outcome.

| Law | Fits | Newly withheld by the two-reading rule | Covered truth among those newly withheld |
|---|---:|---:|---:|
| Every cell independently uniform on .09–.11, 150 per cell | 80 | 0 | — |
| One cell pays .01 with probability .005, otherwise zero, 150 per cell | 160 | 84 | 83/84 |
| Same small-payment law, 60 per cell | 100 | 77 | 77/77 |

The other three cells in the small-payment examples are uniform on .09–.11. The true difference-projection slope is −.09995. The chance of a zero-only sample in the unusual cell is .471 with 150 observations and .740 with 60.

For the 150-row law I also fitted the base directly. It supplied all 160 intervals, and 159 covered. Head supplied 76, all covering.

These are intentionally contrasting cost laws. The small-payment group has very little actual variance despite frequently displaying one value. The observed data on those samples cannot tell it from a group at risk of a much larger payment.

**Rating — no finding.** This is a real cost of the chosen policy, explicitly anticipated by the plan. It can be much larger than the loss rates on particular development laws. The results above are short probes, not population guarantees.

The reproduction script is under (3).

## (2) Do the callers pass the right squared residuals?

### M1 — Major — A survival contrast can receive residuals from horizons it does not read

**Confidence high.**

`src/cleverly/longitudinal/msm.py:1365–1394`  
`src/cleverly/inference/_silent_outcomes.py:470–475`

The iterated longitudinal caller first computes a residual square for every eligible row–cell pair. It then passes two differently weighted quantities:

```python
np.sum(squares, axis=1) / np.maximum(np.sum(read, axis=1), 1)
float(np.mean(squares[read]))
```

The first averages over cells within each row. The second averages over all eligible row–cell pairs. A row following four cells counts twice as much in the reference level as one following two.

There is a second problem. The averaging happens before the coefficient combination is known. A horizon with zero loading in the contrast can therefore affect its residual credit.

**Input.** A two-visit survival panel, 600 rows, regimens never treated, always treated and treated at the first visit only. Fit separate intercept, regimen, modifier and interaction terms at horizons 1 and 2. Give the treated modifier group no first-visit event.

On the first node, 300 rows entered two cells apiece and 300 entered four.

| Quantity | Value |
|---|---:|
| Stored pooled residual mean square | .12616448 |
| Mean of the stored row squares | .13005129 |
| Mean square using horizon 1 alone | .15844984 |
| Rows in the silent direction | 48 |

I deliberately chose contrasts near the cutoff to expose the decision consequence.

| Horizon-1 contrast, in order intercept, regimen, modifier, interaction | Current share | Horizon-1 squares only | Row-consistent reference only |
|---|---:|---:|---:|
| (.7, −.5, 0, 1) | .110799 | .098451 | .117811 |
| (.3, −.9, 0, 1) | .097400 | .086400 | .103663 |

All four horizon-2 coefficients were zero. The maximum absolute loading at node 2 was exactly zero.

For the first contrast, the positive-side residual excess changed from −.360 to 67.431 when I used the first-horizon squares. Its silent contribution stayed at 117.1875. The current public contrast was withheld.

For the second contrast, changing only the reference level crossed .10 in the other direction. The public result was already withheld through its inputs, so this second crossing concerns the individual reading.

The plan acknowledges that several cells may share an approximate residual. It does not explain the inconsistent averaging populations or why an irrelevant horizon should alter the residual reading. The old pooled reference predates this repair. Its new use in the second excess makes this consequential here.

**Smallest fix.** Use the mean of the retained row squares as the row-level reference for netting. For multiple distinct residuals at a node, retain enough information to exclude cells with zero contribution to the combination. Add a test using unequal numbers of eligible cells and a contrast confined to one horizon. If retaining the averaging approximation, state exactly how it works and measure its decision cost.

### Reproduction

`h.py` below means the fixture constructors extracted from the allowed route test file. No test function is called.

```python
from h import *
import cleverly.longitudinal.msm as M
from cleverly.inference._silent_outcomes import silent_variances

def design(label, horizon, data):
    a = by_regimen(label, horizon, data)
    a = np.column_stack([a, a[:, 1]*a[:, 2]])
    return np.column_stack([a*(horizon == t) for t in (1, 2)])

model = MSM(
    design=design,
    terms=("c1","d1","v1","dv1","c2","d2","v2","dv2"),
    design_kind="known", link="identity"
)
original = M.outcome_rows

def capture(data, model, fits, scaler):
    global q
    blocks = original(data, model, fits, scaler)
    r = []
    for f in fits:
        s, n = f.steps[0], f.scored_nodes[0]
        r.append(np.where(n.trained_on & (n.clever != 0),
                          s.pseudo_outcome-s.targeted, np.nan))
    r = np.array(r)
    q = np.nanmean(r[[f.horizon == 1 for f in fits]]**2, axis=0)
    return blocks

M.outcome_rows = capture
d = frame(96, events=True, seed=0)
d.S1 = np.where(d.V+d.A1 == 2, 0., d.S1)
d.B2 = np.where(d.S1, np.nan, d.A2)
d.S2 = np.where(d.S1, np.nan, d.S2.fillna(0))
res = sequential(
    d, leading=dict(never=0, always=1, early=[1,0]),
    columns=SURVIVAL, horizons=[1,2], msm=model
)
p = res.estimates["msm_regimen[v1]"].deciding[0]
b, c = p.design.outcomes
print(b.variance, b.squares.mean(), q.mean())

for i, j in [(.7,-.5), (.3,-.9)]:
    a = np.array([i,j,0,1,0,0,0,0])
    V = a @ p.design.variance @ a * 600**2
    print(np.max(abs(c.loadings @ a)))
    for x in (b, replace(b, squares=q),
              replace(b, variance=b.squares.mean())):
        S = silent_variances([x,c], a)[0]
        print(S/(S+V))
    z = res.contrast(
        lambda t: i*t[0]+j*t[1]+t[2],
        ["msm_regimen["+s+"]" for s in ("c1","d1","dv1")]
    )
    print(z.inference, z.deciding[0].silent_share)
```

### Other callers — no finding

| Route | Check |
|---|---|
| Point MSM and projections | The residual passed through `received_block` is on the influence scale. The initial-residual exception for the continuous MSM follows the corresponding influence calculation. |
| Score calibration | The received-arm residual is selected before squaring. The observation mask and positive weights determine inclusion. |
| Hazard and competing risks | The stored squares matched the walk's cause-specific, node-specific residuals on contributing rows. |
| Weights and clusters | The loading carries the weights. The square is an unweighted residual square. I found no additional multiplication by the weights. |
| Folds and repeats | Separate records survived repeated cross-fitting. No evidence of averaging the three splits into one residual record. |
| Censoring | The censored blip fixture produced finite, aligned records. |
| Scaled costs | After dividing by the squared scale factor, the maximum discrepancy was \(2.22\times10^{-16}\) on both point and longitudinal fits. |

## (3) Is B1 repaired, including close variants?

### M2 — Major — Unequal noise in the other cells can still cancel the entire silent contribution

**Confidence high.**

`src/cleverly/inference/_silent_outcomes.py:411–416,466–475`  
`tests/unit/test_silent_outcome_routes.py:950–963`

**Original B1 — no finding.** I reproduced the first report's first sample.

| Quantity | Reproduction |
|---|---:|
| Estimate | −.099509297 |
| Underlying interval | [−.101834334, −.097152913] |
| Silent contribution | .12547345 |
| Outcome excess | 2.92704266 |
| Residual excess | −.03301349 |
| Head silent share | .198840 |
| Decision | Withheld |

All 60 conditional samples were withheld. Their smallest share was .198227.

**Failing input.** Change just one of the three ordinary cells. Let the untreated \(V=0\) costs be uniform on .04–.16. Keep the other two ordinary cells uniform on .09–.11. Keep the rare treated \(V=1\) cost at 15 with probability 1/150.

Every population cell still has mean .1. There is no treatment imbalance, confounding or fitted difference in population means. Different within-group cost dispersion is entirely plausible.

For the first conditional sample:

| Quantity | Value |
|---|---:|
| Estimate | −.10238668 |
| Shown interval | [−.10844491, −.09625846] |
| Silent contribution \(S\) | .486148 |
| Outcome excess | 3.847386 |
| Outcome \(D\) | 1.121096 |
| Residual excess | 1.409761 |
| Residual \(D\) | .326614 |
| Smaller credit | .653229 |
| Share without netting | .124854 |
| Share after netting | **0** |
| Status | `influence_curve` |

The residual reading is large because the ordinary cell on the same side genuinely has more residual variance. The formula credits that difference against silence in a different cell.

| Probe | Silent samples | Silent shown | Silent covered | Silent withheld without netting |
|---|---:|---:|---:|---:|
| Original report's seeds, conditional | 60 | 60 | 0 | 60 |
| Independent unconditional samples | 62 of 200 | 62 | 0 | 62 |

Across the 60 conditional samples, every final share was zero. The unnetted shares ranged from .11546 to .16311.

The unconditional probe showed all 200 intervals, with 138 covering, or **69% coverage**. The base gave the same result. The repair therefore fails to help on this law. It does not make the existing interval worse.

This differs materially from the acknowledged limitation of a small initial allowance. Here the allowance is large enough to trigger withholding in every silent sample. Netting removes it.

**Smallest fix.** Add the unequal-dispersion fixture to the regression tests. Require the outcome credit computed after removing the silent direction's part of the loading as an additional ceiling on the existing credit. The `AC` variant in the permitted evidence script implements that comparison. It withheld all 60 of these conditional examples. Recheck the loss laws before adopting it. I have not established that this third ceiling is universally preferable.

I rate this major because the plan describes a heuristic, and the problem was already present on the base. The evidence does not support treating B1's underlying cancellation mechanism as closed.

### Reproduction for M2

```python
from h import *
from net_variants import read, rule

for factor in (1, 6):
    for seed in range(60):
        d = frame(300, events=False, seed=seed)
        y = np.random.default_rng(seed+321).uniform(.09,.11,600)
        d.Y = np.where(d.V+d.A1 == 2, 0.,
              np.where(d.V+d.A1 == 0, .1+factor*(y-.1), y))
        e = point(
            d, outcome_learner=LinearRegression(),
            outcome_by_arm=True, q_bounds=(0.,15.),
            effect_modification=EffectModification(
                Linear(["V"]), Modifiers(["V"]), "difference")
        ).estimates["cate_projection[V]"]
        z = read(e)
        print(factor, e.inference, z["C"], z["N"], z["AC"])
        if seed == 0:
            p = e.deciding[0]
            print(e.psi, e.plugin_interval)
            print(rule._block_sums(
                p.design.outcomes[0], p.coefficients, 0))
```

Here `C` is head's rule, `N` removes netting, and `AC` additionally limits the credit using the outcome reading with the silent part removed. I inspected the evidence implementation and checked its head share against the library's own reading.

### m1 — Minor — The surviving miss is described too narrowly

**Confidence high.**

`docs/technical-reference/inference.md:1133–1138,1154–1155,1167–1178`

The new sentence correctly says that an unobserved extreme cost can make the allowance too small. That is an important qualification. It does not describe the scale of the failure, or the separate possibility that netting removes an otherwise adequate allowance.

The reported 10 of 60 at .07–.10 is plausible for the particular probe. It is not a reliable characterization of the remaining problem.

I varied the group prevalence, covariate strength and cluster count independently. These are conditional samples without the rare payment. The other costs follow \(\mu+bX+U(-.01,.01)\), with \(\mu=.4\) when using the covariate and .1 otherwise.

| Rows per arm in \(V=1,V=0\) | Covariate slope | Clusters | Shown out of 60 | Shown without netting |
|---|---:|---:|---:|---:|
| 60, 240 | 0 | Independent | 0 | 0 |
| 240, 60 | 0 | Independent | 0 | 0 |
| 150, 150 | 0 | 12 | 0 | 0 |
| 24, 24 | .05 | Independent | 12 | 8 |
| 24, 24 | .09 | Independent | 16 | 11 |
| 24, 24 | .05 | 12 | 12 | 9 |

The clustered inputs used balanced cluster identifiers with independent draws within clusters. They test the few-cluster calculation, not strong intracluster correlation.

None of the shown intervals covered zero. The shown shares ranged from .00244 to .09881 at slope .05, and from **zero** to .09803 at slope .09. At slope .05 with twelve clusters they ranged from .00222 to .09789.

Thus both mechanisms occur. Sometimes the starting allowance is too small. Sometimes netting carries an otherwise withheld estimate below the cutoff. The unconditional statement that netting is not responsible for the remaining misses is too strong.

**Is the remaining limit acceptable?** The inability to bound the size of an unseen payment from the sample is unavoidable. Accepting that limitation is reasonable for an explicitly heuristic diagnostic. The claim needs qualification, particularly because the diagnostic can assign no label at all.

**Smallest fix.** Add this case to *Known misses*. Explicitly say that the interval can be severely too short even at a zero silent share, and that unequal residual variance in other cells can offset a detected silent direction. Give a numerical example. In *What it costs*, mention that the same rule can remove most intervals for a low-variance group with rare small payments.

### Shared reproduction for (1), M2 and m1

This is the compact form of my independent law generator and fit loop.

```python
from net_cost import *
warnings.simplefilter("ignore")

def run(m=150, k=150, f=1, b=0, g=0, law="zero", N=60):
    out = []
    for seed in range(N):
        r = np.random.default_rng([31, seed])
        i = np.arange(2*(m+k))
        v, a = (i < 2*m)*1., i % 2
        x = r.normal(size=len(i))
        mu = .4 if b else .1
        y = mu+b*x+r.uniform(-.01,.01,len(i))*np.where(v+a==0,f,1)
        h = v+a == 2
        if law == "zero":
            y[h] = 0
        if law == "rare":
            y[h] = mu*m*r.binomial(1,1/m,m)
        if law == "null":
            y[h] = .01*(r.random(m)<.005)
        if law == "dense":
            y[h] = r.uniform(.09,.11,m)
        df = pd.DataFrame(dict(
            V=v,A=a,X=x,Y=y,G=(i//2)%g if g else i))
        d = CausalData.from_frame(
            df,outcome="Y",treatment="A",covariates=["V","X"],
            **({"id":"G"} if g else {}))
        e = TMLE(
            outcome_learner=LinearRegression(),outcome_by_arm=True,
            treatment_learner=DummyClassifier(),cross_fit=False,
            random_state=0,simultaneous=False,
            q_bounds=(0.,max(mu*m,5.)),
            effect_modification=EffectModification(
                Linear(["V"]),Modifiers(["V"]),"difference")
        ).fit(d).single().estimates["cate_projection[V]"]
        z = read(e)
        l,u = e.plugin_interval
        truth = -.09995 if law=="null" else 0.
        out.append([not y[h].any(),e.supplies_inference,l<=truth<=u,
                    z["old"],z["C"],z["N"],e.inference])
    t = pd.DataFrame(out,columns="silent show cover old now raw status".split())
    s = t[t.silent]
    print(len(s),s.show.sum(),s.cover.sum(),(s.raw>.1).sum())
    print(t.show.sum(),t.cover.sum(),(t.show&t.cover).sum())
    print(s.now[s.show].agg(["min","max"]))
    print(s.status.value_counts())

run(f=6,law="rare",N=200)
run(law="null",N=160)
run(60,60,law="null",N=100)
run(law="dense",N=80)
for m,k,b,g in [(24,24,.05,0),(24,24,.09,0),
                (60,240,0,0),(240,60,0,0),
                (150,150,0,12),(24,24,.05,12)]:
    run(m,k,1,b,g)
```

For the direct base run, replace `z = read(e)` with:

```python
z = dict(old=0, C=e.deciding[0].silent_share, N=0)
```

The binary exploratory probe used `r.binomial(1,.04,len(i))`, 60 rows per cell, 160 draws, `LogisticRegression(C=100)` and `q_bounds=None`. Existing constant-cell decisions made it unsuitable for attributing the total withholding rate to this change, so I excluded it from the loss table.

## (4) Does anything outside silent cells change?

**No finding.**

I compared actual fits in the two worktrees. All **16 configurations and 49 estimates** matched in my comparison, including the bytes of the estimate, plugin standard error, plugin limits and influence curve, along with inference status, split shares and captured warning messages.

The configurations covered LTMLE, SDR, IPSI, iterated survival, hazard, competing causes, blip, censored blip, point MSM, projection, doubly robust projection, score calibration, weighted point estimation, clustered point estimation, three cross-fitted repeats and a two-horizon survival fit.

The largest silent share in this comparison was .001844. Most were exactly zero.

The pure arithmetic also supports this result. If every silent contribution is zero, subtracting either nonnegative credit leaves zero.

### Bit-comparison script

```python
from h import *
import h, hashlib

h.quiet = lambda call: call()
d = frame(96,events=True,seed=17)
fits = dict(
    ROUTES,
    weighted=lambda d: point(d,weights="w"),
    cluster=lambda d: point(d,id="g"),
    repeat=lambda d: point(d,cross_fit=True,repeats=3),
    multi=lambda d: sequential(d,columns=SURVIVAL,horizons=[1,2])
)
for label,fn in fits.items():
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        es = fn(d).estimates
        out = [
            (k,e.inference,
             np.array([e.psi,e.plugin_std_error,*e.plugin_interval],
                      float).tobytes(),
             e.influence_curve.tobytes(),
             [p.silent_share for p in e.deciding])
            for k,e in es.items()
        ]
        record = out,[str(w.message) for w in ws]
        print(label,len(out),
              hashlib.sha256(repr(record).encode()).hexdigest()[:16])
```

The two output files had an empty `diff`.

## Checks completed and limitations

### Additional residual checks

The following is the short form of the runtime checks used alongside caller inspection.

```python
from h import *
from h import _doses
import cleverly.inference.influence as I
import cleverly.effect_curves as C
from cleverly.longitudinal.hazard import MSMTargets as H

old = I.received_block
def received(*a,**kw):
    b = old(*a,**kw)
    r = np.asarray(a[5]).ravel()
    if len(r)==len(b.codes):
        np.testing.assert_allclose(b.squares,r**2)
    return b
I.received_block = received

oh = H.outcome_rows
def hazard(self,state,inputs,horizons,piece,*args):
    bs = oh(self,state,inputs,horizons,piece,*args)
    r = piece.residual.reshape(inputs.events.shape)
    z = piece.design(np.arange(600)).reshape(*r.shape,-1)
    for j,b in enumerate(bs):
        t,c = j%2,b.cause
        mask = np.any(z[:,t,c]!=0,axis=1)
        np.testing.assert_allclose(b.squares,r[mask,t,c]**2)
    return bs
H.outcome_rows = hazard

oscore = C._score_outcomes
def scorecheck(p,w,l,a,k,o):
    b = oscore(p,w,l,a,k,o)
    mask = o & (w>0) & (p.weight_t+p.weight_r>0)
    r = p.y-np.where(a==1,p.q_t,p.q_r)
    np.testing.assert_allclose(b.squares,r[mask]**2)
    return b
C._score_outcomes = scorecheck

d = frame(96,events=True,seed=17)
for key,fit in dict(
    ROUTES,
    weights=lambda d: point(d,weights="w",id="g",
                            cross_fit=True,repeats=3),
    dose=lambda d: _doses(96,events=True)[1]
).items():
    es = fit(d).estimates
    for p in next(iter(es.values())).deciding:
        for b in p.design.outcomes:
            assert len(b.codes)==len(b.squares)
            assert np.isfinite(b.squares).all()
            np.testing.assert_allclose(b.squares.mean(),b.variance)

for fit in (point,sequential):
    z = []
    for unit in (1,1000):
        x = d.copy()
        x.Y *= unit*np.random.default_rng(1).uniform(.5,1.5,600)
        e = next(iter(fit(
            x,outcome_learner=LinearRegression(),
            q_bounds=(0,2*unit)).estimates.values()))
        z.append(e.deciding[0].design.outcomes[0].squares/unit**2)
    print(np.max(abs(z[0]-z[1])))
```

These checks passed on the ordinary fixtures. The asymmetric survival fixture in M1 is deliberately different.

### What I could not establish

- The exact original 10/60 stream was not specified in the permitted material. I measured independently generated close variants.
- I did not establish the coverage or loss consequences of a revised netting rule across the registered laws.
- I did not independently verify every replicate-refit, censoring, fold-targeting or saved-result combination. The caller review and runtime probes cover the routes listed above.
- I did not test strong within-cluster outcome dependence.
- The bit comparison is evidence for the exercised inputs, not exhaustive equivalence.
- I ran no test suite or study.

### Commits read

| Repository | Commit |
|---|---|
| Library head | `6ad822cd2f70c90554597f6197b5694af74b63f5` |
| Library base | `d2ae27d3d1d1c0e227a9d9ef4322da5abd6a684a` |
| Plan and review evidence | `c0e7b2b9c7331377f21f59e11998df8a6526bb6d` |

## Commands and tools

One persistent Bash shell, accessed through shell execution and its stdin continuation. No app, connector, browser, `gh`, external reviewer or agent. Nothing pushed or posted. Both library worktrees had clean tracked-file status at the end.

Below is the command inventory in compact form. Repeated reads, output checks and intermediate script corrections are consolidated. The Python heredoc contents are the probe scripts printed above.

### Setup

```bash
HISTFILE=/dev/null bash --noprofile --norc -i
set +H
export TMPDIR=/dev/shm XDG_CACHE_HOME=/dev/shm
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1 GIT_PAGER=cat
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin claude/project-thread-e1wmkx main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 6ad822cd2f70c90554597f6197b5694af74b63f5
git worktree add -q /dev/shm/base \
  d2ae27d3d1d1c0e227a9d9ef4322da5abd6a684a
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git fetch -q origin c0e7b2b9c7331377f21f59e11998df8a6526bb6d
git checkout -q c0e7b2b9c7331377f21f59e11998df8a6526bb6d -- \
  rows/X343/plan.md rows/X343/independent-review.md \
  rows/X343/independent-review-check.md rows/X343/evidence-review
pwd
df -h /dev/shm
stty -echo
cd /dev/shm/tmle
B=/dev/shm
P=$B/plans/rows/X343
E=$P/evidence-review
S=src/cleverly
F=$S/inference/_silent_outcomes.py
T='tests/unit/test_silent_outcome*.py'
D='docs/technical-reference/inference.md docs/technical-reference/point-treatment-tmle.md'
export PYTHONPATH=src:$B/deps:$E:tests/unit
python -m pip install -q --target $B/deps narwhals
python -m pip install -q --target $B/deps cloudpickle
python -c 'import cleverly,pandas,sklearn;print(pandas.__version__,sklearn.__version__)'
```

I also tried importing the route fixture module directly. `pytest` was absent, so I extracted its constructors instead of installing or running the test framework.

### Inspection

```bash
git rev-parse HEAD
git -C ../base rev-parse HEAD
grep -rl 'OutcomeRows(' "$S"
C=$(grep -rlE '(outcome_block|received_block)\(' "$S" |
    grep -v _silent_outcomes)
git diff d2ae27d3 6ad822cd -- $F $C $D $T
git diff d2ae27d3 6ad822cd -- $F
git diff d2ae27d3 6ad822cd -- $C $D $F
git diff d2ae27d3 6ad822cd -- $T
git diff d2ae27d3 6ad822cd -- $D

ls $T
wc -l "$P"/*.md "$E"/*
grep -n '^#' "$P"/{plan,independent-review}.md
sed -n '19,239p' "$P/plan.md"
sed -n '1,65p;231,288p;529,588p' "$P/independent-review.md"
cat "$P/independent-review-check.md"
grep -nE '10 of 60|\.07 to|covariate closely' "$P"/*.md
cat "$E"/{net_cost,net_variants,bits,combos,loss,nodes}.py
head -48 "$E/net_cells.py"
grep -nE '^def |^class ' "$E"/*.py
grep -nE 'silent|outcome' "$E/contrasts.py"

grep -nE 'def |^class ' "$F"
nl -ba "$F" | sed -n '370,419p;442,489p'
grep -nE 'received_block|outcome_block|residual|squares' $C
sed -n '1320,1410p' "$S/longitudinal/msm.py"
sed -n '4308,4398p' "$S/longitudinal/hazard.py"
sed -n '6658,6778p;7020,7062p' "$S/inference/influence.py"
sed -n '2880,2939p' "$S/effect_curves.py"
nl -ba docs/technical-reference/inference.md |
  sed -n '1090,1184p'
grep -nE 'silent|one outcome value|constant outcome' \
  docs/technical-reference/point-treatment-tmle.md
grep -nE '^def |cluster|squares|residual|variance|horizon|regimen' $T
sed -n '1,223p;286,375p;392,441p;484,504p;529,550p;631,646p;826,847p;898,966p' \
  tests/unit/test_silent_outcome_routes.py
```

### Fixture extraction and probes

```bash
sed -n '1,220p' tests/unit/test_silent_outcome_routes.py |
  sed '/import pytest/d;/from cleverly.plotting/d' > "$B/h.py"
sed -n '826,847p' tests/unit/test_silent_outcome_routes.py >> "$B/h.py"

# Write the scripts printed above using cat heredocs under /dev/shm.
# sed edits made the listed law, seed, bound and contrast variants.
python "$B/probe.py"
python "$B/exact.py"
python "$B/ac.py"
python "$B/other.py"
python "$B/bin.py"
python "$B/range.py"
python "$B/multi.py"
python "$B/change.py"
python "$B/change2.py"
python "$B/flip.py"
python "$B/pub.py"
python "$B/verify.py"
PYTHONPATH=$B/base/src:$B/deps:$E python "$B/basecheck.py"

for ver in tmle base; do
  PYTHONPATH=$B/$ver/src:$B/deps \
    python "$B/bits.py" > "$B/$ver.log" 2>&1
done
diff "$B/tmle.log" "$B/base.log"
awk '{n+=$(NF-2)}END{print n}' "$B/tmle.log"
git status --short --untracked-files=no
git -C ../base status --short --untracked-files=no
```

The intermediate survival probes used the same capture script with and without the interaction, two versus three regimens, seeds 0–7, and a grid of intercept and regimen coefficients from −1 to 1 in steps of .1. The final reproduction retains the two informative combinations. Intermediate exploratory inputs that failed validation were corrected before collecting results.

I used `cat`, `head`, `tail`, `grep`, `sed`, `awk`, `sort`, `uniq`, `wc`, `ls`, `nl`, `diff`, `jobs`, shell redirection and background jobs to prepare and inspect these runs. All probe files, dependency installations, logs and checkouts were under `/dev/shm`.