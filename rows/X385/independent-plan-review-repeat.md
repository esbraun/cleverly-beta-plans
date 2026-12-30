# X385 independent plan review, second round

Scripts and outputs: [evidence-review/repeat](evidence-review/repeat/). The report calls that folder `scratch`.

**Verdict — amend**

**2 blockers, 2 major, 5 minor**

Round-one blockers 1 and 3 are closed. Blocker 2 remains open. The plans still allow different floors and can miss a constant treatment level for a projected coefficient.

## Blocker — Availability changes extrema as well as sums

§5, `rows/X385/plan.md:214-220`. High confidence. Round-one blocker 2 remains open.

The specified subtraction cannot update `scmin`, `scmax` and `sitmax` when the removed pair owned an extreme. They are taken over shown rows in `tests/studies/few_cluster_moments.py:187-215`. With losses, `few_cluster_sequential.py:306-324` imputes at those extremes. Checking the unmasked subtraction against the original cannot catch this error.

In a licensed final look with 40 losses I removed 71 pairs, including the largest IID SE and 70 low ones. Cluster SE is 1 and errors alternate ±1. I collapsed the completed stream into one block to isolate the decision. The three rows per setting are original, corrected sums with stale maximum, and full rebuild. At .795 the shipped decision goes **pass, fail, pass**. With a heavy pilot preventing early passes and no early fail, placing this cell at the top of a previously passing ladder gives a false raise to 40. The lower bound on floors cannot fix an erroneous increase.

`switch.py`

```python
import runpy
import numpy as np,pandas as pd
from tests.studies import few_cluster_moments as fm,few_cluster_sequential as seq
arms=(fm.POSITIVE_ARM,fm.CONTROL_ARM)
import random
h=random.Random(385)
for m0 in (.79,.795):
 a0=[h.uniform(m0-.08,m0+.08) for i in range(7889)]+[1.6]+[.55]*70
 data=pd.DataFrame(dict(cell="a",estimate=np.tile([-1.,1.],3980),truth=0.,replicate=np.arange(7960)))
 for arm in arms:
  for key,val in zip(fm.ARM_FIELDS,[1. if arm==arms[0] else a0,0,1,0,2.]):
   data[key+'__'+arm]=val
 def read():
  return fm.moments(data,arms=arms,audit=8000).iloc[0].to_dict()
 base=read()
 for arm in arms:
  data.loc[7889:,"withheld__"+arm]=1
  data.loc[7889:,"covered__"+arm]=0
 after=read()
 for row in [base,dict(after,sitmax=1.6),after]:
  print(m0,seq.decide(row,look=8000,lost=40,licensed=True).decision,round(seq.imputed_bounds(row,8000,40,2.584,seq.COMPONENTS)['C1'],6))
```

```text
0.79 pass 0.794403
0.79 pass 0.796342
0.79 pass 0.791869
0.795 pass 0.799024
0.795 fail 0.801001
0.795 pass 0.796564
```

In the positive rows of the committed `properties.csv` files, 24,167 design and 9,497 MSM decisions have losses. These measure exposure. I did not estimate the reversal rate (`floor.py`).

Rebuild the affected block when an extreme is removed or ownership is uncertain. Use the driver's audit block 0 and look blocks 1–5. Recenter **both deltas and the base** to the same cell shift before subtracting powers. Rebuild numerically ambiguous decisions. Verify against a full key, since subtracting identical contributions is a vacuous baseline check.

Also specify the resolution pass. The two `property-not-decided.csv` files contain 31,466 and 58,833 rows. The 697 open positive design rows are a different count, since the control can decide failure. `few_cluster_longitudinal_looks.py:526-567,811-869` stops by fit when no nondeferred cell remains open. Recompute which failures still stand for deferred cells, release uncovered cells and run resolution on the same streams. Check kept plus lost equals the requested look before calling `replay`, which otherwise reads an absent next block as unchanged sums. Regenerate the undecided table and call `routes` with it. `few_cluster_longitudinal_record.py:500-535` rejects uncovered omissions. A stopped cell with no prior verdict has no “deciding look” to resume from.

## Blocker — A coefficient can read only some rows of a regimen

§§2.2, 3 and T9, `rows/X385/plan.md:68-76,103,148-152,178`. High confidence.

