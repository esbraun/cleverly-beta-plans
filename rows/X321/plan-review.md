**Verdict: amend then implement.** Study D must not be declared before findings 1, 2 and 5 are fixed.

# X321 plan review 1

Plans commit read: `6a414956`. Plan: rev 1. Code: cleverly-tmle main `6a08da3d`.
Counts: 1 blocker, 5 major, 9 minor, 1 nit.

The direction is right: level is an axis, the default stays, and the width rule is shared with the tilt. The code part (A, B, C, E)
needs three changes. Study D is likely to go red by design, and one of its cells measures a fit that the registry refuses.

All commands ran in the cleverly-tmle checkout with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`. The scripts named below are printed in
the appendix; the scratch copies are deleted.

## Plan claims checked

| plan claim | result | how |
| --- | --- | --- |
| the three instruments read licensed at every level | holds | `evidence/repro.py msm`, `lr`, `ev`, `ovb`: `True` at .80 to .999 (E-value .80 to .99) |
| a wide in-sample fit keeps its limits | holds | `repro.py width`: 35 columns (.021 per row) and 135 (.080), both `limit licensed True` |
| O1 to O5 read each end at plus or minus 1.96 SE | holds | `ovb_limit_coverage.py:66`, `:389` |
| the SG rows bound no strength | holds for the scope (`interp:2716`) | `repro.py ovb`: `strong licensed: True` in every cell except `cde_z1`, which is never licensed (finding 2) |
| the marginal study is two-sided .95 | holds | `marginal_bound_coverage.py:59` |
| the E-value rows are two-sided .95 | holds | the row reads the reported risk-ratio interval, `evalue.py:1367` to `:1371` |
| `level=0.5` always raises | holds on O1, O4, O5 and a plain ATE and `ey1`, for both functions | `half.py`: 16 of 16 calls give `alpha must lie in (0, 1); got 1.0` |
| the combined report does not mark the robustness value | holds | `assessment.py:5773` |
| `_omitted_item` and `_marginal_item` print no limit | holds | `assessment.py:5736`, `:6102` |
| the cited lines of `interp`, `ovb`, `summ`, `evalue.py`, `marginal.py`, the figures and the vocabulary | all correct | each line opened |
| a wide label is caught in every SG rule | holds | `wide.py`: `states_wide_design` is true on all ten O parameters, also where the label is experimental for another reason |
| a cross-fitted fit never states a width | holds | `_design_width.design_width` returns `None` unless the scheme is `in_sample` |
| the combined E-value label carries the width | holds for `rr[V=1]` (`plain.py`: `strat experimental True`) and by reading of `combine_support`, which joins the reasons of every experimental input | |
| the pass table of `size.py` | reproduced: .9572/.9137, .9832/.9666, .9895/.9791 at .95, and 1.0 at .975 | `python evidence/size.py` |
| a true .950 is found by the .975 rule with .9998, and .955 with .71 | holds: pass .0002 and .2915 at 16,000 | `g.py` |
| `level_control` fails its band "with probability over .999 at .905" | arithmetic holds (.99998), but the cells do not sit at .905 | finding 1 |
| "the largest file in the repository is 58 MB" | false: `few_cluster_point_estimands/properties.csv` is 84.9 MB | file listing by size |
| `also` is "checked by the same tests as `study`" | false | finding 6 |
| "about 12 CPU-hours" | not reproduced: 22.3 hours for S1 to S7 alone | finding 8 |

**Theory.** The meaning of the level is right for each instrument: `ovb_limit` reports one one-sided limit per end, and the other two
read two-sided intervals. Level as an axis and not a range is right. The strength argument is sound as stated: the pointwise theorem
covers each fixed strength, the two measured strengths are anchors, and the sentence says that coverage need not be monotone. No
interval gets a new remainder, so the linear-remainder verdicts stand.

## Findings

### 1. Blocker: `level_control` will probably be red although nothing is wrong

The control passes only when the 99% upper end of the coverage of the .90 limit lies under .92 in all 46 cells. The plan computes this
at a true coverage of .905. In the stored draws the .90 limits cover up to .9137.

`python size2.py`:

```
max at .90 {'O5_plus1_vs_natural_upper': 0.91375, 'S4_s0_lower': 0.91175, 'S4_all_lower': 0.911}
16000 ctl90 min 0.5630 prod 0.0801
0.9 max cov 0.9137 plug-in min 0.615 prod 0.4644 | predictive min 0.5630 prod 0.0801
0.88 max cov 0.8968 plug-in min 1.000 prod 1.0000 | predictive min 0.9999 prod 0.9999
0.85 max cov 0.8735 plug-in min 1.000 prod 1.0000 | predictive min 0.9981 prod 0.9981
```

By the plan's own predictive method the family passes with probability .08 (.46 when the pilot coverages are taken as true). The plan
declares every red control a harness defect, so a sound study would be read as broken. The plan's joint figure of .967 leaves out both
controls, the primary phase and the refusal gate, although `guide/studies.md`, "Sizing", counts all gated cells.
`wide_level_control` is sound (product 1.0000).

**Fix.** Read the control at `level=0.85`. It still shows the fault of this row, a study that does not see its level. State the joint
probability over positives, both controls, primaries and refusals, and compute it in the design test. With a .85 control and the gate
of finding 5 the property families give about .9666 x .9926 x .9981 = .958, before primaries and refusals.

### 2. Major: the `cde_z1` cell of O2 measures a fit that the registry refuses

`python scope.py` (first 200 primary draws per cell, share of fits whose limit reads licensed at main):

```
('O1','ate') 0.995  ('O1','ey1') 0.995  ('O2','cde_z0') 0.995  ('O2','cde_z1') 0.005
('O3','coin') 0.965 ('O3','coin_vs_always') 0.965  ('O4','w2') 0.98 ('O4','a_w2') 0.98  ('O5', both) 1.0
('O2','cde_z1','inference status'): 199
```

`python z1.py`: 100 of 100 draws have status `sparse_arm_plugin`, with about 29 effective rows in an arm against a floor of 160.
The committed `cells.csv` still says `influence_curve`, because the study ran before the arm floor. So
`test_each_row_covers_every_cell_it_names` passes on a stale file and does not see it. Study D would gate the `.95` of the
`intermediate` rule on this cell. A pass would be evidence for fits that the rule refuses, and a red would withdraw the level from
fits it does not describe.

**Fix.** Take `cde_z1` out of the gate and publish it as a diagnostic, or change its law so that the arm is above the floor and say so
in the declaration. Record each draw's status and scope mismatches in the study. Gate every `ovb_limit` cell on a declared minimum
share of draws inside its row. Publish the coverage of the in-scope draws. Remove `cde_z1` from the cells that the `intermediate` row
names, or state in the row's sentence that it covers level fits above the arm floor only. The S cells are licensed on 96% to 100% of my
small samples and need only the recorded share.

### 3. Major: the plain bound asks the registry nothing, so neither rule reaches it, and the docs edit would be false

`ovb:_limit_reading` returns `None` when the fit has no feature, and `evalue.py:_limit_reading` does the same. That is the ordinary
complete-data ATE. `python plain.py` (135 columns, in sample, n = 4,000):

```
{'ate': ('experimental', True), 'rr': ('experimental', True)}
0.95 () None False ('sensitivity_assumption', 'rv_limit') False   evalue None ('sensitivity_assumption', 'experimental')
0.99 the same      0.8 the same
```

The bound prints clean one-sided limits at any level and never mentions the width. The plan's code changes nothing here and the plan
does not say so. Section 7 then deletes the sentence of `inference.md` that warns about "the limits of the omitted-variable bounds". That
warning would still be true for the most common fit. `validation-methods.md` also says "The shipped bound asks the registry nothing".

**Fix.** Decide this in the plan. The better choice is to apply the width half to the plain bound too: when the estimate's label states
a wide or unread width, return a descriptive reading that names it. The same helper serves both cases, and no number changes. The
E-value summary already prints the reason through its own label, but the combined report does not. For the level, either cite the
study that measured the plain bound and give it a row, or say in the docs and in the summary that the plain limits carry no reading. If
the plain bound stays out, keep the `inference.md` sentence for it.

### 4. Major: `limit_causes` loses the width and the level when the strength is also outside

The plan looks for "a row that covers the fit apart from its level" and returns `None` otherwise. The new strength cap makes the
strength fail often, because the robustness value is read at its own multiplier. With the cap patched in and a wide outcome model,
`python rv.py` gives:

```
O1 ey1 wide True rva 0.537 licensed False ['strength 0.7903 (above 0.2739)'] | No validation study licenses the limit robustness value for this kind of fit ...
O3 ey_regime[coin] wide True rva 0.594 ['strength 0.9331 (above 0.2739)'] | the same note
O5 ey_policy[+1] wide True rva 0.639; O5 ate_policy wide True rva 0.323 | the same note
```

So a wide fit does not name its width on `robustness_value()`, its summary or the combined report, which breaks the first acceptance
criterion. The note is also wrong about the reason, because a study does cover this kind of fit. `scope.py` shows that the cap moves
nearly every robustness value of four of the ten O parameters from licensed to descriptive (shares .995, .965, 1.0 and 1.0), so this is the common case.

**Fix.** Give `LimitCauses` a third field, `strength`, holding the largest measured one. Find the row that covers the fit apart from its
level **and** its strength, and return all three causes. Test every pair and the triple, with a control for each. If several rows share a
rule, prefer the row that covers most and take the union of levels only over rows that cover the fit.

### 5. Major: the .975 gate only fails to reject, and it has no control

The rule passes when the 99% **lower** end of the miss rate is at most .040. It passes more easily with fewer draws, which is the reverse
of the other gates (`Margins`, "more Monte Carlo make a verdict easier"). `python g.py`, pass probability by true coverage:

```
400    {.945: .8839, .95: .952, .955: .9849}
16000  {.945: 0.0, .95: .0002, .955: .2915, .96: .9954, .975: 1.0, .995: 1.0}
```

In `asymmetric-wald`, where the rule comes from, it stands beside a coverage band that binds. Here it would stand alone, so a limit that
truly covers .96 passes nearly always. No control is held to it either.

**Fix.** Declare an equivalence gate: the 99% lower end of coverage at least .955. `size2.py`: `16000 975 floor 0.955 min 0.9977
prod92 0.9926; reject true .95/.955: [1.0, 0.9954]`. A floor of .960 is stricter and needs far more draws (`prod92 0.6074` at 16,000).
Hold the .85 control to this gate as well: it must have its 99% upper end under .955.

### 6. Major: no existing test reads `VerdictEvidence.also`

Section 3 item 9 says that `also` is checked by the same tests as `study`. The registry tests select rows by `row.study[0]` and read
`row.study[1:]` (`test_sensitivity_limit_coverage_registry.py`, `test_each_row_names_passing_cells`). `resolve` reads
`pending_limits(row.study[:1])` (`interp:3523`), and `check_scope_containment` reads `row.study[1:]` (`interp:4243`). A second study named in `also` could be
missing, red, pending or misspelt and nothing would fail.

**Fix.** Plan these tests: each `also` cell exists and passed in study D's `properties.csv`; a red or unknown cell fails; `also` is present
exactly when .95 is in the row's levels; `pending_limits` reads it. A simpler shape is a tuple of study records, so that every present reader
loops over all of them.

### 7. Minor: the rows and the file size are for half the study

The four families have 92 + 92 + 46 + 46 = 276 cells. The shared summary counts replicate rows per property and cell, so 16,000 draws give
4.4 million rows, not 2.2 million. The stored studies use 13.89 bytes per row (O, 192,000 rows) and 21.18 (S, 520,000 rows). For
120 O cells and 156 S cells that is about 80 MB, over the plan's own limit of 55 MB. **Fix.** Plan the compact layout now: one row per draw, end and
strength, with a flag per level, and expand it in the summary. The new pass rules (a band on a one-sided coverage, a control above
.98) also need `PROPERTY_RULES` entries, because `coverage_limit_rule` has only a floor and a ceiling for controls below it.

### 8. Minor: the cost is about twice the estimate

`python cost.py` (one process, 8 draws per cell): `total fit, truth, 4 bounds [1.27, 1.28, 1.46] sum 4.01 h for 20000 22.3`. The truth's
refits cost as much as the fit, not 30% more, and the four calls of `omitted_variable_bounds` per parameter cost more than the fit.
**Fix.** Plan about 25 CPU-hours, or compute the bound once per strength and read the further limits from it, with a check against the package's call.
Do not cut draws.

### 9. Minor: the .975 of the SG rows was not measured on the shipped limits

O1 to O5 used `estimate +/- 1.96 SE`. The shipped limit differs by up to .121 SE at .975 (`repro.py ovb`, O1 `ey1` upper: `(0.975, True,
-0.033, -0.121)`). The plan rejects the stored draws for .95 for this same reason. **Fix.** Say it in the row's sentence if step 1 merges alone. Let
the `upper_level_coverage` family of study D be the evidence that ends the caveat.

### 10. Minor: the primary phase's interval is not defined

"The pair of .975 limits as a two-sided 95% interval" can mean `(ci_lower, ci_upper)`, which spans the whole bound and over-covers each
end. **Fix.** Say that each row holds both limits about one end's center, as `EndReading.interval` does, and that the far side is not a package
output.

### 11. Minor: a pilot of 400 draws cannot check the "weaker behaves like stronger" assumption by coverage

Coverage at 400 draws has a standard error of .011. The bias share grows when the strength falls: S7 upper reads bias/SD -0.147 against -0.129
and -0.126 against -0.108 in two blocks of about 240 draws (`weak.py S7`). S7 upper is already the lowest cell (.9352). The change is small and does not alter the
size by itself. **Fix.** Size the weak strength from the paired difference in standardized bias and SE ratio, not from coverage.

### 12. Minor: closing `level=0.5` leaves the shared statement open

No working use breaks (table above), and no test or page passes `level=0.5`. But `inference/influence.py:3783` and `:3820` still document and accept
`[0.5, 1)` one-sided, and that is where the bad `alpha` is formed. **Fix.** Close both, with one test each.

### 13. Minor: a rule can end with no level

The red-cell reading can remove both .95 and .975. An empty `levels` set would print "measured  intervals only". **Fix.** Say that the row is
then deleted, and refuse an empty set in `CalibrationScope`.

### 14. Minor: the docs list is incomplete

Add: `validation-methods.md`, "Omitted-variable limits and their coverage evidence", where the strength sentence covers only the learned-rule
rows and "The shipped bound asks the registry nothing" stands; the docstring of `interval_reference` if finding 12
closes it; the notebook `msm-projections.ipynb`, which prints `a simulation study checks the slope's 95% limits: False` (its value stays, but its
prose must fit the new reasons); and the new test modules' rows in `evidence.md`, `tests/tiers.py`, `tests/docs_map.py` and
`tests/ci-budget.json`. I found no statement to change in `architecture-invariants.md`. The newest release notes are 0.2.12, the released
version, so none are in progress.

