**Amend**

**1 blocker, 3 major, 5 minor.** I reviewed X345 rev 7 at `71df8c71` against cleverly-tmle `3447345d`. The whole-arm and whole-follower checks can ship independently of X385. The proposed change also restores some intervals, which invalidates the reason for skipping calibration. I found no demonstrated loss of a registered pass.

## Blocker · §§2.2, 4 T3 and 5 · The calibration waiver rests on a false premise

High confidence. `plan.md:70,143,175,210–214`, `targets/builtin.py:1103–1115`, `estimators/tmle.py:11874–11909`. Today conditional effects record no reads. On a binary outcome every code therefore counts. Restricting the read to the pair restores two intervals when only arm 2 is constant. The experiment substitutes the pair in memory for this fixture only. The four points stay fixed.

Keep T3’s pair rule. Remove the withholding-only justification, count gains as well as losses and check conditional coverage for the newly shown pairs, including their bands and refits, before waiving calibration. I found no evidence that the two new intervals undercover.

`three.py`

```python
import inspect,textwrap,warnings,numpy as np,pandas as pd
from cleverly.estimators.tmle import TMLE
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(345)
a=g.integers(3,size=1200)
f=pd.DataFrame(dict(A=a,Y=(a!=2)*g.binomial(1,.4,len(a)),W=g.normal(size=len(a))))
def fit():
 return TMLE(estimands=["att","atc"],random_state=0,outcome_learner=LogisticRegression(),
  treatment_learner=LogisticRegression()).fit(f,outcome="Y",treatment="A",covariates=["W"]).single()
old=TMLE._estimates_for
r=fit()
src=textwrap.dedent(inspect.getsource(old))
# Only for this fixture with reference 0 and nonreference levels 1 and 2
src=src.replace("else frozenset(codes)","else frozenset((0,1 if '[1.' in estimate.name else 2))")
d=old.__globals__.copy()
exec(src,d)
TMLE._estimates_for=d["_estimates_for"]
try:u=fit()
finally:TMLE._estimates_for=old
for k in r.estimates:
 print(k,r[k].inference,u[k].inference,r[k].psi==u[k].psi,np.round(u[k].plugin_interval,4))
```

```text
att[1.0 vs 0.0] constant_arm_cell_plugin influence_curve True [-0.1132  0.0214]
att[2.0 vs 0.0] constant_arm_cell_plugin constant_arm_cell_plugin True [nan nan]
atc[1.0 vs 0.0] constant_arm_cell_plugin influence_curve True [-0.1189  0.0155]
atc[2.0 vs 0.0] constant_arm_cell_plugin constant_arm_cell_plugin True [nan nan]
```

On this law the true effects for 1 versus 0 are zero. Both intervals appeared in all 500 fits. ATT covered 476 times and ATC 480. This supports the narrow change on this law only. `gains.py` reuses the setup above and prints exact binomial limits.

```python
from pathlib import Path
exec(Path("scratch/three.py").read_text().split("try:u=fit()")[0])
from scipy.stats import binomtest
cover=[];shown=[]
try:
 for i in range(500):
  g=np.random.default_rng(345+i)
  a=g.integers(3,size=1200)
  f=pd.DataFrame(dict(A=a,Y=(a!=2)*g.binomial(1,.4,len(a)),W=g.normal(size=len(a))))
  r=fit()
  arm=[e for k,e in r.estimates.items() if '[1.' in k]
  shown.append(sum(e.supplies_inference for e in arm))
  cover.append([e.plugin_interval[0]<=0<=e.plugin_interval[1] for e in arm])
finally:TMLE._estimates_for=old
print(sum(shown),len(cover))
for s in np.sum(cover,axis=0):print(s,binomtest(int(s),len(cover)).proportion_ci())
```

```text
1000 500
476 ConfidenceInterval(low=np.float64(0.9294192037426702), high=np.float64(0.9690068312064947))
480 ConfidenceInterval(low=np.float64(0.9388973906117553), high=np.float64(0.9753986879144546))
```

