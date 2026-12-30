X352 independent review of the plan

# Verdict — revise before implementation

**3 blockers · 5 majors · 2 minors**

The proposed interval is feasible, and the repair of the supported indirect mediation ratio is worth pursuing. I would retain the skew-widened t and reopen the added-variance rule, its interface with the existing library, and the evidence required to close the row.

## Blockers

### B1. Ordering by the unbounded mechanism can remove the entire repair

**Section 2, added variance. Section 4, T9. Confidence high.**

Consider a registry comparing a targeted treatment policy with no treatment. The mechanism is bounded below at .01. There are three strata.

| Stratum | Rows | Treatment chance | Policy treatment chance | Treated risk |
|---|---:|---:|---:|---:|
| A | 4,000 | .009 | 1 | .05 |
| B | 2,000 | .002 | .25 | .50 |
| C | 14,000 | .5 | 0 | immaterial |

Untreated risk is .2 everywhere. The true RR is .8875. Use a pooled initial prediction for treated outcomes. Consider fixed treatment counts of 36 and 4 in A and B, respectively. A has no treated events. B has both outcomes.

The bounded order puts A first. The proposed order puts B first, because `.25/.002 > 1/.009`. B immediately spoils every weight cut. The initial prediction ties, so that cut cannot recover A either.

My calculation using X334's `group_reach` gave the following upper limits.

| Treated events in B | Estimated RR | Proposed order | Bounded order |
|---:|---:|---:|---:|
| 1 | .80625 | .82607 | .92860 |
| 2 | .83750 | .85631 | .94551 |
| 3 | .86875 | .88698 | .97872 |

All three proposed intervals miss. All three bounded-order intervals cover.

For the middle row, the proposed reach is zero and the added variance is zero. The bounded reach is .11629 and the added variance is .003465.

Conditional on these treatment counts, the event of zero treated events in A and mixed outcomes in B has probability

\[
.95^{36}(1-2(.5)^4)=.13806.
\]

This is a constructed influence-curve calculation with the other cells held near expectation. It is not an unconditional package coverage estimate. The setting is plausible for a treatment rarely used in two eligibility strata.

I also checked an empty-cell version using the same .5 fallback as X334's bounded-chance probe. With 100 and 8,000 rows, treatment chances .004 and .00025, and policy probabilities 1 and .075, the proposed lower limit was **1.04775** for a truth of **1.04025**. The bounded-order limit was **1.02673**. The empty-first-cell and exactly-two-mixed-followers event has probability .09066 under independent allocation.

**Smallest fix:** take the maximum reach over both orders, retaining the same credit and adding the group only once. Test reversals in both directions, including stochastic gaps, empty cells, and a bound that actually acts. Repeat the feasibility comparison with that rule.

### B2. The shared group loses an empty last-node level when another shared level has followers

**Section 2, several nodes. Section 3.1. Confidence high.**

The fallback for no shared followers is too narrow. It activates only when the entire shared group has none.

Consider two visits, 10,000 independent people, and common treatment at visit one with mechanism .5. At visit two:

| Baseline stratum | Rows | Policies | Relevant outcome risks |
|---|---:|---|---|
| Rare shared | 200 | Both treat | True .80, empty-cell prediction .02 |
| Ordinary shared | 2,000 | Both do not treat | .02 |
| Deciding | 7,800 | Treat versus do not treat | .10 versus .02 |

At visit two the treatment chance in the rare stratum is .01. Elsewhere it is .5. Of the 100 rare-stratum first-visit followers, none receives the required second treatment. This happens with probability `.99**100 = .3660`.

Take ordinary shared followers with 10 events out of 500, and deciding followers with 195 and 39 events out of 1,950 per arm.

The pooled shared group sees both outcomes. The rare shared level contributes no follower, no full weight and no prediction cut. Its entire mass disappears.

My two-node hand calculation gave:

| Quantity | Value |
|---|---:|
| Estimated means | .0824, .0200 |
| True means | .0980, .0356 |
| Estimated RR | 4.1200 |
| True RR | 2.75281 |
| Log SE | .14727 |
| Acceleration | −.01615 |
| Skew-widened lower limit | **3.01689** |
| Omitted shared-level reach at zero followers | .75728 |