### 15. Minor: the row sentences come too early

Section 3 item 8 names "the two measured strengths" in step 1, before study D has measured .0305. **Fix.** Name .274 in step 1 and add .0305
when D is registered.

### 16. Nit: the E-value figure would state the width three times

`plotting/_evalue.py:_notes` prints every summary note, which already holds the estimate's `experimental` reason, then the new width note, then
the reading's sentence. Drop the last when the note carries the cause.

## Answers to the row-specific questions

- **(a) `cap_width`.** It catches every wide estimate I could build, and it withdraws nothing from a cross-fitted fit. `Support.reason` is a
  string in every real label. Only the stub in `test_the_estimate_cap_leaves_the_shipped_intermediate_row_licensed` has none.
- **(b) The strength cap.** No study measured an SG limit above .274, so the cap withdraws nothing measured. It does change the
  robustness value of most mean-type parameters (finding 4), and the PR body should say so.
- **(c) Causes.** Not well defined when the strength is outside (finding 4). Within one instrument here, each rule has one row.
- **(d) `also`.** Not checked by existing tests (finding 6).
- **(e) `level=0.5`.** Breaks nothing (finding 12).

**Other readers.** `to_dict`, the reprs, the contour, the benchmark, `limit_breakdown_licensed` and the repeats path need no further change. The
continuous-time E-value resolves with an unreadable configuration and stays descriptive. In `bounds_summary` the robustness-value note prints
only when the limit itself is licensed (`elif`), so with several causes print the notes of both readings.