## Major · §§5 and 8 · The study screen does not count the proposed events

High confidence. `plan.md:210–216,250–251`, `studies.md:5–15,19–22`. The longitudinal counter groups by treatment and puts only single-level draws in “whole” (`X385/probes/expected.py:37–50,138–155`). It skips more than 12 levels and hooks a means builder that the MSM bypasses (`longitudinal/estimator.py:7665–7669`). Even two levels of ten independent fair binary followers each have probability 2⁻¹⁹ of a common value. The screen contributes no whole entry for them. For independent followers with risks pᵢ the probability is ∏pᵢ + ∏(1−pᵢ). Pooling marginal frequencies and raising to a count also misses within-cluster dependence.

`probes/rev6/expected_point.py:104–122` crosses arms with low-cardinality columns. It misses continuous score cuts, their complements and groups, and cannot convert string arms to floats. Both two-phase registrations include a binary case-cohort arm comparison (`tests/studies/_two_phase_tmle_law.py:273–279,401`). The binary list also includes ATT and ATC (`tests/studies/known_mechanism_properties.py:141`, `default_bands.py:59`, `band_t_reference.py:90`). Two-arm binary fits already check both arms. A probability below .001 per fit set cannot establish zero changes on fixed seeds.

The .001 ceiling itself fails on the registered ST law. For the cell V=2, A=1 the row masses for Y=0 and 1 are u and t. A nonempty constant cell has probability (1−u)ⁿ + (1−t)ⁿ − 2(1−u−t)ⁿ. At n=3,000 this gives 0.001248 expected hits per 1,000 pairing draws and 0.005490 per 4,400 property draws. Both actual counts were zero. Replace the screen estimate with the exact finite sum where available. `st.py` prints stratum, arm, probability and both expected counts, then checks the property seeds.

```python
import numpy as np
from tests.studies import stratified_law as law, adaptive_iptw_properties as study
keys=[k for k in study.payloads(None) if k[0]=="st_known"]
v,_,a,y=np.array(law.SUPPORT).T
for j in range(3):
 for b in range(2):
  z=(v==j)&(a==b)
  u,t=[law.PROBS[z&(y==i)].sum() for i in (0,1)]
  p=(1-u)**3000+(1-t)**3000-2*(1-u-t)**3000
  print(j,b,"%.6g %.6g %.6g"%(p,1000*p,len(keys)*p))
hits=[]
for key in keys:
 f=study._draw(key)
 if (f.groupby(["V","A"]).Y.nunique()==1).any():hits.append(key)
print(len(keys),hits)
```

```text
0 0 1.79645e-130 1.79645e-127 7.90438e-127
0 1 7.39213e-119 7.39213e-116 3.25254e-115
1 0 1.72585e-79 1.72585e-76 7.59373e-76
1 1 9.90139e-28 9.90139e-25 4.35661e-24
2 0 8.39153e-27 8.39153e-24 3.69227e-23
2 1 1.24764e-06 0.00124764 0.00548961
4400 []
```

Freeze baseline availability first. Screen the actual masks for primary **and gated property** draws, including the pooled union before partitioning, every reported horizon and coefficient, derived readers and refits. Recheck affected cells with the finished builders and labels. Lines 1–4 alone cannot exercise lines 6–18. Stop on a lost pass or uncomputable required gate, mark missing evidence unresolved and record other changes. I found no demonstrated gate loss.

## Major · §§2.4 and 4 T16 · A discarded arm still supplies the failure message

High confidence for the message. `plan.md:122–127,190`, `estimators/tmle.py:11481–11495,11579–11587`, `validation/score.py:942–953`. The pooled record has no thresholds. Counting it whole blames the mean group at 134 times the bar when both varying-arm ratios are below 2×10⁻¹⁵. Today the constant status suppresses that reason. The fit is already experimental for other reasons, so the demonstrated failure is the explanation. I did not observe a label downgrade.

