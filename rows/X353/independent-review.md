# X353 independent review of the change

Scripts and outputs: [evidence-review/build](evidence-review/build/). The report calls that folder `scratch`.

# Part 1 — Change

**Revise before release. 3 blockers, 1 major, 2 minor.**

### Blocker — A shown supplemented interval cites evidence that excluded it

`src/cleverly/longitudinal/estimator.py:9473–9508`, `src/cleverly/_support_families/_hazard.py:220–228`, `tests/studies/canonical_hazard_multinode.py:486–493` · High confidence

On swapped seed 4 the horizon-one policy risk is shown with a larger variance. The report, stored split and saved copy all say supported. G62's only evidence rejects every estimate with a node record, and its own limits say a held prefix has no interval. The plan explicitly leaves labels alone despite this evidence gap. This inherited mismatch now licenses the changed interval. In the committed swapped pilot 204/1,000 draws were flagged and all 1,000 labelled supported. This is material for sparse treatment paths and rare on well-populated ones.

I tried the existing experimental label helper on this case. Apply it to affected G62 estimates before copying labels, including components and derived results. Restore support only for configurations with applicable evidence. Correct the stale limits text.

`label.py`

```python
import numpy as np
from tests.studies import thin_node_supplement as d
from cleverly._support import experimental_for
from cleverly.estimators.serialize import dumps,loads
c=d.CELLS['swapped']
r=d.fit(c,d.draw(c,np.random.default_rng(4)))
n=d.level_name(1)
a=r[n]
print(a.support.row,a.support.evidence,a.supplies_inference,
      a.node.node_variance>a.node.decision_variance)
print(a.support.label,r.repeats[0].estimates[n].support.label,
      loads(dumps(r))[n].support.label)
if a.node and a.support.row.startswith("G62."):
    print(experimental_for(a.support,"The study excluded held cells.").label)
```

```text
G62.three_node ('hazard-multinode',) True True
supported supported supported
experimental
```

### Blocker — The heterogeneous-hazard claim fails on the single-cut paths

`docs/technical-reference/longitudinal-tmle.md:1676–1681`, `src/cleverly/inference/node_variance.py:65–70`, `src/cleverly/longitudinal/sequential.py:5390–5392`, `plan.md:87–94` · High confidence

Consider the last visit conditional on the known surviving population. At a drawn iterated-mean node let the policy equal the true treatment law, so the clever ratio is one. Give 100 independent rows half the mass and hazard .02, and 9,900 the other half and hazard zero. Both groups are large, no clipping occurs and the mass is known. The single cut uses all 10,000. The hidden risk .01 exceeds both R and the added half-width with probability .13262, versus .025 allowed. A known earlier event risk simply scales all three by survival. Taking m heavy rows at hazard 2/m keeps that probability near .135 even for arbitrarily large m.

The test for drawn nodes requires one cut. The previous and new widths coincide here. The columns are reach, previous and new half-widths, hidden error and probability of no event. This affects the claimed protection on weighted drawn nodes, and the same reasoning needs distinct cuts on trimmed and modified policies. Extreme concentration is uncommon. The smallest fix is to limit the heterogeneous claim to paths actually ordered by the relevant weights and warn on single cuts. I also tried ordering by observation weight here, which restores the missing cut. This example tests the cell reach alone.

`one.py`

```python
from tests.unit._boundary_node_support import *
from cleverly.longitudinal.sequential import BoundaryCell
w=np.repeat([50.,50/99],[100,9900])
for order in [np.ones(w.size),w]:
    cell=BoundaryCell(2,w>0,0,order=order,mass=w)
    a=loadings_of(np.ones((len(w),2)),[cell],w)
    print(*(round(x,6) for x in
            (a.nodes[0].reach,shipped_width(a),half_width(a),.5*.02,.98**100)))
```

```text
0.000369 0.001891 0.001891 0.01 0.13262
0.018108 0.001891 0.018108 0.01 0.13262
```

### Blocker — The unseen-history decision can reopen an interval at equality

`src/cleverly/inference/node_variance.py:398`, `longitudinal/estimator.py:6629`, `inference/results.py:766` · High confidence

