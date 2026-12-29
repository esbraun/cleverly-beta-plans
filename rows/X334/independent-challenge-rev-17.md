# Amend

**1 blocker · 6 major · 1 minor**

Reviewed the rev 17 amendment at `dfa1662b` against `be19e73c`. Package runs use `d68f6ab2` with the proposed decisions simulated. Plan references are relative to `rows/X334`.

## Blocker · A contrast of a repeated contrast can still raise

§3.7 and T14, plan.md:422–425,451. High confidence under the specified constructor change.

The T14 pair combines cleanly at the first median. Now ask for twice that contrast. src/cleverly/longitudinal/estimator.py:2758–2769,2931–2959 reads each split again. src/cleverly/inference/results.py:1642–1654 returns the draw when status agrees, 1408–1416 combines the **shown** input reasons into a new ordinary support, and 1759–1766 takes another median. The derived estimate has no components or flag of its own to strip. Its two base records already differ. The equality guard at inference/influence.py:6026–6032 correctly refuses them. Both inputs were experimental already.

Feed clean parent records into derived support composition before the second median, then propagate any applicable report warning separately. Keep the guard. Simulating that change on the same draws gives one experimental result, −.675867, instead of an exception. Add this public call to T14.

`derived.py`

```python
from dataclasses import replace
from tests.studies import canonical_hazard_time_varying_multinode as h
from cleverly._support import experimental_for
d,_=h.draw_from_seed("multinode",2000,73103)
r=h.LTMLE(h.regimens(),reference=h.REFERENCE,n_folds=2,repeats=2,
    simultaneous=False,survival_model="hazard",targeting=h.ALGORITHM,
    tol=h.TOL,random_state=0,**h.learners("both_correct")).fit(d,**h.law.LAW.columns())
k=h.contrast_name("policy",3)
def stamp(draw):
    e=draw.estimates[k]
    f=e.std_error/e.variance**.5
    print(round(f,5),e.support.label)
    if f>1.3000000013:
        e=replace(e,support=experimental_for(e.support,"Flagged."))
    return replace(draw,estimates={**draw.estimates,k:e})
for x in (replace(r,repeats=tuple(map(stamp,r.repeats))),r):
    try:
        y=x.contrast(lambda v:2*v[0],[k],name="double")
        print(y.support.label,round(y.psi,6),y.components)
    except ValueError as err: print(str(err))
```

```text
1.21749 experimental
1.34696 experimental
double carries different support records across repeats; a median over draws estimates one configuration, and combining two would label the median with one draw's evidence
experimental -0.675867 None
```

## Major 1 · The comparison assigns a package label to simulated intervals

§§2a.3 and 7, plan.md:331–350,628–631. High confidence.

The 4,069/22,118 MOVER failures are described as `supported`. evidence/flag_search.py:69–92,115–148 computes candidate endpoints on usable draws. It never asks the package for support. It also compares all usable draws for MOVER with a selected subset for the 17/20,773 figure. The documented 99.2% omits the 10% retention cutoff, first-stage usability screen and selective redraw. On the fix grid a different F can trigger a redraw even when 1.3 clears .945.

Use the same population for the numerical comparison. evidence/flag-test.log:1–3 gives minima .270 for MOVER, .891 for always adding T and **.8865 for the proposed rule** over usable draws at each law. Give the screened conditional result separately. Reserve label claims for actual package fits. No supported failure follows here.

The four named laws also illustrate why the distinction matters. In order the columns after stage are retention, bare, always T, proposed and MOVER coverage. The .934 on law 1928 becomes .924 with the proposal. On 846 it falls from .920 to .909. State these alongside the rev 15 numbers. The .89609 minimum rounds to .896.

`laws.py`

```python
import sys
sys.path.append("plans/rows/X334/evidence")
import flag_search as f
for fam,k,i,kind in [("cov",2,846,"any"),("cov",2,1928,"early"),("path",4,240,"any"),("path",4,112,"cancel")]:
    a=f.one((fam,k,i,1000,101,kind,0,1.3))
    print(i,a["stage"],*[round(a[x]/a["fits"],5) for x in ("u1.3","none","built","r1.3","mover")])
```

