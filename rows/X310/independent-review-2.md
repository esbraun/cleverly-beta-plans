# X310 independent review, second round

Scripts and outputs: [evidence-review/repeat](evidence-review/repeat/). The report calls that folder `scratch`.

**Hold cannot be cleared.** 1 blocker, 4 major, 1 minor.

## 1. Refits

**No finding through the four new callers.** None returned a refused refit’s interval, p-value, band or support label. There are separate public routes to single-split inference and failures replaying allowed fits. Source paths below are relative to `src/cleverly` unless otherwise indicated.

| Public entry points | What reaches the user |
|---|---|
| `diagnostics.learners(checks=('drift',))` → `validation/_learner_assessment.py:706,1516` | The interval concerns training-size drift conditional on data and folds. On the capped design the half-share change was +0.143 SE with 95% half-width 0.115. |
| `validation.refute`, `diagnostics.refute` with learned-rule placebo at an intermediate level, and both `planned_refits` previews → `validation/_level_placebo.py:93,300` | Estimated reference, descriptive t statistic, no reference p-value or verdict. Five-fold and repeated two-fold placebo means were 0.642 and 0.608. Preview only counts work. |
| `sensitivity.benchmark` and the result’s same-named sensitivity method → `sensitivity/omitted_variable.py:4806,4905` | Fixed learned-rule benchmark strengths and point movement. Dropping a rule input can be refused for changing the target. The optimal-rule branch relearns separately. |
| `sensitivity.simulated_confounding` and the result’s same-named method → `sensitivity/simulated_confounding.py:2385` | Frozen learned-rule or relearned optimal-rule cells show estimates, displacement and failures. Movement was +0.001719 at strengths (0.2, 0.2). |

These include eligible routes through either facade’s `run_all` and `result.assess` with refits enabled, curve forwarding and exposure-ranking candidate dispatch where applicable. The learner preview stops before execution.

**Other builders and consumers.** `learners/crossfit.py:1594` defines the marker. `validation/refute.py:6261–6284` also builds it for subsets, bootstrap stability and measurement error, their previews, and learner subsampling including the design ladder. Bootstrap spread is descriptive. Measurement error returned empirical tail probability 0 with “the report states no verdict” for a changed target. TMLE and the longitudinal engines accept it in refit and planning (`estimators/tmle.py:4606`, `longitudinal/estimator.py:12127`). The separate marker at `longitudinal/structural.py:1689,3018` comes from `validation/_structural_refute.py:160,170` for whole or sliced partitions, including subset checks, random common cause, negative control outcome and bootstrap stability. The two types are distinct.

**User splits.** Ordinary lists, tuples and split plans take no exemption. A deliberate private import can wrap arbitrary partitions. All four engines accepted private four-fold inputs as experimental. A private two-fold TMLE fit retained an experimental band after save/load, but its estimator refused another ordinary refit. The exemption flag was false. This is the known private escape hatch.

**Blocker · High confidence · `src/cleverly/estimators/tmle.py:5474–5499,9932–9959,9982`.** Public `retarget` checks the fold count but gives a single draw the repeated fit’s classification. This residual issue predates the four new callers. It needs neither a private import nor a changed estimator. Every direct retarget of one draw from this three-split fit skips combination. Exposure is low for ordinary study users. Internal sweeps can legitimately combine draws afterwards.

`draw.py` uses 240 rows, data seed 3 and fit seed 0. Each pair in `draw.txt` gives folds, estimate, SE, CI, p-value and label for the combined fit then the retarget.

```python
from tests.unit.test_few_folds import _fit,TMLE
for k in (2,3,4,5):
 r=_fit(TMLE,n_folds=k,repeats=3) # data seed 3, fit seed 0
 for e in (r['ate'],r.estimator.retarget(r.data,r.nuisance,estimands=['ate'])[0]['ate']):
  print(k,*(round(float(x),6) for x in (e.psi,e.std_error,*e.ci,e.pvalue)),e.support.label,e.support.reason[:50])
```

```text
2 0.049496 0.062586 -0.074774 0.173766 0.431027 experimental
2 0.063241 0.064671 -0.063646 0.187238 0.329664 experimental
3 0.063573 0.062044 -0.059416 0.186563 0.307829 experimental
3 0.063573 0.062760 -0.059532 0.184006 0.312519 experimental
4 0.065220 0.062540 -0.058824 0.189264 0.299476 experimental
4 0.064399 0.063060 -0.059349 0.185332 0.308711 experimental
5 0.060034 0.062159 -0.063202 0.183269 0.336338 supported T05.binary
5 0.060034 0.062634 -0.062768 0.180257 0.339150 supported T05.binary
```