The example deliberately uses large extrapolation error to expose the failure. The rare treatment and high-risk subgroup are plausible. There are thousands of deciding followers, and the observed shared group itself has ten events.

The plan acknowledges empty paths generally. This is a specific, recoverable loss of information introduced by pooling. A discrete last-node calculation already knows the missing mass.

**Smallest fix:** retain the pooled follow-up group for early events, and also evaluate discrete shared last-node cuts using the at-risk masses, including empty levels. Combine overlapping candidate reaches without counting the same shared uncertainty twice. Add a regression case with one empty shared level beside a populated shared level.

### B3. The slopes specified at the implementation boundary have incompatible signs

**Section 2 and section 3.1–3.3. `inference/results.py:2054–2055`. Confidence high.**

The theory defines the mass as

\[
|\ell_1p_1-\ell_0p_0|
\]

with positive reciprocal slopes for an ordinary RR. Section 3 directs the implementation to pass the existing `ratio_contrast` variable `slopes`. That variable already negates its second entry.

For two means of .2 and .1, with a shared level having probability .8:

| Calculation | Mass |
|---|---:|
| Theory | `abs(5*.8 - 10*.8) = 4` |
| Literal implementation | `abs(5*.8 - (-10)*.8) = 12` |

The resulting squared reach is nine times as large before credit.

At identical means of .2 and identical policies, the theory gives zero. The literal implementation gives 8. This can add uncertainty to a contrast that the plan explicitly requires to remain a point.

The same ambiguity affects smooth gradients, survival complements, decreasing transforms and the signed contributions entering the multi-node credit. These are ordinary inputs.

**Smallest fix:** define the helper using **signed gradient coefficients** throughout. Its mass is `abs(b1*p1 + b0*p0)`. A difference supplies `(1,-1)`. Derive the early-node signed contributions and shared mass from that convention, and test all three interfaces against a common numerical oracle.

## Majors

### M1. The multi-node package evidence measures a different variance calculation

**Section 2a.1. `evidence/ratio_nodes_package.py:23–26`, `ratio_nodes_search.py:18–42`, `nodes.py:35–48`. Confidence high.**

The `two_stochastic` example is the strongest evidence for the credit factor. Its reported coverage changes from .8255 to .9990.

However, the package probe extracts the two means and the existing ratio variance, then passes path counts and outcome counts to `parts`. That function reconstructs:

- Outcome predictions from path event proportions.
- Residual squares from binomial cell counts.
- Treatment chances from marginal sample proportions.
- Credit from terminal path weights.

It omits the fitted sequential-regression residuals required by section 2. The package fit itself includes noise covariates and polynomial learners. Its sequential predictions need not equal those reconstructed quantities.

A simple witness is a path with 100 observations and ten events. Its reconstructed residual sum of squares is 9. If the fitted predictions are .2 for events and .05 for non-events, the actual sum is 6.625. Earlier-node residuals can change it again. The factor and credit need those actual contributions.

There is an additional reproducibility problem. `ratio_nodes_search.py` imports an X334 file under `evidence-review/`, outside the specified evidence checkout. I did not open that file.

**Smallest fix:** capture the exact fitted node predictions, mechanisms, follower masks and residual increments in a short package probe. Compare the reconstructed and actual added variances on the same draws. Make the reference calculation self-contained within the permitted evidence.

### M2. Repeated-split transform equivalence is incompatible with the existing median rule

**Section 3.3 and 3.6, T8. `inference/results.py:1516–1533`, `influence.py:5171,5496–5532`. Confidence high.**

The library transforms each split **before** taking its median and calculating the split displacement. Section 3 also promises that carrying a private variance through an untransformed contrast and transforming later gives the same answer.

Those operations do not commute.

For three split estimates `.8, 1, 1.2`, each with variance `.01`, I called the library's `_median_adjusted_variance`.

| Operation | Variance |
|---|---:|
| Combine on original scale | .05000000 |
| Transform each split to log, then combine | .04018559 |