The ordinary analytic path adds the new variance then subtracts it. With one follower, 1,000 rows, policy share .2 and treatment chance .01, this loses enough precision to flip the inclusive half-SE refusal. The script prints the curve variance in millionths, old and reconstructed decision variances, shift and both refusal flags. This is a constructed decision input, exceptionally unlikely away from the exact threshold. It violates the explicit unchanged-decision requirement. Use the tested `old` expression for ordinary estimates, retaining the design-specific curve variance on replicate routes. Test exact equality in addition to shifts strictly between the two thresholds.

`decision.py`

```python
from tests.unit._boundary_node_support import *
from cleverly.inference.node_variance import NodeVariance,analytic_decision_variance
from cleverly.inference.unseen_history import UnseenShift,UnseenShifts
a=hand_loadings(hand_inputs([Group(1000,1,.2,.01)]))
for i in range(1,200):
    v=NodeVariance(a,np.ones(1),i/1e6)
    old=v.influence_variance+v.decision_variance
    new=analytic_decision_variance(v.variance,v)
    shift=.5*np.sqrt(old)
    s=UnseenShift(UnseenShifts(('x',),np.array([shift])),np.ones(1))
    if s.withholds(old)!=s.withholds(new):
        print(i,old,new,float(shift),s.withholds(old),s.withholds(new))
        break
```

```text
2 1.1750000000000004e-05 1.175000000000027e-05 0.0017139136501002615 True False
```

### Major — A saved pre-change loading cannot be used for a new contrast

`src/cleverly/inference/node_variance.py:280,306,332`, `src/cleverly/inference/results.py:761` · High confidence

A pickled dataclass from the previous schema has only the original loadings. Loading succeeds but a derived contrast that judges unseen histories reads the absent decision array. This affects users revisiting older flagged policy fits. The persistence contract warns of no version migration, so this is a compatibility gap for earlier fits. I reproduced this with a result written by fcae02df in `pair.py` and isolated the missing field below. Falling back to the stored loadings for missing decision data restores the old decision. Use that fallback in equality too and add a legacy fixture.

`saved.py`

```python
from tests.unit.test_boundary_node_mass import _routed,LATE
from cleverly.estimators.serialize import dumps,loads
x=_routed('plain')
a=x[LATE].node.loadings
object.__setattr__(a,'loadings',a.decision)
object.__delattr__(a,'decision')
y=loads(dumps(x))
try: y.contrast(lambda p:p[0],[LATE])
except AttributeError as e: print(e)
b=y[LATE].node.loadings
object.__setattr__(b,'decision',b.loadings)
print(y.contrast(lambda p:p[0],[LATE]).inference)
```

```text
'NodeLoadings' object has no attribute 'decision'
unseen_history_plugin
```

### Minor — A positive-weight follower can cause division by zero

`src/cleverly/longitudinal/sequential.py:5510–5513` · High confidence

With a single treated follower of observation weight `1e-180`, 19 unit-weight nonfollowers, treatment probability .05 and policy share .2, the coefficient is positive but its square underflows. The norm becomes zero while the mass cut with no follower reaches .2. The new rescaling raises. The old calculation returned zero added variance. This is an extreme numerical boundary, unlikely in ordinary use. In `thin.py` I substituted a scaled norm and recovered a half-width of .2. Normalize the vector by its maximum before computing its norm and form the required loading from that unit direction to avoid overflow in the multiplier too.

### Minor — The status table uses the raw cluster count

`docs/technical-reference/inference.md:1809` · High confidence

The entry says fewer than 40 positive-mass clusters. In `forty.py` the in-sample always mean on `k2_l2_none_end`, seed 172, has 40 positive-mass clusters under both laws. Equal sizes give K=40 and influence_curve. Unequal sizes give K=33.405 and unmeasured_estimand_plugin where the old floor was six. The latter is consistent with the package's effective-count rule. Say “rounded effective count below 40” and qualify the unchanged-at-40 criterion accordingly. Floor metadata itself changes even at K=40.

# Part 2 — Study design

**Revise before drawing. 1 blocker, 3 major, 1 minor.**

### Blocker — The status gate passes when the entire unseen-history check disappears

`tests/studies/thin_node_supplement.py:382–389,413,533–536`, `tests/unit/test_thin_node_supplement_design.py:180–185` · High confidence

