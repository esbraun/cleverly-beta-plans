# X381 independent plan review

Scripts and outputs: [evidence-review](evidence-review/). The report calls that folder `scratch`.

**Verdict — stop rev 1.** 2 blockers, 5 majors, 2 minors.

The calibration repair is feasible. The plan’s own ordinary-fit stop fires before a study replay is needed. Keep the shared fit and revise the numerical safeguards and tests. References below use the library at 3e2fe8ff and the plan at 563565cd. EC means `src/cleverly/effect_curves.py`.

### 1. Blocker · A supported fit disappears at unit 1

**§§2a.3–4, 3.2–3, 8 · plan.md:105–115,120–121,189 · _pooled_targeting.py:63–69 · EC:2249–2269 · High confidence**

Compare a continuous score with a copy shifted by .00001, a small intercept update. In 30 three-fold draws of 240 rows, today supports 30. The trial demotes seed 21 and fails to settle on seed 26, losing all seven estimates. Their old slopes were −.960169 (.970769) and .985355 (.982474). At offset .01 both versions support 28 and return two experimental fits. These frequencies describe close comparators, not general usage.

The exact span is unchanged but column scaling changes the relative singular values. Even an automatic rank cut can report `reduced=0`. Raising the local relative cut from 1e-10 to 1e-9 recovered 30/30 and both quoted slopes and SEs. Use these draws as an early stop, define “ordinary” before excluding close copies, and check residual equations on automatic cuts too. The experiment does not justify changing the shared tolerance globally.

I separately paired the plan’s 200 small draws at .01, .1, 10 and 100 with today’s code. Seed 5 loses support at 10 and 100 on both versions, retaining seven intervals. Seed 104 fails at .1 on both. Seed 108 at .01 goes from failure to experimental and seed 155 at .1 is experimental on both. All five have seven supported rows at unit 1. These are repeatable unit effects. They do not establish a regression from the patch.

### 2. Blocker · The paired interval can collapse to a supported point

**§§1, 3.4–5, 4 · plan.md:122–123,140 · EC:2581–2589,2680–2691 · High confidence**

For binary B and scores ±uB the squared terms cancel. Paired risk is −4u times the empirical mean of B times the targeted arm difference. On the log scale softplus(x)−softplus(−x)=x gives the same formula with −u. The binary span is fixed. Multiplying the unit-one point and corrected SE by u therefore gives an exact repair for this example.

At 1e-20, inside the proposed range, all five difference fits on each version have zero SE and read supported. None does at unit 1. The trial restores the point but subtracts identical rounded corrected curves. Both log versions lose the point too. This is inherited and requires extreme units. Form the paired loss, loading and plug-in differences before correction, in a scaled coordinate with its own deciding vector. Withhold the interval if precision cannot be assured. T6 never reads this row.

### 3. Major · A change of row order changes the fit through zero weights

**§§2a.3, 3.1 · plan.md:109,119 · _pooled_targeting.py:63–69,99 · High confidence**

Repeating the first positive row preserves algebraic span but gives that row extra multiplicity in the unweighted SVD. With 300 positive and 300 zero weights, moving the lowest or the middle score to the front changes the trial rank from 5 to 6 and the slope from −1.23557 to −1.16162. Today gives rank 5 in both orders. One of five seeds flips at offset .000002, none at .01. Masking both arms before the SVD gives rank 6 and −1.16162 in both orders and zero flips. Apply the mask to the difference basis too and use the same active rows for projections and rank diagnostics.

There is a second ordering problem in validation. Scores identical on positive mass and different only on every tenth excluded row fail targeting today. The trial returns a zero-width paired result in 5/5 draws per scale. Apply the duplicate check on positive mass in both study.py:7734–7739 and EC:2492–2497. That catches all ten.

### 4. Major · A supported calibration can give an unusable line inside the data

**§§1, 3.5, 4, 9 · plan.md:25–28,123,136,195 · inference/results.py:832–862,1190–1203 · inference/delta.py:859–889 · High confidence**

At level 1 and increment 1e-8, contracting the returned covariance for the line at the lower cell gives −.003906, 0 and .019531 in three draws. The corresponding binary variances are .001547, .001585 and .001615. A double covariance loses the small difference between large terms. At a level of 2⁵² and increment 16, both counts are exact but refused. Multiplying by 1.5 is exact and passes. The default numerical-gradient contrast then gives SEs 789.69, 423.01 and 878.99 instead of about .04. Today the converted slopes are zero there. Even supplying the analytic gradient at 1 + 17 spacings × B gives .167969 (.038189) against .163334 (.039338) on seed 0.

