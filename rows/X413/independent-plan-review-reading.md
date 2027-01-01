# X413 rev 1 — Independent reading review

**Disposition: revise before implementation.** The evidence does not support removing the longitudinal floors, the proposed study can pass a defective rule, and the private-label migration can change sensitivity readings and refusals.

I checked both specified revisions, the archived plans at `933699c6`, and the source across `src/`. I used committed summaries, exact binomial calculations and constructed records. I ran no test suite, study or simulation of §§2.1–2.2.

## Blockers

### 1. Renaming the field can silently downgrade sensitivity readings

Plan 205, 242 and mapping 61 miss the tilt input at `sensitivity/missingness.py:707–715,783–787`. A stale lookup catches `AttributeError` and passes `None`. The same trap exists at `sensitivity/omitted_variable.py:1866–1888`.

By `validation/_interpretation.py:4585–4588,4623–4632,4667–4676`, a readable narrow record becomes “unread” before even the measured-gamma check.

Of two licensed readings on a supported narrow fit, one measured and one between cells, **2/2 become descriptive L0**, without an exception.

Read the private record explicitly at both sites, preserving its reason and width. That keeps 2/2 licensed. Replay the license, rung and grid, including the studied three-column/34-event exception, alongside the numbers.

The seeded reproduction appears below.

### 2. The contrast evidence violates the required union

Guide 36 and plan 62, 154, 215 require either marked parent to mark the contrast. `visits.py:38,74–75` defaults to using the contrast curve twice.

The recorded results contradict the required rule.

| Evidence | Recorded marked contrasts | Required by union | Remaining silent |
|---|---:|---:|---:|
| Z1, 600 draws | 212 | 600 | 0 |
| Z5, 600 draws | 3 | 455 | 145 |
| Z1, 250 draws | 94 | 250 | 0 |
| Z5, 250 draws | 2 | 182 | 68 |

Sources are `out-hold2-rule.txt:3–5,15–17` and `out-all.txt:75–77,87–89`. The “never” parent never fires in these cases, so the corrected totals follow directly from the “always” parent.

Neither Z1 silent coverage quoted at plan 159, 229 exists for the proposed rule.

Use the union on each draw, assert it before aggregation and recompute power. Also replace the observed outcome average at `visits.py:66` with the specified prediction.

### 3. The evidence cannot justify retiring 628 floors

Plan 93–101, 115 uses `panthr.py:6–25`. I recovered the reported totals from the two committed panel tables.

| Cells | Low means flagged | High-coverage contrasts flagged | Lowest unflagged mean coverage |
|---|---:|---:|---:|
| 3,917 equal | 338/343 | 206/1,064 | .888 |
| 3,844 unequal | 324/329 | 196/1,095 | .89163 |

Both .6 and 1 give these totals.

These are whole-cell coverages classified by median counts from **six other draws**, seeds 970000–970005. Those counts use true chances, q=.45 and an independent-row SE proxy (`panel.py:9–14,20–30`).

Even with exactly 940 covers and 500 silent intervals in the same 1,000 draws, silent coverage can range from

\[
\frac{940-500}{500}=.88
\quad\text{to}\quad
\frac{500}{500}=1.
\]

The separate draws give even less information. `clusters.py:18–24` also groups by nominal J, whereas the proposed threshold uses effective clusters.

Record interval shown, covered, effective count and final mark together on clustered draws before changing floors. Section 5 names no such confirmation. Keep current floors and narrowed-limit text until confirmed, as scope 79 requires.

### 4. The study can ship an always-on mark or discard a working count

Plan 225–230 never defines silence by reason versus all cautions. `gate.py:2–3` uses only group shift and limit bias.

S1 is an in-sample 200-row ATE (`holdout.py:36`, `sim.py:43`). Both arms cannot reach 160. Plan 116 therefore forces a mark on every shown fit, versus 0/1,000 at `gate.txt:37`.

Conversely, marking everything gives zero silent misses and no conditional test. Quiet fails but does not block. Turning everything off can still satisfy the negative-control requirement. Turning off only overlap leaves 999/1,000 marked by limits in `gate.txt:3–4`.

Separate reason-specific tests from final union coverage. Require quiet to pass before replacement, name the control estimates and switch off exactly the tested set. Explicitly exclude F16 from the protection gate, given its 988/1,000 silent misses (`gate.txt:34`).

