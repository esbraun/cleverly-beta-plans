# Review of the X355 plan, rev 1

**Verdict: amend then implement.** The defect is real and a refusal before any learner is the right answer. The rule of section 2.2 still passes samples in which the policy sends a large share of the population to a history that nobody has, so section 2.2 must change first. The changed rule needs a repeat review, because it changes a refusal.

Plan read at commit `dd49471d` (2026-12-28). Library at `e5b8b2c1`. Reviewed 2026-12-28.

| blocker | major | minor | nit |
| --- | --- | --- | --- |
| 1 | 6 | 5 | 1 |

## Verified claims

All runs used the plan's scripts copied to a scratch folder, `OMP_NUM_THREADS=1` and the checkout's `src` on the path. Sample counts are smaller than the plan's.

| claim | check | result |
| --- | --- | --- |
| code lines: `sequential` 879, 952, 3735; `hazard` 2511; `estimator` 9200, 9266, 9530, 14679; `frequency` 534 | opened each | correct. `sequential:1109` and `hazard:2511` point a few lines into the function or class |
| section 1, demands 250, 28.8 and 276 | `t1.py`, `held.py` | 249.9 on both models, 28.8 on the hazard model and 0 on the iterated mean, 276 |
| the 250 by hand | 833 units hold (A1 = 0) at visit 2, times .3 | 249.9, and none has A2 = 1 |
| section 1, two learners at a lost level | `held.py` | .268 and .289 (hazard), .302 and .492 (iterated mean). Horizon 1 has demand 0 |
| section 1, late start | `late2.py 12` | mean .225 and .224 without late starters, .278 and .278 with 15%, truth .2737, row `G62.three_node` on the hazard model |
| section 2.2, `.05` | exp(-10/3.3) | .048 |
| section 2.2, cost table | `benign.py`, 100 samples per cell | the .12 law, 6 visits, at 10: .04, .25, .06. The .05 law, 6 visits: 0, .37, .46. The .12 law, 4 visits: .03, .02, 0. Agrees |
| section 2.2, harm table | `harm.py`, 40 samples | n = 1,000 and demand 43: bias -1.38, coverage .75. n = 4,000 and demand 43: -.78, .93. Agrees |
| six visits are withheld today | `benfit.py`, 15 (hazard) and 10 (iterated mean) samples per cell | 30 of 30 and 20 of 20 read `truncated_cumulative_plugin`. The four-visit fits do not |
| section 2.3, five folds | `benfold.py 10 hazard`, 40 fits | the 3 fits with a fold demand of 10 or more cover |
| section 2.4, shares | `warnb.py` | .143 and .168 at 0 and .2%, .143 and .138 at 1%, 0 at 15% |
| section 2.6, rare starts | `near.py 6` | in sample, 1 of 6 cover at .2% (all refused), 5 of 6 at 1% (none refused), 6 of 6 at 3% |
| section 4, shipped tests that fail | the three modules and one named test, with `-p protoplug` | the three named tests fail and 42 pass. The full run of 1,818 was not repeated |
| section 5, count | `count.py 4` | 0 in every listed study. The list is incomplete (finding 5) |
| section 8, order | X347 rev 6, code item 8 and T15 | X347 changes the two shipped checks and X355 changes neither. Landing first and assuming nothing is right |

## Findings

### 1. Blocker. The demand resets at each history, so the rule passes a policy that sends most of the sample to an empty history

Demand is counted over the units that hold the parent history. When few units hold it, demand is small however much weight the policy puts there. The promise of the plan ("the policy would have sent at least 10 of the observed units to a history that none of them has") is then false.

Law: two visits. 0.5% of 2,000 units take A1 = 1, and none of them has A2 = 1. The policy draws A1 = 1 with probability .5 and then A2 = 1 with .9, so it sends 45% of the units, about 790 of those at risk, to (1, 1). Main-effect logistic learners. The visit-2 hazard is .2 in every observed history and .4 after (1, 1). 50 samples (script A).

