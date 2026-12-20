# R · Direct Riesz, learned rules and natural mediation at 10k × 100

**All six cold pilots completed.** The original X155-F5 joint levels were
absent. A different set of arrays remains in declared Riesz dictionaries
(R-120). Plug-in value showed no two-design excess over ATE at this size.
Both mediation fits still predicted on all rows in each fold. None of the
three historical large-size verdicts can be closed from a single rung.

## Evidence and measurement

I read the [brief](briefs/R-res-early.md), [fixed controls](R-res-early-fixed-results.md),
[route inventory](R-scale.md), [driver](probes/R/res_early.py) and records
through plans `416fe18f05c`. The recorded assignment was
`bash briefs/short.sh res-early-light "$REV" light`, with plans
`418d5715d59ff8f35f7aecdbc266e605ee5564fc` and library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The [worker](runs/wave-res-early-light.txt)
reports Debian 12, eight CPUs, 31 GiB, no swap, Python 3.13.18,
cleverly 0.2.11 and the fixed checks' versions and six one-thread limits.
Each fresh interpreter used a 12 GiB address ceiling, L0, one job, data
and fit seed 0 and 1,000 auxiliary rows. The Riesz launch specification
was reconstructed from the finding, mediation from the archived ladder
command and X161 from the paired 300k specifications with n reduced.
Compared with the [harness pin](probes/R/res_early.sh), X155's data and
learner files agree and its route helper lacks only the unused optional
`Workload.measure` field. X161's harness differs only in HOWTO.

All six status and GNU time exits were zero with empty stderr,
`finished=completed`, no warning, exception, refusal, sampler error,
sampled child or shared-memory use. All first wrapped calls were in
`fit0`. Parent attempts match completed learner fits. No extra calls
appeared during reporting. The generic estimates field is null by
design. Each printed report contains the expected rows. Both mediation
logs also contain a plain-text `SAVED_BYTES` line.

| Task | Process seconds / cap | Fit / learner union / remainder, seconds | GNU max RSS KiB | Sampled whole RSS / PSS, bytes |
| --- | ---: | ---: | ---: | ---: |
| [riesz10codes](runs/R-res-early/riesz10codes.jsonl) | 9.16 / 180 | 1.683 / 0.066 / 1.617 | 384,268 | 393,490,432 / 391,137,280 |
| [riesz10cat](runs/R-res-early/riesz10cat.jsonl) | 11.69 / 180 | 3.209 / 0.071 / 3.137 | 422,676 | 432,820,224 / 430,466,048 |
| [plugin10](runs/R-res-early/plugin10.jsonl) | 7.18 / 210 | 0.540 / 0.128 / 0.411 | 365,556 | 374,329,344 / 371,989,504 |
| [ate10](runs/R-res-early/ate10.jsonl) | 6.81 / 210 | 0.452 / 0.117 / 0.334 | 372,528 | 381,468,672 / 379,256,832 |
| [multi10](runs/R-res-early/multi10.jsonl) | 7.97 / 210 | 1.037 / 0.215 / 0.822 | 420,988 | 431,091,712 / 428,887,040 |
| [binary10](runs/R-res-early/binary10.jsonl) | 8.23 / 210 | 1.079 / 0.229 / 0.850 | 418,276 | 428,314,624 / 426,113,024 |

The remainder subtracts the union of instrumented learner intervals from
fit wall before rounding. It includes internal solves and instrumentation.
The [meter](runs/R-res-early/meter.jsonl) detected an extra wrapped fit and
ten retained designs above the eight-design threshold. It cannot validate
an unwrapped solver count or ensure 50 ms samples catch brief allocations.
Each whole RSS maximum occurred during reporting.