For a declared fold rule, filter the saved fold columns first, using each fold’s bar and the draw’s outcome span. Take the worst retained ratio. Likewise split the stacked standard and reduced scores when available (`estimators/targeting.py:2988–3011`). Keep a genuinely indivisible check joint and say so. Include group, draw, fold and column for the largest failure even when the first four names omit it (`_support.py:5045–5059`).

`reason.py`

```python
import warnings,numpy as np,pandas as pd
from cleverly.estimators.tmle import TMLE
from cleverly.validation.score import score_check
from cleverly._support import score_reason
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(0)
a=g.binomial(1,.5,1000)
f=pd.DataFrame(dict(A=a,Y=a*g.binomial(1,.4,len(a)),W=g.normal(size=len(a))))
r=TMLE(estimands=["ey"],targeting_scheme="fold",stopping="scaled_var",
 n_folds=2,random_state=0,outcome_learner=LinearRegression(),
 treatment_learner=LogisticRegression()).fit(f,outcome="Y",treatment="A",covariates=["W"]).single()
t=r.repeats[0].fluctuations["mean"]
q=np.array([abs(j.score)/j.thresholds for j in t.folds])
e=r["ey[1]"]
print(t.names,r["ey[0]"].inference,e.support.label,"not fully targeted" in e.support.reason)
print(score_reason(score_check(r)).split(". The estimate")[0])
print("retained",q[:,1],"pass",bool(q[:,1].max()<=1))
```

```text
('h0', 'h1') constant_arm_cell_plugin experimental False
Targeting did not solve the score equation for mean: the largest score is 134 times its threshold
retained [1.51086776e-15 4.47823520e-16] pass True
```

A second message check uses signed correction rows. `validation/score.py:1165–1172` judges the magnitude but stores the signed value. `_support.py:5041–5047` divides that signed value by the bar. With retained corrections −7 and +2 and bar 1, `signed.py` got “the largest score is 2 times its threshold” from the shipped formatter. Taking absolute values gave 7 for `D*_Q`. Use magnitudes for both judgment and display.

`signed.py`

```python
from cleverly.validation.drtmle import CorrectionRow,CorrectionCheck
from cleverly.validation.score import _correction_rows
from cleverly._support import score_reason
from types import SimpleNamespace
rows=tuple(CorrectionRow(0,1.,"1",k,x,x,0,True) for k,x in [("D*_Q",-7.),("D*_g",2.)])
c=CorrectionCheck(rows,1.,1e-8,100,10.,cross_fitted=False)
d=_correction_rows(c,n_repeats=1)
print(score_reason(SimpleNamespace(rows=d)).split(". The estimate")[0])
print(max((abs(r.score)/r.threshold,r.name) for r in d if not r.passed))
```

```text
Targeting did not solve the score equation for mean (D*_Q)[1], mean (D*_g)[1]: the largest score is 2 times its threshold
(7.0, 'mean (D*_Q)[1]')
```

## Major · §§2.2a and 4 T14 · The repeated-outcome test asks three engines for unavailable fits

High confidence. `plan.md:93–98,186` says to repeat the preceding engine checks at each time. The allowed set is LTMLE, SDR and IPSI (`longitudinal/estimator.py:1537,1597–1599,9727–9728`, `riesz/longitudinal.py:1156–1157`). T14 omits IPSI. Split off an end-of-study matrix for Riesz and both baselines. Keep their repeated refusals. For the three eligible engines below the last Boolean is the proposed withholding decision. Every row has the same final cost, so any nonempty follower subset is constant. Also test a constant subset at just one horizon. Exempt simulated g-formula fits explicitly from the shared follower helper. They have nonempty diagnostic steps and a simulation record (`longitudinal/gformula.py:2635–2676`). Use line 14’s pooled decision there.

`repeat.py`