Count only shown intervals as silent. `hold.py:3` includes missing coverage in the silent count, `sim.py:44` uses plugin intervals, and `out-hold2-rule.txt:12–14` has 14.8% withheld.

#### Exact gate calculation

The proposed two-sided 99% rule accepts \(k\) covers when

\[
P_{\operatorname{Binomial}(n,p_0)}(X\le k)\ge .005.
\]

I calculated these exact binomial results.

| Silent draws | True coverage | Target | Minimum covers to pass | Pass probability |
|---:|---:|---:|---:|---:|
| 1,300 | .889 | .88 | 1,113 | .999882 |
| 500 | .870 | .88 | 421 | .970503 |
| 500 | .853 | .88 | 421 | .777605 |
| 400 | .850 | .88 | 335 | .781380 |
| 2,000 | .890 | .90 | 1,765 | .865594 |
| 2,000 | .857 | .90 | 1,765 | .000477 |

At 400 silent draws, true .85 coverage passes with probability .7814. Even 65 silent misses are below the all-draw rejection threshold of 236/2,000.

At 399 silent draws, even 200 misses pass.

The claimed joint .95 probability does not follow. Predeclare a precision requirement and additional draws for inconclusive conditional results. Pin controls, losses and a failed-control stop before the first run.

### 5. Warning and refusal replay contradicts public removal

Plan 18, 214, 219 demands both unchanged warning and refusal text and removal of the old label.

- `estimators/drtmle.py:567–581` and `estimators/tmle.py:5640–5642` warn that a guarded estimate is experimental. The declared fallback has different advice.
- `longitudinal/estimator.py:10127–10151` calls `inference/sparse.py:405–418,534–549`, where two in-sample messages call BCa experimental pending a study.
- `methods.py:1561–1575,1611–1617` hard-codes three more labels in refusals.

Keeping those six strings leaks the label. Editing them produces replay differences.

Enumerate wording-only changes. Compare occurrence, category, code and numerical content exactly, and check the new wording separately.

Keep the sparse diagnostic flag at `assessment.py:4426–4430`. For n=200 and Kish=40, relative SD is

\[
\sqrt{1/40-1/200}=.1414,
\]

above .125, while `heavy_tail` is false (`inference/sparse.py:13–19,80,139`). Neither can substitute for the other.

## Major findings

### 6. Median and replay refusal checks are absent from §3.5

At `inference/influence.py:6147–6153`, two otherwise identical draws with distinct ordinary records raise `ValueError`. Two equal records with different cautions must still combine.

`longitudinal/estimator.py:16728–16746,16776–16803` compares dataclass fields and component names, labels and evidence. One changed component label alone refuses both trim and bound replay at 17053–17059 and 17270–17279.

Keep the private comparisons, exclude new annotations from the old equality criterion and test both mismatch and match. Include stored copies at 12514–12536 and replay reconstruction at 16551–16597, 16704–16717.

There is also a separate learned-rule mean check. Two unequal records without components return `None` and raise `RuntimeError`, while a reproducible identical-policy exception is allowed (`interventions/learned.py:1881–1906,1971–1997`).

X414 needs explicit replacements for all these checks.

### 7. The migration and leak test miss consumers

The estimate cache token includes every field except two (`inference/influence.py:3743–3751`). Result tokens and nested dataclasses carry it too (`_assessment_cache.py:258–260,302–307,345–358`). Keep distinct keys for distinct licensed readings.

Additional branches and filters include:

| Source | Decision |
|---|---|
| `estimators/base.py:446,1641–1644` | Side-report qualification and native ratio inheritance |
| `estimators/dose_response.py:1274,2006–2033` | Low-df qualification and band limits |
| `inference/results.py:2415–2460,2592,2950–2959` | Percentile eligibility, incomplete propagation and target restrictions |
| `interventions/learned.py:1883–1902` | Compatibility of split records |
| `longitudinal/estimator.py:2330–2385,3263–3273` | Stored component updates and whether targets are reconstructed |
| `_support.py:7332–7350` | Filtering previously reported density and property gaps |
| `study.py:4476–4483` | Reclassification of narrowed bands |
| `targeting_curves.py:1796–1814` | Band qualification from member status |
| `validation/simulation.py:475–476,546–550` | Export inclusion and aggregation across draws |

