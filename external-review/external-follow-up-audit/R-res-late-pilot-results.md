# R · Historical cost checks for X173 through X181

**The hidden DR-TMLE refits did not recur. The large reassignment plans
omitted the dangerous pairwise expansion before fitting.** Neither large
reassignment call went past selection. The 100k point history check stayed
below eight raw designs above its post-fit baseline. Its preview did call
the basis builder on synthetic data. The most urgent remaining scale work
is the two old blockers at full size. Repeated policy warnings warrant a
separate check. No new scale finding or release from this pilot.

I reviewed the [brief](briefs/R-res-late.md), [dispatch](probes/R/res_late.sh),
[probe](probes/R/res_late.py), [prior witnesses](R-scale.md#regression-of-earlier-fixes)
and [deposited outputs](runs/R-res-late/) through plans `4488460fb09`.
The [worker](runs/wave-res-late-pilot.txt) used plans
`db760b518e46c8fb0bcacce3fed314d5244ab0ec` and library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Debian 12 x86-64, eight CPUs,
31 GiB reported, no swap, Python 3.13.18, cleverly source 0.2.11, NumPy
2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, psutil 7.2.2 and
Matplotlib 3.11.2. All six thread settings were one. No wheel, CatBoost,
registered study or Monte Carlo judgement. The [coordinator](handoff.md)
recorded 28 receipts and removal of the worker and disk.

## Controls and completion

All 27 processes have zero status and GNU time exit, start, metrics and end.
The only intentional entry stops were `reassign`, `codes` and `swapentry`.
The two captured complete-data refusals are expected. Only `five` and the
two swap cases wrote stderr. See below for all three. Some archived scripts
suppress warnings or catch exceptions. Their printed summaries and stage
statuses matter even when stderr is empty.

The [control](runs/R-res-late/control.jsonl) counted exactly three injected
L0 fits on 60 total rows. Two retained 32 MiB arrays accompanied a sampled
122,232,832-byte rise (116.6 MiB, required ≥56 MiB). This shows sensitivity
to retained allocations. Setup contributes to the rise, so it cannot
calibrate exact copy counts. All sampled stage increments below use the
50 ms process-tree sampler and stage entry as baseline. MB means decimal
MB. A zero increment can miss transients. GNU time's largest process
high water was 984,352 KiB (`point`), and its longest wall was 34.08 s
(`gamma`), under the 12 GiB address and case-specific time limits. These
are single-process cold observations per task. Several operations share
one process within a task. No warm median, fitted exponent, clearance,
historical default timing from a sentinel, or comparison of estimator accuracy.

## Regression of earlier fixes

### X173-F5 · Reassignment

The [original failure](../library-audit-2026-12-06/findings/X173-F5.md)
attempted 90,000 × 63,190 dense cells during selection. With 20 requested
draws, the policy at `src/cleverly/validation/_reassignment.py:147–185`
compares pairwise and spline storage with the larger of four full encoded
designs and 1 GiB. The ten-fold plans and observed member names agreed.

| Case | n × encoded width | Pairwise / spline / bound, MB | Default members at selection | Planned learner fits, upper bound |
| --- | ---: | ---: | --- | ---: |
| [category](runs/R-res-late/reassign.jsonl) | 100,000 × 355 | 68,245.2 / 3,578.4 / 1,136 | main, hgb | 450 |
| [codes](runs/R-res-late/codes.jsonl) | 100,000 × 100 | 5,454 / 1,008 / 1,073.74 | main, spline, hgb | 460 |
| [small category](runs/R-res-late/small.jsonl) | 1,000 × 13 | 0.983 / 1.310 / 1,073.74 | main, pairwise, spline, hgb | 470 |

The totals equal 400 draw fits plus 10 per listed candidate, 10 for the
user learner and 20 for the reference (`_reassignment.py:468–482`,
`_planned_refits.py:802–816`). The printed plan is a total, so member
omissions are inferred from the count changes and verified at entry.
The large builds took 3.884 and 1.796 s. Sampled whole peaks were 939.3
and 574.7 MB, both before any selection fits. Only the small case finished.
It returned a one-row report after 4.652 s of operation and 0.283 s of
reporting, against a 0.204 s build. The hook counted 410 instrumented fits
and a 0.786 s learner interval union during operation. Other candidates and
reference work are outside this hook. No rejection-level inference.

### X175-F2 · Calibration with a benchmark

The [p11 check](runs/R-res-late/separate.jsonl) at 20k × 100 used 355
encoded columns. Separation was false (1.650 s, +211.7 MB). Full binary
calibration returned strength 0.28415 (1.827 s, +155.2 MB) including a
second separation call. Both increments were under four 56.8 MB designs.

On the [10k × 100 benchmark](runs/R-res-late/benchmark.jsonl) the zero grid
returned a SimulatedConfoundingResult without additional instrumented fits.
The 3.355 s operation exceeded the 0.549 s build. Its two binary models
contained two separation checks taking 3.238 s together. Peak 593.7 MB,
increment 245.7 MB, about 8.65 nominal 10k × 355 designs. Investigate
workspace and solver attribution. The design width here is from the harness
layout, since this route recorded null for design bytes. The [same zero grid
without a benchmark](runs/R-res-late/anchor.jsonl) took 0.002 s against a
0.543 s build, with no sampled increment or additional instrumented fits.
Both calls entered `_calibrate`. Without names it returned in 1.25 µs,
with zero binary models and zero separation calls as expected from
`src/cleverly/sensitivity/simulated_confounding.py:1921–1923`. Both report
callbacks returned no row count. The [old 14.1 GB R0 case](../library-audit-2026-12-06/findings/X175-F2.md)
remains open. The pin uses constraint generation at `:1557`, so the
historical dense solver's slope cannot predict it.

### X176-F2 and F4 · Quantiles and missing outcomes

* [100 columns](runs/R-res-late/lp100.jsonl) and [355 columns](runs/R-res-late/lp355.jsonl)
  at 2,000 rows took 1.633 and 7.181 s for one primal sklearn fit apiece.
  Sampled whole peaks were 330.7 and 567.8 MB. These are old solver
  baselines only.
* [Continuous Gamma 2](runs/R-res-late/gamma.jsonl) at 3k × 100 succeeded.
  The L0 build took 0.195 s with 10 classifier and 10 regression fits.
  The analysis took 28.641 s (+30.7 MB), including 40 linear quantile fits
  at 716–784 rows × 355 columns, all dual, zero primal fallbacks, 15.190 s
  combined. That is 0.380 s per measured quantile fit. Price the other
  learners separately. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md)
  warns of large continuous-outcome costs and names `quantile_learner=`.
  This one Gamma does not time the default grid.