On a seeded rare-arm sample the library withholds horizons two and three. Bypassing the judge removes both refusals. The study takes the missing estimate record as zero shift and the status gate still passes. The test changes a completed flag and cannot detect this. In the pilot 47/1,000 rare draws had unseen status at horizon three and would exercise this failure under the mutation. Rebuild the expected decision from the level fit's shift and old variance, respecting status precedence. The last column tests the smallest guard I tried, a positive level shift missing from the estimate.

`status.py`

```python
import numpy as np,pandas as pd
from tests.studies import thin_node_supplement as s
import cleverly.longitudinal.estimator as e
c=s.CELLS["rare"]
x=s.draw(c,np.random.default_rng(150))
fit=s.fit
for _ in range(2):
    result=fit(c,x)
    s.fit=lambda *_:result
    t=pd.DataFrame(s.key_records(c,x)).assign(replicate=0)
    print(list(t[t.arm=="rule"].unseen_status),
          s.read_gate(c,"status","rule",t).passed,
          result.fits["stay @ t=3"].unseen_history.shift>0 and
          result[s.level_name(3)].unseen is None)
    e._judge_unseen_means=lambda *args,**kwargs:args[1]
```

```text
[0, 1, 1] True False
[0, 0, 0] True True
```

### Major — The sizing test omits the cost of lost fits

`tests/studies/thin_node_supplement_pilot.py:105–145`, `tests/unit/test_thin_node_supplement_design.py:216–241`, `plan.md:235–240` · High confidence in the omission, medium in the projection

The test checks observed losses once, then draws no losses in its predictive studies. A refused draw in the actual harness counts against coverage, control, gain and the 1% cap. For example, the pilot lost 4/1,000 in rare. Even with zero foregone pairs, gains and control hits come from the same covered draws. The pilot simulates them independently. Its product also omits status and uses property logit summaries for primary precision checks.

I tried drawing losses first, conditioning flags on retained draws and pairing the closest control with rule hits. The calculation uses the committed CSV, Jeffreys priors and exact binomial tails. It gets about .90 for only a subset of requirements. This sensitivity calculation leaves the full probability uncertain. The plan's .98 from earlier pilots is unsafe to use for this declaration. This affects every sizing review, especially rare arms. Include these losses in the sizing test, resample paired outcomes jointly and check the actual primary scale before claiming joint power.

`power.py`

```python
import numpy as np,pandas as pd
from scipy.stats import binom
p=pd.read_csv('tmle/tests/studies/thin_node_supplement_pilot.csv')
r=np.random.default_rng(353)
def pred(n,k,t):
    return r.binomial(n,r.beta(k+.5,t-k+.5,50000))
joint=1.
for x in p.query("arm=='rule'").iloc[:10].itertuples():
    n=4000 if x.cell=='rare_mid' else 2400
    l=pred(n,x.lost,1000)
    f=pred(n-l,x.flagged,1000-x.lost)
    if x.cell=='primary':
        ok=binom.sf(pred(n,941,1000)-1,n,.9)<=.005
    else:
        h=pred(f,x.flagged_covered,x.flagged)
        ok=(binom.sf(h-1,f+l,.9)<=.005)&(l<=.01*n)
        if x.cell=='rare_mid':
            c=pred(h,627,690)
            ok &= binom.cdf(c+l,f+l,.9)<.005
    print(x.cell,round(ok.mean(),4))
    joint*=ok.mean()
print(round(joint,4))
```

```text
primary 0.9951
light 0.9969
rare 0.9491
rare_mid 0.9716
rare_high 0.9969
rare_low 0.9998
rare_zero 0.9887
unequal 1.0
swapped 0.9999
static_late 0.9999
0.9012
```

### Major — The published paired gain is missing sampling uncertainty

`tests/studies/thin_node_supplement.py:434–439,521` · High confidence

With nested intervals every discordance is a gain. Conditional on k discordances the lower limit for their winning fraction is .005^(1/k). The code multiplies its transformed limit by the observed discordance rate as if that rate were known. For the rare_mid pilot's 63 gains in 735, it gives .07189. At true gain .085 the purported 99% lower bound exceeds truth 9.45% of the time. The last number below is the exact binomial lower endpoint I tried under nesting. All six gain gates encounter this distinction. The sign test remains valid. Keep the decision and report the exact conditional McNemar p-value with the observed gain, or use an interval for the unconditional paired difference.