A single rule treats W above .5. The identity working model has columns 1−V and V. The high coefficient is the rule mean for V=1, with truth .5×10 + .5×5 = 7.5. Its Jacobian is diagonal. The outcome multiplier is exactly zero at V=0, even for treated followers with nonzero clever covariate. This follows from `src/cleverly/longitudinal/msm.py:1124-1134,1173-1181`. Both coefficients read the same regimen. Testing its level once and then asking which coefficients read that regimen misses the defect. This partition comes directly from the requested coefficient. It requires no search for covariate subgroups. `src/cleverly/_model_scope.py:127-131` drops this information by maximizing over people.

With randomized treatment and 400 people, 75/120 draws at 1% and 11/120 at 5% had a constant treated level for the high coefficient. Every such interval was shown and none covered. Columns count shown today, flagged by the shared regimen mask, flagged using the high coefficient's nonzero rows, covered today, and flagged for the low coefficient.

`msm.py`

```python
import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.msm import MSM
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.simplefilter("ignore")
def design(label,t,h):
 v=np.asarray(h["V"])
 return np.column_stack((1-v,v))
d=DynamicRegimen("r",(lambda h:1.*(h["W"]>.5),),rule_kind="known")
model=MSM(design=design,terms=("low","high"),link="identity",design_kind="known")
for prob in [.01,.05]:
 rows=[]
 for s in range(120):
  g=np.random.default_rng(38500+s)
  a,v=g.integers(2,size=(2,400)); w=g.random(400)
  on=(a==1)&(w>.5); hot=on&(v==1)
  y=np.where(hot,10/prob*g.binomial(1,prob,400),g.gamma(2,2.5,400))
  if np.ptp(y[hot]): continue
  r=LTMLE({"r":d},msm=model,n_folds=1,random_state=0,q_bounds=(-1,2000),
    outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(
    pd.DataFrame(dict(A=a,V=v,W=w,Y=y)),outcome="Y",treatment=["A"],baseline=["V","W"],time_varying=[[]])
  e=r.estimates["msm_regimen[high]"]
  rows.append((e.supplies_inference,np.ptp(y[on])==0,np.ptp(y[hot])==0,
   e.supplies_inference and e.ci[0]<=7.5<=e.ci[1],np.ptp(y[on&(v==0)])==0))
 print(prob,len(rows),np.sum(rows,0),flush=True)
```

```text
0.01 75 [75  0 75  0  0]
0.05 11 [11  0 11  0  0]
```

Intersect each regimen's scored mask with the coefficient's row support **before** testing each level. For the first-order projection use the corresponding component of the solved weighted design, including the fitted link Jacobian and projection weights. The test above reduces to multiplying by V or 1−V. It removes all 86 misses and no sibling interval. Cover the analogous hazard projection and verify support against the corrected curve where used. Keep the separate inheritance rule for contrasts. T9's all-zero regimen control cannot catch a partially zero column. Include these fits in §5 even with a known treatment rule. Also cover SDR and IPSI projections through `longitudinal/msm.py:1522-1552`.

## Major — The proposed bound still needs a small-sample condition

§§2.4 and 9 question 1, `rows/X385/plan.md:122,260`. High confidence. This concerns the new explanation and comparison.

Even for independent units with identical risks and equal weights, the maximum of p(1−p) on [0,U] is attained at min(U,.5). At 95%, U = 1−.025^(1/m) exceeds .5 for m=1 through 5. For four followers with p=.5, no events has probability .0625. The variance .25 exceeds U(1−U)=.239521. At one follower the shipped expression gives .024375. At six it gives .248340 and the two formulas agree.

`src/cleverly/inference/node_variance.py:69-105` and `src/cleverly/longitudinal/sequential.py:5397-5406` use U directly. `rows/X385/probes/rev1/widen.py:36-39` caps it. The reach check in `longitudinal/estimator.py:12726-12743` has no six-unit minimum. State the condition U≤.5 for the equality and distinguish the capped calculation in the experiment. The requested disclosure can be fixed without changing the shipped supplement or the order of work.

## Major — The replay misses retained estimates whose labels change

§§1, 5, 8, `rows/X385/plan.md:31,202-210,218-220,249-251`. High confidence.

The promise about labels conflicts with the overlay. Step 5 compares labels on the draws of a replay run before the floors change. An unflagged draw need never enter that comparison. The floor lookup uses effective clusters in `src/cleverly/inference/cluster.py:2281-2294`.