| n, share with A1 = 1 | model | samples the rule passes | mean demand | median bias in standard errors | coverage in those samples |
| --- | --- | --- | --- | --- | --- |
| 2,000, .005 | hazard | 41 of 50 | 6.6 | -3.5 | .24 |
| | iterated mean | 41 of 50 | 6.6 | -3.9 | .10 |
| 500, .02 | hazard | 44 of 50 | 6.9 | -1.5 | .64 |
| | iterated mean | 44 of 50 | 6.9 | -1.3 | .59 |

All 200 fits report an ordinary interval (`influence_curve`). The one-step form was chosen over the path form (57.6 in `results.md`) and the plan does not say what that gave up. Section 2.6 speaks of "a few units instead of none", and here there are none.

The new warning would fire at visit 1, because the level is rare there. A warning does not meet the row's own standard, which refuses.

**Remediation.** Carry the demand forward on every route: the units the policy sends to $(h,a)$ are the units it sends to $h$ times the policy's average probability of $a$ among the units that hold $h$. Refuse on that number, or on both. A fixed 10 on the carried demand costs much more. With 100 samples per cell of `benign.py`, reading its `path` column at 10, the four-visit .05 law at n = 1,000 goes from .23 to .47 and the six-visit one at n = 4,000 from .46 to .98. A threshold that grows with $\sqrt n$ (finding 2) brings that down: at 30, near $.5\sqrt n$ for n = 4,000, the four-visit .05 law has .08 and the six-visit laws .34 and .51, and six-visit fits are withheld already. Rerun both tables of 2.2 with the new rule, add the law above to them, and add it to T1 or T2 with the mutation "count over the holders only".

### 2. Major. The number 10 does not follow from the harm table, and one sentence that defends it is false

The bias in standard errors grows with $D/\sqrt n$, since the bias is of order $D/n$. The plan's own table shows it, and so do larger samples (script C, with the plan's `one`):

| n | demand | bias in standard errors | coverage |
| --- | --- | --- | --- |
| 1,000 | 43 | -1.38 | .75 of 40 |
| 4,000 | 43 | -.78 | .93 of 40 |
| 16,000 | 42 | -.31 | .96 of 24 |
| 16,000 | 85 | -.66 | .88 of 24 |

Section 2.5 rejects a comparison with the standard error because "a demand of 10 or more is almost always large against the standard error". At n = 4,000 the plan reports coverage .96 at demand 21, and at n = 16,000 a demand of 42 does no visible harm. The rule therefore refuses whole fits of large panels over a few units in a thousand, and the cost table shows such refusals at n = 4,000 (.44 of samples in the six-visit .05 law at 10, .23 at 20).

**Remediation.** Either use a threshold such as $\max(10, c\sqrt n)$ with $c$ read from the table (coverage falls below .90 at about $.5\sqrt n$ to $\sqrt n$), or keep 10 as a rule of support alone, as the shipped level check does with any positive demand. In the second case delete the sentence in 2.5 and say that large samples lose fits whose intervals would cover.

### 3. Major. Many small empty histories need only two visits and a few levels, not many visits

Section 2.6 leaves the sum open because it "happens with many visits" and "chance alone produces it". A treatment with five levels does it in two visits, by structure. Law: half the units have A1 = 0 and none of them takes any dose at visit 2, and the policy spreads its late start over four doses (script B).

| n, late share | largest demand | total demand, about | model | passed | coverage in those |
| --- | --- | --- | --- | --- | --- |
| 300, .30 | 9.0 | 36 | hazard, iterated mean | 56 of 60 each | .70, .55 |
| 1,000, .09 | 9.1 | 37 | hazard, iterated mean | 60 of 60 each | .78, .75 |

If the user pooled the doses into one level, the same sample would be refused. In sound samples a total this large at one visit is rare. Among samples that the rule passes (binary treatment, 4 and 6 visits, 200 per cell, script E), a total of 30 or more at some visit never occurred with four visits, and in at most .145 of the samples of a six-visit cell.

**Remediation.** Add a second condition on the total demand over the empty histories of a visit, with its own threshold and its own row in both tables. Add a five-level test to T3.

### 4. Major. Two kinds of regimen skip the check