`gain.py`

```python
from scipy.stats import binom,beta
import numpy as np
k=np.arange(1,736)
low=(2*.005**(1/k)-1)*k/735
print(round(low[62],5),round(binom.pmf(k,735,.085)[low>.085].sum(),4),
      round(beta.ppf(.005,63,673),5))
```

```text
0.07189 0.0945 0.0612
```

### Major — The declared correct hazard regression cannot represent unequal risks

`tests/studies/thin_node_supplement.py:11–13,249–250`, `tests/studies/canonical_thin_node_supplement.py:107`, `plan.md:214` · High confidence

In unequal, untreated risk .1 at both W values forces a zero W coefficient in an additive logistic regression. Treated risks .002 and .3 require a nonzero one. Swapped and static_late also need treatment interactions, with boundary probabilities in some strata. The observed design has only W and treatment at visit one. C=1e6 is weak regularization. This affects interpretation on every such draw, including the deliberate treatment misspecification. It does not change the policy truth. Describe these laws as outcome misspecification stress tests or include the interaction and resize. I checked the interaction gives full rank for the four probabilities in unequal.

`law.py`

```python
import numpy as np
from tests.studies import thin_node_supplement as s
x=s.CELLS["unequal"]
f=s.draw(x,np.random.default_rng(778))
class Spy(s.LogisticRegression):
    def fit(self,X,y,*a,**kw):
        if len(X)==f.C1.sum():
            super().fit(X,y,*a,**kw)
            print(np.unique(X,axis=0).tolist(),self.C)
        else: super().fit(X,y,*a,**kw)
        return self
s.logistic=lambda:Spy(C=1e6,max_iter=3000)
s.fit(x,f)
A=np.array([[1,w,a,w*a] for w in (0,1) for a in (0,1)])
print(np.linalg.matrix_rank(A[:,:3]),np.linalg.matrix_rank(A))
```

```text
[[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]] 1000000.0
3 4
```

### Minor — Two promised readings cannot be reconstructed from the published rows

`plan.md:235–242`, `tests/studies/thin_node_supplement.py:351–361,558–598` · High confidence

A withheld draw stores one unseen indicator. All other reasons are pooled. No arm or column records interval length with true hazards. The promised shares by status and length relative to the oracle therefore cannot be audited. Store the actual reason and both lengths before aggregation or revise the publication commitment before drawing.

# Part 3 — Six floors

**Do not run as written. 3 blockers, 1 major, 0 minor.**

### Blocker — Four empty pilot keys stop every fresh measurement

`probes/floors/measure_six.py:37–42,65–66,199`, `tests/studies/few_cluster_longitudinal_designs.py:746–756,1299–1313`, `few_cluster_longitudinal_pilot.py:157,170` · High confidence

The driver enumerates the union of both ladders but restricts fits to one family per design. The in-sample ladder begins at six. At four and five, both size laws therefore write a blank key.csv. The existing full study has cross-fitted configurations at those counts. The narrowed pilot fails reading the timing table, including on resume. I stubbed the draw routine and tested the real writer and reader. Filter the pilot keys to nonempty configurations as below, including the reads in compare and step handling, or write a typed header for the empty timing table. Keep property enumeration unchanged.

`empty.py`

```python
import measure_six as m
from pathlib import Path
S=m.S
bad=[k for k in S.keys(m.SPEC) if not m.SPEC.fits_of(S.law.DESIGNS_BY_NAME[k[0]],k[2])]
print(len(bad),bad[:1])
def stub(*args,**kw):
    rows=m.pd.DataFrame()
    rows.attrs.update(lost=[],follow=[],cpu=[])
    return rows
S.key_rows=stub
root=Path("scratch/empty")
try:
    m._pilot_key(bad[0],"pilot","scaled",root)
    m.P._read(root/"pilot",bad[:1],"key.csv")
except Exception as e: print(type(e).__name__,str(e))
print(len(set(S.keys(m.SPEC))-set(bad)))
```

```text
4 [('k1_l2_none_end', 'equal40', 4)]
EmptyDataError No columns to parse from file
72
```

### Blocker — A cached or incomplete pilot can silently remove gates

`probes/floors/measure_six.py:88–97,132–137,166–178`, `tests/studies/few_cluster_longitudinal_pilot.py:168–175` · High confidence