The derivative at the median is 1, so transforming the combined variance afterwards still gives .05.

A separately aggregated hidden variance has the same problem. In general, the median of two sums cannot be recovered from their separate medians.

There is also a smaller numerical distinction for one split. My package fit gave these standard errors in hexadecimal:

```text
ratio()                 0x1.b03221a7293b9p-8
contrast(scale=ratio)   0x1.b03221a7293bfp-8
contrast(transform=log) 0x1.b03221a7293bfp-8
```

The confidence limits happened to round identically. The standard errors were six floating-point steps apart.

**Smallest fix:** perform the transformation and combine the complete variance within each split. Retain split records if later transformation of a median must be supported. Restrict bitwise assertions to routes sharing the same arithmetic, and use a tight tolerance for independently formed gradients.

### M3. The evidence for leaving disjoint arms alone misses an important ordinary regime

**Section 2, static arms. Section 9.2. `evidence/static_arms.py`. Confidence high.**

The reported .9347 minimum over the stated grid is credible. The grid stops at risk .9 and omits highly unequal allocation with two high risks.

Consider 50 treated and 4,000 controls, risks .90 and .98. Both arms expect at least five outcomes of each kind. There are no covariates, hidden strata, shared rows or fitted treatment-model problems.

I summed the independent binomial probabilities, conditioning on both arms showing both outcomes as the plan does.

| Interval | Coverage |
|---|---:|
| Current log Wald | **.88947** |
| Log Wald with a conservative t and small-arm adjustment | .88995 |
| Proposed skew-widened t | .96831 |

The current interval misses .10712 on one side alone. This can arise when comparing survival or treatment success with a small exposed cohort.

The mechanism is ordinary binomial skewness near one. It is distinct from the sparse covariate-stratum problem identified in section 9.

**Smallest fix:** expand the exact grid through .95, .98 and .99, include more unequal allocation, and report the resulting exception. Keeping disjoint arms unchanged remains a defensible scope decision. The present numerical justification is too broad.

### M4. The attributable-fraction and sensitivity routes need a separately defined record

**Section 2, attributable effects. Section 3.3–3.4. `targets/builtin.py:651–689`, `sensitivity/_tilt_targeting.py:720–789,850–868`. Confidence high.**

The PAF derivative in section 2 is correct. The missing specification concerns the actual observed-mean component and its residual credit.

`ey_obs` has the observed-outcome curve. It is not generally the same sample estimator as a policy mean constructed from fitted treatment chances and targeted regressions. In particular, its curve includes contributions from the natural treatment distribution.

For a row with treatment probability .02, bounded to .05, the natural-course loading from a literal raw-policy/ bounded-mechanism calculation is `.02/.05 = .4`. The observed-outcome residual has loading 1. Using .4 credits only .16 of its squared residual.

The plan does not say whether to use the raw, bounded or actual observed-mean loading in this case.

The sensitivity route creates another problem. Its `finish` presently copies the reported skew flag, but the tilted estimate recomputes `whole`, `base` and their curves. Copying an existing added variance as section 3.4 suggests would preserve the old slopes and credit. For example, changing observed risk from .1 to .2 halves the PAF derivative with respect to the reference mean and quarters its squared contribution.

`paf.py` uses within-stratum sample outcome residuals. Its primary study law adds a part in only .001 of fits, so it has very little power to expose incorrect record construction.

**Smallest fix:** define a natural-course record from the actual observed estimator, including its residual coefficient, missingness handling and weights. Recompute the PAF/PAR part inside each tilted or fold-local report. Add a bound-active fit and a tilt with a changed hidden part.

### M5. The study's joint pass probability and stopping rule are insufficiently established

**Sections 2a.4, 5, 8. `evidence/size.py`. Confidence high.**

The stated probability of at least .99 for all gates is unsupported by that script.

It omits, among other things:

- The mean-length ceilings for `large` and `two_ways`.
- The static indirect-difference gates.
- The incremental indirect and total gates.
- Separate coverage and tail gates for `par`.
- Some of the required control comparisons.