* [Missing outcomes](runs/R-res-late/tilt.jsonl) at 10k × 100 had 30
  classifier fits in 0.530 s. Missingness and tipping both succeeded with
  no additional L0 fits. Tilt took 0.123 s, 10 targeted evaluations and
  no measured RSS increase. Search took 0.795 s, 65 evaluations and +28.0 MB.
  The latter exceeded the fit. The script logs success without the crossing
  value. [Complete outcomes](runs/R-res-late/complete.jsonl) had 20 fits in
  0.435 s. Both operations raised CapabilityError naming the absent
  observation mechanism and neither attempted a targeted evaluation.
  The [historical 100k search](../library-audit-2026-12-06/findings/X176-F4.md)
  is still unmeasured here.

### X177-F4 · Balance redraws

All four readings used the randomization reference. Price below is the
pin's `draw_price × B / 10^12` in seconds. The archived printed ratio
uses the obsolete work count.

| Observation | n / p / arms | Draws | Price, s | Whole call, s |
| --- | --- | ---: | ---: | ---: |
| [p07 first call](runs/R-res-late/redraw.jsonl) | 10k / 11 / 2 | 8,800 default | 1.486 | 0.8 rounded |
| [f4k first stream](runs/R-res-late/arms.jsonl) | 50k / 2 / 3 | 1,000 | 0.982 | 0.552 |
| [f4k next stream](runs/R-res-late/arms.jsonl) | 50k / 2 / 5 | 1,000 | 1.634 | 0.873 |
| [standalone first stream](runs/R-res-late/matched.jsonl) | 50k / 2 / 5 | 1,000 | 1.634 | 0.888 |

Only the first-stream K=3 and K=5 rows isolate the arm change. The hook
measured 0.816 s for p07, 1.223 s **combined** for both archived f4k calls
and 0.745 s for the standalone K=5. The K=5 standalone price is over twice
its inner redraw time, conservative in this observation. None shows the
[old underpricing](../library-audit-2026-12-06/findings/X177-F4.md).
No per-arm internal times can be recovered from the combined hook.

### X178-F2 · DR-TMLE E-value

The [original p06](runs/R-res-late/dr.jsonl) made 950 learner fits on
1,500 rows. The E-value row read refit and expensive. No-flag `assess()`
ran four checks, left thirteen unrun, added zero fits, and created no
E-value cache record. The separate ordinary TMLE E-value added zero fits.
On [refits off](runs/R-res-late/drminus.jsonl) the E-value and marginal
bounds were deferred, with zero fits and no E-value invocation. On
[refits on](runs/R-res-late/drplus.jsonl) both completed. The E-value
reported 2.043, descriptive limit 1.788, with one non-evictable cache record.
Its own hook accounted for **all 780** additional learner fits (520 one-column
regressions and 260 one-column classifiers), 1.163 of 1.169 s and a 0.815 s
learner interval union. In both arms omitted confounding, robustness value,
elements, benchmark and contour were unavailable for the DR fit, simulation
deferred for lack of a grid and both missingness tools inapplicable. The
[old hidden cost](../library-audit-2026-12-06/findings/X178-F2.md) did not
recur on the original or the flag pair. No other size requested.