```python
import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,SDR,IPSI,SequentialIPW,SequentialGComputation
from cleverly.interventions import Incremental
from cleverly.longitudinal.data import Repeated
from cleverly.riesz.longitudinal import RieszLTMLE
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(345)
n=600
a,b=g.integers(2,size=(2,n))
f=pd.DataFrame(dict(A=a,B=b,W=g.normal(size=n),Y1=g.normal(10,1,n),Y2=5.))
for cls in [SequentialIPW,SequentialGComputation,RieszLTMLE,LTMLE,SDR,IPSI]:
 opt=dict(random_state=0)
 if cls not in (SequentialIPW,SequentialGComputation):
  opt.update(n_folds=2,q_bounds=(0,100),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression())
 try:
  r=cls({"up":Incremental(2.)} if cls==IPSI else {"never":0},**opt).fit(f,outcome=Repeated(["Y1","Y2"]),treatment=["A","B"],baseline=["W"],time_varying=[[],[]])
  print(cls.__name__,[(t.horizon,e.inference,np.ptp(r.data.outcome_at(t.horizon)[next(s for s in t.steps if s.time==t.horizon).clever!=0])==0) for t,e in zip(r.fits.values(),r.estimates.values())])
 except Exception as e:print(cls.__name__,type(e).__name__)
```

```text
SequentialIPW CapabilityError
SequentialGComputation CapabilityError
RieszLTMLE CapabilityError
LTMLE [(1, 'influence_curve', np.False_), (2, 'influence_curve', np.True_)]
SDR [(1, 'influence_curve', np.False_), (2, 'influence_curve', np.True_)]
IPSI [(1, 'influence_curve', np.False_), (2, 'influence_curve', np.True_)]
```

## Minor · §§1, 2.1, 2.3 and 7 · Narrow the scope and the advice

High confidence. `plan.md:3,29,37–38,56,109,113,158–159,242`. Lines 3 and 109 send mixed regimens wholesale to X385. Line 38 literally promises an interval for one distinct value. Say “the pooled rows vary but a constituent level is constant” and “one or two exceptions to an otherwise constant arm.” Keep the explicit gap in §7, including when each level is flat at a different value. Update the public helper too (`longitudinal/estimator.py:7451–7452` still says 0 or 1).

The residual argument explains why the interval can be too narrow. At known assignment probability ½ and cost 5, the Horvitz–Thompson contribution 10A has variance 25 even with zero within-arm spread (`longitudinal/baselines.py:726–740`). Qualify the miss probability as independent sampling with common risk. Cluster sums also have covariance terms. Limit the plain treated average advice to a known **control** constant with complete, equally weighted observations. In the reverse direction ATT needs the counterfactual control mean among treated. A generic status cannot promise an available `ey1` or its interval.

## Minor · §§1, 2a and 4 T9 · The diagnostic can change

High confidence. `plan.md:33,135,181`. In `routes.py`, seed 345, 12 groups of 50 and a constant control cost of 5, the contrast’s plug-in SE changed from .06024 to .05902 under both jackknife and JK1 refit when I injected the new status. The varying arm stayed at .06024. Full-sample withheld estimates leave the refit covariance and use the curve diagnostic (`inference/cluster_jackknife.py:679–700,785–789`, `inference/replicate.py:1042–1047,1073–1076`). Say which SE remains and test that source. Preserve point estimates.

## Minor · §§2.2 and 7 · Equal within tolerance need not mean one observed value

High confidence. `plan.md:62,135,158,239–244`. `tol.py` fitted 800 rows with control costs 0 and 1. Multiplying by 100 preserved variation. Adding 10¹⁵ preserved the shipped SE .02516 and the gap 1, but the proposed bar rose to 1.776 and withheld the interval. At 2⁵³ and 2⁵³+1 the stored gap was already zero. For 99.1+1.1+.1 versus 100.3 with maximum 105, the gap 1.42×10⁻¹⁴ passes the raw bar 1.87×10⁻¹³ and exceeds the bar 8.35×10⁻¹⁵ after subtracting 100. The plan acknowledges scale sensitivity. Say “equal within numerical tolerance” in the reason, document dependence on the origin and input conversion, and pin both transformations. Never promise recovery of lost integer bits.