It also treats pilot probabilities as known. The primary incremental example has just 1,000 pilot fits. Its direct-effect control is .903, and the repaired result is rounded to 1.000. Neither figure determines the probability of passing a fresh study exactly.

The gate for `two_stochastic` cannot distinguish the stated final rule from the credit-only alternative. Both covered .9990 in the pilot. T9 can distinguish their arithmetic, but the planned study supplies no comparable statistical evidence for the sum of node standard errors.

Finally, section 2a.4 does not explicitly dispose of red indirect-difference, incremental indirect, incremental total, or failed control gates. The implementation could reach the end of the study with an unresolved verdict.

**Smallest fix:** enumerate every gate and its red disposition in one table. Compute the joint assurance using all of them, including length distributions and pilot uncertainty. Add a multi-node law where summing as SEs matters empirically. Run the revised bounded-order and shared-level challenges before implementation.

## Minors

### m1. The decreasing-transform statistic has the wrong sign under the proposed edit

**Section 3.4, T7. `inference/influence.py:3130–3132`. Confidence high.**

Replacing `psi` with `inference_value` fixes an ordinary log ratio. It reverses the reported-scale sign for a decreasing transform.

For `f(x)=-x`, estimate .8 and null .5, the inference-scale comparison is `-.8 < -.5`. T7 requires a positive statistic.

**Smallest fix:** determine the sign from the reported estimate and reported null, or explicitly reverse the comparison for a decreasing transform. Continue inverting the interval on its inference scale.

### m2. The pilot uses two different meanings of interval length

**Section 5. `evidence/pilot.py:67–76`. Confidence high.**

The reported length over Wald uses the width on the log scale divided by `2*z*sd`. The hidden-side ratio over nothing added uses the ratio of standard errors.

These agree with corresponding log-width comparisons under the appropriate common reference. They do not generally equal ratios of reported RR interval lengths after exponentiation.

For symmetric log half-widths .5 and 1, the log-width ratio is 2. The reported-width ratio is `sinh(1)/sinh(.5) = 2.2553`.

**Smallest fix:** specify log-width in the gates, or recompute the pilot and size calculations using reported widths. Use the actual reference quantile for comparisons with today's interval.

---

## What I checked and found sound

| Check | Result |
|---|---|
| Basic feasibility | **No finding.** A fresh TMLE fit with a constant deciding side reproduced the intended repair. |
| Log-ratio Taylor expansion | **No finding** for the quadratic bias bound with centered first-order errors and finite variances. |
| Skew-widened t formula | **No finding** for the signs, containment of the corresponding symmetric interval, and inversion with a fixed added variance. |
| Grouping by unscaled policy gap | **No finding.** It preserves the distinction between a deciding side and shared mass. |
| Signed path decomposition | **No finding** in the algebra when slopes are consistently signed and the path products use the same mechanisms. |
| Multi-node credit | **No finding** in the inequality that total credited squares cannot exceed the squared combined residual. |
| Adding node SEs | **No finding** as a conservative dependence allowance. The empirical necessity remains insufficiently tested. |
| PAF and PAR slopes | **No finding** in the identity-scale derivatives. PAF reverses acceleration relative to the log ratio and multiplies its variance by \(r^2\). |
| Static mediation effects | **No finding** in the block pairing. The indirect effect shares treated rows, while direct and total use different outcome arms. |
| Incremental mediation | **No finding** in the three effect orientations or in taking the final outcome weights from the weighted targeting pass. |
| Gate thresholds | **No finding.** The stated 3,724 coverage successes and 193 one-sided misses are consistent with the given binomial construction. |

### Independent feasibility fit

I fitted 4,000 observations with a 5% deciding stratum, 20 treated observations there and no treated events there. The true RR under equal deciding risks is 1.

| Result | Value |
|---|---:|
| Estimate | 1.02631572 |
| Current interval | [1.01309, 1.03971] |
| Current log SE | .00659478 |
| Hand-computed reach | .04432459 |
| Prototype repaired interval | **[.97894, 1.08230]** |

The existing interval misses and the repaired interval covers.