- **A tilt before a policy.** Section 3, item 2 ends the check of a regimen at an unattached tilt node, so later policy nodes are never read. `IPSI` accepts a known-policy node after a tilt. With A1 tilted, no late starters and a policy that starts 60% late, 1,000 units and two learners that differ only at the empty history, today's estimates are .308 (.281 to .336) and .426 (.397 to .456) (script D). The plan leaves that as it is. The counts of a later visit need no tilt density: skip the demand at the tilt node, keep its observed level in the history, and go on.
- **A policy that is one-hot at every observed history.** `_resolve_plan` (`regimen:1236`) turns such a node into a rule, so `plan.has_policy` is false when no other node draws. The hazard path does not collapse it: `_enumerate_paths` reads `regimen.is_policy` and evaluates the density at every counterfactual history. Take the scope's law with "A1 = 0" in place of the first draw. The early return then skips the check, and so does the shipped `preflight_policy_support`. With a constant treatment learner the two learners give .388 (.315 to .467) and .584 (.502 to .661). With a logistic treatment learner they give .158 and .164, and the shipped warning fires at visit 1. Decide by `slots.draws`, or by `regimen.has_policy`, on the hazard path. The sentence "nothing here changes a fit without a policy node" then needs the same definition.

**Remediation.** Change items 1 and 2 of section 3 as above, and give each case a test whose mutation is today's text.

### 5. Major. The study count omits a registered study that the rule touches, and the refusal text breaks that study's code

`few_cluster_longitudinal_designs` fits a `Stochastic` regimen with 4 to 39 clusters, up to three visits and three levels, survival and competing risks. The plan's table does not list it. With the prototype on the study's own seeds, 60 draws per cell with unequal clusters and no fits (script F), most cells with three visits and three levels hold samples with empty histories, and one draw of `k3_l3_censored_competing` at 10 clusters is refused (demand 13.4). Other maxima reach 9.6. The statement "no sample had a missing history at all, at any demand" holds only for the listed studies, and row 4 of section 2a ("None did in the count") rests on it.

The study also reads refusals by their text. `fit_draw` drops the named regimen and refits only when the message contains "no unit" (`few_cluster_longitudinal_designs.py:304`), and its comment says that every such message does. The proposed text says "none of them received it", so the draw would raise and lose every regimen.

The search pattern of the plan is also too narrow. `Shift`, `JointPolicy` and `RiskRatioTilt` make policy nodes at categorical visits too, and `git grep` for `Stochastic(` and `ModifiedPolicy(` misses them.

**Remediation.** Name this study and its cells in section 5 and run its count before the code, over every registered seed, with `few_cluster_longitudinal_msm`, which reuses it. Search for every member of `POLICY_TYPES` and for `Stochastic`. Put "no unit" in the message, or change the reader in the same row. Section 2.6 on clusters should cite the result.

### 6. Major. `msm=` is listed as having no policy node, and it has

Section 2a says that `msm=` has "no policy node: untouched, T9". `LTMLE(msm=...)` accepts policy regimens on both models, and `tests/unit/test_longitudinal_policy_msm.py` tests it. The late-start sample with a working model over "late" and "never" gives coefficients .338 and -.109 on the hazard model and .338 and -.111 on the iterated mean, both with `influence_curve`. The refusal will reach these fits through `_preflight`, which is right. But T9 as written would assert the opposite, and no test covers the route.

**Remediation.** Move `msm=` to "refused" and add it to T3. `SurvivalCTMLE` refuses a known policy and several treatment visits by itself, so that part of the claim holds.

### 7. Major. T3 does not cover the routes that the plan claims by reading

T3 has no competing-risk outcome, no treatment with more than two levels, no working model and no `IPSI`. The first two change the arrays that the check reads (cause-specific events, the number of levels in the keys), and a binary fixture cannot show a wrong level count.

**Remediation.** Add these four cases. One fixture with three levels and two causes covers the first two. Add the mutation "build the key with two levels".

### 8. Minor. The text of the refusal is wrong for the second demand

In the scope's law the policy gives A2 = 1 to none of the units that hold the history. The message "Of the units that hold that history ... it would give A2 = 1 to about 29" is false there. **Remediation.** Write a second sentence for this case ("the policy gives A2 = 1 after this history to 45% of the units, and nobody received it") and pin it in T2.

### 9. Minor. Three definitions are open for an implementer