**Scope.** The acceptance criteria are met except the first, because of findings 3 and 4. No choice trades statistical quality for study time.

**Mutation controls.** The table in section 4 is sound but lacks: `level` passed to `rva_reading` as well as to `limit_reading`; the combined E-value
label against the source label alone; the cap on the plain bound; and each `also` cell.

**Nuisance standard.** All four points hold. No learner is added. The width reads the count of columns of an in-sample fit, which is the existing
theory condition and no learner class. Study D fits declared correct learners and gates none of them. The docs changes certify no learner.

## Open questions of section 9

| question | answer |
| --- | --- |
| Measure .90 or .99 too? | Agree: no. The .90 limit reads descriptive, and the text names the covered levels |
| One-sided reading for the marginal and E-value studies? | Agree: no. Both report two-sided intervals at .95 |
| Does an unread width withdraw a license? | Agree: yes, as for the tilt |

## Appendix: scripts

`size2.py`

```python
# add .90/.995 controls from stored draws and the containment rule at .975
import numpy as np,pandas as pd
from scipy import stats
o={}
for st in ("ovb_limit_coverage","learned_rule_ovb_limits"):
    d=pd.read_parquet(f"tests/canonical/{st}/property-replicates.parquet"); d=d[(d.property=="interval_calibration")&(d.role=="positive")]
    if "withheld" in d: d=d[d.withheld==0]
    for c,g in d.groupby("cell"):
        if c[:2] in("S8","S9") or c.startswith("S10"): continue
        s=-1 if "_lower__" in c else 1; z=s*(g.estimate-g.truth)/g.std_error
        o[c]=(len(g),*[(z>=-stats.norm.ppf(L)).mean() for L in (.90,.975,.995)])
t=pd.DataFrame(o,index=["n","90","975","995"]).T
print(len(t),"max at .90",t["90"].nlargest(3).to_dict(),"min at .995",t["995"].nsmallest(3).to_dict(),"min .975",t["975"].nsmallest(3).to_dict())
def ok(R,f):
    k=np.arange(int(R*.8),R+1); lo=stats.beta.ppf(.005,k,R-k+1); hi=np.where(k<R,stats.beta.ppf(.995,k+1,np.maximum(R-k,1)),1); s=k[f(lo,hi)]; return s.min(),s.max()
def pred(p,n,R,f):
    a,b=ok(R,f); q=stats.beta.ppf(np.linspace(.005,.995,100),p*n+1,(1-p)*n+1); return np.mean(stats.binom.cdf(b,R,q)-stats.binom.cdf(a-1,R,q))
for R in (16000,20000,30000):
    for name,col,f in (("ctl90","90",lambda l,h:h<.92),("ctl995","995",lambda l,h:l>.98),("975 lower end>=.96","975",lambda l,h:l>=.96)):
        v=np.array([pred(p,n,R,f) for p,n in zip(t[col],t.n)]); print(R,name,"min %.4f prod %.4f sq %.4f"%(v.min(),v.prod(),v.prod()**2))
print("--- control level choice")
def cov(L):
    o={}
    for st in ("ovb_limit_coverage","learned_rule_ovb_limits"):
        d=pd.read_parquet(f"tests/canonical/{st}/property-replicates.parquet"); d=d[(d.property=="interval_calibration")&(d.role=="positive")]
        if "withheld" in d: d=d[d.withheld==0]
        for c,g in d.groupby("cell"):
            if c[:2] in("S8","S9") or c.startswith("S10"): continue
            s=-1 if "_lower__" in c else 1; z=s*(g.estimate-g.truth)/g.std_error; o[c]=(z>=-stats.norm.ppf(L)).mean()
    return pd.Series(o)
n=t["n"]
for L in (.90,.88,.85):
    q=cov(L); a,b=ok(16000,lambda l,h:h<.92); plug=stats.binom.cdf(b,16000,q.values); pr_=np.array([pred(p,m,16000,lambda l,h:h<.92) for p,m in zip(q,n)])
    print(L,"max cov %.4f plug-in min %.3f prod %.4f | predictive min %.4f prod %.4f; if all true coverage equal nominal prod %.4f"%(q.max(),plug.min(),plug.prod(),pr_.min(),pr_.prod(),stats.binom.cdf(b,16000,L)**46))
q=t["975"]
for R in (16000,20000):
    for f in (.955,.96): v=np.array([pred(p,m,R,lambda l,h:l>=f) for p,m in zip(q,n)]); print(R,"975 floor",f,"min %.4f prod92 %.4f; reject true .95/.955:"%(v.min(),v.prod()**2),[round(1-float(stats.binom.sf(ok(R,lambda l,h:l>=f)[0]-1,R,x)),4) for x in (.95,.955,.96)])
```