## Minor · §§2a and 4 · T9 needs to check the actual draws

High confidence. `plan.md:43,135,181`. A percentile interval uses points, but both refit routes also return curve errors (`estimators/tmle.py:12446–12450`, `longitudinal/estimator.py:12071–12080`). The studentized band reads those errors. With 30 draws at 95%, its rank is 30, so one zero error makes the critical value infinite and removes the band even with zero failed draws (`inference/bootstrap.py:670–679,725–732`). A missing parameter can also become NaN with zero failures (:1057–1065). Pin the specific draw, its point and error, the band and the full-sample diagnostic flag. Exercise both materialized and eligible frequency refits and assert which ran. The separate small-panel refusal stays excluded.

## Minor · §4 · T14b can pass its stated mutation

High confidence. `plan.md:100,153,188`, `longitudinal/estimator.py:7132–7151`. With separation at time 1 and a new constant at time 2, adding 2 to the skip set still leaves 1 outside it. Both versions return true. An excluded root also need not be separation. Require an actual separation record, assert the original node list excludes 2 and test separation at 2 itself with an injected record if necessary. Assert the winning status separately.

## What checked out

**No finding on the split.** `plan.md:28–29,37,93,187,242,254` suffices to implement the union first. The warning about the open gap is necessary and §7 requires it. None of the former share, unit, supplement or gradient calculations is needed. In `border.py` (345, 600 rows) LTMLE and SDR showed all six cost means today.

| Last visit among followers | Rev 7 | Where specified |
|---|---|---|
| Dynamic, 151 at one level, all 5 | Withhold | §1 explicitly allows one level |
| 151 and 130, all 5 | Withhold | Explicit T14a |
| Same counts, each level flat, 5 versus 6 | Keep today's decision | Implied by pooled spread |
| 151 varying and one singleton | Keep today's decision | §1 and T14a, no size cutoff |
| Stochastic mass 1 on level 0, 319 at 5 | Withhold | Implied by nonzero support |
| One discordant row of weight zero, 280 left at 5 | Withhold | Explicit T14a |

These decisions are right for this scope. A singleton alone in the **whole** set also triggers. An empty node supplies no observation. An unchanged mixed interval can still undercover. T14a should exhibit a positive-weight, observed, trained row with zero clever covariate, using a constructed step if needed. An ordinary nonfollower often fails both masks (`longitudinal/regimen.py:1093–1118`, `sequential.py:4698–4709`).

**No finding on inheritance in the paths tested.** Use observed raw outcomes and positive weights at the reported time with nonzero final clever covariate, before dividing into levels. A repeated measurement is specific to its visit. An earlier carried prediction supplies no new observation. Retain existing event risk sets, cause and all-cause checks, supplementation and hazard exclusions. Explicitly bypass the new helper for binomial fits to preserve §1’s zero-weight exception. Clusters change variance and precedence. Point strata restrict the mask before comparing values. `edges.py` found just arm 0 for 5, 5, zero-weight 7 and a missing value beside a varying arm.