The shipped floor is 30. In the study's 39-cluster property stream, followers have both event values but a flat A2 or A3 level in 230/1,000, 427/2,000 and 640/3,000 draws. Even giving every other draw a hit precludes early passage and gives a failure bound of .810694 at 3,000 (`few_cluster_sequential.py:417-436`). This implies 40 at the end of the ladder under the stated mask. Both mechanism cells are gated and nondeferred in the pilot. This bounds coverage. I did not rebuild the entire floor.

`upper.py`

```python
from tests.studies import few_cluster_longitudinal_designs as D,few_cluster_sequential as S
import numpy as np
name="k3_l3_none_survival"; d=D.law.DESIGNS_BY_NAME[name]; print(d.top,flush=True)
x=0
for i in range(8000):
 f=D.law.draw(d,39,'equal40',D.draw_seed(name,'equal40',39,i,'property'),latent='scaled')
 a,b,c,u,v,y=(f[k].to_numpy() for k in ("A1","A2","A3","L2","L3","Y3"))
 k=(a==d.top)&(b==np.where(u==1,d.top,0))&(c==np.where(v==1,d.top,0))
 if k.any() and np.ptp(y[k]) and any(len(z) and not np.ptp(z) for arm in (b,c) for j in (0,d.top) for z in [y[k&(arm==j)]]):x+=1
 if i+1 in S.LOOKS:
  t=i+1; h=S.coverage_bound({"hits__t_reference":t-x},t,S.Z_FAIL)
  print(t,x,h.point,h.toward_fail,flush=True)
  if t>=3000 and h.toward_fail<.90:break
```

```text
2
1000 230 0.77 0.8121123221605975
2000 427 0.7865 0.8157689146724505
3000 640 0.7866666666666666 0.8106940721588125
```

The first five draws all escape the level flag. Three labels change with that overlay. All five retain inference and identical limits.

`label3.py`

```python
from tests.studies import few_cluster_longitudinal_designs as D
import cleverly._inference_status as S
import numpy as np
name="k3_l3_none_survival"; d=D.law.DESIGNS_BY_NAME[name]
old=S.LONGITUDINAL_ESTIMAND_FLOORS
key=("ltmle_cross_fitted",S.PanelDesign(3,3,"none","survival"),"rule_mean")
print(old[key],flush=True)
for i in range(5):
 f=D.law.draw(d,39,"equal40",D.draw_seed(name,"equal40",39,i,"property"),latent="scaled")
 def fit(floor):
  S.LONGITUDINAL_ESTIMAND_FLOORS={**old,key:floor}
  r,_=D.fit_draw(d,f,39,key[0],"estimated")
  x=next(x for x in r.fits.values() if x.horizon==3 and x.regimen.label=="rule")
  m=x.steps[-1].clever!=0
  flat=any(f.Y3[m&(f[k]==v)].nunique()==1 for k in ["A2","A3"] for v in (0,2))
  e=r.estimates["risk_regimen[rule @ t=3]"]
  return flat,e.inference,e.supplies_inference,e.plugin_interval,e.floor_reason
 a=fit(30);b=fit(40)
 print(i,*a[:3],b[1],b[2],a[3]==b[3],a[4],flush=True)
```

```text
30
0 False few_cluster_estimand_plugin True few_cluster_estimand_plugin True True None
1 False influence_curve True few_cluster_estimand_plugin True True None
2 False influence_curve True few_cluster_estimand_plugin True True None
3 False few_cluster_estimand_plugin True few_cluster_estimand_plugin True True None
4 False influence_curve True few_cluster_estimand_plugin True True None
```

Qualify §1 to allow floor labels to change. After deriving the overlay, replay the label lookup for all affected routes including unflagged draws, compare step 5 against that result, and check the limits separately. Here that accounts for all three changes with zero changes to limits.

## Minor — The 26 draws do not all reach the direct reader

§5, `rows/X385/plan.md:202-208`. High confidence. `tests/studies/sdr_repeated_properties.py:703-731` loops over five horizon-3 targets. The old 26 combine 10 at horizon 2 and 16 at horizon 3. Reading earlier treatments adds five at horizon 3. The right counts are 31 flagged draws and 21 reaching this reader, including 42 rule means and contrasts. Use the actual target list. In a separate status substitution on the 16 last-treatment cases, all 32 direct SE accesses raised and all 32 retained triples matched.

`stud.py`