`g.py`

```python
import numpy as np
from scipy import stats
b=stats.beta; B=stats.binom
def pr(R,q,ok):
    k=np.arange(int(R*.8),R); lo=b.ppf(.005,k,R-k+1); hi=b.ppf(.995,k+1,R-k); s=k[ok(lo,hi)]; return B.cdf(s.max(),R,q)-B.cdf(s.min()-1,R,q)
for R in (400,4000,16000):
  print(R,"plan .975 rule passes at true cov",{q:round(pr(R,q,lambda l,h:h>=.96),4) for q in (.945,.95,.955,.96,.965,.975,.99,.995,.9685)})
  print(R,"containment lower>=.96",{q:round(pr(R,q,lambda l,h:l>=.96) if R>400 else -1,4) for q in (.955,.96,.965,.9685,.97,.975)})
print("level_control fails at .905", stats.binom.cdf(0,1,.5) and pr(16000,.905,lambda l,h:h<.92), "at .915",pr(16000,.915,lambda l,h:h<.92))
print("wide over .98 at .995",pr(16000,.995,lambda l,h:l>.98), {q:round(pr(16000,q,lambda l,h:l>.98),3) for q in (.99,.985,.984)})
```

`scope.py`

```python
import sys, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,".")
from collections import Counter
from cleverly.sensitivity import omitted_variable_bounds
from cleverly.validation._interpretation import fit_configuration, VERDICT_EVIDENCE
from tests.studies import ovb_limit_coverage as s
n=200; lic=Counter(); why=Counter(); rn=Counter()
rows={r.rule:r for r in VERDICT_EVIDENCE if r.instrument=="ovb_limit"}
for c,spec in s.CELLS.items():
  for i in range(n):
    f,_=s.draw_scenario(c,2000,i); fit=s.fit(c,f)
    for lab in spec.parameters:
        r,name=s.parameter_result(c,fit,lab)
        b=omitted_variable_bounds(r,name); lic[c,lab]+=b.limit_reading.licensed
        rn[c,lab]+=b.rva_reading.licensed and (b.robustness_value_ci or 0)/(1-(b.robustness_value_ci or 0))**.5>.2739
        m=rows[spec.rule].scope.mismatches(fit_configuration(r,name))
        for x in m:
            if "strength" not in x: why[c,lab,x.split(" ")[0]+" "+x.split(" ")[1]]+=1
print({k:v/n for k,v in lic.items()}); print(dict(why)); print("rva now licensed, past .2739:",{k:v/n for k,v in rn.items()})
```