```text
846 3 0.99918 0.90826 0.92026 0.9085 0.89662
1928 3 0.99339 0.92379 0.93443 0.92448 0.91403
240 3 0.99766 0.92798 0.92994 0.92863 0.91049
112 3 0.99921 0.92831 0.92917 0.92838 0.89609
```

## Major 2 · The documentation promises the wrong interval for repeated fits

§§3.7 and 7, plan.md:419–425,627–632. High confidence in the discrepancy, exploratory repair.

The proposed user guide says firing adds the part. The median has no components and adds zero. On three two-fold splits of `two_stochastic`, 398/400 medians warn, yet only 262/400 cover (.655, MCSE .024). A common warning on any flag warns 400/400 and leaves the same 262 hits. The first split under the proposal covers 400/400. These are experimental fits. This shows neither a supported failure nor a new numerical regression from rev 15.

At minimum document the exception and the observed cost, and test the separate warning. As a sensitivity check, multiplying the flagged median SE by the median factor gave 400/400 hits. That may be excessive and needs independent study before adoption. Columns count median flags, any flags, single hits, unchanged median hits and widened hits.

`median.py`

```python
import numpy as np, warnings
from tests.studies import correlated_contrast_interval as c
warnings.filterwarnings("ignore")
rows=[]
for i in range(400):
    d,t,p,q,l,g=c._longitudinal("two_stochastic",np.random.default_rng(171000+i),3000)
    fit=c.LTMLE(p,reference="zero",n_folds=2,repeats=3,simultaneous=False,
        random_state=0,outcome_learner=q,pseudo_learner=l,treatment_learner=g).fit(
        d,outcome="Y",treatment=("A1","A2"),baseline=("W",),time_varying=((),("L2",)))
    k=next(k for k in fit.estimates if k.startswith("ate"))
    m=fit[k]
    a=[r.estimates[k] for r in fit.repeats]
    if not m.supplies_inference:
        print("withheld",i,[e.inference for e in a])
        continue
    f=[e.std_error/np.sqrt(e.variance) for e in a]
    hit=lambda e:e.ci[0]<=t<=e.ci[1]
    if f[0]<=1.3000000013: object.__setattr__(a[0],"_added",0.)
    flag=np.median(f)>1.3000000013
    before=hit(m)
    object.__setattr__(m,"_added",m.variance*(np.median(f)**2-1)*flag)
    rows.append([flag,max(f)>1.3000000013,hit(a[0]),before,hit(m)])
    if i%50==49: print(i+1,len(rows),np.sum(rows,0))
print(len(rows),np.sum(rows,0))
```

```text
50 50 [50 50 50 34 50]
100 100 [100 100 100  68 100]
150 150 [150 150 150 101 150]
200 200 [200 200 200 129 200]
250 250 [250 250 250 158 250]
300 300 [299 300 300 198 300]
350 350 [348 350 350 234 350]
400 400 [398 400 400 262 400]
400 [398 400 400 262 400]
```

## Major 3 · Support can cross from a report to the wrong member

§3.7, plan.md:422–425,451. High confidence in the paths. The flags below are simulated.

An estimate constructor alone cannot implement the rebuild rule. src/cleverly/study.py:4431–4439,4487–4497 combines the old whole band's support with the subset warning. Removing every contrast still leaves the flag reason on a band of 12 means. The bootstrap band uses the same pattern. src/cleverly/longitudinal/estimator.py:2280–2300 and src/cleverly/inference/influence.py:1537–1549 copy the median's experimental reason to an otherwise supported split. Conversely a median rebuilt from clean support alone has no components from which to recover its flag. Target and width checks run after the median at longitudinal/estimator.py:9531–9570,5516,5655–5666.

