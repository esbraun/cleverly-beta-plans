# Repeat review of the X355 plan, rev 2

**Verdict: amend then implement.** The new rule is right for the mean of one policy and for the contrasts that a fit reports. It does not hold for quantities made from those means, and three statements about routes are wrong against the code. The amendment changes which intervals are withheld, so the changed parts need a short repeat.

Plan read at commit `bde10785` (2026-12-28), with its diff against `dd49471d`. Library at `e5b8b2c1`. Reviewed 2026-12-28.

| blocker | major | minor | nit |
| --- | --- | --- | --- |
| 1 | 3 | 4 | 2 |

## Verified claims

All runs used copies of the plan's scripts, `OMP_NUM_THREADS=1` and smaller counts than the plan's.

| claim | check | result |
| --- | --- | --- |
| $U$ in the first table of 2.2 | `t2.py`, `held2.py`, `tilt.py` | the scope's law .18 and .36 on the hazard model, 0 on the iterated mean. Level lost to censoring .46 at horizon 2 and 0 at horizon 1. Tilt and then policy .296 |
| both laws of the first review are flagged | `few_holders.py` and `doses.py`, full counts | 200 of 200 and 240 of 240. The means of $B$ and the coverages agree |
| harm table | `harm3.py 4`, and the plan's saved 720 samples read again | agrees with the table, the contrast column included |
| cost table | `cost3.py` at 3 to 5 visits, n = 200 and 1,000 | agrees, the worst policy included |
| last table of 2.2 | `sound.py 8`, and the saved 800 fits read again with $B$ | 12, 37 and 7 newly flagged, and all of them cover |
| "covers .92", "at 1 .83" | $\Phi(1.96-c)-\Phi(-1.96-c)$ | .921 and .830 |
| the warning's shares, 2.4 | `warnb.py` | .143 and .168, .143 and .138, 0. The two study laws 0 |
| new code lines | opened each | `estimator` 6166, 6227, 6234, 6394, 6436, 6774, 6991, 9200, 10639 and 14679, `hazard` 2511, `regimen` 1236 and the entry before `truncated_cumulative_plugin` are right |
| a contrast keeps its interval when only a level is withheld | a withheld status put on the level alone | the contrast's interval is unchanged on both models, so its own test works |

## The first review's findings

| finding | closed? |
| --- | --- |
| 1 demand resets | yes. $s(h,a)$ is carried forward, and the review's law is flagged in every sample |
| 2 the number 10 | yes. The cutoff follows the standard error, and the harm table supports .5 |
| 3 many small histories | yes. $U$ is a sum |
| 4 tilt first, collapsed policy | in part. A tilt before a policy and a collapsed policy are covered. A tilt before a fixed level is not (finding 2) |
| 5 the omitted study | in part. The study is counted, but the reading of its flagged draws is wrong (finding 3) |
| 6 `msm=` | in part. The route is named, but its rule passes harmful coefficients (finding 1) |
| 7 routes in T3 | yes, with one gap in what T3 compares (finding 7) |
| 8 text for the second demand | yes. The text states a share of the population, which is right on both routes |
| 9 definitions | yes. The masks, held visits and collapsed nodes are defined |
| 10 failed refits | no. They are not gone (finding 4) |
| 11 worst policy | yes |
| 12 tests and docs | yes |
| 13 "95% confidence" | yes |

## Findings

### 1. Blocker. A quantity made from shown means can have a large $B$ and still show its interval

Section 2.2 gives a reported contrast its own $B$, "judged by its own width". Every other quantity is withheld only when an input is: `contrast()`, `ratio()`, `rmst`, `restricted_horizons=` and the working-model coefficients. Two policies that agree on most of their course have highly correlated estimates. Their difference then has a standard error far below that of either mean, so a share $U$ that is harmless for the mean is large for the difference.

Law: the plan's late-start law. The policy "late" is compared with the same policy without late starts. Each quantity uses only means that the rule shows (scripts A and B).

| quantity | model | $B$ of the mean | $B$ of the difference | coverage |
| --- | --- | --- | --- | --- |
| `contrast()`, n = 1,000, late share .01 | hazard, iterated mean | .28 | 25 | .67 and .50 of 30 |
| `ratio()`, the same fits | hazard, iterated mean | .28 | 25 | 0 and 0 of 30 |
| working-model slope between the two, n = 1,000, late share .015 | hazard, iterated mean | .41 | | 0 and 0 of 12 |