`z1.py`

```python
import sys, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,".")
from collections import Counter
from cleverly.sensitivity import omitted_variable_bounds
from cleverly.validation._interpretation import fit_configuration
from tests.studies import ovb_limit_coverage as s
import inspect
c=Counter()
for i in range(100):
    f,_=s.draw_scenario("O2",2000,i); fit=s.fit("O2",f)
    r,n=s.parameter_result("O2",fit,"cde_z1"); b=omitted_variable_bounds(r,n)
    c[r[n].inference,r[n].support.label]+=1
print(c); print(r[n].support.reason[:900]); print(b.summary().note_codes); print(b); print(b.limit_reading.plain[-300:])
cell=__import__("pandas").read_csv("tests/canonical/ovb_limit_coverage/cells.csv"); print(cell[["scenario","parameter","inference","arms","min_event_count"]].to_string())
```

`plain.py`

```python
import sys, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,".")
import numpy as np, pandas as pd
from cleverly.estimators import TMLE
from cleverly.sensitivity import omitted_variable_bounds, robustness_value
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
g=np.random.default_rng(1); n=4000
W=g.normal(size=(n,2)); A=(g.random(n)<1/(1+np.exp(-.3*W[:,0]))).astype(float); Y=(g.random(n)<1/(1+np.exp(-.4*A-.4*W[:,0]))).astype(float); V=(g.random(n)<.5).astype(int)
f=pd.DataFrame(dict(W1=W[:,0],W2=W[:,1],A=A,Y=Y,V=V))
lr=lambda: LogisticRegression(C=1e6,max_iter=3000)
q=make_pipeline(PolynomialFeatures(15,include_bias=False),StandardScaler(),lr())
for cf in (False,):
    r=TMLE(outcome_learner=q,treatment_learner=lr(),cross_fit=cf,simultaneous=False,estimands=("ate","rr","ey0"),random_state=0).fit(f,outcome="Y",treatment="A",covariates=["W1","W2"]).single()
    print("cross_fit",cf,{k:(r[k].support.label,"columns" in r[k].support.reason) for k in ("ate","rr")})
    for L in (.95,.99,.8):
        b=omitted_variable_bounds(r,"ate",level=L); e=r.sensitivity.evalue("rr")
        print(L,b.features,b.limit_reading,b.limit_descriptive,b.summary().note_codes,"column" in str(b.summary()),"evalue",e.limit_reading,e.summary().note_codes)
    print(dict(robustness_value(r,"ate",level=.99)).keys())
r=TMLE(outcome_learner=q,treatment_learner=lr(),cross_fit=False,simultaneous=False,estimands=("rr","ate"),random_state=0).fit(f,outcome="Y",treatment="A",covariates=["W1","W2","V"],strata=["V"]).single()
e=r.sensitivity.evalue("rr[V=1]")
from cleverly._design_width import states_wide_design
print("strat",e.support.label,states_wide_design(e.support.reason),e.limit_reading.licensed)
for est in ("ate[V=1]",):
    try:
        e=r.sensitivity.evalue(est); print(est,e.scale,e.support.label,states_wide_design(e.support.reason),e.limit_reading)
    except Exception as x: print(type(x),str(x)[:300])
```