Plan 214 misses all four of `fold_evaluated_support`, `pooled_support`, `band_support` and `simultaneous_support` (`estimators/base.py:684–685,2061–2064`, `targeting_curves.py:1920–1923`), plus status values and private repr.

Check nested fields and values, including `effect_curves.py:1345–1346,2015`, `longitudinal/estimator.py:3962–3972,4243`, `exposure_ranking.py:913`, `survival/result.py:1458,1665–1668` and `sensitivity/evalue.py:375–378`. Seed one leak per schema. Preserve genuine overlap diagnostics.

Existing study readers need an adapter even without reruns:

- `tests/studies/_design_width_law.py:365–380`
- `tests/studies/_design_width_clusters_law.py:216`
- `tests/studies/clustered_site_composition_properties.py:267,520–521`
- `tests/studies/ovb_limit_plain.py:799`
- `tests/studies/x334_parts.py:168–176`
- `tests/studies/thin_node_supplement.py:447`

#### Seeded reproduction for the private readers

The script uses ordinary Gaussian rows and deliberately changes only metadata. The first three lines show current, stale and corrected tilt access. The final line gives accepted equal and unequal medians, matched equal and unequal replays, and distinct keys.

```python
from types import SimpleNamespace as S
from dataclasses import replace
import numpy as np
from cleverly.inference.influence import ParameterEstimate, median_estimates
from cleverly._support import Support
from cleverly.validation._interpretation import Resolution, cap_tilt
from cleverly.longitudinal.estimator import _fitted_replay_matches
from cleverly._assessment_cache import _cache_key
rng = np.random.default_rng(413)
r = Resolution("L2", True, "", S(scope=S(tilts=(-1.,1.))))
s = Support("supported","ok")
for obj, field in [(S(support=s),"support"),(S(_support=s),"support"),
                   (S(_support=s),"_support")]:
    print([cap_tilt(r,getattr(obj,field,None),g).rung for g in (1.,.5)])
tot = np.zeros(5,int)
for i in range(100):
    x = rng.normal(size=200)
    a = ParameterEstimate("a",x.mean(),x-x.mean(),x.var()/200,200,200,support=s)
    b = replace(a,support=replace(s,label="experimental"))
    def accepts(p):
        try:
            median_estimates([{"a":a},{"a":p}])
            return True
        except ValueError as e:
            assert "different support" in str(e)
            return False
    def rec(p):
        return S(estimates={"a":replace(a,components=(a,p))},
                 fits={},msm_fits={},n_repeats=1)
    def matches(p):
        return _fitted_replay_matches(rec(a),rec(a),rec(p))
    tot += [accepts(a),accepts(b),matches(a),matches(b),
            _cache_key("k",[a],{}) != _cache_key("k",[b],{})]
print(tot.tolist())
```

Output:

```text
['L2', 'L2']
['L0', 'L0']
['L2', 'L2']
[100, 0, 100, 0, 100]
```

The differences occur in 100/100 injected cases, with zero spontaneous failures in the equal controls. These are conditional checks, not an estimate of natural record disagreement.

### 8. The crosswalk misses distinct outcomes

**No finding** on the 20 withheld and eight shown status totals (`_inference_status.py:1316–2454`). The four-file test at plan 213 cannot cover the following omissions.

| Missing or insufficiently distinguished reason | Source |
|---|---|
| Binary versus declared-bound assumptions, unanimous versus ≤5% minority rules | `_support.py:465–474,486–501` |
| Unavailable, uncorrected and concentrated arm leverage | `estimators/_arm_leverage.py:101–114,1225–1231` |
| Unread design width | `_design_width.py:1491–1493,1562` |
| Score cluster size, count, reference, constant cell and replicate distinctions | `effect_curves.py:1561–1586,1599–1612` |
| Structural 0/24/40 floors and weak-feature warning | `longitudinal/structural.py:1225–1232,4544–4552` |
| Dose density subset, low effective df and quadrature warning | `estimators/dose_response.py:1271–1274,1571–1587,2041–2055` |
| Ratio, cause-count and sample restrictions | `survival/result.py:209–213,236–261` |
| Case-control and derivative restrictions | `_support.py:4143–4153,4935–4961` |
| Max-T configuration and family size | `exposure_ranking.py:214–264` |