Subtracting the lower value and dividing by the observed increment restores the binary results below. Keep centred points and curves for local predictions and covariance, and document the raw matrix’s precision limit. T2 constructs the level contrast but skips its assertion. Treat 16 spacings as a conservative policy, not a test for identity. A 4096 ns difference at 1.7e18 was refused in all three draws. One float32 spacing above 1 survived promotion and gave the right binary slopes. Lost input precision cannot be inferred from double spacing. The 1e±30 bounds are also policy limits. A peak deviation floor does not bound weighted SD away from zero with arbitrarily small positive mass.

### 5. Major · The wrong-regression coverage result is specific to the law

**§§2, 2a.1, 7, 9 · plan.md:44–48,65–78,197 · EC:2450,2561 · High confidence**

Take uniform S on ±.1, ±1, ±3, randomized treatment with probability .5 and Bernoulli outcomes. Write e = expit(2S). True arm means in reference, treated order are .5(1−e,e). Replace .5 by .5 + .42h(|S|), where h = (−.74736892,1,−.25263108) is the normalized cross product of x(expit(2x)−.5) and the ones vector for x=(.1,1,3).

Both projections have slope 2. Symmetry and the two orthogonalities make the arm means, calibration scores and limiting small-unit risk score agree, so the wrong fit needs no population update in that limit. The intercept cross term vanishes. The slope Jacobian E[S²e(1−e)(Qr+Qt)] is .02161122 under truth and .03526622 under the wrong fit. Known assignment cancels regression error in the population augmented equation. Its derivative uses truth, while the reported inverse uses the fit. The reported/actual spread is .61280, giving 2Φ(1.96 × .61280)−1 = .77028. Using the true derivative restores .95000.

In `coverage.py` I used seed 381, 500 multinomial draws per size, the grouped solver in `coverage3.py`, known assignment and either the wrong table or fitted arm-by-cell means clipped at 1e-7. Columns below run from 1e-12 to 1 within each pair.

| n | Wrong coverage | Fitted coverage | Wrong bias | Fitted bias | RMS gap / spread, wrong and fitted |
|---|---|---|---|---|---|
| 6000 | .734, .736 | .954, .954 | .0030, .0027 | .0024, .0024 | .0133, .0000 |
| 24000 | .814, .812 | .946, .946 | .0008, .0007 | .0006, .0006 | .0130, .0000 |

This confirms the separate Jacobian issue at both units. Keep X392 separate, qualify the coverage claim and correct EC:2450 as well as the technical reference. The evidence does not warrant a unit-specific warning.

### 6. Major · The proposed identity gate rejects correct calculations

**§4 · plan.md:142 · test_score_assessment_tmle.py:687–690,706–740 · High confidence**

T8 currently tests the largest raw gap against 1e-8. All four extreme combinations fail on the trial. The difference gap of 4096 is only 1.61e-14 SE. Back-convert slopes and divide risk gaps by max(1,u²) for difference or max(1,u) for log. All four then pass and all four old errors still fail. Keep a separate small-risk check like finding 2.

**`gap.py`** uses the deterministic tight-bounds law.

```python
import numpy as np
from cleverly import effect_curves as ec
from tests.unit.test_score_assessment_tmle import six,TIGHT_BOUNDS,six_scores
f,D,d=six(TIGHT_BOUNDS)
for scale in ('difference','log_ratio'):
 for u in (1.,1e-10,1e10):
  s={k:u*x for k,x in six_scores(d).items()}
  p=ec._target_scores(f,D,list(s.values()),scale=scale,pair=(1.,0.)).pooled
  a=ec.score_assessment(f,D,s,scale=scale)
  b=ec._one_step_estimates(p.q_t,p.q_r,p.targeted_t,p.targeted_r,s,scale=scale,weights=D.weights)
  z=np.array([y for k in s for y in b[k].values()])[[0,1,2,4,5,6,3]]
  diff=abs(z-[e.psi for _,_,e in a.rows()])
  factor=max(1,u**(2 if scale=="difference" else 1))
  print(scale,u,"%.3g"%diff.max(),"%.3g"%max(diff*np.array([1/factor,1,u]*2+[1/factor])))
```

