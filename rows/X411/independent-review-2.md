# Verdict — Amend draft 3 before retiring the existing safeguards

**One blocker remains.** The two original overlap examples now fire, but small changes to subgroup size and risk defeat both proposed checks. Keep 20 as a candidate for X413. Retain the interim longitudinal rule while testing it.

| Finding | Status | Decision |
|---|---|---|
| B1 · Small low-overlap groups | **Open** | The half-share rule can dilute a material group. The clipping calculation understates possible bias. |
| B2 · Skewed costs | **Closed** | The standing sentence reaches even the silent samples and survives export. |
| M1 · DR-TMLE | **Closed** | The withdrawn promise covers estimated treatment, observation and censoring mechanisms. |
| M2 · Longitudinal fallback | **Partly** | The design label is gone. On censored data the count detects failures but frequently flags well-covered contrasts. |
| M3 · Own-data check | **Partly** | The narrower scope and second world help. The stress law, target and denominators need definitions. |
| M4 · Study screen | **Partly** | The ordinary screen is stronger. Sparse silent subsets and changes in dependence still have no reliable gate. |
| M5 · Row closures | **Closed** | All six numerical repairs remain open. |
| m1 · Messages | **Closed** | Four categories, detailed reasons, deduplication and declared reanalysis address the request. |

## B1 · Why the blocker remains (§§2.4, 5.2–5.3)

I fit the treated mean with a main-effect logistic outcome regression missing a treatment interaction. Both probes used the probabilities stored by the fit and 400 independent draws. “Silent” below refers only to the proposed count below 20 and clipping score above 0.25.

| Treatment probabilities | Covered overall | Count fired | Clipping fired | Covered when both silent |
|---|---:|---:|---:|---:|
| Declared, no clipping | 258/400 | 0 | 0 | **258/400 (.645)** |
| Estimated, floor .05 | 298/400 | 0 | 40 | **272/360 (.756)** |

In the first law, 2.1% of 4,000 people have treatment probability .015, versus .50 elsewhere. Their treated risk is .85, versus .05 otherwise. They expect **1.26 treated people** and contribute about 42% of the expected squared weights. Reaching 50% adds hundreds of ordinary followers. The median count was **289**.

With no treated subgroup member, coverage was **16/131**. These 131 draws all read `supported` today. Across all draws each arm had at least 69 events and non-events and treated Kish size exceeded 592. Moving the cutoff from 10 to 20 cannot fix this.

In the second law, the rare group's prevalence is .004 and its treatment probability .003. The script multiplies the mean relative clipping change by the observed outcome SD. A binary conditional risk error can greatly exceed that SD. Using the unit range raised the flag count from **40 to 382**.

For the lower limit alone, with true propensity \(g\), clipped value \(h\) and outcome range \(R\), the absolute clipping remainder is bounded by

\[
R\,E\left[\left|1-\frac{g}{h}\right|\right].
\]

Substitution of fitted \(g\) gives a sensitivity calculation. It cannot bound error in \(g\) itself. Include both ends of the actual limits. For unbounded outcomes, state the assumed error scale or retain a warning.

A shift of .25 SE gives .943 coverage under a Gaussian pivot with correct SE. The one-point guarantee needs those assumptions.

**X413 gate.** Add both laws. Check smaller low-probability groups for material potential error relative to the SE before pooling them with ordinary rows. Compare several prespecified shares and report coverage among silent fits as well as warning frequency on well-covered laws.

## M2 · What the count measures and how it transfers

### Definition and code

For a previous inverse path weight \(c\), current follow indicator \(I\) and conditional follow probability \(g\),

\[
E[(cI/g)^2\mid H]=c^2/g,
\qquad
\operatorname{Var}(cI/g\mid H)=c^2(1/g-1).
\]

The scripts rank by the **second moment**. That is a useful overlap proxy. Actual interval variance also depends on residuals and dependence.

The two panel scripts correctly sort descending, include the crossing row and sum \(g\) over that prefix among prior followers. Use the minimum over visits. Specify ties, empty risk sets and zero probabilities.

The point script floors even declared probabilities at the automatic limit for counting, separately refits the propensity and applies the variance-concentration rule to binary outcomes too. Thus its combined rates do not exactly implement §5.3. Use the fit's pre-limit probabilities and separate any stabilization.

On the 200-row good-overlap law the count alone fired **1/400 at 10 and 23/400 at 20**.

### Committed and additional cells

I reproduced the 943-cell comparison, including 480 above 20 and 376 of those below 20 nominal clusters. The filter omits the fixed “first” plan. The committed script assigns the same true-probability counts to estimated and known fits. Its table compares cell medians with separate coverage estimates.

I extended that comparison to censored fixed plans including “first”, using equal clusters of 40, end outcomes, positive t-reference cells with at least 98% shown, and 20 fresh draws per design and size.

I multiplied treatment and conditional retention probabilities, updated on observed followers who remained uncensored and took the smaller plan count per draw for contrasts.

| Censored cells | Below .90 caught at 10 | Below .90 caught at 20 | At least .94 flagged at 20 | Lowest coverage left at 20 |
|---|---:|---:|---:|---:|
| 959 means | 147/155 | 155/155 | 22/337 | .905 |
| 885 contrasts | 40/40 | 40/40 | 183/510 | .928 |

### Probabilities estimated by the fit

I also read actual fitted treatment and retention probabilities in 40 fresh fits per configuration. For two censored visits, the in-sample always-minus-never contrast gave the following results.

