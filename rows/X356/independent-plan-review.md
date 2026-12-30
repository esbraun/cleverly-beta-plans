X356 independent review of the plan

# Verdict — revise before implementation

**5 blockers · 5 majors · 1 minor**

The repair is feasible on ordinary designs. I reproduced that independently. Rev 3 does not establish its promised invariance or its justification for the declared-mechanism interval. Three counterexamples reach the proposed estimator even with identical primary predictions, and one changes a currently successful fit into an exception.

## Findings

### B1. Floating-point noise chooses the axes of a balanced factor

**Blocker · §2 steps 2–4, §2a.3, `evidence/canon.py:19–37` · Confidence high**

**Input.** A three-level factor with 2,000 observations per level, sorted by level, an intercept and two dummy columns. Shift the first dummy by 2. This is a plausible data layout and an innocuous change of origin.

The prototype produced these canonical columns, omitting the intercept.

| Level | Original | Shifted |
|---|---:|---:|
| 0 | −0.169660, −1.404000 | −1.404485, −0.165598 |
| 1 | 1.300730, 0.555070 | 0.558830, 1.299118 |
| 2 | −1.131069, 0.848930 | 0.845654, −1.133521 |

The largest change was **1.98245035**. Reversing the rows and restoring their order changed a column by 0.55506995. At 60,000 rows the shift changed a column by 2.24523269.

The intercept's projection into the nonconstant space should be zero. I measured its norm after the prototype's normalization as `2.212588e-6` and `1.816857e-6`, respectively. Both exceed the `1e-6` acceptance threshold. The procedure therefore takes an axis from numerical noise before reaching either dummy.

The documented tie exception permits changes of term order and reference level. Neither changed here. The evidence uses 600 observations and cycles the group labels.

**Smallest fix.** Remove known constant directions from the candidate terms explicitly. Establish numerical rank before normalizing candidate projections. Test sorted and interleaved balanced groups at several sample sizes, including 6,000, with shifts, row permutations and weights.

### B2. A sign ambiguity changes the estimator outside an eigenvalue tie

**Blocker · §1.1, §2 step 4, §4 basis and coding tests · Confidence high**

**Input.** A balanced binary modifier, coded first as `V` and then as `1−V`. Use `guard=("Q",)` and a monotone increasing regression tree for the reduced outcome regression. A shape-constrained learner is a plausible user choice. My synthetic outcome construction for this particular example is a stress fixture.

There is only **one** nonconstant eigenvector. Its third moment is zero. The fallback takes its sign from the declared term, and recoding reverses that sign.

I held the primary regressions fixed and mapped the answers back.

| Coding | Intercept | Slope | Slope IC SE | Exit |
|---|---:|---:|---:|---|
| `V` | 1.803110 | 0.076574 | 0.417133 | tolerance |
| `1−V` | 1.868487 | 0.006930 | 0.445823 | tolerance |

The canonical columns differ by 2. The slope moves by about 0.167 SE. Both fits solve. An ordinary unrestricted tree on this fixture gave equal answers, which is why a test restricted to that learner can miss the problem.

The basis test allows a sign change. The estimator test promises invariance under negative units. Those requirements are incompatible for arbitrary signed-target regression learners. A quantile dummy regressor also changed the slope IC SE from 0.478008 to 0.461779.

**Smallest fix.** State the symmetry requirement on the reductions, or make their fitted functions equivariant under target negation, for example by explicitly symmetrizing the two fits. Include zero-skew singleton axes in the exceptions if unrestricted learners remain supported. Add a shape-constrained learner to the coding test.

### B3. Medians over repeated splits undo the repair

**Blocker · §2a.2, §3.4, §4; `estimators/tmle.py:5123,6544–6570`, `inference/influence.py:5193–5201,5519–5530` · Confidence high**

**Input.** Three repeats of three-fold cross-fitting, tree reductions, `guard=("Q",)`, a continuous modifier and an intercept. Change the origin by 2.

I ran the canonical fit once. Its three coefficient vectors, expressed in the original columns, were

```
1.18567044   0.95717595
1.23510081   1.11958909
1.53192549   1.18341813
```

Taking the library's coordinatewise median gives `(1.23510081, 1.11958909)`. Expressing those **same three vectors** in the shifted coding, taking the median, and mapping back gives `(1.40426741, 1.11958909)`.

The intercept moves by **0.16916660** without running a second alternation. The fitted effect at the original origin moves by the same amount.