| Scale, u | Today raw | Today scaled | Trial raw | Trial scaled |
|---|---:|---:|---:|---:|
| Difference, 1 | 8.55e-15 | 8.55e-15 | 1.22e-15 | 1.22e-15 |
| Difference, 1e-10 | 3.37e9 | .337 | 7.63e-6 | 8.05e-16 |
| Difference, 1e10 | 8190 | 1.31 | 4100 | 1.87e-15 |
| Log, 1 | 4.53e-14 | 4.53e-14 | 3.77e-14 | 3.77e-14 |
| Log, 1e-10 | 7.4e9 | .74 | .00187 | 1.87e-13 |
| Log, 1e10 | 1.4 | 3.22 | 4.77e-7 | 8.84e-13 |

### 7. Major · The replay cannot decide the stated study stop

**§§2a.4, 5 · plan.md:115,151–165 · probes/third/study3_compare.py:7–19 · tests/studies/score_assessment_properties.py:73–164 · High confidence**

The comparator skips errors, counts coverage flips even in the bias group, and takes a minimum over estimates within a replicate. One matching estimate can hide six mismatches. It never computes the gated verdicts. The .006 maximum in a sample is no bound on unseen draws or newly reduced fits. The 1/84 flip is in the bias group.

I grouped committed property rows by exact cell and used comparison.csv’s reduced counts. For k hits in n draws and m reduced fits, I took the lower 99% Clopper–Pearson endpoint at k−m and upper at k+m. Against the [.92,.98] gate, paired gives [.939515,.960789] across seven rows, single [.941295,.957212] across three. No standardized absolute error was within 3e-6 of 1.959964. Recorded SE-ratio intervals span [.979334,1.032414] and [.974679,1.018729] against [.93,1.07]. The tightest bias headroom is .089619 SD after the confidence interval, versus .006 × 155/2000 = .000465 SD if that maximum holds.

No coverage reversal from the recorded reduced subset alone. SE ratios, bias and fit failures remain unbounded by this argument. Match every parameter by key, fail on missing fits and recompute the actual gates on replaced rows. Require evidence bounding the untouched rows or make the no-rerun conclusion conditional. The committed aggregate counts do not identify all affected seeds.

### 8. Minor · The assessment can hide the comparator’s support

**§§2a.2, 6 · EC:1902–1905,2770–2784 · High confidence**

With 20 high comparator rows among 1200, primary status is supported and compared status experimental in 3/3 seeds on both versions. This inherited mismatch matters when counting losses. Inspect all seven rows and combine both statuses for the documented worst label.

### 9. Minor · Several mutants test a different defect

**§4 · probes/third/mutants.sh:9–24 · probes/third/test_score_units.py:39–52,74–91 · High confidence**

The centre mutant leaves a contradictory centre and scales raw values. It does not isolate loss of anchored subtraction. The off-mass mutant changes z but keeps the repeated raw value. There is no swapped-map mutant in the script. T5 matches “constant” while the proposed message says “takes one value”. It never pins 16 versus 17 or the actual range boundaries. A build using 8 spacings passes the listed refusal examples and changes the contract. Test adjacent representable inputs on both columns and match the final message. The scale, intercept, curve, deciding, raw-risk and subtraction mutations target relevant paths. T3’s relative SE comparison cannot detect a common multiplier.

### Paired reproduction for findings 1–4 and 8

Run `all.py` once per tree. The helper captures the nuisance fit once per input so changing the external score cannot retrain a learner. The tolerance and mask experiments are temporary and restored after each call.