### X179-F1 · Learner swaps and repeated warnings

[Explicit GLM](runs/R-res-late/swapglm.jsonl) and [default entry](runs/R-res-late/swapentry.jsonl)
each printed a 0.2 s MTP fit at 500 rows. Calibration used zero refits,
overfit gap one (three logistic fits, 0.036/0.035 s), and drift 20 of
10–80 (600 logistic fits, 2.142/2.170 s). All returned. The explicit
alternative planned and returned six swap refits in 0.593 s with 150
logistic fits. The following history request printed zero refits.
The default planned nine swaps and 2,340 default-library candidate fits
against 30 learner fits for the user's own fit. It explicitly left wall
time unpriced. Entry stopped before the first swap fit, with 21 earlier
refits returned. No default swap wall or failure rate follows.

No CostWarning fired. The cost table is empty at
`src/cleverly/learners/_cost.py:618`. The preview and one-hour warning
require a price (`validation/_learner_cost.py:372–373,401–412` and
[learner guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md)).
That warning branch is untested. The [old missing candidate counts](../library-audit-2026-12-06/findings/X179-F1.md)
are visible now, but full unpriced execution still needs independent sizing.

**Candidate S3 seam, pending native verification.** [Default entry stderr](runs/R-res-late/swapentry.stderr)
has 22 identical PositivityWarnings about the uncapped +0.5 policy assigning
0.4% of doses above 3.53. [GLM stderr](runs/R-res-late/swapglm.stderr)
has 28. The totals match one original warning plus every returned refit.
The extrapolation caution is useful. Repeating it for hidden fits can obscure
distinct problems. `src/cleverly/validation/_learner_assessment.py:694–703`
calls `refitted = estimator.refit(...)` directly in the drift and swap loops
at `:1535` and `:1998`. The related [X172-F9](../library-audit-2026-12-06/findings/X172-F9.md)
concerned `refute()`, which now collects and mutes at `validation/refute.py:6669`.
If reproduced, retain the original warning and collect repeated warnings by
check with counts and first distinct messages. The pilot resets the filter
to default and wraps the warning dispatcher and refitter. It has no stderr
stage markers. The [standalone check](probes/R/swap_warnings.py) and its
[brief](briefs/R-swap-warning.md) isolate calibration, drift and explicit
swaps without those hooks and vary the first cap alone. No standalone
result claimed here.

### X179-F4 and F7 · History costs

The literal zero-basis preview criterion **failed**. All four cold tasks
logged 29 calls on an 8,192-row, 33-column spline basis. This is the
synthetic speed calibration in
`src/cleverly/validation/_learner_longitudinal.py:902–941`, with eight
seed-0 Gaussian inputs, one width probe and a timed loop. It is cached
per process. The count need not be constant elsewhere. The default width
check on analyst data uses `basis_form` at `:1051–1060`. No preview
performed a user-data projection or constructed a basis on the user's
rows. The historical duplication of full work was absent. Keep calibration
and user bases separate in later counters.

* [Point preview](runs/R-res-late/pointplan.jsonl) took 1.102 s (+105.7 MB).
  [Execution](runs/R-res-late/point.jsonl) took 6.854 s (+542.3 MB), below
  the printed 13 s. Execution added one 100k × 401 spline basis and one
  projection (4.959 s), no refits. The check ran 22 of 399 redraws,
  S = 0.0008173 and adjusted p = 0.909. Against 80 MB raw and 320.8 MB
  expanded designs, increments were 1.32 / 0.33 equivalents for preview
  and 6.78 / 1.69 for execution. The archived high-water differences
  were +51 and +452 MiB (its code divides KiB by 1,024 despite printing
  MB). These use prior peak instead of current RSS. The [old large
  peak](../library-audit-2026-12-06/findings/X179-F4.md) did not recur at
  this fixed size. There is no matched fit wall in p05.