At 2–4 folds this exposes the refused interval. At 5 the support claim is wrong even though the point estimates coincide. T05 measured the median of three. Smallest fix is to keep a private per-draw operation for sweeps and apply single-split refusal and classification to the public result before recording it.

The same problem is visible without calling `retarget`. In `bench.py`, read `r.repeats[0].estimates['ate']` on the same seeded fits. `bench.txt` reproduces both single-draw intervals above at 2 and 5, including T05 at 5. The first two-fold draws of LTMLE, SDR and IPSI also expose experimental intervals [0.486804, 0.739055], [0.485298, 0.738216] and [0.503276, 0.639888]. Keep the full draw estimates internally for combination. Withhold refused inference on the public repeat records and avoid copying the median’s support onto them.

**Major · High confidence · `validation/_learner_assessment.py:1259–1271`, `estimators/tmle.py:4605,8820–8826`.** After refitting on the fit’s own frozen folds, the overfit check switches to in-sample mode but keeps the cross-fitting partitions. It fails on three splits. On a single split it compares the fit with itself and calls the comparison in-sample. This affects direct frozen TMLE refits followed by this check, a narrower path than ordinary estimation. The main interval is unaffected. Clear the frozen folds and seeds and any split plan on the in-sample copy. This is adjacent to the change, outside the four new marker calls.

`gap.py` and `gap.txt` give original then replay for each pair.

```python
from tests.unit.test_few_folds import _fit,TMLE
for v,b in [(5,1),(2,3)]:
 r=_fit(TMLE,n_folds=v,repeats=b) # seeds 3 and 0
 frozen=r.estimator.refit(r.data,frozen_folds=tuple(d.folds for d in r.repeats))
 for x in (r,frozen):
  c=x.diagnostics.learners(checks=('overfit_gap',),random_state=0)['overfit_gap']
  print(v,c.status,c.reading)
```

```text
5 ran     -0.10 SE   in sample 0.06721   cross-fitted 0.07369   risk ratios 0.994, 0.978
5 ran     +0.00 SE   in sample 0.07369   cross-fitted 0.07369   risk ratios 1.000, 1.000
2 ran     +0.28 SE   in sample 0.06721   cross-fitted 0.04950   risk ratios 0.985, 0.898
2 failed  DataError  got 3 split(s) for 1 repeat(s)
```

**Major · High confidence · `sensitivity/_simulated_confounding_longitudinal.py:707–730,818–820`, `validation/refute.py:7457–7479`, `validation/_planned_refits.py:678–689`, `validation/_learner_cost.py:121–126,164–172`.** These paths replay seeds without the supplied partitions. After a seeded longitudinal refit on distinct user partitions without explicit learner seeds, all draws inherit the same seed. The new duplicate-seed guard at `longitudinal/estimator.py:12128–12131` then rejects the replay. This is reproducible on that path. Ordinary generated splits in the controls worked.

`surface.py` and `surface.txt` compare a fit and its frozen refit. The grid changes only outcome strength from zero to 10⁻⁹.

```python
from tests.unit.test_simulated_confounding_longitudinal import (
 _ltmle,_panel,COLUMNS,CONTRAST,ConfounderStrengthGrid,simulated_confounding)
from cleverly.learners import random_partition
g=ConfounderStrengthGrid(treatment=(0.,),outcome=(0.,1e-9))
for v,b in [(5,1),(2,3)]:
 r=_ltmle(n_folds=v,repeats=b,q_bounds=(-10.,10.)).fit(_panel(seed=0),**COLUMNS)
 f=tuple(random_partition(400,v,seed=i+17) for i in range(b))
 q=r.estimator.refit(r.data,frozen_folds=f)
 for a in (r,q):
  x=simulated_confounding(a,CONTRAST,grid=g,random_state=3)
  print(v,[d.seed for d in a.repeats],x.refit_folds,x.complete,
        x.cells[0].estimate,x.cells[1].estimate,x.cells[1].failure)
  try:
   t=a.diagnostics.refute(estimand=CONTRAST,tests=('random_common_cause',),n_replicates=3,random_state=3)
   print(t.tests[0])
  except Exception as e:print(str(e)[:250])
```