```python
import numpy as np, warnings
from cleverly import effect_curves as ec, _pooled_targeting as pt
from cleverly.inference.results import smooth_contrast, estimate_covariance
from tests.unit.test_score_silent_cells import frame, pattern, assess
warnings.simplefilter("ignore")
I,B="calibration[(intercept)]","calibration[S]"
def hold(d,scale="difference",**kw):
    calls=[]
    fn=ec.score_assessment
    ec.score_assessment=lambda *a,**k:calls.append((a,k))
    try: assess(d,scale,**kw)
    finally: ec.score_assessment=fn
    (f,D,_),k=calls[0]
    return lambda s,**z:fn(f,D,dict(S=s,**z),**k)

for v in (1e-5,.01):
    counts=np.zeros((2,3),int)
    for i in range(30):
        d=frame(pattern(240,0.,1.),seed=i)
        s=.15+.25*d.W.to_numpy()
        run=hold(d.assign(S=s),"log_ratio",cross_fit=True,n_folds=3)
        for j,tol in enumerate([1e-10,1e-9]):
            pt.TARGETING_SPAN_RTOL=tol
            try:
                a=run(s,Z=s+v)
                counts[j,int(a.status!="supported")]+=1
            except ec.DataError: counts[j,2]+=1
            finally: pt.TARGETING_SPAN_RTOL=1e-10
    print(v,counts.tolist())

s=pattern(1200,0.,1.)
for scale in ("difference","log_ratio"):
    zero=[0,0]
    same=0
    for i in range(5):
        d=frame(s,seed=i)
        run=hold(d,scale)
        for j,u in enumerate((1.,1e-20)):
            a=run(u*s,Z=-u*s)
            e=list(a.estimates.values())[-1]
            zero[j]+=int(e.plugin_std_error==0)
            if not i: print(scale,u,round(e.psi/u,5),round(e.plugin_std_error/u,5),e.support.label)
        off=d.index%10==0
        d.loc[off,"wt"]=0
        z=np.where(off,.5,s)
        assert np.array_equal(s[~off],z[~off])
        try:
            a=hold(d,scale,weights="wt")(s,Z=z)
            same+=int(list(a.estimates.values())[-1].plugin_std_error==0)
        except ec.DataError: pass
    print(zero,same)

for i in range(3):
    d=frame(s,seed=i)
    run=hold(d)
    a=run(d.W,Z=(d.index%60==0).astype(float))
    print(i,a.status,a.compared.status)
    for x in (s,1+1e-8*s,2**52+16*s,1.5*(2**52+16*s)):
        try:
            a=run(x)
            g=np.array([1.,x[0]])
            c=estimate_covariance(a.estimates,[I,B])
            e=smooth_contrast(a.estimates,lambda b:b@g,[I,B],n=len(s))
            print(*(round(float(y),6) for y in (a[B].psi*np.ptp(x),g@c@g,e.plugin_std_error)))
        except (ec.DataError,np.linalg.LinAlgError) as err: print(type(err).__name__)
for v in (2e-6,.01):
    flips=[0,0]
    for i in range(5):
        d=frame(pattern(600,0.,1.),seed=i)
        d.loc[300:,"wt"]=0
        s=.15+.25*d.W[:300]
        results=[]
        for j in (s.idxmin(),(s-.15).abs().idxmin()):
            r=d.loc[[j]+list(d.index.drop(j))].reset_index(drop=True)
            x=.15+.25*r.W
            run=hold(r,"log_ratio",weights="wt")
            orig=ec.arm_span_basis
            on=(r.wt.to_numpy()>0)[:,None]
            row=[]
            for mask in (False,True):
                if mask: ec.arm_span_basis=lambda t,b,k:orig(t*on,b*on,k)
                try:
                    a=run(x,Z=x+v)
                    row.append((int(a.span["rank"]),round(a[B].psi,5)))
                except ec.DataError: row.append(("fail",))
                finally: ec.arm_span_basis=orig
            results.append(row)
        if not i: print(v,results)
        for k in (0,1): flips[k]+=int(results[0][k][0]!=results[1][k][0])
    print(flips)
```

**Output grouped by scenario**. Counts are supported, experimental, failed.

| Input | Today | Trial |
|---|---|---|
| .00001, default / looser cut | 30/0/0, 30/0/0 | 28/1/1, 30/0/0 |
| .01, both cuts | 28/2/0 | 28/2/0 |
| Difference seed 0, point and SE divided by u, 1 → 1e-20 | −.54216 (.07941) → −.43776 (0) | −.54216 (.07941) → −.54216 (0) |
| Log seed 0, same | −.13554 (.01987) → 0 (0) | −.13554 (.01987) → 0 (0) |
| Zero SE counts at 1 and 1e-20, each scale | 0, 5 | 0, 5 |
| Duplicates returning zero SE, each scale | 0 | 5 |
| Primary / compared, seeds 0–2 | supported / experimental | supported / experimental |
| Rank flips at .000002, unmasked / masked | 0 / 0 | 1 / 0 |
| Rank flips at .01, unmasked / masked | 0 / 0 | 0 / 0 |

Seed 0 output for the line, in order of input, gives converted slope, contracted variance and default contrast SE.

```text
today                           trial
.107747 .001547 .039338         .107747 .001547 .039338
.000809 .000756 .027509         .107747 -.003906 .039127
0 .000768 .027705               DataError
0 .000780 .027921               .107747 -17179869184 789.688262
```