Keep the median decision through copies, reset it on recombination, propagate ordinary support conditions separately, and rebuild band reasons from retained members and band conditions. In the test, using the clean source removes both stale reasons with the same critical value 2.7585 and the subset still experimental. The mixed pair uses one real fit and one variance perturbation. The final checks show that unequal ordinary records raise and a withheld draw suppresses the median interval.

`narrow.py`

```python
from dataclasses import replace
from tests.studies import canonical_hazard_time_varying_multinode as h
from cleverly._support import combine_support,experimental_for
from cleverly.study import _narrow_bands
d,_=h.draw_from_seed("multinode",2000,73192)
r=h.fit("multinode",d,simultaneous=True)
b=r.simultaneous
e=r[h.contrast_name("rule",3)]
f=experimental_for(e.support,"Flagged.")
keep={k:v for k,v in r.estimates.items() if v.components is None}
from types import SimpleNamespace as NS
print(round(e.std_error/e.variance**.5,3),len(keep))
for s in [combine_support([b.support,f]),b.support]:
    x=_narrow_bands(replace(r,simultaneous=replace(b,support=s)),keep,NS(runtime=NS(random_state=0)))
    print(x.support.label,"Flagged." in x.support.reason,round(x.critical_value,4))
from cleverly.inference.influence import median_estimates,carry_support,with_precedent_status
k=e.name
def merge(a,b):
    return median_estimates(with_precedent_status([{k:a},{k:b}]))[k]
u=replace(e,variance=e.variance*3)
print(round(u.std_error/u.variance**.5,3))
m=merge(e,u)
print(m.components,m._added)
for s in [experimental_for(m.support,"Median flag."),m.support]:
    print("Median flag." in carry_support({k:u},{k:replace(m,support=s)})[k].support.reason)
try: merge(e,replace(e,support=f))
except ValueError as err: print("different support records" in str(err))
from cleverly._inference_status import FEW_DECIDING_UNITS_STATUS
w=replace(e,inference=FEW_DECIDING_UNITS_STATUS)
print(merge(e,w).supplies_inference,merge(e,w)._added)
```

```text
1.658 12
experimental True 2.7585
experimental False 2.7585
1.258
None 0.0
True
False
True
False 0.0
```

## Major 4 · Correct hidden T can license an incorrect interval

§5, plan.md:465–473,508–521. High confidence.

`__parts` specifies equality for T and positivity for the applied part. Keep the hidden T, flag, label and reason correct and apply twice T only at `two_stochastic`. There is no length or conditional gate there. Every passing run still passes because the reported floor can only improve, and both controls are unchanged. Even an exact applied-variance check misses a multiplier applied only in endpoint construction. This is a study gap independent of T11's unit fixtures.

The package probe counts flags, then hits with 0, half, full, double and 100 times T. Even half gives the same 400 hits. Check the applied increment, SE and both limits independently on the oracle draws, including the zero branch. For 2T that catches 200/200 of the first 200 here by the increment alone, versus zero at T. Include `__parts` explicitly in the matrix.

`mut.py`

```python
import warnings,numpy as np
warnings.filterwarnings("ignore")
from tests.studies import correlated_contrast_interval as c
rows=[]
for i in range(400):
    e,t=c._fit_longitudinal(*c._longitudinal("two_stochastic",np.random.default_rng(172000+i),3000))
    T=e._added
    flag=T>e.variance*((1.3*(1+1e-9))**2-1)
    a=[flag]
    for m in (0,.5,1,2,100):
        object.__setattr__(e,"_added",m*T*flag)
        a.append(e.ci[0]<=t<=e.ci[1])
    rows.append(a)
print(np.sum(rows,0))
```

```text
[400 265 400 400 400 400]
```

## Major 5 · The joint pass claim is not identified by the pilots

§§2a.4 and 5, plan.md:368,513,519–520,547–549,561–570. High confidence.