```python
from tests.studies import sdr_repeated_properties as sr
import numpy as np, warnings
warnings.simplefilter("ignore")
print(sr.GATED_LABELS,sr.RULE_LABEL)
spec=next(x for x in sr.FIT_SETS if x[0]=='correction_necessity')
counts=np.zeros(5,int)
for (p,) in sr._payloads((spec,)):
 f=sr._draw(p); k=f.A1==1; flags=[]
 for t in (2,3):
  k &= (f[f'A{t}']==(f[f'Y{t-1}']>0)) & f[f'Y{t}'].notna()
  for j in range(2,t+1):
   flags.append(any(f[f"Y{t}"][k&(f[f"A{j}"]==a)].nunique()==1 for a in [0,1]))
 counts+=flags+[any(flags),any(flags[1:])]
 if not any(flags):continue
 r=sr.fit(f,"mechanism_correct")
 for x in r.fits.values():
  if x.regimen.label==sr.RULE_LABEL and x.horizon==3:
   assert np.array_equal(x.steps[-1].clever!=0,k)
print(counts)
```

```text
('never_t3', 'always_t3', 'rule_t3', 'always_vs_never_t3', 'rule_vs_never_t3') treat then treat after an outcome
[10  5 16 31 21]
```

## Minor — Mixed visits need an identity test

§§1, 2.2, 3 and T7, `rows/X385/plan.md:54,84-93,150,176`. High confidence in the dispatch gap. I could show potential over-withholding only.

A mixed visit forms no groups but determines whether another visit counts. In `mixed.py` (seed 385, 400 people), visit 1 leaves A alone and visit 2 leaves B alone and shifts D by 0 or .1. Both fits show intervals, all 400 score, treated outcomes are constant and the mean minus the sample mean is 0 or .000404. `policy_moves_dose` says both policies move. `joint_policy_moves` says false then true. See `src/cleverly/interventions/policy.py:2914-2940,5306-5328`. The mixed resolver returns only realized values (`longitudinal/regimen.py:2028-2044`).

Specify componentwise identity for mixed visits, testing all categorical levels and the declared dose maps on positive branches. The zero shift exempts this plan. A shift of .1 exposes A. Add both to T7.

## Minor — Two readings of an event visit

§§2.2, 3 and T3–T4, `rows/X385/plan.md:82,153,172-173`. High confidence. Line 153 says only the horizon's visit is read by level. Line 82 says every categorical visit. In `prefix.py` (seeds 385–387, n=800), the rule treats above W=.5 then treats everyone. The second event has risk 0 for A=1 and .15 otherwise. All six baseline fits show inference. IPW has 166, 180 and 168 scored rows, varying at B=1 but flat at A=1 in all three. Reading only B misses all three. Say “use the horizon's event, group by each categorical visit through that horizon” and run T4 on both baselines.

## Minor — A longitudinal reader can change its diagnostic

§§4–5, `rows/X385/plan.md:170,204-208`. High confidence in the exception. I did not establish a gate reversal. `rows/X345/plan.md:33` already explains the variance change. In `jk.py` I inserted the status at the mean builder on a 16-PSU JK1 panel (seed 385). With one exception, checking all refits falsely failed replicate 0. Checking only the full sample restored today's .032839 with no failures. With no exception, the full-sample flag removed the refit covariance and changed .032337 to .033713. Relabeling a finished estimate retains the wrong number.

Restrict the bitwise promise to unchanged variance sources. Insert the status before design inference and derived estimates, including inside the preflight replay. Use T1's equality on the ordinary fit and check the fallback explicitly in T6.

## Minor — T3 needs negative controls and a replacement assertion

§§2.2, 4, `rows/X385/plan.md:73-78,172,184-187`. High confidence by source. `src/cleverly/longitudinal/drift.py:1248-1249` and `collaborative.py:182-184` admit only static binary arms. No public mixed-level positive case exists there. The drift risk residual actually uses arm × (weight − h_l), while the stored hazard array holds arm × inverse probability (`drift.py:904-919,1547-1559`). Skipping a new level check can pass both tests. Mark them as unchanged controls, test an erroneous override, and list IPSI explicitly with its stitched residual weight (`ipsi.py:449-457,653-661`). Replace the opposite expectation in X345 T14a (`rows/X345/plan.md:188`) for one constant level in a varying node.

## Checks with no finding