The library also selects the central influence curves by coordinate and takes medians of adjusted variances. These operations do not commute with a general change of basis. Repeated bands and bootstrap refits call the combination machinery too.

**Smallest fix.** Define the repeated estimator and its uncertainty in a common canonical coordinate system before reporting. Derive how to report arbitrary user contrasts with the repeated-split variance rule. Otherwise explicitly exclude repeated fits from the invariance promise. Add the three-vector example as a deterministic test.

### B4. The random-transform argument does not establish the reported variance

**Blocker · §2 lines 58–84, §4 random-`T` test, §7 · Confidence high that the argument is insufficient**

**Input.** An in-sample trial with declared treatment probabilities, two approximately Gaussian modifiers, a wrong outcome model, and a guard containing `"g"`. Flexible reduced regressions are a stated use case.

There are four separate problems with the argument.

1. **The stated normal example has the wrong limiting tie behavior.** With a fixed relative tolerance of `1e-5`, sample eigenvalue gaps at a population tie converge to zero. Eventually the axes enter the same block with probability tending to one. The declared-order fallback then operates. The claim that sampling noise determines those eigenvectors at every sample size ignores step 4. Random signs in zero-skew directions and population gaps exactly on the decision boundary need separate treatment.

2. **A finite-dimensional weight class does not by itself give the claimed uniform expansion.** The fitted nonlinear reductions and targeted nuisance functions depend on the rotation. They need not be linear combinations of the fits at the original `p` weights. Uniform convergence of the reductions alone supplies neither the required rate nor stochastic equicontinuity of the fitted score process.

3. **Conditioning on the design does not freeze the fitted noise direction.** Equation (10) uses treatment residuals from the same observations. Its direction can depend on those residuals even conditional on all modifiers and weights. For a simple illustration, let \(Z\) be a two-dimensional standard normal score and select \(u=Z/\|Z\|\). Every fixed direction has a centred, unit-variance score. The selected score is \(\|Z\|\), with mean 1.2533 and variance 0.4292. This is a deliberately simplified counterexample to the inference step, not a claim that this exact distribution is the library's limit.

4. **The statement about studentization is incorrect as written.** If the conditional limit really is \(N(0,\sigma^2(T))\) and the reported variance consistently estimates that realised variance, dividing by \(\sigma(T)\) gives a standard normal conditional and unconditional limit. Variation of that variance alone does not produce a nonstandard studentized mixture. Conversely, the common design-dependent part of the influence curve need not be independent of the selected rotation. Its covariance with the selection statistic needs analysis.

The cases also combine distinct issues. A target-linear learner can be inconsistent. A consistent nonlinear learner need not have a stable targeted limit. With `guard=("g",)` alone, no \(Q_r\) correction is subtracted, so inconsistency of an unused \(Q_r\) is not a reason for misstatement of that curve. The library's theorem discussion also restricts its guarantee for cross-fitting.

The plan's own 40-draw results include canonical coverage of 0.70 and 0.48. They cannot validate the proposed argument. They use plain Wald intervals and omit the library's actual variance corrections.

**Smallest fix.** Separate a stable-transform theorem, an exact equivariance result conditional on the complete fitting procedure, and the remaining adaptive cases. State the rate, positivity, score and empirical-process conditions for each. For the unresolved cases, retain the existing status only as an explicit existing limitation. Do not claim validity of the realised-rotation variance until it is established. Add a declared-mechanism, nonlinear-reduction assessment of the actual reported intervals.

### B5. A previously admitted weighted projection becomes impossible

**Blocker · §1, §2a.2, §3.4; `fluctuation/submodel.py:1607–1638` · Confidence high**

**Input.** `Linear(["V","W"], intercept=False)` where `V` and `W` are complementary subgroup indicators. Set `target_weights=True`, `guard=("Q",)` and use linear reductions.

This is an ordinary saturated two-group model. Its raw columns have disjoint support.

The original fit succeeded.

```
coefficients  [2.88573146, 2.48498109]
exit          tolerance
```

The canonical fit raised

```
target_weights=True requires each row to load at most one
clever-covariate column, but 600 row(s) load multiple score equations.
```

The refusal is based on overlapping columns, not the number of terms. The canonical intercept and contrast overlap everywhere.

There is a related field error even for a single weighted column. The weighted solver fits `sign(h)` and puts `abs(h)` in the fitting weights. Rescaling `h` by positive 2 leaves the fitted covariate unchanged. Multiplying its fitted epsilon by 2, as the table prescribes for an ordinary covariate, doubles the supposed logit offset. Its Hessian-based standard error also needs the fitting-form convention.