- **"Units at risk" in the second demand.** Section 2.2 says all units at risk at $k$, section 3 says "the units at risk", and the first demand uses only those that follow the regimen. The prototype uses all units at risk for $P$ and followers for $m(h)$.
- **Held visits.** The prototype adds the held visit to the history (`node_kind` is categorical there) and one-hots `plan.values`. Section 3 says "the unit's own level". State that a held visit adds no new key and is read for loss only.
- **A node that collapsed to a rule after a draw.** The text covers "a rule node", but the implementer must know that `plan.arm` holds the collapsed code and 0 off the risk set.

**Remediation.** Give the formulas of both demands with their masks (`masks.at_risk`, `masks.following`, `event_indicators`) in section 3.

### 10. Minor. The cost of failed refits is not counted

The jackknife withholds the interval when any refit raises (`inference/cluster_jackknife.py:41`). A history of demand 10 or more held by a single unit passes the fit and fails one refit. In the sound laws at n = 4,000 this happens in up to .11 of four-visit samples of one law and policy that the rule passes, and at n = 1,000 in up to .30 (script E, exactly one follower). The bootstrap drops about a third of its draws in the same samples. **Remediation.** Add these shares to 2.2, and say in 2.6 and in the docs that a clustered jackknife fit can lose its interval.

### 11. Minor. The averages of the cost table hide the worst policy

The table averages three policies. In the .05 law with 6 visits and n = 1,000, the policy that treats with .9 is refused in .91 of samples and the one with (.2, .6) in 0. At 4 visits it is .63 against 0. **Remediation.** Add the largest of the three to each cell.

### 12. Minor. Lists of tests and docs are incomplete

- The run of 1,818 shipped tests used the refusal only. The warning also changes output, and `test_longitudinal_at_risk_positivity.py`, `test_longitudinal_mixed_node_sites.py`, summary fixtures and tests that turn warnings into errors can move. Run the same modules with the warning on.
- Section 7 omits `docs/user-guide/longitudinal-plans.md`, which teaches these policies, and `longitudinal-tmle.md:3465`, which says how a replicate refit fails. The paragraph on the share is at `longitudinal-tmle.md:176`. Line 170 is about another status.
- No step checks that the examples in `longitudinal-plans.md` and `treatment-rules.ipynb` still fit. Add it to section 8.

### 13. Nit. "With 95% confidence" describes one history

The bound $e^{-D/r}$ holds for one history chosen in advance, and the check takes the largest over all of them. In the even law with 10 visits the plan reports refusals of up to .01, so the effect is small. Say "for a given history".

## Checks without a finding

- **Theory, 2.1.** The argument that the influence curve cannot see an empty history is right. "No new estimator" and "no linear-remainder question" are right.
- **Second demand.** The scope's law needs it, and the prototype gives 28.8 as stated. For a policy that does not depend on covariates it equals the first demand.
- **Whole sample instead of folds.** The numbers support it.
- **No new study.** Right, provided the count of finding 5 is complete.
- **Leaving static arms and pure rules out.** Right, apart from the collapsed case of finding 4.
- **Order with X347.** Right.
- **Section 2a.** All four questions are answered. Answers 2 and 4 need findings 5 and 6, and answer 3 needs findings 1 and 3.

## Scripts

They import `proto.py`, `late.py`, `late2.py`, `harm.py` and `benign.py` of `probes/` and the helpers of X347's evidence review. Run them from a folder that holds copies.

**A, finding 1** (output in the finding: groups by `n`, model and `D < 10`)