`wide.py`

```python
import sys, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,".")
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from cleverly._design_width import states_wide_design, states_unread_width
from cleverly.sensitivity import omitted_variable_bounds
from tests.studies import ovb_limit_coverage as s, sensitivity_limit_laws as laws
wide=lambda: make_pipeline(PolynomialFeatures(9,include_bias=False),StandardScaler(),LogisticRegression(C=100,max_iter=300))
class Opaque(LogisticRegression):
    def cleverly_design_columns(self,n): raise RuntimeError("no")
orig=s._estimator
def go(tag, ql):
    def est(**k):
        e=orig(**k); e.outcome_learner=ql(); return e
    s._estimator=est
    for c,spec in s.CELLS.items():
        f,_=s.draw_scenario(c,2000,0)
        try: fit=s.fit(c,f)
        except Exception as x: print(tag,c,type(x).__name__,str(x)[:200]); continue
        for lab in spec.parameters:
            r,name=s.parameter_result(c,fit,lab); su=r[name].support
            b=omitted_variable_bounds(r,name)
            print(tag,c,name,su.label,"wide",states_wide_design(su.reason),"unread",states_unread_width(su.reason),"lic",b.limit_reading.licensed)
go("wide",wide); go("opaque",Opaque)
```

`rv.py`

```python
import sys, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,".")
from dataclasses import replace
from cleverly.validation import _interpretation as I
from cleverly.sensitivity import omitted_variable as ov
exec(open("wide.py").read().split("orig=s._estimator")[0])
e0=s._estimator
def est(**k):
    e=e0(**k); e.outcome_learner=wide(); return e
s._estimator=est
I.VERDICT_EVIDENCE=tuple(replace(r,scope=replace(r.scope,strength_max=I._LR_STRENGTH)) if r.instrument=="ovb_limit" and r.study[0]=="ovb-limit-coverage" else r for r in I.VERDICT_EVIDENCE)
for c in ("O1","O3","O5"):
    f,_=s.draw_scenario(c,2000,0); fit=s.fit(c,f)
    for lab in s.CELLS[c].parameters:
        r,n=s.parameter_result(c,fit,lab); v=ov.robustness_value(r,n); b=ov.omitted_variable_bounds(r,n)
        cf=I.fit_configuration(r,n); row=[x for x in I.VERDICT_EVIDENCE if x.instrument=="ovb_limit" and x.rule==s.CELLS[c].rule][0]
        m=row.scope.mismatches(replace(cf,strength=ov._rva_strength(v["rva"],1.)))
        print(c,n,"wide",states_wide_design(r[n].support.reason),"rva",round(v["rva"],3),"licensed",v["limit_licensed"],m,"|",v.summary().note("limits_descriptive").text if not v["limit_licensed"] else "")
```