**Smallest fix.** Inventory the existing disjoint-support route explicitly. Preserve its fitting form or narrow the scope and document the compatibility decision. Give weighted epsilon and its uncertainty separate mapping rules. Test complementary indicators and a non-unit single column.

---

### M1. Raw rank checks and final normal equations remain coding-sensitive

**Major · §1.1, §3.4, §8 X333; `effect_modification.py:633–634,767–776`, `msm.py:184,225–227`, `inference/influence.py:6860–6908` · Confidence high**

**Input.** A continuous modifier of SD about one, recorded relative to a baseline or with a large positive origin. Temperature, calendar and instrument readings are common examples.

With 600 generated observations I obtained

| Shift | Reciprocal condition of raw Gram | Current rank decision |
|---:|---:|---|
| 0 | 0.985816 | pass |
| 200 | 6.32617e−10 | pass |
| 310 | 1.09610e−10 | pass |
| 320 | 9.65382e−11 | refuse |
| 2020 | 6.08034e−14 | refuse |

The span is unchanged. The actual rank check refused the shift of 320.

For a direct projection of a fixed contrast, the shift of 200 gave **identical rounded canonical columns**. The raw normal equations returned slopes `0.9943497353180394` and `0.9943497352985157`. Their difference was approximately `2.39e-9` nominal slope SE, above the proposed `1e-9` test tolerance. At 310 the difference was approximately `1.10e-8` SE.

These are small numerical differences on admitted designs. The refusal is a much larger practical distinction. The prototype replaces the design itself, so it bypasses the proposed final raw projection calculation.

**Smallest fix.** Qualify the promise by the numerical admissibility of both designs, coordinate the rank policy with X333, and compute the final projection and influence-curve solves in the well-conditioned basis before mapping. Test near the actual rank cutoff with the production reporting path.

### M2. Rounding destroys the exact transform assumed by the field table

**Major · §2 steps 1, 2 and 5, lines 52–59 and 83; §3.4 · Confidence high**

**Input.** A continuous modifier plus a nearly redundant measurement of it. I used `V` and `V + 3e-5*sin(i)` as a reproducible, deliberately near-limit example.

The raw Gram reciprocal condition was `1.26496e-10`, which passes. Swapping those terms changed **31 rounded entries** in 600 rows by up to `1.00000008e-10`. The effect exceeds the single-row explanation of the rounding exception.

More fundamentally, the actual solver design is

\[
D=\operatorname{round}(\phi T,10)=\phi T+E.
\]

In general \(E\) is outside the original span. Consequently the exact statements about the estimand, transformed scores and initial scores cannot all apply to `D`. For a residual vector \(r\), the score contains the extra term \(E^\top Wr/n\). Mapping the rounded score by \(T^{-T}\) does not reconstruct the raw score. The initial state has already been discarded when the proposed helper runs.

The near-constant test also has an approximation built in. A projection of squared length `1−5e-11` need not be the constant. Zero-weight rows can make a constant on weighted support differ from the constant at other rows.

**Smallest fix.** Specify the unrounded design, rounded learner inputs and reporting design separately. Use the exact linear design where the equalities are needed, or give and test error bounds for each mapped quantity. Save the initial residual information required for genuine raw scores. Do not assert exact equality for the rounded design.

### M3. The score and correction reports can still change their pass decisions

**Major · §3.4, §6; `validation/score.py:130–173,637–759`, `validation/drtmle.py:401–439` · Confidence high**

**Input.** A slope whose unit changes by a factor of 1,000, such as kilograms to grams, on a guarded fit with a small nonzero closing mechanism score.

The score report compares the maximum absolute user score with `0.001 * largest_SE / sqrt(n)`. The mechanism score is checked this way even when a different outcome stopping rule is declared. `correction_check` has an analogous absolute threshold.

On a 600-row, `scaled_var`, `guard=("Q",)` probe I measured these mechanism scores after mapping, in outcome units.

```
intercept    2.90554e-8   -4.02861e-8
slope       -1.64630e-8   -7.64420e-8
```

The mapped influence-curve SEs were about 0.333 and 0.425. The original bar is about `1.73e-5`. After scaling the modifier by 1,000 the largest slope score is `7.64e-5`, while the slope SE shrinks and the intercept SE stays fixed. The new bar is about `1.36e-5`. The same solved state changes from pass to fail.