Explicitly retire study-only reasons. A missing count cannot pass a numerical comparison.

`targeting_curves.py:125–142,210–216` withholds below 50 top rows or 40 clusters, marks below 200 top rows, and has five local withholding reasons. At 49, 50, 199 and 200 top rows, the row guards give withheld, marked, marked and clear.

Mapping 22 misstates an interior tied cut, whose edge cannot be identified (`targeting_curves.py:195–199`). Hold the two proposed additions for owner approval.

Preserve warnings independently, including:

- Reduced folds and capped weights (`_summary/vocabulary.py:618–644`).
- Out-of-range levels, cumulative truncation, mechanism failure and Monte Carlo share (`longitudinal/estimator.py:1101–1105,12948–12958,14969–14972,16215–16221`).
- Internal resampling and tuning edges (`learners/_fitting.py:679`, `interventions/tuning.py:1192–1208`).
- Concentrated or count-like weights (`data/weighting.py:504–511,615–621`) and ignored learner weights (`estimators/tmle.py:8832`).
- Trial variance fallback (`estimators/atmle.py:4761–4767`).
- Collaborative failures (`estimators/ctmle.py:2571`, `longitudinal/collaborative.py:3101–3109`).
- Riesz tails and solver exhaustion (`riesz/diagnostics.py:155–163`, `riesz/direct.py:692–706`, `riesz/longitudinal.py:344–356`).

Check recorded notes and deduplication as well as emitted warnings (`_warnings.py:3–20`).

### 9. Some valid fits have no treatment array to scan

Plan 145–148, 176 promises raw chances. `estimators/_nuisance.py:403–427,3549` deliberately stores NaNs and raises on access for a missing-outcome natural mean. A declared weighted mechanism can instead be estimated (389–398).

Longitudinal g-computation divides by no mechanism and can lack even its diagnostic fit (`longitudinal/estimator.py:9868,14918–14972,15684`).

Branch on the mechanism actually consumed. For a natural mean with 100 observations each observed with probability .8, the response-only count is 80 with equal weights. Multiplying by the placeholder gives NaN.

Cover these additional routes:

- Armwise non-simplex fits (`estimators/_nuisance.py:237–239`).
- Tilt updates and fold averaging (`sensitivity/_tilt_targeting.py:632–669,843–895`).
- Omitted side estimates (`estimators/tmle.py:13930–13949`) and dropped repeats (`inference/influence.py:6093–6110`).
- Unseen-history restoration (`inference/unseen_history.py:249–277`).
- Linearized and refitted replicates and delete-cluster refits (`inference/replicate.py:899–920,1141–1159`, `inference/cluster_jackknife.py:841–855`).

Recompute SE-dependent marks after the final variance. A shift of .8 SE becomes .4 when refitting doubles the SE.

### 10. Two-sided clipping cancels in the written rule

Plan 132 puts absolute values only on h.

Take one group of weight 1/20 with g=.01 and another of weight 19/20 with g=.99, bounds [.05,.95], h=R=1 and q=.5.

The two parts are

\[
\frac1{20}(1-.01/.05)=.04,
\qquad
\frac{19}{20}(1-.99/.95)=-.04.
\]

Opposite prediction errors can add. At SE=.04 the written score is zero, versus **1** using absolute discrepancies, above .65.

`sim.py:59–60` already takes the absolute product. `longitudinal/_omission.py:181–195` explicitly declines upper clipping, shifts and tilts.

Specify the absolute product, prediction weighting and unavailable cases. Include an upper-only and a cancellation test without changing withholding.

### 11. Union cannot recover a contrast's own failure

Mapping 43, 49 misses the two literal reasons at `inference/influence.py:2914–2921`.

Identical policies may have two well-estimated parents and zero distinguishing rows. Missing records are unknown. Preserve the zero-row warning and unavailable-check note before merging.

For repeats, plan 149 requires half, 215 requires union and 170 keeps the smallest count. One flagged split of three fails the first and passes the second.

With two factors 1 and 1.4, even half disagrees with today's median factor 1.2 (`inference/influence.py:527,546–547,6035–6040,6221–6226`).