| Levels | Clusters | Committed coverage | Median fitted count | Below 20 |
|---:|---:|---:|---:|---:|
| 3 | 10 | .892 | .46 | 40/40 |
| 2 | 10 | .947 | 11.48 | 38/40 |
| 2 | 39 | .945 | 53.62 | 0/40 |

Cross-fitting gave the same three flag frequencies.

These are related laws and shared cells. The large replicate records for the few-cluster longitudinal designs study were unavailable, so these comparisons cannot establish coverage conditional on silence.

**20 is a fair starting point for means.** Evaluate the extra warnings separately for contrasts and retain checks for cluster dependence.

## Remaining decisions

### B2 · Closed (§§5.2–5.3)

At log-scale SD 2.5 the committed probe flags 397/400 and covers 0/3 silent draws. At 1.5 it covers .862 in 138 silent draws.

Keep the sentence visible under the table and in exports. Ten is a provisional cutoff. The standing sentence is what closes this blocker.

### M1 · Closed (§5.2)

Remove the residual unqualified sentence promising validity with one wrong model. State the ordinary rate and regularity conditions, preserve proved exceptions and existing projection withholding.

No extra mark is needed for a claim the library withdraws.

### M3 · Partly (§5.4)

Keep independent one-visit rows, pre-limit simulation, explicit exclusions and permanent cautions.

An empty binary cell allows both 0 and 1. An unbounded outcome may have no finite endpoint. Define the stress direction or try both, specify the thin group and recompute truth independently in each world.

Report requested, failed, withheld, shown and covered counts, with shown and all-draw coverage. Say when no defensible stress law exists.

### M4 · Partly (§5.5)

Exact probabilities of clearing 925/1,000 on coverage alone confirm the draft's arithmetic.

| True coverage | Probability of clearing |
|---:|---:|
| .90 | .00376 |
| .92 | .30412 |
| .95 | .99974 |

The 7% spread check targets SE shrinkage.

With only ten silent draws, true .80 coverage still clears 9/10 with probability .376. Zero silent draws give no estimate.

Require adequate precision, more draws or an inconclusive result on either side of the cutoff. Specify SE aggregation, bias, tail misses, losses and warning rates. Screen changes in visits or repeats whenever they alter deciding rows or dependence.

### M5 · Closed (§7)

Keep X352, X385, X387 and X401, plus X384 and X396 at ordinary priority.

Carry X386's earlier-event check into X401 and X399's bound decision into X352. Preserve the X391 exception, X395 stress case and internal X403 split records.

Separate numerical fixes from the bit-identical migration replay.

### m1 · Closed (§§5.2–5.5)

The four categories are easier to read. Individual reason codes, measurements, deduplication and thresholds on expansion preserve the useful detail. Declared reanalysis resolves the development-cost ambiguity.

## Reproducer for B1

The first output line per law gives seed, median count, count flags, SD flags and unit-range flags. The following lines give coverage overall, when both proposed checks stay silent, and with no treated subgroup member.

```python
import warnings, numpy as np, pandas as pd
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression as LR

warnings.simplefilter("ignore")
for seed,n,s,p,b,d,lo in [(41139,4000,.021,.015,.05,.8,.005),
                          (41140,6000,.004,.003,.015,.835,.05)]:
    rows=[]
    for i in range(400):
        r=np.random.default_rng([seed,i])
        x=r.binomial(1,s,n)
        g=np.where(x,p,.5)
        a=r.binomial(1,g)
        y=r.binomial(1,b+d*x*a)
        f=TMLE(
            cross_fit=False, estimands=("ey1",), random_state=1,
            outcome_learner=LR(C=1e6), treatment_learner=LR(C=1e6),
            g_bounds=(lo,1-lo)
        ).fit(
            pd.DataFrame(dict(X=x,A=a,Y=y)),
            treatment="A", outcome="Y", covariates=["X"],
            **({"treatment_probabilities":g} if seed==41139 else {})
        ).single()
        e=f["ey1"]
        l,u=e.plugin_interval
        h=f.nuisance.propensity.values[:,1]
        if seed==41139:
            assert np.allclose(h,g)
        z=np.sort(np.maximum(h,5/(np.sqrt(n)*np.log(n))))
        v=(1/z).cumsum()
        c=z[:v.searchsorted(v[-1]/2)+1].sum()
        q=np.maximum(1-h/lo,0).mean()/np.sqrt(e.variance)
        rows.append([l<=b+d*s<=u,c,q*y.std(),q,(a*x).sum()])
    hit,c,sd,unit,t=np.array(rows).T
    print(seed,round(np.median(c),2),sum(c<20),sum(sd>.25),sum(unit>.25))
    for mask in [c>=0,(c>=20)&(sd<=.25),t==0]:
        print(int(hit[mask].sum()),"/",int(mask.sum()))
```

```text
41139 289.24 0 0 0
258 / 400
258 / 400
16 / 131
41140 1170.97 0 40 382
298 / 400
272 / 360
272 / 373
```

## Scope

Both requested revisions and the source import were verified. I used small probes and committed summaries. I ran no test suite or registered study. The proposed interface remains unbuilt.

**Closing judgment.** Keep the three outcomes, the four caution categories and the revised row dispositions. Amend B1 before adopting the rule. Make the remaining statistical questions explicit acceptance conditions for X412 and X413.