For 4,000 draws the two-sided coverage gate passes at 3,724–3,895 hits. Write B(k,p) for the binomial CDF at that size. Multiplying B(3895,p) − B(3723,p) over the nine independent printed coverage inputs (.955 three times, .957, .951, .964 twice, .960 twice), treated as bare where needed, gives .999544 before the other requirements. This is only a partial calculation.

For `none_hidden` the table gives .975 reported and .967 among the .725 unflagged share. That fixes .701075 bare hits per draw on unflagged fits. The flagged share contributes .273925 reported hits and anywhere from zero to .273925 bare hits. Both .960 and .970 bare coverage fit those inputs. The former passes coverage with probability .999999, the latter .926957, giving a joint upper bound .92654 in the latter example even before tails. Using .975 directly gives .319752 on the wrong interval. The missing bare tails and length variability matter too.

The two red studies correctly defer a joint calculation. The general risk claim below .02 still lacks support. For example, using the normal ratio approximation in tests/studies/mtp_policy_variance_properties.py:1431–1445 with c=1, SE ≈ ratio/√(2×15600), a central 99% interval and pilot ratio 1.074 gives about .00061 probability of fitting inside [.93,1.07]. This is a sensitivity calculation on 200 pilot fits, not a forecast.

Remove the .95 and .02 assurances pending joint resampling by replicate, preserving shared fits, missingness and labels. Supply bare pilot outcomes, actual supported counts, controls and band results. The marginal conditional calculations do check out. At 2,000 the cutoff is 1,871 hits and power is .81525 at .94 and .99822 at .95. At 5,700 it is .99959 at .94.

## Major 6 · The declarations understate which gates get easier

§5, plan.md:465–475,557–570. High confidence.

The SE substitution is explicit. The hazard pointwise and simultaneous **coverage ceilings** also cease to constrain what is shown. At 15,600 fits, 14,820 bare hits and 15,444 reported hits (.95 and .99) pass the new coverage pair. The latter necessarily fails the old .98 upper ceiling. Likewise reported efficiency now uses the bare SE. See tests/studies/evidence/property_verdicts.py:972–980,1524–1542 and evidence/registry.py:41–59. Primary sanity uses 1.20, separate from calibration's 1.07.

For pricing, 1.29–1.30 exceeds 1.07, but the option verdict checks the **lower confidence endpoint** against [.93,1.25]. A ratio of 1.29 with interval [1.24,1.34] passes that clause. Its old upper constraint on the option SE is removed from the user-facing result. The nominal clause on the bare normal interval requires the upper coverage endpoint to reach .95. The Wald control must still use the curve SE, or the same coverage would have to reach .95 and fall strictly below it. See tests/studies/mtp_policy_variance_properties.py:135–152,453–458,744–752. evidence/flag_probe.py:25–32 uses bare `.ci`, so the pricing pilot column does not establish the normal gate's coverage.

List the displaced checks by name, print the old verdict beside each new one, and separate the curve control, bare option normal and reported union. Specify which SE is used on the omitted pricing tau2 and correct-model p4 option rows too (mtp_policy_variance_properties.py:171–201). Keep the actual Wald control unchanged. This resolves the possible contradiction without changing a margin.

## Minor · The SE jump need not equal the length jump

§§2 and 7, plan.md:125,632–633. High confidence.

src/cleverly/inference/influence.py:3178–3207 takes the union of the asymmetric curve interval and the policy normal interval. With curve variance 1, policy variance 2 and T equal to 1.38000001, the SE factor approaches 1.3. With negligible skew and large df the length factor approaches √(2.38/2) = 1.091. Say “1.3 times the SE” and “interval without T”. Likewise at plan.md:633 the one-node 1.4 is an SE factor. The length relative to normal was 1.5422 (point95.out). The rev 16 pricing probe averaged 1.3834 versus 1.3566 for SE and length.

## Checks with no finding