I also ran one draw each of the supplied static and incremental mediation probes. The static draw read `supported`, missed under today's interval and the unaugmented skew interval, and covered with the added part. The incremental draw returned all three supported effects. Its 33 recorded outcome tilts were consistent with three blocks over eleven passes.

### Unchanged arithmetic

On the same fit I compared disjoint static arms using the existing library and independently rebuilt the confidence limits using its actual reference df and margin.

| Route | Existing interval | Bitwise equality |
|---|---|---|
| RR | [.7874917321961145, 1.2055689149769977] | Yes |
| OR | [.7443831127352822, 1.2596888071010857] | Yes |

Both used `interval_scale="log"` and approximately 399 reference df. A plain normal reconstruction failed equality, which is relevant to T2.

### Routes requiring explicit test coverage

Beyond the table in section 2a.2, I would identify these separately in the route inventory:

- Incremental mediation block comparisons through `MediationResult.ratio()`, including comparisons across two incremental interventions. The fitted incremental effects have no ratio scale, but the public block-ratio method remains callable.
- The discrete-time shared-level case where one shared level is empty and another populated.
- Fold-local and tilted natural-course records with bounded treatment probabilities.
- Different gradient signs in arbitrary smooth functions, including sums and decreasing transforms.
- The other `smooth_contrast` callers in `longitudinal/blip.py`, `longitudinal/structural.py`, `estimators/atmle_result.py` and `survival/result.py`. These need an explicit exclusion or inclusion check based on the input types and records.
- Transformation of an already-combined repeated estimate, distinguished from transformation within each split.

## What I could not check

- There is no implementation of the proposed change. I could verify baseline arithmetic and emulate selected changes, but could not perform a genuine before-and-after implementation comparison.
- I did not run suites, studies, broad simulation searches or the registered-study audit.
- I did not independently reproduce the reported thousands of laws, coverage rates or runtime budget.
- I could not inspect the X334 `evidence-review` module imported by the multi-node search within the permitted file set.
- The constructed order and multi-node witnesses are conditional influence-curve calculations. Their reported probabilities describe specified events, not measured unconditional package coverage.
- I did not validate citations in excluded review files or open any review or progress file.

## Commits reviewed

| Repository | Commit |
|---|---|
| `cleverly-tmle` | `581e1a3acf893c2df80c077c036cae12568ee152` |
| `cleverly-beta-plans` | `2be7195bf130112d5e41e33edb724c2e1b5a61d5` |

I verified the library HEAD and checked that the selected plan paths matched the specified commit. I used X352 rev 7 and X334 rev 9.

## Commands and tools

One persistent Bash shell, with Python, Git and ordinary shell utilities. **No app, connector or `gh` was used.** No pushes, posts or library changes. Temporary scripts and downloaded dependencies were confined to `/dev/shm`.

The following is the short-form command record. Repeated reads are consolidated by file and range, and the probe bodies follow separately.