```python
"""a level at visit 1 that few units take, none of whom continues. The policy sends 45% there and on. Coverage, main-effect logistic learners."""
import warnings; warnings.filterwarnings("ignore")
import proto; from late import lr,ex; import numpy as np,pandas as pd,sys
from concurrent.futures import ProcessPoolExecutor
from cleverly.interventions import Stochastic
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression
H0=.12
def one(a):
    n,rate,m,s=a; r=np.random.default_rng(s); w=r.integers(0,2,n)*1.; A1=(r.random(n)<rate)*1; y1=(r.random(n)<H0)*1.
    A2=np.where(A1==1,0,r.integers(0,2,n)); y2=np.maximum(y1,(r.random(n)<.2)*1.)
    d=pd.DataFrame(dict(W=w,A1=A1,A2=np.where(y1==1,np.nan,A2),Y1=y1,Y2=y2))
    # truth: hazard .2 at visit 2 in every history seen, .4 after (1,1), which no sample shows
    reg=DynamicRegimen("q",(Stochastic(lambda h:np.tile([.5,.5],(len(h),1)),"a",density_kind="known"),Stochastic(lambda h:(lambda z:np.c_[1-z,z])(np.where(np.asarray(h["A1"])==1,.9,.5)),"b",density_kind="known")))
    proto.MODE=m; proto.LOG.clear(); k=dict(survival_model="hazard",targeting="iterative") if m=="hazard" else dict(pseudo_learner=LinearRegression())
    try: R=LTMLE({"q":reg},reference="q",horizons=[2],outcome_learner=lr(),treatment_learner=lr(),random_state=0,n_folds=1,simultaneous=False,**k).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"])
    except Exception as e: return n,rate,m,np.nan,np.nan,np.nan,np.nan,str(e)[:60]
    t=1-(1-H0)*(.5*.8+.5*(.1*.8+.9*.6)); e=next(iter(R.estimates.values())); z=(e.psi-t)/e.plugin_std_error
    return n,rate,m,proto.LOG[0][2],z,abs(z)<1.96,float(e.plugin_std_error),e.inference
if __name__=="__main__":
    J=[(n,rt,m,s) for n,rt in ((2000,.005),(500,.02)) for m in ("hazard","iter") for s in range(50)]
    with ProcessPoolExecutor(3) as e: R=pd.DataFrame(list(e.map(one,J,chunksize=5)),columns="n rate model D z cov se inf".split())
    R["pass10"]=R.D<10; print(R.groupby(["n","rate","model","pass10"]).agg(D=("D","mean"),z=("z","median"),cov=("cov","mean"),se=("se","mean"),N=("z","count")).round(3)); print(R.inf.value_counts())
```

**B, finding 3**

```python
"""four doses: nobody with A1=0 takes any dose at visit 2. policy spreads its late start over the doses, so each history asks for less than 10"""
import warnings; warnings.filterwarnings("ignore")
import proto; from late import lr,ex; import numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from cleverly.interventions import Stochastic
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression
K=5
def hz(w,first,a): return np.where((first==0)&(a>0),.45,ex(-1.7+.4*w-.9*(a>0)))
def one(a):
    n,late,m,s=a; r=np.random.default_rng(s); w=r.integers(0,2,n)*1.; A1=np.where(r.random(n)<.5,0,r.integers(1,K,n)); y1=(r.random(n)<ex(-1.7+.4*w-.9*(A1>0)))*1.
    A2=np.where(A1==0,0,np.where(r.random(n)<.7,r.integers(1,K,n),0)); y2=np.maximum(y1,(r.random(n)<hz(w,A1,A2))*1.)
    d=pd.DataFrame(dict(W=w,A1=A1,A2=np.where(y1==1,np.nan,A2),Y1=y1,Y2=y2))
    p1=np.r_[.5,np.full(4,.125)]
    def f2(h):
        z=np.asarray(h["A1"])==0; o=np.empty((len(z),K)); o[z]=np.r_[1-late,np.full(4,late/4)]; o[~z]=np.r_[.3,np.full(4,.175)]; return o
    reg=DynamicRegimen("late",(Stochastic(lambda h:np.tile(p1,(len(h),1)),"a",density_kind="known"),Stochastic(f2,"b",density_kind="known")))
    proto.MODE=m; proto.LOG.clear()
    k=dict(survival_model="hazard",targeting="iterative") if m=="hazard" else dict(pseudo_learner=LinearRegression())
    R=LTMLE({"late":reg},reference="late",horizons=[2],outcome_learner=lr(),treatment_learner=lr(),random_state=0,n_folds=1,simultaneous=False,**k).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"])
    t=0
    for x in (0.,1.):
        h0=ex(-1.7+.4*x); h1=ex(-2.6+.4*x)
        t+=.5*(.5*(1-(1-h0)*((1-late)*(1-h0)+late*.55))+.5*(1-(1-h1)*(.3*(1-h0)+.7*(1-h1))))
    e=next(iter(R.estimates.values())); z=(e.psi-t)/e.plugin_std_error
    return n,late,m,proto.LOG[0][2],z,abs(z)<1.96,e.inference
if __name__=="__main__":
    J=[(n,l,m,s) for n,l in ((300,.3),(1000,.09)) for m in ("hazard","iter") for s in range(60)]
    with ProcessPoolExecutor(4) as e: R=pd.DataFrame(list(e.map(one,J,chunksize=5)),columns="n late model Dmax z cov inf".split())
    R["pass10"]=R.Dmax<10
    print(R.groupby(["n","late","model","pass10"]).agg(D=("Dmax","mean"),z=("z","mean"),cov=("cov","mean"),N=("z","count")).round(3)); print(R.inf.value_counts())
```