- `border.py` injected the status in memory. With two repeats and two folds, never at 1 and always at 2 were flat. Six shown estimates became two, withholding both differences. A 100× difference, its further division by 100, a ratio, serialization and replay at (.02, .98) retained withholding. A ratio still needs a valid denominator.
- `events.py` used 1,200 rows with two folds and two repeats. In both engines the first treated risk, its difference, RMST through 2 and the RMST difference were withheld. Visit 2 stayed shown. With competing risks only cause x at visit 1 triggered, and both RMST results inherited it. RMST reads earlier risks (`longitudinal/estimator.py:3352–3361,3561–3578`).
- `routes.py` kept withholding under linearized weights, JK1 refit and cluster jackknife. When deletion 0 alone removed the one discordant cost, both refit methods flagged 0 for the mean and difference. Linearization did not refit. Both ordinary bootstrap routes retained all 30 draws. Keep the original separation skip list and combine applicable statuses by precedence.
- For §3 lines 12–14, pass data or a computed flag to both the ordinary and policy-weighted calls (`longitudinal/estimator.py:6433,6490,6506,6758,6806`). Preserve IPW’s event checks at `baselines.py:666`. G-computation uses the sequential path. Compute MSM reads outside the measured-term branch at :7559–7561, using nonzero projection weights, since :7625 assigns every contributor. Stamp support with the resulting status at :7635–7641. Line 5’s early limit is safe after dropping patterns with no positive projection weight. No separate mixed-level machinery is needed for saved fits or bound replays.

**No finding on ordinary column arithmetic, T8 or T19.** In 100 seeded fits, T16’s retained ratios .5 and 2 became 13.69 and 54.78 on the first fit using the discarded bar. The 100 false failures fell to zero with separate bars (`bars.py`). I found no hidden failing retained column under that rule. Keep the mechanism check unconditional. T8’s independent expected names catch wrong reads if both shown and withheld names occur. Identical behavior via duplicated code is indistinguishable. In `patterns.py` 500 randomized designs had 137 nonempty answers. Filtering before limiting and keeping row positions aligned gave zero mismatches, limiting first gave 105 and limiting one too low gave 137. Pin a nonempty oracle. The .1 + .2 gap was 5.55×10⁻¹⁷. Costs 5.001 and 5.004 differed until rounded to cents.

## Study recount and limits

I matched 248 registrations. The per-cell calculations and seed counts are in the named scratch outputs. Expected counts below refer to generated draws, before refusals or gate rules.

- `full.txt` covers 115,800 primary draws in 62 scenarios of 18 registrations. One hit occurred in `few_cluster_point_estimands`, replicate 1241. All 29 treated outcomes were 1, the 41 controls varied, and shipped ATE, ATT and ATC already withheld (`laws.txt`). Estimating each cluster’s probability of missing each outcome and raising to ten clusters gave treated and control probabilities .000170 and .000138 per draw, about .51 and .41 expected in 3,000 (`cluster.txt`, 100,000 simulated clusters, seed 345). The plan’s 4.8×10⁻⁸ estimate misses the scale.
- `other.txt` covers 7,920 draws in 264 further scenarios. `extra.txt` checks 58,600 full primary draws in six of those registrations, including known mechanisms and missingness tilts. No hits. In the stratified law at n=2,000 the V=2 treated probability is .00011589. One of 10,800 property draws hit, replicate 829, seed 2902429025. Both rows exist in the table. Only bias is gated there (`tests/studies/stratified_tmle_properties.py:299–326`). The two-phase case-cohort probabilities by arm are 1.74×10⁻¹⁷ and 2.56×10⁻⁵² at 1,000, 9.22×10⁻⁶⁸ and 2.32×10⁻²⁰⁷ at 4,000.
- `cuts.txt` and `cutB.txt`, `cutU.txt`, `cutD.txt` cover top sets, complements and groups including ties. Across 6,000 draws each of B, U and D the largest conditional expected counts were 4.85×10⁻⁷, 7.11×10⁻¹⁷ and 8.16×10⁻⁹. No hits. `cells.txt` uses the study laws. For near 4,000 and 20,000 the control probabilities .001558 and .001565 predict 3.12 and 3.13 in 2,000, with 5 and 3 observed. Small-sample Wald treated boundary 500 and 1,000 gave expected/observed 207.51/191 and 21.53/17. Asymmetric Wald boundary 1,000 gave 43.06/41. Rare treated stratum counts were 30.80/37 and 61.60/69. These binary hits alone imply no change.
- `long.txt`, `more.txt` and `summary.txt` cover all 66 longitudinal registrations at preflight, 593 primary and 2,528 property combinations. No constant among 318 Gaussian combinations. There were 15 sampled hits across 2,803 binomial combinations. `pooled.txt` checked 64,800 regimen-horizon observations in 42 cells from nine scenarios, including static and dynamic rules, with zero hits. The largest empirical independent-row probability was 2.61×10⁻³⁰. The deep stack’s four property cells had zero hits in 3,600 draws each (`extra.txt`).
- `nodes.txt` gives 64 boundary probabilities. For interior n=200 always at visit 4 the law gives .49760. The stored supplement fired in 2,039/4,000 across nodes, a different event. In 1,000 repeated SDR correction draws the dynamic rule had zero pooled constants at every visit versus 10 and 16 partial constants at visits 2 and 3. Those belong to X385.