Keep the private flag. Specify public aggregation separately for split means, medians, derived estimates built within each split and parent unions. Select a triggering split and retain count, threshold, place and share together. A median-point split can have no count.

Preserve whether variance was added (`inference/influence.py:528–543`).

#### Seeded reproduction for boundary inputs

```python
import numpy as np
from dataclasses import replace
from cleverly.inference.influence import ParameterEstimate as E, _over_limit
from cleverly.inference._hidden import Node, Population, PolicyRecord
from cleverly._support import Support
from cleverly.estimators._nuisance import UnfittedPropensity
from cleverly.interventions.learned import mean_over_splits
r=np.random.default_rng(413)
n=200
g=np.full((n,2),.5)
y=r.binomial(1,.5,n)
node=Node(r.integers(2,size=n),g,g,np.ones(n,bool))
p=Population(np.arange(n),np.ones(n),y,(1,None),(node,))
a=E("a",y.mean(),y-y.mean(),y.var()/n,n,n,support=Support("supported","ok"))
b=replace(a,support=Support("experimental","x"))
try:
    mean_over_splits([{"a":a},{"a":b}],variance=np.var)
except RuntimeError as e:
    print("different inference statuses or support records" in str(e))
for arm in (a,replace(a,_record=PolicyRecord(p,(g,),(g,),(y-.5,)))):
    d=E("d",0.,np.zeros(n),0.,n,n,bounds=(-1.,1.),components=(arm,arm))
    print(d.support.reason.split(".")[0])
try:
    UnfittedPropensity(np.full_like(g,np.nan),(0.,1.)).arm(1.)
except ValueError:
    print("unfitted raises")
f=[1.,1.4]
print(any(map(_over_limit,f)),_over_limit(np.median(f)))
v=np.repeat([.01,.99],[10,190])
w=1-v/v.clip(.05,.95)
print(round(w.mean()*.5/.04,3),round(abs(w).mean()*.5/.04,3))
```

Output:

```text
True
Missing or incompatible policy records prevent checking for hidden variance
No row of this sample tells the two policies apart
unfitted raises
True False
-0.0 1.0
```

The data are ordinary binary draws. Equal policies and absent records give these reasons independently of the outcomes on every such input. The clipping example fixes group sizes. No sampling frequency is inferred for other designs.

### 12. Failed refits are only one way to lose bootstrap draws

Mapping 55–56 misses incomplete inputs and nonfinite transformations (`inference/results.py:2412–2453,2602–2609`).

Of 200 requested, 0 raised, 3 incomplete and 2 nonfinite gives 195 usable and 5 losses. Reporting 0 failures alone erases the selection warning.

Keep separate counts, the fewer-than-two withholding reason and diagnostic-only status, including BCa, boundary and hidden variance (`inference/influence.py:4128–4141,4270–4296`).

Export counts and locations for bootstrap, band and adjusted columns alongside codes. Plan 183 supplies no bootstrap counts or mapping back to a place.

### 13. The fallback and merge baseline are incomplete

Plan 160, 230, 257–269 restores only longitudinal floors and follower counts after two failures. It loses narrowed-limit text, has no clustered failure trigger and leaves X414 deleting the fallback.

Freeze the actual merged baseline for replay.

| Pending change | Required handoff |
|---|---|
| X352, plan 335–338,399 | Equal-policy, missing-record, ratio flag and tilted withholding cases |
| X385, plan 34,277,291–295 | Changed withholding, nine point floors and 281 provisional longitudinal floors, including rules and projections outside the static panel |
| X392, plan 141–142,297–306,334–336 | Reopened floor and reduced-span retries |

Check each post-merge status, flag and floor with paired counts on its affected routes. A 25-cluster fit below a merged floor of 40 clears both proposed cluster rules. Old cell totals cannot validate that change.

Keep the post-merge private floor decisions separate from public marks. Retain fallback logic until replaced.

**No finding** on separating X395's interval repair from X413 ([X395 plan, lines 28–33 and 103–115](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X395/plan.md)). Freeze its position relative to the replay base.

### 14. The merged-law tests can pass for the wrong reason

X357 scope 7–16 at `933699c6` concerns a longitudinal policy and a rule contrast. `x357.py:1,7–19` instead calculates one-visit means.