**Round-one blocker 1 — closed.** In `policy.py`, fixing one treatment and leaving the other natural gave flags (true, false) and (false, true) in the two orders. Both intervals show today. Reading every categorical visit through the horizon catches both, consistent with the 47/47 misses in each order in the challenge. The exemption for an entirely natural plan is explicit.

**Observed course and T7.** No finding for the single-treatment cases. At seed 392 with 500 rows, the point codes and longitudinal maps agreed on identity, changing an unreceived level at one history and swapping the levels there. They found 0, 1 and 1 changed histories, even after censoring the first 40 outcomes including that history. The flat treated group had 248 and 227 scored rows. In the binary run (`check.py`), for those three policies, equal factors (2,2), tilt 2 and a stochastic rule equal to the declared .5 law, today's point availability was 110100 complete and 111100 censored. Longitudinal availability was 111111. The proposed exemption is 100100 in both (1 means exempt). This tests level flags independently of other statuses.

Use positive branch mass per row on the resolved maps (`longitudinal/regimen.py:1906-1925`). Keep the identity decision before translating known tilts. Public LTMLE with declared probabilities accepted 1 and 2 but cleared both factor tuples (`joint.py`, `estimator.py:8409-8446`). The declaration survives. IPSI handles estimated tilts. A stochastic declaration remains a rule even at the same density.

**Round-one blocker 3 — closed.** For Gaussian g-computation I computed z = diag(v) X (X′ diag(v) X)⁻¹ b with v the fitted-row weights and b = (1, weighted mean W, .25). The mask was |z| > 1e−10 max |z|. In `stack.py`, seed 389, 400 people, the unweighted, weighted with missing outcomes, and one-weight perturbation cases retained 350, 245 and 281 rows. Treated W=0 contributed 0, 0 and 36. The first two flag, the third varies. All show today. Values 7.410719, 7.409097 and 7.415975 matched z′Y. All 12 outcome perturbations agreed within 1e−8. Two folds were refused.

Use absolute magnitudes after multiplying by fit weights, including in T3. The prototype omits that weight in the cutoff. At a constant last event with no regression, `more.py` found 155 clever rows and constant node 2, already withheld. The fallback preserves that check. If the chain stops before a fitted last regression its propagated multiplier is zero (`longitudinal/baselines.py:288-311`). The threshold is a numerical convention.

**Other coefficients and separable effects.** No finding for ordinary means when the table denotes nonzero support. Iterated residuals, SDR's cumulative product, direct Riesz's learned product and IPW's final event term agree after observation, risk and positive-weight filtering. Normalization and preceding survival can scale the coefficient. Use the horizon's cause and survival through the preceding visit. See `longitudinal/sequential.py:5516-5524`, `sdr.py:351-383`, `riesz/longitudinal.py:708-710`, `baselines.py:649-684,752-782`. The separable builder checks the relapse arm for relapse, the competing arm for its hazard and the full competing cell in the relapse arm (`separable.py:1639-1653`). Its two T3 controls distinguish a mistaken union.

**T4–T5 and isotonic values.** No finding. In `causes.py` (seed 385, n=800), both recursions showed all four estimates. Swapping causes only at visit 2 exchanged the treated spreads (0,1) and (1,0) on the same survivors. Use a held treatment and allow earlier events. Test repeated outcomes separately. RMST through h reads risks before h. Test h+1 as the positive case, and check the actual components of ratios, restricted contrasts and incidence totals.

In `iso.py` two of 60 seeds (8, 59, n=240) pooled a flagged second horizon with a clean first. At seed 8, .315539 and .307018 became .311278. Each has weight ½ in both displayed values. With a second regimen, `band.py` gave 9 members today, 7 with horizon-only exclusion and 5 with block inheritance. The latter retained the three never risks, rule risk 3 and contrast 3. Build from unprojected members and also exclude withheld displayed values as in `longitudinal/estimator.py:9477-9496,12420-12432`. Carry block membership from lines 5084–5096, including an unchanged middle member and excluding hazard limits. The moves list alone is insufficient and line 15754 discards it on replay.