### No finding and limits

- **Feasibility.** On the exact six-cell law at 1e-12, 1 and 1e12 I get today’s ranks 3, 5, 2 and slopes −.356087, −.632916, 3.566982. Trial rank is 5 throughout, slopes agree with −.63291631 within 7e-12 using unrounded truth, and SEs are .681424, .681944, .679666. It recovers the required .276829 and 4.199898 absolute errors at the extremes to numerical precision. There is no additional gain target.
- **Premise.** For each fixed unit, subtracting arm constants and dividing by nonzero spread is invertible on the joint span. The log pair tends to (−z,z)/2 at zero and centred positive parts at infinity. Different units need not span the same space. At a null calibrated line the limiting risk pair equals the slope pair. On −2 through 2 and on 1200 Student-t(2) scores with seed 381, rank falls from 4 to 3 at 1e-12, fourth relative singular values 1.2e-13 and 1.06e-12. That is consistent with the numerical cut. With standardized intercept .4 and slope .7 both retain rank 5, including at level 1e12 and unit 1e12 separately. Qualify “every unit” by numerical independence.
- **Theory.** The coordinate map and both corrections to the decision are sound for fixed external scores, positive spread, nonsingular information, overlap including observation probabilities, bounded moments, stable nuisance limits and negligible solving error. For the common first-order curve require both nuisances consistent, product error little-o of n⁻¹ᐟ² and cross-fitting or empirical-process control. With wrong Q the empirical residual term can persist. With wrong assignment the population term can transmit an order n⁻¹ᐟ² targeting update. The best-constant remainder still applies to single risks.
- **Return path.** Mapping the curve and deciding coefficients together preserves the covariance transformation and offset. On 40 clusters with the reference outcome constant only at B=1, the trial intercept stays .163500 (.039997), df 18.99336, offset −.0000081365 at units 1 and 1e-12. Only the slope gets the constant-cell status. With that arm empty the intercept stays .163003 (.039550) and the slope is withheld. Four zero-mass clusters give zero excluded curve entries and slope df 34. Ten clusters give df 8 and critical value 2.306 at 95%, consistent with inference/delta.py:234–265. Fitted-line stopping is invariant on a fixed span.
- **Routes.** Public calls and the study helper converge at study.py:7769. Omitted cases include a nondefault multi-arm pair, continuous outcomes with and without declared bounds, known versus clipped mechanisms, and a comparator-only downgrade. Public settings reject repeats, bootstrap, jackknife and replicate refits, target weights, nonrelative stopping, nonpooled schemes and CV evaluation at study.py:5924–5942. Linearized replicates do not refit an axis. Direct EC calls bypass that settings guard. Failed pooled solves raise at _pooled_targeting.py:265–281. No other production caller surfaced. The study also uses the auxiliary for its plug-in control. No new stored score field is required.
- **Limits.** I did not run a suite, a registered study, the mutant harness or an exhaustive replay. I did not independently verify every pickle, replicate design, zero-mass fold or direct unsupported setting. The coverage simulation used grouped equations, without the library’s finite-sample leverage correction. No required score-study table was missing. Sparse-checkout omissions such as adaptive_iptw/property-replicates.parquet prevented a general audit of unrelated studies.

### Commands and tools

- PowerShell with `git -C plans rev-parse HEAD`, `git -C tmle rev-parse HEAD`, `git -C tmle ls-files -t`, `rg`, `Get-Content`, `Select-Object`, `Select-String`, `Import-Csv`, `Group-Object`, `Get-ChildItem`, `Get-Process`, `Test-Path`, `New-Item`, `Copy-Item`, `Push-Location`, `git apply` in the scratch copy, `Pop-Location` and `Set-Content`.
- `env/Scripts/python.exe` with bytecode disabled, one BLAS thread and the selected source tree first. Scratch scripts used were `common.py`, `both.py`, `worker.py`, `contrast.py`, `level.py`, `zero.py`, `ordinary.py`, `pair.py`, `rank.py`, `tiny.py`, `mirror.py`, `loss.py`, `law.py`, `coverage.py`, `study.py`, `edge.py`, `routes.py`, `spectrum.py`, `pad.py`, `pad2.py`, `check.py`, `all.py`, `t8.py` and `gap.py`. The trial ran the two parts of `all.py` separately. Numerical tools were NumPy, SciPy, pandas and the library’s fixture helpers.