**C, finding 2**

```python
from harm import *
if __name__=="__main__":
    jobs=[(n,d/(.45*.87*n/2),s) for n,d,k in ((1000,20,40),(4000,20,40),(16000,20,24),(16000,40,24)) for s in range(k)]; out=[]
    with ProcessPoolExecutor(4) as ex_:
        for r in ex_.map(one,jobs): out.append(r); pd.DataFrame(out,columns="n late D z cov covd inf".split()).to_csv("c.csv")
    R=pd.DataFrame(out,columns="n late D z cov covd inf".split())
    print(R.groupby(["n","late"]).agg(D=("D","mean"),bias_se=("z","mean"),cov=("cov","mean"),covd=("covd","mean"),N=("z","count")).round(3)); print(R.inf.value_counts())
```

**D, finding 4, first case**

```python
"""tilt first, then a policy that starts everyone untreated late; nobody does. IPSI, mean outcome and survival"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from policy_arm import *
from cleverly.interventions import Incremental,Stochastic
from cleverly.longitudinal import IPSI,LTMLE,DynamicRegimen
from sklearn.linear_model import LogisticRegression,LinearRegression
g=np.random.default_rng(0); n=1000; W=g.integers(0,2,n); A1=g.integers(0,2,n); A2=np.where(A1==1,g.integers(0,2,n),0); Y=(g.random(n)<.3)*1.
d=pd.DataFrame(dict(W=W,A1=A1,A2=A2,Y=Y))
late=Stochastic(lambda h:(lambda z:np.c_[1-z,z])(np.where(np.asarray(h["A1"])==0,.6,.5)),"late",density_kind="known")
class AltR(LinearRegression):
    def fit(self,x,y,sample_weight=None): self.p=np.average(y,weights=sample_weight); return self
    def predict(self,x): x=np.asarray(x); return np.where((x[:,-1]>0)&(x[:,-2]==0),.9,self.p)
class AltC(Const):
    def predict_proba(self,x): x=np.asarray(x); p=np.where((x[:,-1]>0)&(x[:,-2]==0),.9,.3) if x.shape[1]>2 else np.full(len(x),.3); return np.c_[1-p,p]
for ln in (Const(.3),AltC(.3)):
  try:
    r=IPSI({"q":DynamicRegimen("q",(Incremental(2.0),late))},outcome_learner=ln,pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(C=np.inf),n_folds=1,random_state=0,simultaneous=False).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]])
    print(type(ln).__name__,table(r))
  except Exception as e: print(type(e).__name__,str(e)[:500])
```

**E, findings 3, 10 and 11** (`one`: exactly one follower and a demand of 10 or more; `sum30`: total demand of 30 or more at a visit; both among passed samples)