**Refits and T6.** No finding on switching the level check off only in the four refitter copies. Refits supply point values. The full fit decides covariance eligibility (`inference/cluster_jackknife.py:664-700`, `replicate.py:1058-1090`). The JK1 result above agrees with the first review’s point jackknife example. I found no needed record lost for a retained parameter or wrong interval caused by this switch. Keep whole-arm failures and genuine fit failures. Test linearization, refits, splits and bootstrap separately. Supply replicates through `LongitudinalData.from_frame`. Public truncation replay checks equality at fitted bounds, but T6 needs the private replay estimates at other bounds. The table omits status (`longitudinal/estimator.py:16058-16069,16537-16587`).

**T8–T11.** In `tests.py`, a two-fold fitted policy at seed 3 had one separated fold, no constant node and a flat level. T8 can read both records. T9's hazard coefficient was already withheld for too few deciding units at one visit. Two visits gave a shown sparse-arm interval, so the amended control is feasible. Add the partial support case above. No finding on T10 or T11. Use declared probabilities for AdaptiveIPTW, separate missingness from the level flag and compare a rule with a static arm containing varying nonfollowers. The earlier `supp.py` example supplies T11's empty first visit and varying second node with a flat level. Test the supplement separately from the winning status.

**Price and question 1.** No finding on the three rows or the decision to withhold. With 1,200 seeds per row, `price.py` used the displayed `ci` for both mean and contrast.

| Treated share, risk, n | Flagged | Mean covered | Contrast covered |
|---|---:|---:|---:|
| .10, .05, 400 | 537 | 519 (.966) | 516 (.961) |
| .02, .10, 1,000 | 561 | 545 (.971) | 552 (.984) |
| .02, .005, 1,000 | 1,156 | 1,095 (.947) | 1,112 (.962) |

In `risk.py` I grouped identical binomial counts for 12,000 trials per sparse law, seed 345. With four high-risk followers the displayed means covered 990/1,490 (.664) and 944/1,525 (.619) conditional on a flat group. All were shown and 1,490 and 1,524 were labelled supported. A blanket binary exemption would restore many useful intervals and these misses. A count cutoff cannot control unequal influence. Keep the precaution pending X387. These conditional experiments establish neither a general coverage guarantee nor an optimal cutoff.

**Replay checks.** No finding on the paired sums, first deciding look or upward overlay in isolation. In `key.py` the eight-cluster equal40 two-visit survival key reproduced all 161 looks from 672 blocks with no losses. In the 100-draw audit block 12 flags reduced both shown counts to 88. Positive hits went 92→82 and control hits 69→62. After `reshift` the largest checked sum error versus rebuilding was 1.11e−16. Extremes survived in this block.

Steps 1–5 can stop a row if applied at the builders. Start with all 248 registrations, including summary-only and joint readers. Use a data-only screen only where it contains every possible flag. Rebuild derived estimates, bands and study-specific contrasts, including the alternate reference in `tests/studies/few_cluster_longitudinal_designs.py:535-542,614-618`. Temporarily adapt direct readers in step 3. In `gate.py` the study reader rejected a five-member band for a declared nine-member family (`evidence/simultaneous.py:535-555`). A required gate left in that state must stop the row. I found no basis for clearing every study from the old inventory.

## Limits

I reviewed the amendment at `08a42a37` against `3447345d`. Neither planned implementation was available. I tested selected public fits, independent masks and in-memory status substitutions. I did not run the full registry, reconstruct all floors, or verify the future warnings, serialization, plots and every test combination. Some large records were absent. The specified interpreter could not read some installed packages, so I used an existing dependency directory after the requested source entries and verified NumPy 2.5.5 and the library import. No network or worktree edits.

## Commands and tools

- PowerShell with `git rev-parse`, `git diff ad95a998 08a42a37 -- rows/X385/plan.md rows/X385/scope.md`, `git status`, `rg`, `Get-Content`, `Select-String`, `Select-Object`, `Get-ChildItem`, `Get-Item`, `Get-Command`, `Get-Date`, `Get-Process`, `Measure-Object`, `Set-Content`, `uv cache dir --offline` and .NET file I/O.
- Python 3.13 via `runpy` with bytecode disabled and single-thread numerical settings. Scripts were `version.py`, `registry.py`, `floor.py`, `switch.py`, `key.py`, `upper.py`, `label.py`, `label2.py`, `label3.py`, `msm.py`, `more.py`, `stack.py`, `policy.py`, `mixed.py`, `joint.py`, `prefix.py`, `causes.py`, `iso.py`, `band.py`, `gate.py`, `jk.py`, `tests.py`, `stud.py`, `check.py`, `price.py` and `risk.py`.