The `_ratio_bar` amendment covers only some rows. It does not address these absolute tests. Correction identity checks also use an outcome-scale threshold independent of term units.

**Smallest fix.** Judge solver adequacy using retained canonical scores and canonical bars. Report raw scores for interpretation alongside a labelled canonical decision. Give correction identity residuals a scale-aware tolerance. Test pass/fail and row labels as well as the numerical field values.

### M4. The proposed 45-degree test fails on a linear declared-mechanism fit

**Major · §2 lines 64–66, §4 line 167 · Confidence high**

**Input.** The normal-modifier law of `cover.py`, seed 19, 600 observations, declared mechanism, linear reductions and `guard=("g",)`. I rotated only the two nonconstant canonical columns by 45 degrees.

| | Original axes | Rotated axes |
|---|---:|---:|
| Intercept | 0.78969072 | 0.78969256 |
| First slope | 0.57053456 | 0.57053934 |
| Second slope | 0.65834398 | 0.65834568 |
| Second slope IC SE | 0.20312903 | 0.20313202 |
| Exit | tolerance | tolerance |

The first slope moved by **2.20e-5 SE**, against the planned `1e-9`. Turning rounding off made essentially no difference.

This does not disprove the fixed-point algebra or ordinary coding invariance. Rotation changes the coordinatewise stopping problem, while a successful canonicalization aims to avoid changing that problem at all. The proposed test conflates the two.

**Smallest fix.** Test exact mapping on a frozen state, and equation-space equivariance with controlled full-rank least-squares solves. Test the shipped finite solver separately against an empirically justified tolerance and record its residuals. A linear-learner rotation test cannot validate nonlinear adaptive inference.

### M5. The evidence gate misses changes to reported uncertainty and some refit routes

**Major · §§2a.2, 2a.4, 4, 5 and 8; `evidence/study_law.py`, `evidence/few.py`, `estimators/tmle.py:5870–5920,5975–6017,6065–6108,11686–11720` · Confidence high**

**Input.** A declared-mechanism projection with stable points and changed SEs, a cluster jackknife, or a replicate-weight design. These are supported inference settings in the existing engine.

- `study_law.py` selects only groups with `n<=4000`, returns only the last coefficient, and computes an empirical curve SE. Its final movement gate uses only the point. A mutation doubling the reported standard error while leaving points unchanged produces exactly **zero** movement on that gate.
- The registered study reads both coefficients, reported SEs, plug-in SEs and calibration controls. The evidence file states that the study-law results predate the final tie rule and second orthonormalization.
- `few.py` correctly considers both coefficient movements, but the plan's own results already contain **5 of 56** fits above 0.01 SE. The rerun exception is reasonable if it is an explicit exception to the general stop rule.
- Bootstrap builds fresh nuisances. Cluster deletion and replicate-weight refits also rebuild fits with different rows or weights. The plan's route inventory misses the latter two. They can create ties or lose weighted rank. Retargeting cached nuisances is a different operation.
- Simultaneous bands are an additional output. A maximum over standardized coefficient coordinates is generally basis-dependent. For example, two independent standardized coordinates have a two-sided 95% maximum critical value of about 2.236. Two nearly identical standardized coordinates approach 1.960. Changing the set of coordinate contrasts changes that band even with correctly mapped curves.

The 0.01-SE gate is computable and can fail. It cannot support the broader claim about unchanged uncertainty. The decisive registered-study check is scheduled after the loop and routes have been implemented.

**Smallest fix.** Define the comparisons in a common set of scientific contrasts. Gate all registered terms, SEs, interval availability and relevant study decisions against the actual reporting path. Include the ladder groups and fail on exceptions or missing comparisons. Move the paired check ahead of full implementation. Test fresh bootstrap, cluster deletion and replicate-weight refits separately. State which coordinate-specific intervals and bands are outside the invariance claim.

---

### m1. The record table does not specify how the covariance reaches every reader

**Minor · §3.4; `fluctuation/iterative.py:156–185`, `fluctuation/mechanism.py:807,867–881`, `estimators/targeting.py:3621–3650` · Confidence high**

`NewtonDetail` is local to the solver. The closing outcome solve slices its joint record into blocks, and the multi-arm mechanism solver concatenates already-solved arms. Adding a covariance only to `NewtonDetail` does not deliver it to the proposed exit helper.