The 20% level at n=2,000 has six expected takers, enough to trip unrelated arm or event checks.

The script splits 2,000 people into 6,000 cells and `reach.py:24–32` returns prefix length divided by cell count. The whole rare level thus reports 1/3, versus person share 1 and target share .2. The n factors cancel in the shift, but the printed shares differ.

Test each separately. Run the original longitudinal policy and contrast through the post-X385 shown subset. The fallback to pooled final-node Kish (`longitudinal/estimator.py:5575–5582`) restores the original blind spot, with counts 143 and 190 against 20 (plan 103). Require this check even on fallback.

For X391 and X406 separate centring from validation refitting. At `933699c6`, X391 plan 19–35, 81–83 distinguishes mass before fold normalization, zero weights, cluster sums, supplied folds, known scores, strata, observed/intermediate masks and marginal dependencies. X406 scope 5 distinguishes pooled targeting.

Test nine positive units plus one zero against ten positive, known-score versus observed ATT/ATC, and side report versus headline (`estimators/tmle.py:12744–12830,13088–13104,13770–13784`).

Assert the intended reason, location and count, then disable it.

For X395 use 9 versus 10 non-events with both arms above their own floors and test native, derived and reversed ratios.

### 15. The remaining test oracles need controls

Plan 209–219, 259–265.

| Test | Can it fail for the intended defect? |
|---|---|
| 4.1 Hand arrays | Only if the fixtures force each mutation to differ. Raw-g and h mutations are identical to the original when no bound binds. |
| 4.2 Table | Yes for the six checked entries. An isolated 3% error in an unchecked knot passes. |
| 4.3 Merged laws | An unrelated caution can satisfy a generic firing assertion. |
| 4.4 Mapping rows | A “nothing printed” case can fail correctly because of an unrelated caution. Isolate the reason being removed. |
| 4.5 Reason inventory | Misses literal reasons and producers outside the four named files. |
| 4.6 Public leak | Misses prefixed keys, status values, nested records, warnings and refusals. |
| 4.7 Merge | Cannot distinguish the contradictory repeat rules without separate expected outputs. |
| 4.8 Never raises | An always-empty implementation passes. |
| 4.9 Existing tests | Removal of old assertions can leave their behavior unchecked. |
| A/B replay | The proposed numerical mutation can round away. |

For 4.1 require a clipped prefix, nonconstant predictions, nonzero inside and outside curve mass and a later stay probability strictly between zero and one. Assert intermediate counts and the winning prefix. Test each helper independently, including ties, partial cluster sums and weights applied once.

For 4.2 check off-grid interpolation, reversal near q=1, the 25 boundary and no finite crossing (`reach.py:6–20,28`).

For 4.3–4.7 use the isolated positives, negatives and leak checks above. Test union with overlapping and distinct reasons, null counts and column-only marks. Recheck after two-phase reconstruction (`estimators/two_phase.py:1455–1484`), stored component restoration (`longitudinal/estimator.py:2330–2385,3263–3273`), blip bands (`longitudinal/blip.py:1956`), narrowed bands (`study.py:4476–4483`), longitudinal structural bands (`longitudinal/structural.py:3518,5424–5425`) and the density-gap filter (`_support.py:7332–7350`).

For 4.8 assert which estimates remain, which are withheld and which retain independent flags. Zero width with one unit per fold must retain the fold caution (scope 69, plan 156). For 4.9 require a replacement assertion for each removed behavior.

For replay, compare identical legacy numerical fields with exact schemas for added and retired fields. At variance 16, adding 1e−15 rounds to 16. Use `nextafter` toward infinity, giving 16.000000000000004. Mutate a refusal, warning, sensitivity license and verdict too.

Run a rename rehearsal before the study and repeat replay after integrating X412. Its call check alone cannot detect changed numbers.

## End of the row

**No finding** on computing counts beside the old record before switching printers, the explicit one-visit stop or rolling back a numerical difference.

The remaining stopping conditions are insufficient. Check paired clustered evidence and negative controls before retiring any floor. Add a stop for a missing control, too few shown draws or a failed quiet check. Rehearse the private rename before paying for the full study.

**Keep the existing branch whenever its proposed replacement remains inconclusive.**