**What I could not verify.** No finished revision exists to test. I did not certify zero changed gates, bands, support labels or study readers. I did not derive exact probabilities for every registered cell. The broad screens use empirical frequencies, up to 30 point draws or three longitudinal primary draws and one property draw per sampled group. Zeros from high cardinality or underflow are inconclusive. The preflight hook sees the first intercepted fit and planned support. Numeric settings can share a group. I did not exhaust learned weights, refits, all gates, or 25 scenarios without ordinary A/Y columns in projection, blip, few-event, E-value and variable-importance studies. The two few-cluster longitudinal moment studies lack the usual property generator. `records.txt` checked available replicate indices. I regenerated seeds from source where the tables had no seed column.

The checkout has 193 complete directories of 276. Missing large files affect the following groups.

- Longitudinal — `few_cluster_arm_means_ltmle`, `few_cluster_longitudinal_designs`, `few_cluster_longitudinal_msm`, `in_sample_design_width_longitudinal`.
- Screened point — `clustered_arm_reference`, `learned_rule_fold_covariance`, `omitted_variable_bound_plugin`, `ovb_limit_default_level`, `ovb_limit_plain`, `projection_thin_cells`, `replicate_thin_projections`, `working_model_few_events`, and parquet only for `few_cluster_point_estimands`.
- Binary point — `band_t_reference`, `blip_projection`, `clustered_in_sample_tmle`, `clustered_site_composition`, `composite_tmle_targets`, the three `ctmle_oat_per_arm_parametric` variants, `few_cluster_arm_means`, `few_cluster_floor_stacked`, `few_cluster_floor_tmle`, the three `in_sample_design_width` variants, `inverse_weight_calibration`, `learned_rule_contrast_comparators`, `multi_arm_drtmle`, `npcausal_stratified_incremental`, `projection_compositions`, `riesz_point`, `variable_importance`.
- All continuous-dose, separate time-to-event, hazard and structural nested mean groups, plus asymmetric-refit, `continuous_survival_concrete`, `deep_ltmle_crossfit`, `hte3_ep`, `long_horizon_lmtp_parity` and `long_horizon_ltmle_parity`. The repeated SDR folder was present.

## Commands and tools

- PowerShell, `git -C plans rev-parse HEAD`, `git -C tmle rev-parse HEAD`, `git -C plans diff 5f530580 71df8c71 -- rows/X345/plan.md rows/X345/studies.md rows/X345/scope.md`, `git diff --name-only`, `git status`, `rg`, `Get-Content`, `Get-ChildItem`, `Select-String`, `Measure-Object`, `Get-Process`, `Stop-Process` for slow review runs, and .NET file I/O.
- Python 3.13 with bytecode disabled, `tmle/src` and `tmle` first on the import path, NumPy, pandas, SciPy, scikit-learn, PyArrow and the shipped library and study modules. Scratch runs used `python registry.py`, `python primary.py full`, `python primary.py other`, `python long.py`, `python long.py more`, `python summary.py` and direct or sequential `batch.py` runs of `three gains st reason signed fold repeat border events routes tol patterns cluster laws cells cuts nodes pooled extra stored records`, plus the first review’s `bars.py` and `edges.py`.