```text
5 [3] original True  -2.085927538 -2.085927538
5 [3] original True  -2.118645223 -2.085927538
2 [1576890651, 755404144, 607385081] original True -2.078362396 -2.078362396
2 [3, 3, 3] original False -2.094253514 None
```

At five folds the label says `original` but the nonzero cell tracks the original seed’s partition, moving 0.032718. At two folds the cell fails and `random_common_cause` raises “frozen_seeds holds 3 seeds, of which only 1 are distinct … the fit would combine one split more than once.” The partitions differ. The drift preview also says “not priced” for LTMLE, SDR and IPSI with [0, 0, 0] (`preview.py`, `preview.txt`). Drift itself can run (`price.py`, `price.txt`). Pass the stored partitions alongside the seeds when promising original splits, including in previews. Keep the guard for seeds alone.

**Major · High confidence · `longitudinal/structural.py:4654–4655,5312,5399,5433–5439`.** `check_model().ltmle` exposes a complete exempt LTMLE fit from just the first split. This happens on every successful check of this repeated two-fold configuration. The check’s own statistic uses all 11 splits. The embedded result is experimental and its own refit refuses. Return a point-only record when that individual split fails the floor, keeping the curves inside the check.

`check.py` and `check.txt` give the check’s split count and p-value, then the embedded counts and contrast.

```python
from tests.unit.test_few_folds import _structural
c=_structural(n_folds=2,repeats=11).check_model() # seeds 3 and 0
r=c.ltmle
print(c.n_splits,c.pvalue,len(r.repeats),r.repeats[0].folds.n_folds)
for name,e in r.estimates.items():
 print(name,e.psi,e.ci,e.pvalue,e.support.label)
try:r.estimator.refit(r.data)
except Exception as e:print(type(e).__name__,str(e)[:40])
```

```text
11 0.329258 1 2
ate_regimen[never vs always] -0.107286 (-0.286518, 0.081775) 0.267777 experimental
MethodConfigurationError LTMLE cross-fits one split of 2 folds.
```

## 2. Support after the merge

**No finding on understated counts.** `_support_folds.py:39–273` agrees with the counts I could establish for all 190 rows, including all 20 repeated rows. `registry.py`, `inventory.py`, `sources.py` and `audit.py` map 90 study slugs to manifests, look up cited names in the configurations and small tables, and compare the registry with the relevant arm’s outer folds and splits. `audit.txt` reports 128 manifest comparisons, 48 from declarations and 14 from defaults. A single split is inferred where the fit specifies no repetition.

- T49.known keeps 10 for the main projection. The five-fold thin cell covers the t interval alone. T48 is the intermediate study. The withdrawn rows are absent.
- The five-fold band exists for T02.binary. T10.fold_evaluated uses 10 despite the primary study’s 5. G33’s property fits use 5 despite the two-fold primary arm. T59 uses 2 for BRR, Fay, JKn and bootstrap, 5 for JK1. G42’s repeated arm uses 11 splits of 2.
- **Counts requiring source or default reading** were T10.fold_evaluated, both T11, T14, T16.natural_course, T-point-mtp-tuning.fitted, T32, D05, all C05, C06 and C10, every T49 and T50 except T49.weighted, T54.stacked, G12.nodes4, all G24–G26, G33, G34, G39 and G41, and G50.cross_fitted. This list refers to rows in the fold table only.

**Minor · High confidence · `_support_families/_tmle.py:126–127`.** T04’s public limits say “The label does not check the number of folds” immediately before the new exact-count limit. `limits.py` and `limits.txt` show `evaluation_folds=2`, supported at 2 and experimental at 3, 4 and 5. Delete the obsolete clause.

## 3. Two-fold page

**Major · High confidence in the discrepancy · `docs/technical-reference/cv-tmle.md:1208–1214`, `tests/canonical/two_fold/blip-current-se.json:7–15`.** The page quotes 50 extreme splits among 24,500 after describing 3,000 paired draws. Five two-fold fits, one five-fold fit and one ten-fold fit give 21,000. The SE counts in `readings/blip-present-se.json` imply 3,500 draws. Every reader of this probe encounters the unexplained extra 500 draws. It does not affect the declared gates. Identify the extra draws and which sample supplies the medians and spike count, or recompute those summaries on the same 3,000. Changing only the denominator would assume the numerator.

`counts.py` and `counts.txt` check the design and the two records.