For example, a covariance with unit diagonal and off-diagonal 0.9 gives variance 3.8 for the sum of its coordinates. Retaining the diagonal alone gives 2.

**Smallest fix.** Specify covariance propagation through the returned fluctuation, joint block slices, bounded mechanism wrapper and armwise concatenation. Include singular-Hessian and absent-covariance cases. Keep the additional data private to guarded projections if byte-level compatibility of other stored results is required.

## Checks with no finding

| Check | Result |
|---|---|
| Basic feasibility | **No finding.** My independent three-term tree probe gave identical displayed coefficients `(1.09398589, 1.01515605, 0.46360084)` and IC SEs `(0.21658608, 0.32376938, 0.31864465)` under a full mix of the design. Both exited at the cap. This establishes feasibility of coding agreement, not satisfactory convergence. |
| Exact, unrounded linear algebra | **No finding.** With full weighted rank, an exact constant split, separated eigenvalues and a resolved sign, the orthogonal conjugation argument works. The change-of-coordinate formulas for coefficients, ordinary covariate epsilons, reductions and scores have the right orientation. |
| H1 span condition | **No finding.** For an invertible fixed transform the stated collection of measurability conditions is equivalent in either basis. |
| Zero weights | **No finding** in the ordinary full-rank probe. Altering the zero-weight row's modifier to 80 left all positive-weight rounded columns unchanged. The excluded row was evaluated as `(1, 159.00189102)`. |
| Mechanism layout | **No finding** for the standard binary and multi-arm projection routes. `_term_rows` uses `j*K+k` for the complement form and `k*p+j` for the armwise mechanism. Equation (10) is term-major. The implementation should use the carrier's complement predicate. |
| Partial reduced refits | **No finding** in the proposed storage strategy. `_replace_families` uses `replace`, so it can preserve the canonical transform with omitted families. The production and foldwise sets must all receive it. |
| Existing projection refusals | **No finding** for log ratio, bivariate reduction, missing outcomes, strata, one-step targeting and evaluation. The weighted-form exception is B5. |
| Unguarded numerical control | **No finding** in the executable control. With the prototype's raw bypass versus the original evaluator, coefficient, plug-in SE, influence-curve, epsilon and score bytes all matched. Coefficients were `(1.52207984, 0.97938407)`. |
| Keeping canonical reductions | **No finding.** Avoiding repeated inverse and forward mappings is the correct choice. The reported correction should read the final mapped set, while refits should read the canonical set. |

## What I could not establish

There is no implementation of §3 to review. In particular, I could not certify bit equality of all unchanged fits, the proposed serialized field layout, covariance propagation, or execution of the new mapping through loaded results, plots, bootstrap, sensitivity, retargeting and all foldwise refits. The raw-bypass control tests the prototype only.

I inspected the relevant source paths and read the supplied evidence. I did not run a suite, registered study or coverage experiment. I did not inspect the referenced prior reviews or progress files. I did not independently read the original statistical paper. My inference finding concerns the argument supplied by this plan and the repository's stated theorem conditions.

## Reproduction

**Commits read**

- Library `581e1a3acf893c2df80c077c036cae12568ee152`
- Plan `e9edc62ea3015e89f0a090e57ae9d38811c1fc68`, X356 rev 3

**Tools.** One persistent Bash shell, Git, Python, pip, `rg`, `grep`, `sed`, `cat`, `nl`, `head`, `tail`, `cut`, `find`, `ls`, `wc`, `which`, `pwd`, `df`, and shell built-ins including `history`. No app, connector, browser, `gh`, or external posting tool. All scratch files and downloaded dependencies were under `/dev/shm`.

### Probe scripts, short form

The following consolidates the short scratch scripts. The evidence modules supply the original prototype and fixture definitions.

**`b.py`, `m.py`, `a.py` — basis, tie, zero-weight and projection checks**