| RSS bytes | After data | Plan peak | Before fit | Fit peak at exit | Above data / above pre-fit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Riesz codes | 272,429,056 | 343,498,752 | 290,078,720 | 362,856,448 | 90,427,392 / 72,777,728 |
| Riesz categories | 273,973,248 | 391,929,856 | 335,413,248 | 402,440,192 | 128,466,944 / 67,026,944 |
| Plug-in | 274,042,880 | 306,438,144 | 306,438,144 | 347,062,272 | 73,019,392 / 40,624,128 |
| ATE | 275,398,656 | 307,810,304 | 307,810,304 | 350,228,480 | 74,829,824 / 42,418,176 |
| Multi | 274,071,552 | 306,540,544 | 306,540,544 | 399,216,640 | 125,145,088 / 92,676,096 |
| Binary | 275,439,616 | 308,174,848 | 308,174,848 | 398,606,336 | 123,166,720 / 90,431,488 |

The [historical harness](../library-audit-2026-12-06/harness/cell.py#L267-L283)
uses the last sample through plan end when a plan exists, despite calling
its difference `peak_above_data`. Pre-fit is the closer comparison. Here
after-data includes the generated input and precedes building the study.
Neither baseline removes allocator effects. Under [historical §4](../library-audit-2026-12-06/README.md)
and [follow-up §7](../external-follow-up-audit.md) these single cold records
support no warm medians, exponents or extrapolations.

## Historical comparisons

### X155-F5 · Joint levels absent, other storage remains

The [original finding](../library-audit-2026-12-06/findings/X155-F5.md)
concerned boxed joint categorical levels. Both declared `Linear`
dictionaries used x001–x070, 72 columns with intercept and cell. Each
record shows 20 constructions in planning and 20 during fit, consistent
with sizing and constructing ten folds in each phase. Those are calls,
not 40 simultaneously retained objects. Each joint-level array held zero
bytes, shape (0, 20) for codes or (0, 285) for categories. The corresponding
marginal arrays summed to 320 or 4,560 bytes per dictionary.

Using after-data / pre-fit differences gives 15.70 / 12.64 and 22.30 / 11.64
units of the 5,760,000-byte dictionary respectively. Using the encoded
designs of 8,080,000 and 28,480,000 bytes gives 11.19 / 9.01 and 4.51 / 2.35.
These are RSS ratios. The identical 125,082,788-byte plan predictions name
the direct phase, whose [calculation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/engine.py#L408-L449)
uses dictionary width and member counts. No budget refusal or failure was
observed. The 100k case and 300k historical stop remain open.

Both ATEs printed 0.153251. Each plan reported 730 exact fits. Ten
wrapped outcome fits and 30 probability predictions were recorded.
The other 720 planned items are minimum-distance Lasso solves, two arms
× ten outer folds × six training sets × six penalties. The learner
counter cannot check that total. See R-121 for a separate boundary case.

### X161-F1 · The two extra designs did not appear at 10k

The two binary point frames used the same law, seed and 28,480,000-byte
design. Plug-in value minus ATE in peak increments was −1,810,432 bytes
above data and −1,794,048 above pre-fit, about −0.064 and −0.063 designs.
These small differences do not establish an advantage. Both made 20 of
20 fits on 180,000 training rows in total. Plug-in made 60 probability
calls over 240,000 rows against 40 over 40,000 for ATE. The extra 200,000
rows match both arms over all ten folds. The largest learner matrices
were 28,480,000 and 25,632,000 bytes. A rule value of 0.663911 and an ATE
of 0.152187 target different quantities.

The [pooled route](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_nuisance.py#L3620-L3632)
passes row sources. At 3,560,000 cells one arm fits the
[8,000,000-cell block](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_nuisance.py#L1739-L1776),
so this does not test splitting a large arm across blocks. The ATE plan
quoted 37,735,200 bytes above prepared data excluding learner workspace.
The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md#L258-L265)
excludes learned rules from that check. The [X161-F1](../library-audit-2026-12-06/findings/X161-F1.md)
100k/300k comparison and million-row extrapolation remain open.

### X162-F2 · All-row predictions persist

The [natural mediation route](../library-audit-2026-12-06/evidence/X136/X162-scale/mediation_route.py)
uses no intermediate confounder, a continuous outcome with observed-range
bounds and ten folds. Changing five continuous mediators to one binary
mediator also changes the outcome law. Both reports printed three means
and three contrasts. Both made 60 of 60 fits on 540,000 training rows,
80 regression predictions over 800,000 rows and 20 probability predictions
over 200,000 rows. The [fold code](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_mediation_nuisance.py#L298-L351)
reuses an arm buffer but [keeps fold views](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_mediation_nuisance.py#L405-L422).
The [pseudo-regressions](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_mediation_targeting.py#L550-L588)
read those views and predict at control and observed treatment.

| Route | Fit increment per row above data / pre-fit, bytes | Historical design units in same order | Widest input / largest matrix bytes | Temporary save bytes |
| --- | ---: | ---: | ---: | ---: |
| Multi | 12,515 / 9,268 | 4.39 / 3.25 | 361 / 28,880,000 | 12,453,886 |
| Binary | 12,317 / 9,043 | 4.32 / 3.18 | 357 / 28,560,000 | 12,057,166 |

The historical denominator is 28,480,000 bytes in both arms. Saving was
part of report only. The [old 10k multi cell](../library-audit-2026-12-06/evidence/X136/X162-scale/scale.md)
reported 4.57 designs and an 18 MB save. The [X162-F2](../library-audit-2026-12-06/findings/X162-F2.md)
decision used a ladder through 300k and an 8 GB extrapolation line at one
million rows. Neither resolution nor recurrence follows here.

## Findings

The following independent checks use public estimation calls and inspect
the same internal results as the pin's unit tests. They are proposed
verification snippets, not additional executions. Save each block as a
separate file on the pinned environment. No run is released by this note.

### R-120: A declared direct Riesz basis keeps every fold's unused sorted history

- **Severity:** S2
- **Confidence:** confirmed by exact storage derivation
- **Lens:** scale
- **Area:** POINT
- **Component:** `DirectRiesz(dictionary=Linear(...))`, default theorem tuning
- **Location:** [src/cleverly/riesz/dictionary.py:440–463](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/dictionary.py#L440-L463) builds `knots = tuple(np.sort(train[:, c]) for c in positions)` before checking for a declared dictionary. [direct.py:223–250](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/direct.py#L223-L250) collects every fold and [direct.py:633–641](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/direct.py#L633-L641) keeps the tuple in the representer.

**What is wrong.** Every continuous history column is sorted and copied
for every training fold, including columns unused by a narrow fixed basis.
With ten folds this stores nine full continuous histories in sorted order.

**Why it is wrong.** [Declared bases read raw values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/dictionary.py#L350-L388).
The other reader, the appendix start, is [disabled under theorem tuning](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/min_distance.py#L972-L988).
Each sort produces an independent float64 array. With V validation folds
partitioning n rows, each row appears in V−1 training sets. For c continuous
history columns, one tuple of fold dictionaries therefore holds exactly
8 × c × n × (V−1) payload bytes in knots. This count needs neither equal
fold sizes nor an RSS inference. The [memory description](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/riesz-tmle.md#memory)
describes a maximum across fold problems. The [direct phase](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/_memory.py#L178-L206)
has no term for this sum. The solver can process one fold at a time while
the dictionaries for all folds remain live.

**Reproduction.** The light hook records categorical widths, not knots.
Subtracting 20 from 100 history columns and 285 from 355 gives 80 and
70 sorted columns. Thus the pilot dimensions imply 57,600,000 and
50,400,000 bytes per ten-fold tuple. These are 7.13 and 1.77 encoded
design equivalents. Do not sum repeated construction calls. A separate
all-continuous check, `python check_knots.py`, isolates the threshold.

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.bases import Linear
from cleverly.riesz import DirectRiesz

rng = np.random.default_rng(19)
w = tuple(f"W{i}" for i in range(100))
frame = pd.DataFrame(rng.uniform(-1, 1, (1000, 100)), columns=w)
frame["A"] = rng.binomial(1, .5, len(frame))
frame["Y"] = rng.binomial(1, .5, len(frame))
effect = CausalStudy(frame, design=PointTreatment(
    outcome="Y", treatment="A", adjustment=w)).identify(ATE())
fit = effect.estimate(method="riesz_tmle", n_folds=10, random_state=0,
    outcome_learner=LogisticRegression(max_iter=1000),
    representer=DirectRiesz(dictionary=Linear(list(w[:5]))))
ds = fit.stacks[0][0].direct.dictionaries
print(sum(a.nbytes for d in ds for a in d.knots), 8 * len(frame) * 101)
```

The derived payload is 7,200,000 bytes versus an 808,000-byte full
outcome design, or 8.91 designs. An implementation that creates knots
only when the estimator needs them would require zero here.

**Impact.** S2 rests on unnecessary storage above the §7 eight-design
line in the all-continuous case and its growth with fold count. A missing
explanation alone would be S3. Neither mixed pilot crosses that line on
knots alone. No actual out-of-memory event or incorrect numerical result
is asserted. Independently verify the live array sum on the public fit
before final triage. A claim that the guard admits an unsafe fit would
also require separate budget evidence.

**Suggested fix.** Build the sorted values only for the default transform
or an appendix start that needs them, preserve any public access lazily
and include unavoidable live storage in sizing.

**Related.** [X155-F5](../library-audit-2026-12-06/findings/X155-F5.md)
removed joint categorical tuples. This concerns sorted continuous columns.

---

### R-121: A direct Riesz plan calls the full penalty grid an exact solve count

- **Severity:** S3
- **Confidence:** likely
- **Lens:** scale
- **Area:** POINT
- **Component:** `planned_fits` for direct Riesz with cross-validated theorem penalties
- **Location:** [src/cleverly/riesz/engine.py:598–608](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/engine.py#L598-L608) counts `members * folds.n_folds * (inner + searched)` as “minimum-distance Lasso solves” without an upper-bound flag.

**What is wrong.** The [exact flag](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_planned_fits.py#L448-L460)
says these are the fits made. A successful estimate can omit solves
at the small-penalty end of a singular problem.

**Why it is wrong.** [The path](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/min_distance.py#L576-L599)
breaks before coordinate descent on the first unbounded problem, skipping
all smaller penalties. [Selection](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/min_distance.py#L1022-L1042)
assigns missing inner fits infinite loss and can choose a finite alternative.
A boundedness check is work, but it does not solve the Lasso.

**Reproduction.** The [seeded unit fixture](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_riesz_direct.py#L1466-L1479)
asserts an infinite grid loss alongside a finite selected loss and
convergence. The following check, `python check_solves.py`, adds a
counter to that fixture. The plan predicts 2 × 2 × 6 × 6 = 144
representer solves. Expect fewer than 144 calls if the fixture follows
the documented early exit.

```python
from unittest.mock import patch
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
from cleverly.riesz import min_distance

frame = make_binary_outcome(n=300, seed=1)[0]
effect = CausalStudy(frame, design=PointTreatment(
    outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))).identify(ATE())
kw = dict(method="riesz_tmle", n_folds=2, random_state=0,
          outcome_learner=LogisticRegression(max_iter=1000))
plan = effect.planned_fits(**kw)
with patch.object(min_distance, "coordinate_descent",
                  wraps=min_distance.coordinate_descent) as solve:
    result = effect.estimate(**kw)
print(plan.exact, sum(r.fits for r in plan.rows if r.role == "representer"),
      solve.call_count)
```

**Impact.** The ambiguity is between grid slots and realized solves.
The [plan contract](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_planned_fits.py#L175-L184)
counts attempted fits. Check the skipped tail separately from its first
failed boundedness check and include a full-rank control before confirming.
The six light logs show no such shortfall. No more-than-twofold error
or incorrect estimate has been established to warrant S2.

**Suggested fix.** Label the solve count an upper bound where a grid
can stop early, or report the exact count of nominal grid slots separately.

**Related.** The question arose while reconciling X155-F5's learner log.
Its retention defect is separate.