- **Direct medians** — No finding on the even split arithmetic. The T14 pair averages 1.28225. With first factor 1.2 and second 1.400000002 or 1.400000006 the decisions are off and on. A warning implies at least half flagged. Exactly half can go either way. Use the tolerance once after taking the median. A withheld split takes precedence before combining. Other unequal records should still raise. Across 80 hazard datasets (160 experimental comparisons), 10 pairs mixed flags. The median warned 97 times versus 102 for any flag. Both covered 147 times versus 156 for split one.
- **Decision count** — No finding. Seed 73192 gave one decision at all five held horizons and 1, 2, 3 in the unheld study, with the same population object in both arms. Changing a held arm at visit 2 raises `CapabilityError`. At seed 170 both arms count two when they agree at node 1, even with only level 1 observed there using DummyClassifier. Logistic fitting refused the single class. Literal `NaturalCourse()` is refused. An identity modified policy at a real decision still counts. Store the design count on the shared population at longitudinal/estimator.py:6323, using longitudinal/data.py:2396. Current inference/_hidden.py:18–36 lacks a held marker.
- **Rebuilds** — No finding on fresh replay from clean support (5 stale reasons in 59 become zero), same-version load, fixed sensitivity ends or whole-band studentization. Include the equal-bound text restoration and repeated replay at longitudinal/estimator.py:16016,16073,16122–16130. No double addition found. Cluster jackknife and survey refits retain exclusions (inference/cluster_jackknife.py:832–843, replicate.py:908–921,1127–1147). The fast bootstrap computes curve pairs directly (longitudinal/frequency.py:468–506), matching the full refit's exclusion of T (inference/influence.py:3313–3319). No regression found in the net denominator, single-split rule, learned mean deferral, separable exception or confidence-level handling.

| Cell | Bare | Reported | Mean factor cap | Unflagged floor |
| --- | --- | --- | --- | --- |
| policy_pair | coverage and tails | print | 1.10 | yes |
| none_hidden | coverage and tails | print | 1.25 | yes |
| half_hidden | fail floor | pass floor | — | yes |
| two_stochastic | fail floor | pass floor | — | no |

No finding on opposite verdicts in this matrix. The reported floor is redundant where a nested bare interval already clears it. On 500 fresh fits each, bare/reported coverage was .958/.976 and .828/1 for none/half, with .240/.406 flagged and no supported fits. The none share cap is .45.

Zero addition fails the two positive rescue floors when the bare controls fail without losses. Never firing fails the oracle, always firing empties conditional rows, and keeping `supported` fails the label comparison on flagged supported parents. On the 240 archived rule draws, off/on disagree with 147/93 decisions. Half/right/double give mean factors 1.196/1.350/1.600 versus cap 1.50. Keeping the label raises the supported count from 92 to 239. Of 200 further hazard bands, 67 both carried support before flagging and had no flagged members. The rev 15 bands covered 65 of those 67, an upper bound on hits after removing small T.

## Limits

Rev 17 is unbuilt. No canonical rows, full study verdicts, full grid rerun or end-to-end refit certification. I did not independently verify the 99.2% from the aggregate log. No claim of undercoverage on supported package fits. The threshold decision remains with the owner.

## Commands and tools

- PowerShell with `Get-Content`, `Get-ChildItem`, `Select-String`, `Select-Object`, `Where-Object`, `Get-Process`, `Get-Date`, `Resolve-Path`, `New-Item`, `Tee-Object`, .NET file I/O and `rg -n`.
- `git -C plans diff -U0 be19e73c dfa1662b -- rows/X334/plan.md`, diff stat, `git rev-parse HEAD` and `git --no-optional-locks status --short` in both repositories.
- Environment Python with bytecode disabled, one OpenBLAS thread and resolved `tmle/src`, `tmle` first on PYTHONPATH. Ran `python -c` and `python <script>` with `-u` or `-W ignore` as needed. Scripts were `laws.py`, `derived.py`, `median.py`, `narrow.py`, `mut.py`, `power.py`, `haz.py`, `cells.py`, `boundary.py`, `nodes.py`, `cases.py`, `singlelevel.py`, `replay.py`, `pairs.py` and `band.py`.