```python
import numpy as np, canon as C, inspect
from cleverly.msm import check_projection_rank

def D(X,w=None):
    if w is None:
        w=np.ones(len(X))
    return np.round(X@C.canon(X,w),10)

for n in (600,3000,6000,12000,30000,60000):
    i=np.arange(n)
    for u in (i%3, i*3//n):
        X=np.c_[np.ones(n),u==1,u==2]
        for h in (2,50,150):
            Y=X.copy()
            Y[:,1]+=h
            print(n,h,1/np.linalg.cond(Y.T@Y),
                  abs(D(X)-D(Y)).max(),
                  abs(D(X)-D(X[::-1])[::-1]).max())

n=600
i=np.arange(n)
o=np.ones(n)
v=i%2
u=i%4//2
for X in (np.c_[o,v],np.c_[o,i%3==1,i%3==2],
          np.c_[o,v,u],np.c_[o,i%5-2,v]):
    Y=X.copy()
    Y[:,1]*=-1
    print("flip",abs(D(X)-D(Y)).max())

for delta in (0,1e-6,1e-5,1e-4,.001,.002):
    X=np.c_[o,v,u]
    w=o+delta*(v==u)
    Z=D(X,w)[:,1:]
    M=(w[:,None]*Z).T@(Z*(Z*Z).sum(1)[:,None])/w.sum()
    print(np.linalg.eigvalsh(M),
          abs(D(X,w)-D(X[:,[0,2,1]],w)).max())

X=np.c_[o,v]
w=o.copy()
w[-1]=0
X[-1,1]=80
print(D(X,w)[-1],abs(D(X,w)[:-1]-D(X[:-1])).max())

v=np.random.default_rng(7).normal(size=n)
X=np.c_[o,v,v+3e-5*np.sin(i)]
print(1/np.linalg.cond(X.T@X),
      (D(X)!=D(X[:,[0,2,1]])).sum())

r=np.random.default_rng(8)
v=r.normal(size=n)
y=1+v+.2*r.normal(size=n)
for h in (0,200,310,320,2020):
    X=np.c_[o,v+h]
    G=X.T@X/n
    b=np.linalg.solve(G,X.T@y/n)
    print(h,1/np.linalg.cond(G),b[1],
          (b[1]-np.polyfit(v,y,1)[0])/(.2/np.sqrt(n)),
          (D(X)!=D(np.c_[o,v])).sum())
    try:
        check_projection_rank(G,["1","v"])
    except Exception as e:
        print(str(e)[:120])

# Instrument the prototype's pre-normalization projection.
exec(inspect.getsource(C.canon).replace(
    "P=P/","print(P[:,0],np.linalg.norm(P[:,0])/1e-8);P=P/"))
n=6000
u=np.arange(n)*3//n
o=np.ones(n)
for h in (0,2):
    X=np.c_[o,(u==1)+h,u==2]
    print((X@canon(X,o))[::2000])
```

**`f.py`, `t.py` — feasibility, sign and weighted-form checks**

```python
import warnings,numpy as np,canon as C,size as S
from sklearn.dummy import DummyRegressor
warnings.simplefilter("ignore")

def fit(f,B,kind="tree",guard=("Q","g"),mode="canon",
        intercept=True,repeat=False,**kw):
    C.CFG.update(BASIS=mode,DIGITS=10,B=B)
    l=S.learners(kind)
    if kind in ("mono","quantile"):
        learner=(S.DecisionTreeRegressor(
            min_samples_leaf=40,monotonic_cst=[1])
            if kind=="mono" else
            DummyRegressor(strategy="quantile",quantile=.75))
        l=dict(S.learners("linear"),reduced_outcome_learner=learner)
    cols=["V","W"][:len(B)-int(intercept)]
    opts=dict(cross_fit=False)
    if repeat:
        opts=dict(cross_fit=True,n_folds=3,repeats=3)
    z=S.DRTMLE(
        outcome_learner=S.LinearRegression(),
        treatment_learner=S.LogisticRegression(C=np.inf),
        simultaneous=False,q_bounds=(-15.,35.),random_state=0,
        guard=guard,effect_modification=S.EffectModification(
            S.Linear(cols,intercept=intercept),
            S.Modifiers(cols),"difference"),
        **opts,**l,**kw).fit(
            f,outcome="Y",treatment="A",
            covariates=["V","W"]).single()
    return z

def report(z):
    a=list(z.estimates.values())
    T=C.LAST["T"]
    ic=np.column_stack([e.influence_curve for e in a])@T.T
    x=next(iter(z.fluctuations.values()))
    print(T@[e.psi for e in a],ic.std(0,ddof=1)/np.sqrt(len(ic)),
          x.reduction.exit_reason if x.reduction else "-",x.score)

f=S.frame(19,600,"q_wrong","normal")
f.pop("G")
for B in (np.eye(3),np.array([[1,3,-2],[0,2,.5],[0,.3,1]])):
    report(fit(f,B))

f.V=np.arange(600)%2
for k in ("tree","quantile","mono"):
    for B in (np.eye(2),np.array([[1,1],[0,-1]])):
        report(fit(f,B,k,("Q",)))

f.W=1-f.V
for mode in ("raw","canon"):
    try:
        report(fit(f,np.eye(2),"linear",("Q",),mode,
                   intercept=False,target_weights=True))
    except Exception as e:
        print(mode,str(e)[:280])
```

