# R · Cold pilots for collaborative search, exposure ranking and adaptive trial TMLE

**All eight pilots completed.** At the tested sizes the collaborative path
shared its propensity arrays with the cache, and keeping all 100 exposure
fits preserved every reported ranking triple. Both trial encodings completed
all 75 planned learner fits. The trial and ranking plans each need a
qualification about what their cost notes describe. The original large
comparisons remain open. Following [independent review](reviews/R-res-early-challenge.md),
R-117 is S3 for the incorrect path description and R-118 is S4 for wording.

## Records and controls

I read the [brief](briefs/R-res-early.md), [fixed checks](R-res-early-fixed-results.md),
[open comparisons](reviews/R-open-0406.md), [archived inputs](R-scale.md),
[driver](probes/R/res_early.py) and [records](runs/R-res-early/) through
plans `cf773fcfd56`. The [search](runs/wave-res-early-search.txt),
[rank](runs/wave-res-early-rank.txt) and [trial](runs/wave-res-early-trial.txt)
workers used plans `418d5715d59ff8f35f7aecdbc266e605ee5564fc` and library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. All report Debian 12, eight CPUs,
31 GiB, no swap, Python 3.13.18, cleverly 0.2.11 and the same package
versions and six one-thread limits as the fixed checks. Each task had a
12 GiB address limit. This review used the deposited records and source only.

All status files and GNU time exits were zero, stderr empty and final states
`completed`. I found no printed exception in the historical text mixed into
the search logs, truncated stage, refusal, sampler failure, sampled child
or shared-memory use. No warning was logged. The historical search script
suppresses warnings. Rank and trial reached the first wrapped learner in
`fit0`, with equal attempts and completed fits and no extra learner calls
at report. The generic report field `estimates` is null by design here.
The ranking entries and the printed trial rows carry the results.

| Task | GNU maximum RSS KiB | Sampled whole peak RSS / PSS in bytes |
| --- | ---: | ---: |
| [smallorderedin](runs/R-res-early/smallorderedin.jsonl) | 286,912 | 293,445,632 / 290,565,120 |
| [smallgreedyin](runs/R-res-early/smallgreedyin.jsonl) | 284,920 | 291,360,768 / 288,483,328 |
| [smallorderedcf](runs/R-res-early/smallorderedcf.jsonl) | 287,044 | 293,625,856 / 290,783,232 |
| [smallgreedycf](runs/R-res-early/smallgreedycf.jsonl) | 286,436 | 292,904,960 / 289,977,344 |
| [rank3keep0](runs/R-res-early/rank3keep0.jsonl) | 351,444 | 357,781,504 / 355,651,584 |
| [rank3keep1](runs/R-res-early/rank3keep1.jsonl) | 401,076 | 408,604,672 / 406,414,336 |
| [midcodes](runs/R-res-early/midcodes.jsonl) | 300,856 | 307,757,056 / 305,727,488 |
| [midcat](runs/R-res-early/midcat.jsonl) | 343,336 | 322,367,488 / 320,208,896 |

The [fixed meter](runs/R-res-early/meter.jsonl) detected the extra learner
call and the ten retained arrays above the eight-design line. The nominal
50 ms sampler can miss short peaks, particularly evident in midcat. RSS and
PSS maxima are independent. The [historical §4](../library-audit-2026-12-06/README.md)
thresholds concern fit memory above input and reference workloads. A process
peak including report, or a ratio to a small input design, cannot identify
simultaneous design copies. These are individual cold checks under
[§7](../external-follow-up-audit.md), without warm repeats, growth rates,
extrapolations or statistical verdicts.

## X153-F1 and F8 · What the selector kept

The four p10 runs used 5,000 Gaussian rows, 20 inputs, data seed 1, fit seed
0, logistic regression and tracemalloc. All four reported 21 positions,
21 cache entries at capture, maximum 21 up to capture and zero positions
with a targeted fit or submodel. The path reached 1,680,336 bytes of NumPy
storage. The 1,680,000 bytes in the cache added **zero** to that union.
The two rounded historical MB totals overlap. Neither measures process peak.