Start normally in a directory with frozen gates. The fresh pilot is skipped. In the injected case 360 required licences disappear. Even an empty fresh declaration passes the union check. Dropping both step laws still covers every ladder, removing 18 active keys. A failing step cell or fresh-only C1 failure can thus disappear. A missing pilot directory only prints a warning. The underlying reader also skips absent moment files and checks equal lengths without requiring 400. This affects reused or partially restored folders.

Validate both sources separately before grouping, require 400 reconciled draws per pilot fit and verify stream and version on resume. Rebuild the union at run and read and require keyed equality. The trial equality check rejects the stale table. Leave frozen comparisons in a separate namespace.

`cache.py`

```python
import measure_six as m
from pathlib import Path
from types import SimpleNamespace
m.RECORD=Path("tmle")/m.RECORD
p=Path("scratch/cache")
p.mkdir(exist_ok=True)
a=SimpleNamespace(output=p,frozen=False,pilots_only=True,only=None,jobs=1)
t=m.declare()
fresh=m.committed()
fresh["licensed"]=True
m.pilots=lambda *_:fresh
t.to_csv(p/"gates.csv",index=False)
m.run(a)
new=m.declare(fresh)
read=m.pd.read_csv(p/"gates.csv")
print("lost licences",sum(new.gated & ~new.deferred & new.licensed & ~read.licensed))
print("matches rebuild",read.equals(new))
print("empty fresh accepted",m.declare(fresh.iloc[:0]).equals(t))
drop=t[~t.sizes.isin(m.S.STEP_LAWS)]
print("keys",len(m.active(t)),len(m.active(drop)))
print("same ladders",all({c.split("__j")[-1] for c in v}==
    {c.split("__j")[-1] for c in m.required(drop)[k]} for k,v in m.required(t).items()))
```

```text
lost licences 360
matches rebuild False
empty fresh accepted True
keys 88 70
same ladders True
```

### Blocker — A pass from the wrong key or stream can clear a floor

`probes/floors/measure_six.py:151–178` · High confidence

One cross-fitted step directory marked done contains a pilot stamp, one old moment row from the committed record, a duplicated open look and 68 terminal passes belonging to other keys. All the actual in-sample keys are absent. The reader clears the six-cluster entry. Removing one pass correctly gives 40, and repeating a terminal look raises. The reader pools by cell without validating ownership, the sequence or the moments. It would equally accept a stale pass copied over a current failure. This requires a damaged, mixed or incorrectly restored archive. It affects every floor read from such a record.

The existing run-time stamp check rejected the injected stream. Apply it with the full expected stamp for each key at read time too. Require the correct key's cells and run `K.key_differences` against its moments and losses before accepting any pass. Bind the moments to the run with a checked digest so that swapping old sums together with their decisions also fails.

`looks.py`

```python
import measure_six as m
from types import SimpleNamespace
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
m.RECORD=Path("tmle")/m.RECORD
p=Path("scratch/cache2")
t=m.declare()
p.mkdir(exist_ok=True)
t.to_csv(p/'gates.csv',index=False)
key=next(k for k in m.active(t) if k[1] in m.S.STEP_LAWS)
d=p/"keys"/m.S.key_label(key)
d.mkdir(parents=True,exist_ok=True)
(d/"done").touch()
(d/m.K.STATE).write_text('{"stamp":{"stream":"pilot"}}')
for f in ("key.csv","property-lost.csv"):
    (d/f).write_text("fit,estimand,replicate\n")
import pyarrow.parquet as pq
old=pq.ParquetFile(m.RECORD/'property-moments.part-001.parquet')
next(old.iter_batches(batch_size=1)).to_pandas().to_parquet(d/'property-moments.parquet')
cells=next(iter(m.required(t).values()))
def check(rows):
    m.pd.DataFrame(rows,columns=["cell","look","decision"]).to_csv(d/m.K.LOOKS_FILE,index=False)
    out=StringIO()
    try:
        with redirect_stdout(out): m.read(SimpleNamespace(output=p,frozen=False))
        print(out.getvalue().splitlines()[-6])
    except ValueError as e: print(e)
good=[(c,8000,"pass") for c in cells]
o=(cells[0],1000,m.seq.OPEN)
check([o,o]+good)
check(good[:-1])
check(good+good[:1])
try: m.K._finished(d,{"stream":m.K.stream_of(key)})
except ValueError: print("stamp refused")
```