```bash
cd /dev/shm
HISTFILE=/dev/null bash --norc -i
stty -echo
export TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1
export GIT_TERMINAL_PROMPT=0 OPENBLAS_NUM_THREADS=1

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
git checkout -q 2be7195bf130112d5e41e33edb724c2e1b5a61d5 -- \
  rows/X352/plan.md rows/X352/scope.md rows/X352/evidence \
  rows/X334/plan.md rows/X334/evidence
cd rows/X352

wc -l plan.md scope.md
ls evidence
grep -n '^#' plan.md ../X334/plan.md
cat scope.md
sed -n '1,321p' plan.md
sed -n '37,110p' ../X334/plan.md
head -80 ../X334/evidence/hidden_variance.py
head -26 ../X334/evidence/bounded_chance.py

grep -A16 '^dependencies' /dev/shm/tmle/pyproject.toml
export PYTHONPATH=/dev/shm/tmle/src
python -c 'import cleverly'
python -c 'import sklearn,pandas;print(sklearn.__version__)'
python -m pip install -q --disable-pip-version-check \
  --no-cache-dir --target /dev/shm/deps --no-deps \
  narwhals 'scikit-learn>=1.8' cloudpickle >/dev/shm/log 2>&1
cat /dev/shm/log
ls /dev/shm/deps
export PYTHONPATH=$PYTHONPATH:/dev/shm/deps:/dev/shm/plans/rows/X334/evidence
python -c 'import cleverly,sklearn;print(sklearn.__version__)'

head -105 evidence/pilot.py
head -58 evidence/search.py
head -58 evidence/ratio_nodes_search.py
head -30 evidence/ratio_nodes_package.py
head -55 evidence/static_arms.py
head -44 evidence/mediation.py
head -32 evidence/mediation_incremental.py
head -26 evidence/paf.py
sed -n '30,50p' evidence/nodes.py
cat evidence/size.py evidence/size.txt evidence/static_arms.txt
head -12 evidence/mediation.txt
head -5 evidence/mediation_incremental.txt
head -4 evidence/paf.txt evidence/ratio_nodes_package.txt
grep -nE 'natural|large|two_ways' evidence/pilot.txt
grep -nE 'def |group|reach|pred|slope|variance|median|interval' \
  evidence/{search_read,mediation,mediation_incremental,paf,nodes,static_sparse}.py

L=/dev/shm/tmle/src/cleverly
find "$L" -name results.py -o -name influence.py
grep -nE 'ratio_contrast\(|smooth_contrast\(' $(find "$L" -name '*.py')
sed -n '1042,1173p;1211,1237p;1281,1389p;1484,1535p;1923,2080p' \
  "$L/inference/results.py"
sed -n '2765,2814p;2895,2928p;2981,3008p;3084,3139p;3193,3297p;5171,5185p;5496,5576p' \
  "$L/inference/influence.py"
sed -n '98,152p;234,267p;453,487p' "$L/inference/delta.py"
sed -n '651,705p' "$L/targets/builtin.py"
sed -n '1300,1355p' "$L/estimators/base.py"
sed -n '170,182p;564,661p;1185,1246p;1350,1446p' \
  "$L/estimators/mediation.py"
sed -n '292,300p;1010,1077p;1085,1154p;1174,1233p' \
  "$L/estimators/_mediation_targeting.py"
sed -n '720,791p;850,900p' "$L/sensitivity/_tilt_targeting.py"
grep -nE 'def |skew|slope|reference|variance|paf|par|h_y|solve_tilt|offset|targeted|bound' \
  "$L"/inference/{results,influence,delta,node_variance}.py \
  "$L"/estimators/{base,mediation,_mediation_targeting,iptw}.py \
  "$L"/sensitivity/_tilt_targeting.py "$L"/targets/builtin.py
grep -B20 'return smooth_contrast' \
  "$L"/longitudinal/{blip,structural}.py \
  "$L"/estimators/atmle_result.py "$L"/survival/result.py

# Probe creation, variants, and execution
cat > /dev/shm/order.py <<'PY'
# Order probe below
PY
python /dev/shm/order.py
# sed substitutions changed stratum counts, gaps, risks and allocations
# to produce b.py, c.py and d.py as described below.
python /dev/shm/b.py
python /dev/shm/c.py
python /dev/shm/d.py
cat /dev/shm/c.py
cat > /dev/shm/fit.py <<'PY'
# Fit probe below
PY
python /dev/shm/fit.py
sed -i 's/\.p_value/.pvalue/' /dev/shm/fit.py
python -W ignore /dev/shm/fit.py
# Added the margin and reference-df reconstruction below.
python -W ignore /dev/shm/fit.py
cat > /dev/shm/n.py <<'PY'
# Two-node probe below
PY
python /dev/shm/n.py
PYTHONPATH=evidence:$PYTHONPATH python - <<'PY'
# Static exact, mediation and median probes below
PY
python - <<'PY'
# Direct binomial and gate calculations below
PY

git -C /dev/shm/tmle rev-parse HEAD
git -C /dev/shm/tmle status --short -uno
git diff --cached --quiet 2be7195bf130112d5e41e33edb724c2e1b5a61d5 \
  -- plan.md scope.md evidence ../X334/plan.md ../X334/evidence
echo $?
git -C /dev/shm/plans log -1 --format=%H 2be7195b
exit
```