`half.py`

```python
import sys, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,".")
from cleverly.sensitivity import omitted_variable_bounds, robustness_value
from tests.studies import ovb_limit_coverage as s, canonical_stratified_tmle as cst
def t(tag,r,n):
    for f in (omitted_variable_bounds,robustness_value):
        try: x=f(r,n,level=.5); print(tag,n,r[n].interval_scale,f.__name__,"ok",getattr(x,"ci_lower",None),getattr(x,"lower",None))
        except Exception as e: print(tag,n,r[n].interval_scale,f.__name__,type(e).__name__,str(e)[:90])
for c in ("O1","O4","O5"):
    f,_=s.draw_scenario(c,2000,3); fit=s.fit(c,f)
    for lab in s.CELLS[c].parameters:
        r,n=s.parameter_result(c,fit,lab); t(c,r,n)
f,_=s.draw_scenario("O3",2000,3); r=s._estimator(estimands=("ate","ey1")).fit(f,outcome="Y",treatment="A",covariates=list(s.COVARIATES)).single()
t("plain",r,"ate"); t("plain",r,"ey1")
import pandas as pd
g=f.assign(Y=f.Y*1.0+f.W1*.3); r=None
```

`weak.py`

```python
import sys, warnings, time; warnings.filterwarnings("ignore"); sys.path.insert(0,".")
import numpy as np
from tests.studies import _learned_rule_ovb_limits_law as law
from cleverly.sensitivity import omitted_variable_bounds as ovb
from cleverly.validation._interpretation import VERDICT_EVIDENCE, fit_configuration
from scipy.stats import norm
c=sys.argv[1]; T=float(sys.argv[2]); off=int(sys.argv[3]); t0=time.time()
S={"weak":(.03,.03,1.),"strong":(.3,.2,1.)}
out={}; ref=0; i=0; lic={}
while time.time()-t0<T:
    f=law.draw(c,2000,991_000_000+off+i); fit=law.fit(c,f,5_000+off+i); i+=1
    for p in law.PARAMETERS[c]:
        r=law.result_of(fit,c,p); tr=law.parameter_truth(c,p,law.split_rules(c,fit,p.level))
        for k,s in S.items():
            b={L:ovb(r,p.name,cf_y=s[0],cf_d=s[1],level=L) for L in (.95,.975)}
            if b[.95]._ci_lower is None if hasattr(b[.95],"_ci_lower") else False: ref+=1; continue
            lic.setdefault((p.label,k),[]).append(b[.95].limit_reading.licensed)
            m=law.strength_of(*s)
            el=law.ov.sensitivity_elements(r,p.name)
            for end in ("lower","upper"):
                rd=law.end_reading(c,r,p,el,b[.975],end); t=tr.target(end,m)
                lim=getattr(b[.95],"ci_"+end); sg=1 if end=="lower" else -1
                out.setdefault((p.label,end,k),[]).append((rd.center-t,rd.std_error,sg*(t-lim)>=0))
print(c,"draws",i,"refused",ref,"sec/draw",round((time.time()-t0)/i,2),"licensed",{k:round(np.mean(v),3) for k,v in lic.items()})
for k,v in out.items():
    a=np.array(v,float); sd=a[:,0].std(ddof=1); print(k,"bias/SD %.3f (se %.3f) SE/SD %.3f cover95 %.3f"%(a[:,0].mean()/sd,1/len(a)**.5,a[:,1].mean()/sd,a[:,2].mean()))
```