**`r.py` — repeated-coordinate aggregation**

```python
# Use fit and imports above, with the original continuous frame.
f=S.frame(19,600,"q_wrong","normal")
f.pop("G")
z=fit(f,np.eye(2),"tree",("Q",),repeat=True)
p=np.array([[e.psi for e in a.estimates.values()]
            for a in z.repeats])@C.LAST["T"].T
B=np.array([[1,2],[0,1]])
print(p,np.median(p,0),np.median(p@np.linalg.inv(B).T,0)@B.T)
```

**`g.py` — declared-mechanism rotation**

```python
import cover,canon as C,numpy as np
old=C.canon
src=open(cover.__file__).read().split("if __name__")[0]
src=src.replace("random_state=0",'guard=("g",),random_state=0')
src=src.replace('("raw","canon","tmle")','("canon",)')
src=src.replace("o[b]=",
    "print(next(iter(z.fluctuations.values())).reduction.exit_reason);o[b]=")
for digits in ("10","None"):
    exec(src.replace("DIGITS=10","DIGITS="+digits))
    C.canon=old
    a=go(("linear",600,19))[1]["canon"]
    R=np.array([[1,0,0],[0,2**-.5,2**-.5],
                [0,-2**-.5,2**-.5]])
    C.canon=lambda x,w:old(x,w)@R
    b=go(("linear",600,19))[1]["canon"]
    print(a,b,abs(a-b)/np.tile(a[3:],2))
```

**`check.py` — unchanged control and diagnostic scores**

```python
# Use fit and imports from f.py.
f=S.frame(19,600,"q_wrong","normal")
f.pop("G")
C.LAST["T"]=np.eye(2)
C.EM.EffectModificationSet.evaluate=classmethod(C._ev)
a=fit(f,np.eye(2),"linear",(),"raw")
C.EM.EffectModificationSet.evaluate=classmethod(C.evaluate)
b=fit(f,np.eye(2),"linear",(),"raw")

def bits(z):
    x=next(iter(z.fluctuations.values()))
    return [np.asarray(v).tobytes() for v in
            [x.score,x.epsilon]+
            [v for e in z.estimates.values()
             for v in (e.psi,e.plugin_std_error,e.influence_curve)]]

print(bits(a)==bits(b))
z=fit(f,np.eye(2),"linear",("Q",),stopping="scaled_var")
x=next(iter(z.fluctuations.values()))
T=C.LAST["T"]
print(np.linalg.solve(T.T,x.mechanism.score.reshape(2,2))*50)
report(z)
```

### Command list, short form

The following lists the shell operations, with repeated source inspections grouped by file and the scratch here-documents represented by the scripts above.