* [Five nodes](runs/R-res-late/five.jsonl) and [three nodes](runs/R-res-late/three.jsonl)
  used 5k × 100 with censoring. Builds took 1.680 and 1.298 s, including
  200 and 120 L0 fits, with learner interval unions 0.427 and 0.281 s.
  Previews took 1.201 and 1.130 s (+197.5 and +123.6 MB). Execution
  took 4.579 and 2.348 s, below the 15 and 7 s stated bounds. Both
  were slower than their builds, a [previously accepted bounded cost](../library-audit-2026-12-06/findings/X179-F7.md).
  Both returned a one-row report with no refits. Ten and six node models
  each had one principal-component basis and one projection. Basis widths
  were 250, 245, 240, 234, 229 for both mechanisms at the five visits,
  and the first three widths on the shorter design.
* All treatment checks flagged with adjusted p = 0.0025. Censoring stopped
  sequentially with adjusted p = 1. In the five-node case the first four
  treatments used 3,999 draws each and censoring used 62, 37, 40 and
  112. The recorded detail cuts off before the last pair's counts.
  In the shorter case all three treatments used 2,399 draws and censoring
  used 85, 39 and 35. [Five-node stderr](runs/R-res-late/five.stderr)
  warns of `truncated_cumulative_plugin` and withheld inference on the
  always and never means and their contrast. No such warning in `three`.
* Operation increments 264.0 and 195.9 MB are 16.06 and 12.59 times the
  route's 16.44 and 15.56 MB history designs. The five-node plan alone
  reached 12.01 equivalents. Investigate simultaneous node histories,
  synthetic calibration, PCA and redraw workspaces separately. These ratios
  do not count distinct copies. Larger samples can change basis form under
  the n/20 rule and may change stopping behavior.

### X181-F4 · Plots over time

On the five-visit, two-fold 10k × 100 L0 input, [p11](runs/R-res-late/trace.jsonl)
returned 36,740 BalanceOverTime rows. Its profile includes sampler and
thread costs. Of 1.709 s cumulative in covariate balance, 0.769 s was in
time bands. The [split](runs/R-res-late/split.jsonl) and [full sequence](runs/R-res-late/long.jsonl)
both fit in 1.093 s, with 24 classifier and 16 regression fits each.
No additional raw L0 calls were observed during plotting. Draw here
means figure construction by p03, before saving. Every real figure
produced nonempty PNG and SVG output.

| Stage | Draw, s | Draw increment, MB | PNG / SVG, s |
| --- | ---: | ---: | ---: |
| Split table plus blank figure | 1.995 | 88.8 | 0.02 / 0.01 blank |
| Split balance from table | 1.465 | 2.1 | 0.66 / 0.63 |
| Overlap | 0.457 | 11.2 | 0.75 / 0.66 |
| Weights | 0.145 | 0.9 | 0.18 / 0.18 |
| Balance from result | 3.304 | 103.3 | 0.65 / 0.62 |
| Calibration | 14.024 | 129.4 | 0.65 / 0.55 |
| Influence | 0.015 | 0 | 0.27 / 0.07 |
| Result plot | 0.045 | 0 | 0.10 / 0.09 |

Balance and calibration took 3.02 and 12.83 times the matched fit before
saving. Calibration is an adjacent signal, separate from the
[historical balance defect](../library-audit-2026-12-06/findings/X181-F4.md).
The smaller size cannot settle the original 100k thresholds of 30 s or
1 GB. Preserve the sequence but isolate both operations on fresh results
before any causal attribution or performance finding.

## Follow-up priorities

1. Resolve the native warning candidate separately. For the two scale
   blockers, measure the admitted 100-input reassignment candidates at both
   encodings before attempting 20 draws at R0. Track candidate switches
   with n. Advance X175 first to 30k with and without the benchmark,
   then reassess 100k. Record actual design and LP workspace.
2. Preserve p03 calibration alongside balance at 30k then 100k and the
   p11 profile at 20k. Record matched isolated cold and warm draws and
   saves. Check longitudinal history at 10k, 30k, 100k on both node counts,
   capturing untruncated node details, basis form, memory and early stops.
   Reconcile with H without pooling different fixtures.
3. Keep the [remaining ladder](briefs/R-res-late.md#conditional-follow-up-no-release)
   for X176 primal and selected solvers, continuous 5k then 10k and
   missingness pairs 30k then 100k, X177 full p07, f4b and f4 with any
   unrecovered B labelled a reconstruction. Price X179 default swaps by
   measuring the expensive learner work first. Neither the empty cost
   table nor the explicit GLM timings establish feasibility.
4. No extension is released. Require a fresh reviewed brief and dispatcher,
   conservative twofold time and memory reserve under the process ceiling,
   host floor and 60-minute cap, and matched intermediate rungs when
   needed. Use separate cold and ≥3 warm fresh-result observations for a
   performance conclusion, learner interval unions, and isolated RSS.
   Keep these pilots outside the warm medians. Do not extrapolate through
   solver, basis, guard, redraw reference or node-count changes.