```python
import json,random,sys
from pathlib import Path
p=Path('tests/canonical/two_fold')
c=json.loads((p/'blip-current-se.json').read_text())['cells']['blip:cs']
s=json.loads((Path(sys.argv[1])/'blip-present-se.json').read_text())['standard_errors']
import pyarrow.parquet as pq
sample=random.Random(3).sample(range(c['draws']),3)
f=pq.ParquetFile(p/'round-1/rows/blip-cs-fits.parquet')
v={i:[] for i in sample}
for b in f.iter_batches(4096,columns=['draw','stream','folds'],use_threads=False):
 for i,t,k in zip(*(x.to_pylist() for x in b.columns)):
  if i in v and t=='gated':v[i].append(k)
print(sample,[sorted(v[i]) for i in sample])
print(c['draws'],7*c['draws'],c['split_fits'],c['split_fits_over_10_medians'])
for k in ['2','5','10']:
 print(k,(s[k]['shown']+s[k]['withheld'])//5,c['draws']*(5 if k=='2' else 1))
```

```text
[974, 2427, 2229] [[2, 2, 2, 2, 2, 5, 10], [2, 2, 2, 2, 2, 5, 10], [2, 2, 2, 2, 2, 5, 10]]
3000 21000 24500 50
2 17500 15000
5 3500 3000
10 3500 3000
```

**No finding on the decision tables.** `page.py` matched all 40 first-round and 8 second-round gate and calibration rows, including coefficient order and verdicts. `raw.py` checked realized folds, repetitions and failures in the gated fit records. All 18 and 7 controls agreed. The design, thresholds, two looks, variance ratios, repeated-fit ranges, withheld shares and sparse-law figures agree with the readings.

- Round 2 governs TMLE. Adaptive coverage loss was 0.01667 before rounding. Five-fold excess was 0.014 with upper bound 0.02083. The earlier paired probe supports the 2.6%, 1.0% and 0.7% SE reductions.
- BlipProjection remains undetermined at two folds and passes at five. Transforming the stored log SD ratios gives −0.02683 to −0.01442, explaining the page’s −0.027 versus −0.026 in `round-1.md:52`. The five-fold upper changes applied to the full reading are 0.008398, −0.001913, 0.003315, −0.004197 and 0.004432. Three are positive and the largest projected excess is 0.023158, below 0.04. The 0.008 is rounded. This probe gives no new declared verdict.

## Other checks and limits

- **No finding** on ordinary own-split replays at five folds or three splits of two for all four engines, rejection of plain two-to-four-fold inputs, changed repeat settings on refit, or a mismatched fold count on retarget. BRR requested at five realized two. Redrawing worked and the public frozen tuple was refused as specified for external splits. The fold-targeted companion explicitly says experimental.
- **No finding** on TMLE and LTMLE five-fold bootstrap and jackknife with 20 clusters. Repeated jackknife and longitudinal bootstrap with repeats have separate restrictions. The bootstrap probes used four draws to check routing only.
- All 90 cited studies have missing files marked S, totaling 192 parquet, 166 gz and 9 CSV files. I could check study settings and cited cell names, not independently reconstruct every realized partition, split count or passing cell from individual replicates. `skipped.txt` lists missing canonical files. The two-fold rows were present. The two adaptive failures are confirmed at 1/20,000 and 1/25,000. Their stored errors name the rare class but do not identify the specific learner. I did not rerun studies, the paired probes or a test suite.

## Commands

- `git rev-parse HEAD`, `git diff fcae02df...962e6322 -- src`, `git show bad89151 -- src tests/unit/test_few_folds.py docs/technical-reference/cv-tmle.md`, `git show bad89151 -- tests/studies/two_fold.py tests/unit/test_two_fold_package.py`, `git ls-files -t tests/canonical`, plus scoped stats, `rg`, `Get-Content`, `Get-ChildItem` and Python inspections.
- With bytecode disabled, one numerical thread and the source and repository roots first on `PYTHONPATH`, ran Python on `calls.py`, `draw.py`, `routes.py`, `bench.py`, `price.py`, `preview.py`, `extras.py`, `gap.py`, `surface.py`, `check.py`, `private.py`, `limits.py`, `boot.py`, `registry.py`, `inventory.py`, `sources.py`, `audit.py`, `page.py`, `raw.py`, and `blip.py` and `counts.py` with the readings directory. Scripts and matching text outputs are in `scratch/`.