```text
ltmle_in_sample k1_l2_none_end contrast_always_never entry 6 cells 68 missing 0 not passed 0 -> 6
ltmle_in_sample k1_l2_none_end contrast_always_never entry 6 cells 68 missing 1 not passed 0 -> 40
a cell has two terminal looks
stamp refused
```

### Major — The historical comparison can overlook a deleted terminal decision

`probes/floors/measure_six.py:185–203`, `plan.md:292` · High confidence

The check joins from new to old and compares only matches. Keeping just the first open look of a two-look cell yields perfect agreement in the printed diagnostics. A missing terminal pass would prevent this cell from clearing in read, but the required pre-run validation would miss the discrepancy. This matters once, during the historical check. I tested equality of the two index sets. Restrict the historical record to the intended keys and cells first, then require unique matching look sets, decisions, bound columns, missingness and values. Apply the same requirement to the pilot flags.

`compare.py`

```python
from types import SimpleNamespace
from pathlib import Path
import measure_six as m
p=Path("scratch/check")
p.mkdir(exist_ok=True)
m.RECORD=p
m.pd.DataFrame({"gated":[True]}).to_csv(p/"gates.csv",index=False)
old=m.pd.DataFrame(dict(cell=["A","A"],look=[1000,2000],
    decision=[m.seq.OPEN,"pass"],se_bound=[1.3,1.1]))
old.to_parquet(p/"property-looks.parquet")
new=old.iloc[:1]
m.verdicts=lambda *_:(None,new)
m.compare(SimpleNamespace(output=p))
print(old.set_index(["cell","look"]).index.equals(new.set_index(["cell","look"]).index))
```

```text
1 looks read, 1 of them in the record; decisions that differ: 0 ; largest difference of a bound: 0.0
False
```

## Checks with no finding

- **Part 1 — no finding** on the risk estimand or the common-hazard calculation. Solving (1−h)^m=α/2 gives the stated one-sided limit. Maximizing Bernoulli variance caps p at .5. Changing one hazard multiplies weight × policy probability × prior survival by a continuation factor of magnitude at most one, negative for competing hazards. Thus mass times d is an upper bound, with equality at the final single-cause visit. The normal quantile sets the loading minimum. The reported interval retains its own reference and degrees of freedom.
- **Part 1 — no finding** on absolute coefficients, zero weights, distinct carriers, cluster totals, ordinary ordered cuts, adding two nodes, or separating the old decision array from the reported variance outside the boundary above. I traced the jackknife and replicate replacements, constant predictions, refusal paths and band exclusions. In `pair.py` all 12 estimates per ordinary path matched the base exactly in point, variance, interval, status, df and label. Weighted clustered two-fold, repeated, late-node, policy and competing-risk examples had no variance decreases or status changes.
- **Part 1 — no finding** on the new floor lookup. `verify.py` checked all 358 direct entries and 36 identity, one log and one logit inheritance at 39 and 40 effective clusters. Only the specified six means or contrasts remain below 40. The unequal-size example retained the reason in the full summary and the status after saving.
- **Part 2 — no finding** on the 36 law-by-horizon truths, critical values, control directions or shard allocation. Summing incident risk over surviving mass gave .2903 for primary and .281 for static_late. Seven shards exactly partitioned 26,200 property draws. All 40,720 checked property, primary, pilot and smoke seeds were distinct. The committed one-cut and share-cut controls covered 191/271 and 2/204.
- **Part 3 — no finding** on the six starting values, scaled versus step stream selection, the five look sizes, the normal run's checkpoint stamp check or rejection of duplicate terminal decisions. The committed gates gave 88 active keys. The floor scripts use a scratch copy of `measure_six.py`.

## Limits

No suite, registered study or floor measurement ran. The six actual verdicts and the historical replay remain unverified. I did not exhaustively render plots, refit every learner or execute every replicate design. The sparse checkout lacks the large replicate records for hazard-multinode, outcome-floor-targeting and other studies outside few-cluster-longitudinal-designs and boundary-node-ltmle. I could not independently recompute their historical coverage, SE ratios or replay claims. Both worktrees remained clean.