```bash
HISTFILE=/dev/null bash --noprofile --norc
cd /dev/shm
export HOME=$PWD TMPDIR=$PWD PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1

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
git checkout -q e9edc62ea3015e89f0a090e57ae9d38811c1fc68 \
  -- rows/X356/plan.md rows/X356/scope.md rows/X356/evidence

pwd
cd /dev/shm/plans/rows/X356
wc -l plan.md scope.md evidence/*
cat scope.md
grep -n '^#' plan.md
nl -ba plan.md | head -88
nl -ba plan.md | tail -119
df -h /dev/shm
python -c "import numpy,scipy,pandas,sklearn"
cat evidence/{canon,coding,routes,ties,study_law,cover}.py
export E=$PWD/evidence

cd /dev/shm/tmle
ls
which rg
find . -name drtmle.py
export PYTHONPATH=$PWD/src:$PWD:$E
cat $E/size.py
python -c 'import canon,size'
cd src/cleverly
grep -A22 '^dependencies' ../../pyproject.toml
python -c 'import numpy,sklearn;print(numpy.__version__,sklearn.__version__)'
export PYTHONPATH=/dev/shm/deps:$PYTHONPATH
python -m pip install -q --no-deps -t /dev/shm/deps narwhals cloudpickle
python -c 'import canon,size'
git rev-parse HEAD

# Source searches, grouped by inspected subject.
rg -n 'nuisance\.reduced|\.reduced\b|fit_reduced\(' -g '*.py'
rg -n 'rank|solve|gram|cond|def subset|return EffectModificationSet' effect_modification.py
rg -A40 'def check_projection_rank' msm.py
rg '_MIN_RCOND' msm.py
rg -n 'class Linear|class Modifiers|intercept' bases.py
rg -n 'effect_modification|projection|target_weights|epsilon|score_initial|threshold|rule_ratio|closing|joint' estimators/targeting.py
rg -n 'projection|effect_modification|target_weights|median|aggregate_repeats|combine_repeats|simultaneous|critical|absolute_score_weights|targeting_submodel|def _solve_reduction' estimators/tmle.py
rg -n 'target_weights|guard|targeting=|known|replicate|bootstrap|retarget|sensitivity|basis|reduced|effect_modification' estimators/drtmle.py
rg -n 'class ReducedSet|def |target|guard|foldwise|_column|residual' estimators/reduced.py
rg -A26 'def _replace_families' estimators/reduced.py
rg -n 'class |def |fields\(|reduced' estimators/serialize.py
rg -n 'def |score|epsilon|NewtonDetail|target_weights|absolute_score_weights' fluctuation/{mechanism,iterative}.py
rg -n 'def |target_weights' fluctuation/_score.py
rg -n 'def fitting_form|def .*repeat' fluctuation estimators
rg -n 'target_weights' | grep -E 'drtmle|effect_modification'
rg -n 'def |threshold|ratio|score_threshold' validation/score.py
rg -n 'threshold|reference_se' validation/drtmle.py
rg -n 'def .*projection|def .*effect_modification|median\(' inference/influence.py
rg -n 'def |design|cond|rank' inference/_projection_leverage.py
rg -n 'def |median|quantile' inference/bootstrap.py
rg -n 'weights|retarget' sensitivity/*.py | grep -E 'replace\(|retarget\('
rg -n 'epsilon_std_error|\.epsilon\b|\.score_scale' -g '*.py' |
  grep -E 'sensitivity|plot|validation|diagnos|assessment'
rg -n 'DR-TMLE|H2|known weight|noise' ../../docs/technical-reference/conditional-effects.md
rg -n 'known|positivity|truncat|cross.fit|bounded' ../../docs/technical-reference/dr-tmle/theorem.md
rg -n 'def |p_value|coverage|ratio|slope' ../../tests/studies/projection_methods.py

# Source excerpts.
sed -n '885,935p' ../../docs/technical-reference/conditional-effects.md
sed -n '747,778p' effect_modification.py
sed -n '440,502p;840,866p' estimators/drtmle.py
sed -n '2080,2170p;2430,2608p;3200,3540p;3618,3670p' estimators/targeting.py
sed -n '5870,5922p;5975,6017p;6050,6108p;11373,11409p;11686,11723p' estimators/tmle.py
sed -n '1585,1705p' fluctuation/submodel.py
sed -n '112,132p' fluctuation/_score.py
sed -n '130,136p;635,760p' validation/score.py
sed -n '382,410p;900,978p' validation/drtmle.py
sed -n '5186,5208p;5495,5530p;6810,7010p' inference/influence.py
sed -n '490,536p;617,660p' ../../tests/studies/projection_methods.py
cat $E/few.py
head -18 $E/results.txt
rg -n 'guard|cross_fit|learner' $E/results.txt

# Scratch scripts were written with cat > /dev/shm/NAME.py <<'PY'.
python /dev/shm/b.py
python /dev/shm/f.py
python /dev/shm/r.py
python /dev/shm/t.py
python /dev/shm/m.py
python /dev/shm/g.py
python /dev/shm/a.py
sed 's/DIGITS=10/DIGITS=None/' /dev/shm/g.py |
  sed "/^a=go/i src=src.replace('DIGITS=10','DIGITS=None');exec(src)" |
  python
python /dev/shm/check.py
sed -i 's/x.mechanism.score)/x.mechanism.score.reshape(2,2))/' /dev/shm/check.py
python /dev/shm/check.py
history | grep -E '^[ ]+[0-9]+  (rg|sed|cat|export|grep|python|nl|pwd|df|git|cd)' |
  cut -c1-110
```

**Recommendation.** Resolve B1–B3 and B5 in the probes before building the record conversion. Resolve the scope of the statistical guarantee in B4 before committing to an interval claim. The repeated-split counterexample already meets the plan's substantive stop condition. It is independent of the unstable alternation.