The shell environment initially lacked `narwhals`. The dependency download also supplied scikit-learn 1.10.0 in the temporary import path. The pre-existing version was 1.8.0.

## Probe scripts, short form

### 1. Bounded-order reversal

```python
import numpy as np
from scipy.stats import t, binom
from hidden_variance import group_reach, Z

def probe(sizes, chances, policy, counts, events,
          fitted, initial, upper=True):
    n = sum(sizes)
    g = np.repeat(chances, sizes)
    G = g.clip(.01)
    p = np.repeat(policy, sizes)
    A = np.zeros(n, bool)
    y = (np.arange(n) % 5 == 0).astype(float)
    for j, m, b in zip(np.cumsum([0]+sizes[:-1]), counts, events):
        A[j:j+m] = True
        y[j:j+m] = np.arange(m) < b
    q = np.repeat(fitted, sizes)
    u = p*q + (1-p)*.2
    r = u.mean()
    I = (u-r + A*p/G*(y-q)
         + (~A)*(1-p)/(1-G)*(y-.2))/r
    I -= (~A)/(1-G)*(y-.2)/.2
    B = I-I.mean()
    s = I.std()/np.sqrt(n)
    df = max(5, 2/((B**4).sum()/(B@B)**2-1/n))
    a = (B**3).sum()/6/(B@B)**1.5
    for order in (g, G):
        R = group_reach(p/r, G, np.where(A,y,np.nan), n,
                        Q=np.full(n, initial), free=order)
        V = np.sum((A*p/G*(y-q)/r)**2)/n**2
        h = max(0, (R/Z)**2-V)
        sign = 1 if upper else -1
        k = t.ppf(.975,df)+max(0,sign*a*8.683)
        print(R,V,h,r/.2,
              np.exp(np.log(r/.2)+sign*np.sqrt(s*s+h)*k))

for b in (1,2,3):
    probe([4000,2000,14000], [.009,.002,.5],
          [1,.25,0], [36,4,7000], [0,b,0],
          [0,b/4,0], .1)

# Additional order checks with the second chance .001 and .003,
# policy probability .2 and treated risk .5 in that stratum.
for g in (.001,.003):
    probe([4000,2000,14000], [.009,g,.5],
          [1,.2,0], [36,int(2000*g),7000],
          [0,int(1000*g),0], [0,.5,0], .1)

probe([200,4000,15800], [.006,.0005,.5],
      [1,.1,0], [0,2,7900], [0,1,0], [.5]*3, .5, False)
probe([100,8000,11900], [.004,.00025,.5],
      [1,.075,0], [0,2,5950], [0,1,0], [.5]*3, .5, False)
print(.95**36*(1-2*.5**4))
print(.996**100*binom.pmf(2,8000,.00025)*.5)
```

### 2. Independent TMLE fit, interval repair and unchanged controls

```python
import numpy as np, pandas as pd
from dataclasses import replace
from sklearn.linear_model import LogisticRegression as LR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.interventions import Static, Rule
from cleverly.inference.results import transform_estimate
from cleverly.inference.delta import Transform, wald_ci

def rule(W):
    return 1-np.asarray(W["S"])

cells = [[0,0,0],[0,0,1],[0,1,0],[0,1,1],
         [1,0,0],[1,0,1],[1,1,0]]
S,A,Y = np.repeat(cells,[2736,684,304,76,162,18,20],0).T
model = make_pipeline(PolynomialFeatures(2,interaction_only=True),
                      LR(C=1e6,max_iter=500,tol=1e-10))
r = TMLE(outcome_learner=model, treatment_learner=LR(),
         cross_fit=False, simultaneous=False, estimands=None,
         random_state=0, interventions=[
             Static(1),Static(0),Rule(rule,name="r",rule_kind="known")
         ]).fit(pd.DataFrame(dict(A=A,Y=Y,S=S)),
                outcome="Y",treatment="A",covariates=["S"]).single()
x,y,z = ["ey_regime["+a+"]" for a in ["r","always 1","always 0"]]
e = r.ratio(x,y)
R = .05*(1-.025**(1/20))/r.estimates[y].psi
f = replace(e,psi=e.log_psi,scale="difference",log_psi=None,
            skew_interval=True,variance=e._default_variance()
            +(R/1.959964)**2)
print(e.psi,e.ci,e.std_error,e.support.label,R,np.exp(f.ci))

for k in ["rr","or"]:
    d = r.ratio(y,z,kind=k)
    rebuilt = np.exp(wald_ci(d.log_psi,d.std_error,.05,
                     df=d._test_df(),margin=d.residual_margin))
    print(k,d.ci,d.interval_scale,d.wald_test().pvalue,
          np.array_equal(d.ci,rebuilt))

print(e.std_error.hex())
for kw in [dict(scale="ratio"),dict(transform=Transform.log()),{}]:
    d = r.contrast(lambda p:p[0]/p[1],[x,y],
        gradient=lambda p:np.array([1/p[1],-p[0]/p[1]**2]),**kw)
    if not kw:
        d = transform_estimate(d,Transform.log())
    print(d.std_error.hex(),d.ci)
```