Ordered reported six mechanism counts of 41 and greedy six of 211, both in
sample and cross-fitted. These learners are unwrapped. The zero L0 call
counter is inapplicable. The historical “branches 1” counts the full
[`build_path` call](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/ctmle.py#L4962-L4974).
The five [selection folds](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/ctmle.py#L5408-L5424)
consume an iterator. The hook cannot attribute their transient arrays.

* [X153-F1](../library-audit-2026-12-06/findings/X153-F1.md) did not recur
  here. In the separate [in-sample control](runs/R-scale/cache.jsonl),
  [disabling eviction](runs/R-scale/mutant.jsonl) restored 211 entries
  with identical mechanism counts and estimate 0.1766334089146948, also
  observed in smallgreedyin. The 20k checks and 100k × 100 comparison
  remain open. A bounded greedy prefix can test eviction only.
* [X153-F8](../library-audit-2026-12-06/findings/X153-F8.md) showed about
  eleven row vectors per position at 20k × 40. Here the script reports
  about two, consistent with [dropping both fields](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/ctmle.py#L5645-L5655).
  The original size and ordered R0 peak remain unverified. Keep
  [X153-F2 advance warning](R-search-results.md) separate.

## X160-F2 · Retention at 100 candidates

The [archived route](../library-audit-2026-12-06/evidence/X136/X160-scale/x160_routes.py)
used 3,000 rows, 100 inputs, L0, data and fit seed 0, 20 binary inputs
and 80 additional candidates from seed 160. Only `keep_fits` changed.
Both ten-fold runs planned and made exactly 2,000 fits, with 4,000
probability predictions and 100 report rows. I compared the two `rank.entries`
records in order. All 100 names, estimates and adjusted p-values match as
printed, within the requested absolute tolerance of 1e−10. The two results
kept zero and 100 fits respectively.

| Sampled RSS in bytes | Discard | Keep |
| --- | ---: | ---: |
| After input | 270,163,968 | 271,413,248 |
| Plan peak | 282,144,768 | 283,803,648 |
| Before fit | 282,144,768 | 281,763,840 |
| First learner entry | 297,345,024 | 318,050,304 |
| Fit peak at stage exit | 318,042,112 | 368,140,288 |
| Held after reading learner logs | 324,476,928 | 374,575,104 |
| Report peak | 357,781,504 | 408,604,672 |

The [driver](probes/R/res_early.py#L471-L493) leaves the phase label in
place between stages. The final `resources.metrics.fit0` includes log
processing and reaches the held reading. Use the exit record for the fit.
The historical design is 8,544,000 bytes. The candidate comparison is
10,440,000 bytes at 435 columns, consistent with the widest learner input.
The largest learner matrix spanned training rows only at 9,396,000 bytes.
The retained fit peak above input crosses eight comparison designs.
The discard arm stays below. Retained results, temporary allocations and
instrumentation all contribute.

The [earlier 25/50 pairs](R-scale-pilot-results.md) used different widths,
rows and cross-fitting. The current [retention code](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/exposure_ranking.py#L1583-L1639)
strips designs and rebuilds them in turn. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/rank-exposures.md#L185-L206)
describes shared columns and per-candidate storage. Its fourteen-column
example is for fits without cross-fitting. These records show a retention
cost but cannot establish the old quadratic mechanism, the number of
independent copies or clearance of the [X160-F2](../library-audit-2026-12-06/findings/X160-F2.md)
100k-row memory stop.

## X154-F2 · The solver at 600 × 20

Both L0 trials used data and fit seed 0, source seed 13, the pooled trial
ATE, five outer folds and one job. Each recorded ten working-model
searches, 75 learner fits, 90 probability predictions and one experimental
ATE row. The figures below are the deposited cold observations. The path
timer covers only the serial `_RLoss.path` calls.

| Record | Codes | Categories |
| --- | ---: | ---: |
| Maximum effect / bias widths before screening | 289 / 578 | 2,627 / 5,254 |
| Predicted selection bytes | 17,640,960 | 1,134,762,400 |
| RSS after data and before fit, bytes | 268,898,304 | 270,512,128 |
| Sampled fit peak RSS, bytes | 285,429,760 | 315,879,424 |
| Recorded fit / path / learner union, seconds | 8.508 / 7.466 / 0.109 | 15.297 / 12.412 / 0.110 |
| Printed ATE | 0.239772 | 0.250281 |

Changing the encoding changes the model inputs. Equality of the estimates
is not a control. The [selection budget](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/adaptive-tmle.md#memory-and-run-time)
uses pre-screen widths. These admissions show neither a false refusal nor
the accuracy of the allocation bound. The [X154-F2](../library-audit-2026-12-06/findings/X154-F2.md)
1,000 × 20 timeout remains untested. The separate [X154-F1 wide check](R-res-early-fixed-results.md)
stopped the admitted arm at entry. No [larger check](briefs/R-res-early-large.md)
is released by this review.

## Findings

### R-117: The adaptive trial plan counts a full grid for every final lasso path

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** POINT
- **Component:** `TrialATE`, `AdaptiveTMLEMethod`, `planned_fits().notes`
- **Location:** [src/cleverly/estimators/atmle_result.py:1087–1095](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle_result.py#L1087-L1095) says “penalty paths of 100 penalties each”.

**What is wrong.** Both previews say the solver takes 60 paths of 100
penalties each. Both ran 60 paths. Only the 50 inner-fold calls took 100
grid points each. Every all-row path took between one and seven.

**Why it is wrong.** The [serial solver](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle.py#L2029-L2046)
passes the grid to each inner fold and `grid[: index + 1]` to the
all-row fit after selecting the penalty. Independently, a [zero maximum](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle.py#L597-L604)
gives a singleton grid and skips the serial inner loop. This second case
is a source qualification only.

**Reproduction.** The recorded [trial assignment](briefs/R-res-early.md)
was `bash briefs/short.sh res-early-trial "$REV" trial` at the execution
pin above. Compare the plan with `resources.path_counts` in
[midcodes](runs/R-res-early/midcodes.jsonl) and
[midcat](runs/R-res-early/midcat.jsonl). In order, each group starts with
five 100s. The sixth entries are `4,4,1,3,7,1,3,1,6,1` for codes and
`3,1,1,1,1,2,1,1,1,2` for categories. The [hook](probes/R/res_early.py#L381-L393)
records the length of the grid passed to each call. The solver slice
independently explains the short entries.

**Impact.** A user estimating the work after cross-validation would budget
for a full grid at every final fit. The records establish an inaccurate
solver description. They show no discrepancy in planned learner counts,
no factor-of-two error in total fit count and no effect on the estimate.

**Suggested fix.** State the maximum numbers of paths and grid points,
and say that each all-row path stops at its selected penalty.

**Related.** [X154-F2](../library-audit-2026-12-06/findings/X154-F2.md)
concerned an expensive solver with no advance description. A description
now exists. The remaining wording defect can be checked without timing it.

---

### R-118: The exposure ranking plan leaves its per-candidate memory note unlabelled

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** COND
- **Component:** `rank_exposures_plan(...).notes` with multiple candidates
- **Location:** [src/cleverly/exposure_ranking.py:1885–1894](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/exposure_ranking.py#L1885-L1894) passes each candidate plan to `builder.absorb`. In [src/cleverly/_planned_fits.py:1822–1824](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_planned_fits.py#L1822-L1824) the rows get a scope but the notes pass through as `self.note(text)`.

**What is wrong.** The 100-candidate plan shows one memory note beginning
“The fit is predicted to need about 13.0 MiB” and describes a check before
the first learner. It never identifies this as one candidate's point fit.
The aggregate plan gives `peak_bytes=None`.

**Why it is wrong.** The [point-fit note](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_memory.py#L740-L760)
describes that fit's own allocations above prepared data. The ranking
planner [omits the retention switch](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/exposure_ranking.py#L1763-L1772)
because it does not change the fit count. The builder [collapses identical notes](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_planned_fits.py#L1733-L1742).
The remaining sentence has lost its scope. The [large-runs guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/rank-exposures.md#large-runs)
separately explains the storage that accumulates across candidates.

**Reproduction.** The recorded [ranking assignment](briefs/R-res-early.md)
was `bash briefs/short.sh res-early-rank "$REV" rank`. Read the `plan`
and `rank` stages of [rank3keep0](runs/R-res-early/rank3keep0.jsonl) and
[rank3keep1](runs/R-res-early/rank3keep1.jsonl). Both report 13,624,200
bytes above prepared data for 435 columns and ten folds. The outputs keep
zero versus 100 fits. To verify scope independently of RSS, trace
`engine._planned_fits(candidate_data)` into `absorb` and compare the
candidate-specific rows with the unqualified note. The two arms deliberately
call the same planner. Identical notes alone would be expected.

**Impact.** Readers can mistake a candidate's check for protection against
the full ranking's peak, especially with default retention. This is an
ambiguity in the public preview. The planner promises fit counts and
reports them correctly. Its note excludes learner workspace, and the RSS
figures do not establish a bad candidate prediction or failed guard.

**Suggested fix.** Label the note as a per-candidate check and say that
the ranking's retained results and joint adjustment require separate memory.

**Related.** [X160-F2](../library-audit-2026-12-06/findings/X160-F2.md)
concerned retention of an entire design for every candidate. The present
issue is the scope of the preview, independent of that implementation.