The means of the same fits cover .90. If the user names the second policy as `reference=`, the rule withholds the reported difference of the same two policies, so the fit would withhold a number that `contrast()` then shows. The sentence "An interval that is shown can be off by at most $.5\,\delta/\sigma$ standard errors" is false for all of these quantities.

**Remediation.** Give each level the possible shift $U\sigma$ on the outcome scale, and let every quantity made from levels carry $\sum_i |g_i|\,U_i\sigma_i$, with $g$ the gradient that its variance already uses. Judge it by that sum over its own standard error. The derived estimates have the gradient in the delta method. For a working model, use the weight that the coefficient puts on each cell (`_loadings` in `_estimand_kinds.py` has it up to scale for the identity link; other links need the projection's Jacobian). If this is too much for one row, withhold every quantity that is made from two or more estimates when any of them has $U>0$, and say so. Add to T8 two policies whose means are shown and whose difference, ratio, restricted-mean difference and slope are withheld, with the mutation "inherit only".

### 2. Major. A tilt followed by a fixed level is left out, and it reaches histories that nobody has

Section 1 leaves out a regimen "without a policy at any visit", where policy means `regimen.has_policy` or `plan.has_policy`. Neither is true for a tilt (`regimen.py:409`, `:886`). A tilt draws both levels at its visit, so a fixed level at a later visit is asked for after both of them. `IPSI({"q": DynamicRegimen("q", (Incremental(2.0), 1))})` is accepted.

Law: nobody untreated at visit 1 is treated at visit 2, n = 1,000. The regimen doubles the odds at visit 1 and then treats everyone. Two learners that differ only in what they give the untreated of visit 1 report .288 (.252 to .326) and .485 (.444 to .526). With logistic learners and a risk of .6 in the empty history, the interval covers in .17 of 30 samples. All read `influence_curve` (script C).

The hazard paths would act differently, because `PathSlots.draws` counts a tilt as a draw (`hazard.py`, `_enumerate_paths`). The two parts of the plan's definition therefore disagree.

**Remediation.** Compute $U$ for every regimen that draws at some visit: a policy, a modified policy or a tilt (`has_policy or has_tilt`). The formula already holds, with the observed share at the tilt. Correct the "Unchanged" item and question 1 of section 9, whose reason (the history is a function of the covariates) does not apply after a tilt. Add the case to T5 with the mutation "test `has_policy` only".

### 3. Major. `few_cluster_plugin` shows its interval, so it does not come first, and the count's reading of the few-cluster study is wrong

Section 2a says "`few_cluster_plugin` comes first" and T8 requires that "a few-cluster fit keeps `few_cluster_plugin`". Section 5 says that the flagged draws lie below the floors, "where the interval is withheld today". In the table of statuses `few_cluster_plugin`, `unmeasured_estimand_plugin` and `few_cluster_estimand_plugin` are all *shown* with a label. `precedent_status` puts a withheld status before a shown one, so the code of section 3 would withhold, and T8 would fail. An implementer who makes T8 pass leaves the harmful interval on show.

The late-start law at n = 1,000, iterated mean, 12 samples per count (script D):

| clusters | status today | mean $B$ | coverage of the shown interval |
| --- | --- | --- | --- |
| 4 | `few_cluster_plugin` | 11.0 | .42 |
| 8, 12 and 20 | `unmeasured_estimand_plugin` | 8 to 10 | .08 at each |

**Remediation.** State that the new status wins over every shown status, and reverse the T8 assertion. Only a fit whose status is withheld already keeps it. Correct section 5: below its floor the study's flagged draws lose a labelled interval that they show today. The conclusion (the floors do not move, one row in `recorded-before.md`) can stand if the count with fits confirms it.

### 4. Major. A jackknife or replicate refit that takes the new status does count as failed

Sections 2.5, 2a and 10 say that with a status "nothing new can fail" in refits. `refit_withheld` (`inference/cluster_jackknife.py`) counts a refit as failed when its estimate carries any parameter status outside a short list of exceptions, and `jackknife_estimates` and `refit_estimates` both read it. Item 5 of section 3 adds the new status to `PARAMETER_STATUSES`.

Script E puts a stand-in parameter status on every fit with $B\ge.5$. The three late starters of 1,500 units sit in one of 50 clusters. The full fit has $U=0$ and shows its interval. With `cluster_variance="jackknife"` the refit without that cluster has $B=8.4$, and the mean and the contrast both lose their interval with `jackknife_refit_plugin`. That contradicts sections 2.3 and T6, by which a history held by one unit does not lose the interval. T8 tests the bootstrap only, and the bootstrap reads no status.

**Remediation.** Decide the case and write it down. The status says nothing against the point value that the refit reports, so the consistent choice is to add it to the exceptions in `refit_withheld`. The delete-one variance then includes the jump of the estimate when the history empties. Add a jackknife fit and a `replicate_variance="refit"` fit of this kind to T8, with the mutation "leave the status out of the exceptions". Correct the row in 2a and the answer to finding 10.

### 5. Minor. The new status can hide the truncation status of a level and give a withheld contrast its interval back

`_estimates` hands the truncation status on to a contrast by reading the level's *final* status (`estimator.py:6227`). The new status precedes it, so on a level where both apply that line reads the new status and hands on nothing. The clipping rule is applied again to the contrast. The second rule (a few rows carry the curve) is read from the contrast's own curve, which can pass. In script F the level has $B=.85$ and meets the second rule, while the contrast has $B=.38$ and does not. That contrast is withheld today and would show an interval. Section 2 says that the row "withdraws intervals and adds none". `_policy_estimates` reads `level_of[...].inference` directly (`:6440`) and has the same problem in the other direction.

**Remediation.** Keep the status of each level from before the new test, and hand that one to the contrast in both functions. Add the case to T8.

### 6. Minor. "One place" does not set the field on every fit that is read

- `_msm_estimates` reads `msm_fit.fits`, a tuple inside a frozen `MSMRegimenFit`. Replacing the entries of `fits` does not change it.
- The truncation replay builds new fits (`estimator.py`, from line 14941, composed at 15030 and 15053). They have no stored $U$ unless it is copied from the draw's fits.
- With `isotonic=True` the unprojected fits are kept before the projection (just above line 10630) and composed a second time at 10667. The field must be set before that point.
- Item 7 needs the running $U$ at every visit. Item 1 returns it for the reported horizons only.

T8 would catch the first two. **Remediation.** Name these four in items 1 and 4, and add `isotonic=True` to T8.

### 7. Minor. T3 and T7 can pass under their mutations

T3 does not say that $U$ is compared with a number. On a route test that asserts only "withheld", the mutations "build the key with two levels" and "read one cause's events" can leave $U$ wrong and still above the cutoff. T7's mutation "drop the weights" does not fail for the paths when only the steps are tested. The prototype itself averages the path masses without weights. **Remediation.** Require the hand-computed $U$ in the three-level, two-cause fixture, and run T7 on the hazard paths and on the steps.

### 8. Minor. The standard error and $\sigma$ in $B$ have open cases

- Section 2.2 uses the standard error "that the fit would report", and item 3 the clustered one from the curve. They differ under `variance="policy_weighted"`, the jackknife, replicate weights, the boundary-node supplement and the corrected working-model curve. Choose one. The curve's own error is known where the status is stamped, and the plan should say that it is used even when the reported one is larger.
- $\hat\psi(1-\hat\psi)$ can be negative for `SDR`, whose estimate can leave [0, 1]. The comparison with a missing value is then false, so a contrast can miss the flag. Clip it at 0 and withhold when $U>0$ and $\sigma=0$.

### 9. Nit. The sum over two regimens ignores a shared empty history

When both policies use the same empty history, an error of the outcome model there cancels in part, so the bias of the contrast is at most $\sum_h |s_1(h)-s_2(h)|\,|\delta(h)|$ and not the sum. The sum is on the safe side. Say so in the docs, or store the shares by history.

### 10. Nit. `SurvivalDRTMLE` takes no policy

`drift.py` refuses every `DynamicRegimen`, so the row "where it accepts a policy regimen" can join the untouched routes.

## Checks without a finding

- **Theory, 2.1 and 2.2.** The bias is $U\delta$, carried shares are the right quantity, and the event-free factor belongs there. A history that empties because all its holders had the event adds nothing, as it should.
- **Paths on the hazard model, steps elsewhere.** Right: the two models read the policy at different histories.
- **Competing risks.** Events of any cause in $\hat S$ and each cause's own $\sigma$ are right. With rare events (risk .002 in the histories seen) $B$ stays far above .5, because the standard error falls with $\sigma$.
- **Held visits, repeats, whole sample in place of folds, the percentile bootstrap.** Right as written.
- **What the rule hides.** Small panels of three to five visits, as the plan says. In the plan's count, no registered cell above its floor loses a verdict.
- **Not repeated:** the plugin run over 124 test modules, the long-horizon counts, `rows.py` and the few-cluster study's own counts.

## Scripts

They import `proto2.py`, `late.py`, `late2.py` and `tilt.py` of `probes/`. Run them from a folder that holds copies.

**A, finding 1, `contrast()` and `ratio()`** (argument 30)

```python
"""two policies that differ only in the late start. Each level's own B below .5; their difference made by result.contrast()/ratio"""
import proto2 as proto, sys
from late2 import *
from cleverly.longitudinal import LTMLE
def one(a):
    n,l,s,m=a; proto.LOG.clear(); proto.MODE=m
    A=mk(.5,l,.8); N=mk(.5,0.,.8); A=DynamicRegimen("late",A.plan); N=DynamicRegimen("nolate",N.plan)
    o=dict(reference="never",horizons=[3],outcome_learner=lr(),treatment_learner=lr(),censoring_learner=lr(),random_state=0,n_folds=1,simultaneous=False)
    o.update(dict(survival_model="hazard",targeting="iterative") if m=="hazard" else dict(pseudo_learner=LinearRegression()))
    r=LTMLE({"late":A,"nolate":N,"never":0},**o).fit(draw_c(n,s),outcome=[f"Y{k}" for k in (1,2,3)],treatment=[f"A{k}" for k in (1,2,3)],censoring=[f"C{k}" for k in (1,2,3)],baseline=["W"])
    f=lambda x:f"risk_regimen[{x} @ t=3]"; e=r.estimates[f("late")]; e0=r.estimates[f("nolate")]
    c=r.contrast(lambda v:v[0]-v[1],[f("late"),f("nolate")]); rr=r.ratio(f("late"),f("nolate"))
    U={k:u for k,u,_ in proto.LOG}; t=truth(.5,l,.8); t0=truth(.5,0.,.8); sg=(e.psi*(1-e.psi))**.5
    return n,l,m,U["late"],U.get("nolate"),U["late"]*sg/e.plugin_std_error,U["late"]*sg/c.plugin_std_error,(c.psi-(t-t0))/c.plugin_std_error,c.ci[0]<=t-t0<=c.ci[1],rr.ci[0]<=t/t0<=rr.ci[1],e.ci[0]<=t<=e.ci[1],c.inference
if __name__=="__main__":
    J=[(n,l,s,m) for n,l in ((1000,.01),(1000,.02),(4000,.01)) for m in ("hazard","iter") for s in range(int(sys.argv[1]))]
    with ProcessPoolExecutor(3) as e: R=pd.DataFrame(list(e.map(one,J,chunksize=2)),columns="n l m U U0 Blevel Bcontrast z cov_c cov_rr cov_level inf".split())
    R["shown"]=R.Blevel<.5
    print(R.groupby(["n","l","m","shown"]).agg(U=("U","mean"),U0=("U0","max"),Bl=("Blevel","mean"),Bc=("Bcontrast","mean"),z=("z","mean"),cov_c=("cov_c","mean"),cov_rr=("cov_rr","mean"),cov_level=("cov_level","mean"),N=("z","count"),inf=("inf","first")).round(3).to_string())
```

**B, finding 1, working model**

```python
"""msm: the slope between two policies that differ only in the late start; each cell's own B below .5"""
import proto2 as proto,sys; from late2 import *
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
def one(a):
    n,l,s,m=a; proto.MODE=m; proto.LOG.clear()
    M=MSM(design=lambda label,horizon,w:np.column_stack([np.ones(len(w)),np.full(len(w),float(label=="late"))]),terms=("a","b"),design_kind="known",weights=lambda l,h,w:np.ones(len(w)),weights_kind="known")
    o=dict(horizons=[3],outcome_learner=lr(),treatment_learner=lr(),censoring_learner=lr(),random_state=0,n_folds=1,simultaneous=False,msm=M)
    o.update(dict(survival_model="hazard",targeting="one_step") if m=="hazard" else dict(pseudo_learner=LinearRegression()))
    A=mk(.5,l,.8); N=DynamicRegimen("nolate",mk(.5,0.,.8).plan)
    r=LTMLE({"late":A,"nolate":N},**o).fit(draw_c(n,s),outcome=["Y1","Y2","Y3"],treatment=["A1","A2","A3"],censoring=["C1","C2","C3"],baseline=["W"])
    U=proto.LOG[0][1]; b=r.estimates["msm_regimen[b]"]; f=[x for x in r.repeats[0].msm_fits[0].fits if x.regimen.label=="late"][0]
    p=f.psi_scaled; se=np.std(f.influence_curve_scaled)/n**.5; L=lambda q:np.log(q/(1-q)); link=str(M.link); g=L if "logit" in link else (lambda q:q); t=g(truth(.5,l,.8))-g(truth(.5,0.,.8))
    return m,U*(p*(1-p))**.5/se,(b.psi-t)/b.plugin_std_error,(None if b.ci is None else b.ci[0]<=t<=b.ci[1]),b.inference,link,b.psi,t
if __name__=="__main__":
    R=pd.DataFrame([one((1000,.015,s,m)) for m in ("hazard","iter") for s in range(12)],columns="m Bcell z cov inf link b t".split()); print(R.groupby(["m","link","inf"])[["Bcell","z","cov","b","t"]].mean())
```

**C, finding 2**

```python
import warnings; warnings.filterwarnings("ignore")
exec(open("tilt.py").read().split("for ln in")[0])
class C2(Const):
    def fit(self,x,y,sample_weight=None): self.seen=np.unique(np.asarray(x)[:,-1]); return super().fit(x,y) if hasattr(super(),"fit") else self
    def predict_proba(self,x):
        x=np.asarray(x); p=np.where(x[:,-1]==0,.9,.3); C2.log.append((x.shape,np.unique(x,axis=0).tolist())); return np.c_[1-p,p]
C2.log=[]
class AR(LinearRegression):pass
regs={"static after tilt":(Incremental(2.0),1)}
# survival-free mean outcome; cohort where nobody with A1=0 has A2=1
for nm,pl in regs.items():
  for ln in (Const(.3),C2(.3)):
    r=IPSI({"q":DynamicRegimen("q",pl)},outcome_learner=ln,pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(C=np.inf),n_folds=1,random_state=0,simultaneous=False).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]])
    print(nm,type(ln).__name__,table(r),[str(x)[:120] for x in proto.LOG] if "proto" in globals() else "")
print(C2.log[:2])
# simulation with logistic learners: truth 0.9 risk in the empty history
def sim(s,n=1000):
    g=np.random.default_rng(s); W=g.integers(0,2,n); A1=g.integers(0,2,n); A2=np.where(A1==1,g.integers(0,2,n),0); Y=(g.random(n)<.3)*1.
    d=pd.DataFrame(dict(W=W,A1=A1,A2=A2,Y=Y)); lr=lambda:LogisticRegression(C=np.inf,max_iter=1000)
    out=[]
    for pl in regs.values():
        e=next(iter(IPSI({"q":DynamicRegimen("q",pl)},outcome_learner=lr(),pseudo_learner=LinearRegression(),treatment_learner=lr(),n_folds=1,random_state=0,simultaneous=False).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]]).estimates.values()))
        out.append((e.psi,e.ci,e.inference,e.support.label))
    return out
t=(1/3)*.6+(2/3)*.3   # delta 2 on odds 1: P(A1=1)=2/3; Y risk .6 in (0,1), never seen
R=[sim(s) for s in range(30)]
for j in (0,): print("truth",t,"mean",np.mean([r[j][0] for r in R]),"cover",np.mean([r[j][1][0]<=t<=r[j][1][1] for r in R]),R[0][j][2:])
```

**D, finding 3**

```python
import proto2 as proto; from late2 import *
from cleverly._inference_status import precedent_status
print("precedent of few cluster + a withheld parameter status:",precedent_status(("few_cluster_plugin","truncated_cumulative_plugin")))
from cleverly.longitudinal import LTMLE
t=truth(*P)
for J in (4,8,12,20):
  out=[]
  for s in range(12):
    d=draw_c(1000,s,0.); d["id"]=np.arange(1000)%J; proto.MODE="iter"; proto.LOG.clear()
    r=LTMLE({"late":mk(*P),"never":0},reference="never",horizons=[3],outcome_learner=lr(),treatment_learner=lr(),censoring_learner=lr(),pseudo_learner=LinearRegression(),random_state=0,n_folds=1,simultaneous=False).fit(d,outcome=["Y1","Y2","Y3"],treatment=["A1","A2","A3"],censoring=["C1","C2","C3"],baseline=["W"],id="id")
    e=r.estimates["risk_regimen[late @ t=3]"]; out.append((e.inference,e.ci is not None and e.ci[0]<=t<=e.ci[1],proto.LOG[0][1]*(e.psi*(1-e.psi))**.5/e.plugin_std_error))
  print(J,"clusters",out[0][0],"interval shown, covers",np.mean([x[1] for x in out]).round(2),"B",np.mean([x[2] for x in out]).round(1))
```

**E, finding 4**

```python
"""jackknife: one cluster holds the last units of a history. does a parameter status in a refit withhold the interval of the full fit? emulate with a stamped status"""
import proto2 as proto; from late2 import *
from cleverly.longitudinal import estimator as E
from cleverly._inference_status import precedent_status,TRUNCATED_CUMULATIVE_STATUS
# emulate section 3 with an existing parameter status: stamp the record "truncated_cumulative_plugin" on fits with B>=.5
orig=E._truncation_status; proto.MODE="iter"
def ts(status,curve,flags,*,truncation,name,cluster):
    from cleverly.inference.influence import influence_variance
    s=orig(status,curve,flags,truncation=truncation,name=name,cluster=cluster)
    U={k:u for k,u,_ in proto.LOG[-1:]}.get("late",0.)
    se=influence_variance(np.asarray(curve,float),cluster)**.5
    if "late" in name and U*.42/se>=.5: H.append((name,round(U,3),round(U*.42/se,2))); return precedent_status((s,TRUNCATED_CUMULATIVE_STATUS))
    return s
H=[]; E._truncation_status=ts
d=draw_c(1500,3,0.); d["id"]=np.arange(1500)%50
# only cluster 7 holds late starters: two units
el=np.flatnonzero((d.id==7)&(d.A1==0)&d.A2.notna()); d.loc[el[:3],"A2"]=1.; d.loc[el[:3],["Y2"]]=0.; d.loc[el[:3],"C2"]=1.; d.loc[el[:3],"A3"]=[0.,1.,1.]; d.loc[el[:3],"C3"]=1.; d.loc[el[:3],"Y3"]=[0.,1.,0.]
z=np.flatnonzero((d.id==7)&(d.A1==0)&(d.A2==0)&d.A3.notna()); d.loc[z[:2],"A3"]=1.; d.loc[z[:2],"C3"]=1.; d.loc[z[:2],"Y3"]=0.; print(len(el),len(z))
z=np.flatnonzero((d.A1==1)&(d.A2==0)&d.A3.notna()); d.loc[z[::2],"A3"]=1.; print("late starters",((d.A1==0)&(d.A2==1)).sum(),"in cluster 7 only")
from cleverly.longitudinal import LTMLE
def f(**kw): return LTMLE({"late":mk(*P),"never":0},reference="never",horizons=[3],outcome_learner=lr(),treatment_learner=lr(),censoring_learner=lr(),pseudo_learner=LinearRegression(),random_state=0,n_folds=1,simultaneous=False,**kw).fit(d,outcome=["Y1","Y2","Y3"],treatment=["A1","A2","A3"],censoring=["C1","C2","C3"],baseline=["W"],id="id")
for kw in ({},dict(cluster_variance="jackknife")):
    H.clear(); r=f(**kw); print(kw,{k:(round(e.psi,3),e.inference) for k,e in r.estimates.items()},len(H),H[:2])
print(d.loc[list(el[:3])+list(z[:2])])
```

**F, finding 5**

```python
"""T2 of a level is lost when the unseen status replaces it: precedence and the read of line 6227, on synthetic curves"""
import numpy as np
from cleverly.longitudinal.estimator import _truncation_status as T
from cleverly._inference_status import TRUNCATED_CUMULATIVE_STATUS as TR
g=np.random.default_rng(0); n=1000
a=np.zeros(n); k=g.choice(n,40,replace=False); a[k]=g.normal(size=40)*g.choice([1,3],40); a-=a.mean(); a*=.01*n**.5/a.std()
b=g.choice([-1.,1.],n)*.02*n**.5; fl=[(False,True)]; kw=dict(truncation="auto",name="x",cluster=None)
print("level",T("influence_curve",a,fl,**kw),"| contrast from its own curve",T("influence_curve",a-b,fl*2,**kw))
U,psi=.05,.03; s=(psi*(1-psi))**.5; print("B level",U*s/.01,"B contrast",U*s/((a-b).std()/n**.5))
```