### 3. Empty shared level over two nodes

```python
import numpy as np
from scipy.stats import t
N = 10000
p,r = .0824,.02
I = []
for n,u,v,m,b,k,c in [
    (200,.02,.02,0,0,0,0),
    (2000,.02,.02,500,10,500,10),
    (7800,.10,.02,1950,195,1950,39)]:
    x = np.full(n,u/p-v/r)
    x[:m] += 4*((np.arange(m)<b)-u)/p
    j = 0 if u==v else m
    x[j:j+k] -= 4*((np.arange(k)<c)-v)/r
    I.extend(x)
x = np.array(I)
s = np.linalg.norm(x)/N
a = sum(x**3)/6/(x@x)**1.5
df = 2/(sum(x**4)/(x@x)**2-1/N)
print(s,a,df,p/r,(p+.0156)/(r+.0156),
      p/r*np.exp(-s*(t.ppf(.975,df)+max(0,-a*8.683))),
      .99**100,.02*(1/r-1/p))
```

### 4. Static-arm exact coverage

```python
import numpy as np
from scipy.stats import binom,norm,t
from static_arms import one

for n in [12,20,30,50,100,200]:
    print(n,one(n,4000,5/n,.2,False)[:4])
for n in [12,30,50,100,200]:
    print(n,one(n,4000,1-5/n,.98,False)[:4])

# Independent summation for the reported example.
x = np.arange(1,50)[:,None]
y = np.arange(1,4000)
p,q = x/50,y/4000
w = binom.pmf(x,50,.9)*binom.pmf(y,4000,.98)
for z in (norm.ppf(.975),t.ppf(.975,49)*np.sqrt(50/49)):
    ok = abs(np.log(p/q*.98/.9)) <= z*np.sqrt(
        (1/p-1)/50+(1/q-1)/4000)
    print((w*ok).sum()/w.sum())
```

### 5. Mediation, repeated estimates and gate arithmetic

```python
import numpy as np
import mediation as m, mediation_incremental as mi
from cleverly.inference.influence import _median_adjusted_variance as var
from scipy.stats import binom

k = list(m.LAWS)[3]
print(m.one((k,0)))
print(mi.one((k,0)))
y = m.SEEN[-1][0]
B = [b for b in m.SEEN if np.array_equal(b[0],y)]
print(len(B),[np.ptp(a[2]-b[2])
              for a,b in zip(B[:3],B[-3:])])

x = np.array([.8,1,1.2])
v = np.full(3,.01)
print(var(x,v),var(np.log(x),v/x**2))

print(binom.sf(193,4000,.0348))
k = np.arange(4001)
d = k/4000
for probability,margin in [(.0372-.0085,.015),
                           (.0573-.0205,.02)]:
    h = k[d-2.575829*np.sqrt(d*(1-d)/4000)>margin].min()
    print(h,binom.sf(h-1,4000,probability))
```

The earliest useful stopping point is **before library implementation**, after resolving B1–B3 and rerunning short fitted-record probes. The current evidence establishes that the method can help. It does not yet establish that the specified implementation will deliver the measured repair across the promised routes.