```python
"""benign.py per policy and per-visit supply: share refused at 10 by policy; share with a history of D>=10 held by exactly 1 (or 1-2) followers"""

from benign import *
def sup(a):
    T,n,gl,ql,s=a; r=np.random.default_rng(s); w=r.normal(size=n); alive=np.ones(n,bool); code=np.zeros(n,int); prev=np.zeros(n); mx={0:0.,1:0.,2:0.}
    tot=0.
    for k in range(T):
        g=ex(gl[0]+gl[1]*w+gl[2]*(prev-.5)); a_=(r.random(n)<g).astype(int); q1=np.clip(ql[0]+ql[1]*prev,0,1); K=2**k
        D=np.column_stack([np.bincount(code[alive],weights=(1-q1)[alive],minlength=K),np.bincount(code[alive],weights=q1[alive],minlength=K)]).ravel(); new=code*2+a_; stay=alive&(r.random(n)>.03)
        F=np.bincount(new[stay],minlength=2*K); tot=max(tot,D[F==0].sum())
        for m in mx: mx[m]=max(mx[m],D[F==m].max(initial=0))
        y=r.random(n)<.05; alive=stay&~y; code=new; prev=a_.astype(float)
    return T,n,str(gl),str(ql),mx[0]>=10,(mx[0]<10)&(mx[1]>=10),(mx[0]<10)&(max(mx[1],mx[2])>=10),(mx[0]<10)&(tot>=30)
if __name__=="__main__":
    J=[(T,n,g,q,s) for T in (4,6) for n in (1000,4000) for g in ((0,.5,0),(-1,.5,2),(-1.5,1,3)) for q in ((.5,0),(.2,.6),(.9,0)) for s in range(200)]
    with ProcessPoolExecutor(4) as e: R=pd.DataFrame(list(e.map(sup,J,chunksize=100)),columns="T n g q refused one oneortwo sum30".split())
    pd.set_option("display.width",200); print(R.groupby(["T","n","g","q"]).mean().round(3).to_string())
```

**F, finding 5**

```python
"""rule on few_cluster_longitudinal_designs, a registered study that the plan's table omits. No fits: stops after the preflight."""
import warnings; warnings.filterwarnings("ignore")
import proto, numpy as np
from cleverly.longitudinal import sequential as S
from tests.studies import few_cluster_longitudinal_designs as D, clustered_panel_laws as law
class Stop(BaseException): pass
p=S.preflight_policy_support
def stop(d,pl,h,f): p(d,pl,h,f); raise Stop
S.preflight_policy_support=stop; proto.MODE="iter"
for name in D.S_L2.designs:
    de=law.DESIGNS_BY_NAME[name]
    if not name.startswith("k3_l3") or de.continuous: continue
    for J in (4,6,8,10):
        ref=0;shipped=0;mx=[];N=60
        for r in range(N):
            seed=D.draw_seed(name,"unequal40",J,r,"property")
            f=law.draw(de,J,"unequal40",seed); f=f[0] if isinstance(f,tuple) else f
            proto.LOG.clear(); k=law.columns(de); o=k.pop("outcome")
            try: D.subject(de,J,"ltmle_in_sample","known").fit(f,outcome=o,id=law.ID,**k)
            except Stop: pass
            except Exception as e: shipped+=1; msg=str(e)[:90]; continue
            v=max([x[2] for x in proto.LOG],default=0); mx.append(v); ref+=v>=10
        print(name,"J",J,"shipped refusals",shipped,"new refusals",ref,"of",N,"max demand",round(max(mx,default=0),1),flush=True)
```

**G, finding 4, second case.** In `dropped.py`, keep the rows of weight 1, and fit with `Const()` and `Alt()`:

```python
d = law(0); d = d[d.wt == 1].reset_index(drop=True).drop(columns="wt")
d.loc[(d.A1 == 1) & (d.Y1 == 0) & (np.arange(len(d)) % 3 == 0), "A2"] = 1
r = DynamicRegimen("q", (0, Stochastic(q, "second", density_kind="known")))
for ln in (Const(), Alt()):  # add mech=LogisticRegression() for the second pair of numbers
    print(table(ltmle({"q": r}, "q", [2], learner=ln).fit(d, outcome=["Y1", "Y2"], treatment=["A1", "A2"], baseline=["W"])))
```

**H, finding 6.** `fitc(draw_c(2000, 1, 0.), mk(*P), model, msm=m, reference=None, horizons=[3], simultaneous=False)`, with `targeting="one_step"` on the hazard model and

```python
m=MSM(design=lambda label,horizon,w:np.column_stack([np.ones(len(w)),np.full(len(w),float(label=="late"))]),terms=("a","b"),design_kind="known",weights=lambda l,h,w:np.ones(len(w)),weights_kind="known")
```