`cost.py`

```python
import sys,time,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,".")
from tests.studies import _learned_rule_ovb_limits_law as law
from cleverly.sensitivity import omitted_variable_bounds as ovb
T=[0,0,0]; k=8
for c in law.GATED:
    law.fit(c,law.draw(c,2000,5),5); t=[0,0,0]
    for i in range(k):
        f=law.draw(c,2000,99_100_000+i); a=time.perf_counter(); fit=law.fit(c,f,i); b=time.perf_counter()
        sp={p.level:law.split_rules(c,fit,p.level) for p in law.PARAMETERS[c]}
        for p in law.PARAMETERS[c]: law.parameter_truth(c,p,sp[p.level])
        d=time.perf_counter()
        for p in law.PARAMETERS[c]:
            for s in ((.03,.03),(.3,.2)):
                for L in (.95,.975): ovb(law.result_of(fit,c,p),p.name,cf_y=s[0],cf_d=s[1],level=L)
        e=time.perf_counter(); t[0]+=b-a;t[1]+=d-b;t[2]+=e-d
    print(c,[round(x/k,3) for x in t]); T=[x+y/k for x,y in zip(T,t)]
print("total fit, truth, 4 bounds",[round(x,2) for x in T],"sum",round(sum(T),2),"h for 20000",round(sum(T)*20000/3600,1))
```

## Remediation, plan rev 2

Every finding was accepted. Sections are those of [plan.md](plan.md) rev 2.

| finding | what changed |
| --- | --- |
| 1 blocker | `level_control` reads `level=0.85`. The table of section 5 gives the joint probability of all four families (.976 at 20,000 draws), and the design test adds primaries, refusals and the in-scope share. [evidence/size.py](evidence/size.py) was rewritten to match |
| 2 major | `cde_z1` is a diagnostic only and leaves the `intermediate` row. Each draw records its status and scope, with a gated share of .90 per cell and the in-scope coverage published. The same fault was found in E3 `rr[V=2]` (99 of 100 draws `sparse_arm_plugin`), which leaves the `stratum` row |
| 3 major | The width reaches the plain bound and the plain E-value (section 3, item 5). Its level stays unbound: no row claims coverage for it. The docs say so, and [X326](../X326/scope.md) holds the rest |
| 4 major | `LimitCauses` has levels, strength and width. All causes that hold print. Pairs and the triple are tested with controls |
| 5 major | The .975 gate is a 99% lower end of at least .955, and the .85 control must fail it too |
| 6 major | `also` is gone. `studies` is a tuple of records that every reader loops over, with tests for red, missing, misspelt and pending cells |
| 7 minor | One row per draw, end and strength with a flag per level: about 39 MB. New `PROPERTY_RULES` entries are planned, and the file-size claim is corrected |
| 8 minor | About 25 CPU-hours on two runners. Draws rose from 16,000 to 20,000 |
| 9 minor | The normal-limit caveat is in finding 3's table and the step 1 sentences. `upper_level_coverage` ends it |
| 10 minor | The primary interval is both limits about one end's center |
| 11 minor | The weak strength is sized from the paired change in standardized bias and SE ratio |
| 12 minor | `inference/influence.py:3783` and `:3820` close with `level=0.5` |
| 13 minor | A row with no level is deleted, and `CalibrationScope` refuses an empty set |
| 14 to 16, minor and nit | The docs list, the order in which sentences name strengths, and the E-value figure's repeated sentence are in sections 7 and 3 |
