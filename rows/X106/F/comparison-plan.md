# X106 part F comparison plan: plot display limits and shared preparation

Rev 2, 2026-11-14 (cloud thread "Limit plot display and share nuisance report"). Rev 2 adopts
every finding of the [design review](design-review.md) (B1, B2, M1 to M3, X1, X2, m1 to m7, N1 to
N3); the finding ids are cited where each change lands. It fills, per
component, every field of the [review procedure](../../../external-review/scaling-assessment-2026-11-14/review-procedure.md)'s
"Review the plan before implementation", under the shared method of [plan.md](../plan.md)
section 2, for part F (plan.md 3.6, and the F rows of 3.13). Plan review of `plan.md` approved no
component; this file is what the design review judges.

## 0. Common to every component

- **Baseline.** cleverly-tmle main `ace81996` (#678 merged; release PR #673 still open and main
  frozen). If main moves before the acceptance runs, the baseline becomes the main commit the
  branch is rebased on, and every locator below is re-checked there.
- **Candidate.** The head of `claude/project-thread-8kbo7d` in cleverly-tmle, one commit per
  component so each can be reverted alone.
- **Isolation (plan.md 2.2, B1).** Two worktrees, `/home/user/wt-x106f-base` and
  `/home/user/wt-x106f-cand`, one `uv sync --locked --extra all` venv. Each arm's subprocess sets
  `PYTHONPATH=<arm worktree>/src`, records `cleverly.__file__` and the worktree's
  `git rev-parse HEAD`, and refuses to run when the import path is outside the arm's worktree. The
  sentinel is `"max_points" in inspect.signature(cleverly.plotting.influence).parameters`: false at
  baseline, true at candidate, read back in every record.
- **Harness.** A copy of the assessment's `plots/probe.py` in `rows/X106/F/evidence/<date>/`
  (immutable original untouched), changed only to (a) drop its hard-coded `sys.path`, (b) take
  keyword arguments for the plot call from the command line, (c) add the fixtures named below,
  (d) write PDF bytes beside PNG and SVG, and (e) record the arm's path, HEAD and sentinel. Stage
  records stay as the probe writes them: `imports`, `estimation` or `fixture_total`, optional
  `summary_preparation`, `construction` (the public plot call), `canvas_draw`, `save_png`,
  `save_svg`, `save_pdf`, each with flushed start and end lines, RSS sampled every 5 ms over the
  process (`psutil`, single process, no workers), stage RSS absolute and incremental (sampled
  peak minus RSS at stage start), and whole-process `ru_maxrss`.
- **Machine.** This cloud container class (4-core quota, 16 GiB), `OMP/OPENBLAS/MKL/VECLIB/
  NUMEXPR_NUM_THREADS=1`, `MPLBACKEND=Agg`, `PYTHONDONTWRITEBYTECODE=1`, no other heavy job running.
  Budgets: 300 s wall and 6 GiB RSS per subprocess; a budget stop is recorded as censored.
- **Timing claims (E components).** plan.md 2.2 defaults: per acceptance cell a 5-pair pilot in
  alternating fresh subprocesses (ABAB), n from the formula with `s_80`, REVISE when n > 30 or the
  pilot ratio is at or below the threshold; acceptance is the lower 95% bound of the mean paired
  log ratio (baseline over candidate) of the `construction` stage at least `log(threshold)`. The
  pilot is run at each acceptance cell, not only at 100k, because the claims are made where the
  removed work is largest; 100k pilots are still run for the 100k cells.
- **Small-data nonregression (every component).** 10k cell, `construction` wall ratio
  (candidate over baseline) upper 95% bound at most 1.10 with a 0.05 s absolute floor, and
  incremental `construction` RSS ratio at most 1.05 with a 20 MiB floor, sized as plan.md 2.2
  says. For D components the candidate is called with the new option at its default (`None`)
  and, separately, with the option set.
- **Deterministic exports (X1).** The harness sets `rcParams["svg.hashsalt"] = "x106f"` and saves
  SVG with `metadata={"Date": None}` and PDF with `metadata={"CreationDate": None}`, and records
  these settings in each stage record; without them Matplotlib writes a date into both formats and
  random ids into SVG, so bytes differ between saves of one figure.
- **Memory at the acceptance cells (m6).** For E components the incremental `construction` RSS
  ratio (candidate over baseline) is at most 1.05 with a 20 MiB floor at every acceptance cell, not
  only at 10k, judged on the same pairs as the timing.
- **Display claims (D components).** The primary benefit is deterministic: drawn vertex or
  segment count and exported SVG and PDF bytes. Each such cell is run twice per arm and must give
  identical counts and bytes (a determinism check, not a pairing); no timing threshold is
  claimed, timings are reported only.
- **Display contract (procedure table, "Does a display cap alter only the display?").** For every
  D option, a fast-suite test calls the plot with and without the option on the same input and
  requires: identical title, subtitle, axis labels and every annotation text; the notes list
  equal except for the one added display-limit note; identical warnings; and the result's
  `assessment_cache` keys and every estimate's point, SE and interval unchanged by the call. With
  the option at `None` the drawn arrays equal the baseline's (pinned by the witnesses below).
- **Studies.** No registered study calls a plot or `_shown_covariates`; `positivity_report` keeps
  its arithmetic. Every E component here is bitwise. No study moves and none is regenerated
  (plan.md 2.4). The plotting modules appear in study manifests as Python module hashes only,
  which nothing gates.
- **Library and native code.** No new dependency and no native code. Every component uses NumPy
  and Matplotlib routines already in use (`np.sort`, `np.searchsorted`, `np.histogram`,
  `LineCollection` through `vlines`/`hlines`).
- **Draft code and the arms.** The E components were drafted in the main checkout while the
  design review ran (the review noted it). Acceptance runs never use that checkout: the candidate
  arm is a worktree at a pushed commit of the branch, per the isolation rule above.
- **Owner.** This thread implements; an Opus medium subagent reviews the design
  (`design-review.md`) and the implementation (`impl-review.md`). Rollback: revert the
  component's commit; each new option is additive and defaults to today's drawing.

## 1. Diagnosis (exploratory, single observations)

Run in this container on `ace81996` with the assessment's point fixture shape (two normal
covariates, logistic learners, one in-sample fit), timings of the public call in seconds,
fonts already loaded. These numbers chose the components and thresholds; they are not evidence
for any claim.

| route | 100k | 1m | where the time goes at 1m (cProfile, separate run) |
| --- | ---: | ---: | --- |
| `overlap(result)` | 0.092 | 0.623 | `positivity_report(result)` 0.43 s, called at `_overlap.py:348` only for its refusals and discarded; the histograms 0.10 s, each computed twice (`:387-393` for the peak, again in `_mirror`) |
| `influence(result)` | 0.019 | 0.147 | `influence_row` 0.096 s (`_diagnostics.py:1834`), recomputing cluster sums, skewness and kurtosis to read one number, the Kish count |
| `calibration(result)` cold | 0.233 | 2.591 | `nuisance_diagnostics` 2.46 s: weighted AUC 1.47 s (part A3a), recalibration slope 0.64 s, calibration table 0.29 s |
| `calibration(result)` warm, then `learners(result)` | 0.010 | 0.014 | the report is read from `assessment_cache` (`assessment.py:3277-3299`, `_assessment_cache.py:119`) |
| `forest(result)` | 0.023 | 0.051 | `summary()` 0.042 s |
| `balance(result)` | 0.122 | 0.339 | `covariate_balance` 0.22 s |
| `_shown_covariates`, prepared balance, n = 4,000 | P = 200: 0.002 | P = 1,000: 0.048 | quadratic in P: each covariate rescans every row (`_weights.py:599-610`) |

So the assessment's "calibration and learners each prepare the report cold" does not hold at the
baseline: both read the one cached report. Its "overlap reuses counts" item is real but small;
the large shared-preparation waste in `overlap` is the discarded support report, which the
assessment did not name. The forest summary is not a cost at these sizes.

## 2. Components

| id | public entry | mode | claim |
| --- | --- | --- | --- |
| F1a | `influence(..., max_points=None)` | D | bounded drawn vertices and export bytes, exact diagnostics |
| F1b | rasterized influence line | D | measured and reported only (M2) |
| F1c | `influence` reads the Kish count off its own unit values | E, bitwise | construction time at 1m |
| F2 | `curve(..., max_rug_points=None)` | D | explicit, row-order-free rug limit |
| F3 | `zipper(..., max_intervals=None)` | D | bounded segments and export bytes, exact coverage |
| F4a | `calibration` and `learners` share one report | E | met at baseline; witness only |
| F4b | calibration-only preparation | not pursued | reason below; measured after part A |
| F4c | `overlap` refusals without the support report; histogram counts reused | E, bitwise | construction time at 100k and 1m |
| F4d | `forest` question without `summary()` | E | only if stage-0 diagnosis finds a cost |
| F4e | `balance` ranks covariates in one pass | E, bitwise | construction time at large P |
| F4f | `balance(..., page=None)` | D | every covariate reachable at a hard per-page count |

### F1a: influence display limit (D)

- **Entry and configurations.** `influence(source, *, max_points=None, ...)` on every source it
  accepts today (a `ParameterEstimate`, any fitted result with estimates, clustered or not).
- **Bottleneck.** `_diagnostics.py:1789-1796` draws `count + 1` vertices (N1): 1,000,001 at 1m
  (assessment `influence-1000000.log`). Matplotlib's path simplification shrinks the exported SVG
  (53 KiB) but the artist keeps every vertex, and simplification is a renderer setting the
  package does not control.
- **Change.** The exact `fraction` and `share` arrays (full sort, cumulative sums, top point and
  every note) are computed as today. Only the line's vertices are reduced when
  `max_points < count + 1`. Because both coordinates rise from 0 to 1, the L1 arc length from the
  origin is `s = fraction + share`, strictly increasing from 0 to about 2. Kept indices are
  `minimum(searchsorted(s, linspace(0, 2, max_points - 3), side="left"), count)`, joined with
  `{0, top, count}` and de-duplicated, so at most `max_points` vertices are drawn and the
  endpoints and the top-1% point are exact vertices. The clip is required (B1): `share[-1]` is a
  sequential cumulative sum over a pairwise total, so `s[-1]` can fall just below 2 and the last
  target would index past the end (the review hit this on 6 of 20 Student-t curves). Between two
  kept vertices `i < j` every dropped vertex `k` has `s_k - s_i < 2 / (max_points - 4)`. The curve
  is concave (squares sorted largest first), so it lies above every chord and the vertical gap at
  `k` is at most `share_k - share_i <= s_k - s_i` (N2); the test states the bound as a vertical gap
  in axis units.
- **Validation.** `max_points` must be an `int` (not `bool`) of at least 16, else `ValueError`
  naming the argument. `None` draws every vertex, as today.
- **Notes.** When vertices are dropped, one note: "Line drawn through {kept} of {count + 1}
  points, chosen evenly along its length; the ranking, the top share and the Kish count use
  every {unit}." No note when nothing is dropped.
- **Cost model.** The sort stays O(n log n); the drawn path drops from O(n) to O(max_points).
- **Fixtures and cells.** The assessment's synthetic Student-t(5) stored curve
  (`make_estimate`, seed 721) at 10k, 100k, 300k, 1m, and the clustered 1m fixture (50,000
  clusters of 20). `max_points` in {default, 2,000}.
- **Primary benefit.** Drawn line vertices at most 2,000 at every n with the option set; SVG and
  PDF bytes of the 1m figure reported for both arms and for F1b.
- **Nonregression.** Default call: drawn arrays equal to baseline (witness W-F1-default);
  10k small-data limits of section 0.
- **Witnesses.** All F1a witnesses use `max_points = 16` unless stated, so every fixture is
  reduced (M1). (W-F1-gap) on 6 fixtures (n in {50, 1,000, 100,000}, a curve whose `s[-1] < 2`
  (B1), a curve with one unit
  carrying 90% of the sum of squares, a clustered curve), the largest vertical gap between the
  drawn polyline and the exact one, evaluated at every exact vertex with `np.interp`, is at most
  `2 / (max_points - 4)`; (W-F1-exact) the first and last drawn vertices and the top point are
  bitwise the exact ones, and the annotation, subtitle and Kish note equal the unlimited call's;
  (W-F1-mut) a mutation control: a selector that omits `top` from the joined set must fail
  W-F1-exact on the 90% fixture at `max_points = 16`, and the test first asserts that the
  unjoined grid does not contain `top` there, so the control cannot pass vacuously (M1); (W-F1-default) `max_points=None` and `max_points >= count + 1`
  draw arrays bitwise equal to the baseline's `fraction, share`.

### F1b: rasterized influence line (D, measured alternative)

- Plan.md 3.6 asks to measure rasterizing the curve artist in vector output (native-speedups row
  8). Cells: 1m and clustered 1m, `max_points=None`, line `rasterized=True` versus not, and F1a at
  2,000. Metrics: SVG and PDF bytes, `save_svg` and `save_pdf` times (paired, 5 pairs, reported),
  in-memory vertices.
- **Report only (M2).** F1a ships. Rasterizing is measured and reported in `acceptance.md`
  and is not adopted in F: adopting it for the default call would change default exports, against
  the D rule that `None` draws what it draws today, and an opt-in would add a second display
  option for a benefit F1a already gives. A later request can add it behind its own option.

### F1c: Kish count from the plot's own unit values (E, bitwise)

- **Bottleneck.** `influence_row(label, curve, cluster=cluster)` at `_diagnostics.py:1834-1837`
  regroups the curve and computes the third and fourth moments, Edgeworth loss and BCa
  placeholders to read `.kish` (0.096 s of 0.147 s at 1m).
- **Change.** `_concentration` returns its unit values (`cluster_sums(curve, cluster)`, the same
  array `influence_row` builds) and the plot calls `kish_count(values)`
  (`inference/influence.py:839`), the function `influence_row` itself returns
  (`sparse.py:333`). Plan.md 3.6's "share grouping, order and moments between the diagnostic and
  the plot" is met this way: one grouping, one sort, and the moments the plot does not read are
  not computed. `influence_row`'s zero-spread branch (`kish = inf`) cannot be reached, because
  `_concentration` refuses a zero total first.
- **Cells.** Unclustered 100k, 300k, 1m; clustered 1m. **Threshold** 1.25 on `construction` at
  100k and 1m (expected about 2 at 1m from the profile). 10k nonregression.
- **Witnesses.** (W-F1c) the Kish note string is equal, and `kish_count(values)` is bitwise
  `influence_row(...).kish`, on unclustered, clustered (unequal cluster sizes, unsorted codes,
  string codes) and one-unit-dominant curves; a mutation control that passes the raw row curve
  instead of the cluster sums must fail on the clustered fixture.

### F2: conditional-effect rug limit (D)

- **Entry.** `curve(..., max_rug_points=None)` for the conditional-effect view, the only route
  that draws a rug (`_curves.py:2368`, `_rug` at `:2622-2645`). Every other `curve` route accepts
  the argument and ignores it, documented as "no rug on this view".
- **Bottleneck.** `_rug` thins to at most 20,000 ticks with a row-order stride (`:2633-2634`),
  undocumented. The 100k, 300k and 1m SVGs are 3.4 MB against 32-39 KiB PNGs (assessment
  `report.md`); the stride can alias a row ordering.
- **Change.** `None` keeps today's stride and draw exactly. An integer `m >= 0` selects, when the
  panel has more than `m` values, the `m` evenly spaced order statistics
  (`np.sort(values)[round(linspace(0, size - 1, m))]`), so the drawn rug does not depend on row
  order and represents the panel's distribution to 1/(m - 1) in rank (N3). `m = 0` draws no rug
  and `m = 1` draws the panel's minimum. A bool or
  negative value raises `ValueError`.
- **Deviation from plan.md 3.6.** The plan names `random_state=`. A seeded random sample is
  reproducible only with the seed and still varies between seeds; evenly spaced order statistics
  are deterministic, row-order invariant and spread exactly over the ranks, so no seed is needed
  and `random_state` is not added. The design review is asked to confirm this.
- **Notes.** When ticks are thinned, one note per figure: "Rug: at most {m} of each panel's
  rows' {modifier} values, evenly spaced in rank ({largest} rows in the largest panel)." With
  `m = 0`: "No rug is drawn." With `m = 1`: "Rug: each panel's smallest {modifier} value only."
  The default stride also gains a note, only when some panel holds more than 20,000 values (stride
  above 1): "Rug: at most 20,000 ticks per panel; a panel with more rows draws every k-th row in
  row order ({largest} rows in the largest panel)." One figure-level note holds the largest panel's
  count because `by=` panels differ in size (m1). This is the current silent cap disclosed, which
  the procedure asks of a limit; it changes the default figure's notes only, not its artists, and
  is declared here as the one permitted change to default output (m1). `test_plotting_curves.py`
  and the whole `test_documentation_runtime.py` are run for notes that tests pin.
- **Cells.** The assessment's conditional TMLE fixture (`curve_effect`, simultaneous bands on) at
  100k and 300k, and its fixed-sieve EP fixture at 1m (the TMLE 1m fit timed out in the
  assessment; the rug does not depend on the engine). `max_rug_points` in {default, 2,000, 0}.
- **Primary benefit.** Rug segments and SVG and PDF bytes, deterministic.
- **Witnesses.** (W-F2-order) for a permuted copy of a panel's values the selected ticks are
  bitwise equal; a mutation control using the stride must fail on a sorted-then-blocked input;
  (W-F2-quantiles) on 1,000 values with `m = 11` the ticks are the 0, 10, ..., 100th percentiles
  by rank; (W-F2-default) `None` draws the baseline's ticks exactly, including below and above
  20,000 values; display contract of section 0 (curve, band marks, subtitle and band notes
  unchanged).

### F3: zipper interval limit (D)

- **Entry.** `zipper(study, *, max_intervals=None, ...)` on every `StudyResult`.
- **Bottleneck.** One segment per replication per panel (`_zipper.py:212-224`); exact vector
  exports grow with B, and lines merge long before B reaches 10,000 on a 2.6 in panel.
- **Change.** `None` draws every interval, as today. An `int` (not `bool`) `m >= 2` draws, per
  panel with more
  than `m` replications, the intervals at the `m` evenly spaced ranks of the sorted centres,
  including the first and last, at their original heights, so the axis still spans every
  replication. Line width uses the drawn count. Any other value raises `ValueError` naming the
  argument (m2). Subtitle coverage, the below and above counts in
  the notes, and `n_failed` keep using every replication.
- **Notes.** "Drawn: {m} of {B} intervals per panel, evenly spaced by sorted centre (both ends
  kept); {estimand}: {misses drawn} of the drawn intervals miss, {misses} of {B} in the study."
- **Cells.** Synthetic studies of B in {1,000; 10,000; 100,000} replications and 3 estimands,
  built by `dataclasses.replace` on the existing `_study()` test fixture with seeded normal
  interval records whose limits agree with their `covered` flags, coverage near 0.9. `max_intervals`
  in {default, 500}.
- **Primary benefit.** Drawn segments and SVG and PDF bytes.
- **Witnesses.** (W-F3-exact) subtitle and below/above notes equal the unlimited call's; (W-F3-rank)
  drawn heights are exactly the selected ranks and include 1 and B; (W-F3-share) the drawn miss
  share differs from the study's by at most the number of covered/missed runs in rank order
  divided by m, checked on a fixture with misses at both ends; a mutation control that draws the
  first m ranks must fail W-F3-rank.

### F4a: calibration and learners share one report (E; met at baseline)

- Both plots reach the report through `result.diagnostics.nuisance_models()`
  (`_diagnostics.py:234, 956, 995`), which files it in the result's `assessment_cache`
  (`assessment.py:3277-3299`). The point, longitudinal (`_longitudinal_report`), continuous-time
  survival and augmented-trial routes all go through it; an effect curve's facade delegates to its
  producing fit (`_curve_assessment.py:359-367`).
- **No code change.** A fast-suite witness pins it: with the report builder patched to count
  calls (`validation.nuisance.nuisance_diagnostics`, `assessment._longitudinal_nuisances`,
  `survival.diagnostics.nuisance_report`), `calibration(result)` then `learners(result)` (and
  `result.diagnostics.nuisance_models()` after them) build the report once per result, on the
  point, longitudinal and continuous-survival matrix fixtures (where one of the two plots
  refuses, as calibration does on continuous survival and learners on `ltmle_repeats`, the count
  is still one, since both reach the report before refusing). The control that clears
  `assessment_cache` and repeats the calls must count two; it runs on the point fixture, where
  both plots draw (m3).

### F4b: calibration-only preparation (not pursued in F)

- The assessment suggests preparing only the calibration bins when only the plot is asked for.
  The plot reads the bins and the calibration slope, which costs 0.64 s of the 2.46 s at 1m; the
  AUC (1.47 s) is part A3a's vectorization. A calibration-only path would build the tables and
  slope outside the cached report, so the common sequence (plot, then `summary()` or `assess()`,
  which read the full report) would compute them twice, and the report object would need lazy
  fields that every reader of `nuisance_models()` sees. After A3a the remaining non-plot share is
  expected below a quarter of the cold call.
- **Recorded measurement.** After part A merges, on main at 1m (point fixture), the share is the
  median of 3 unprofiled timings of `nuisance_diagnostics(result)` minus the median of 3 timings
  of building only what the plot reads (`_calibration_table` and `_recalibration` per probability
  model, called directly), as a fraction of the first (m4); reported in `acceptance.md`. If that share is at least 0.5 s and at least a third of the call, F opens a follow-up
  component with its own comparison plan before F closes; otherwise F4b is closed with that
  measurement.

### F4c: overlap without the discarded support report (E, bitwise)

- **Bottleneck.** `_overlap.py:348` calls `positivity_report(result)` only so its refusals fire
  ("no mechanism, a continuous dose"), computing and discarding quantiles, truncation, Kish
  counts, the targeting submodel and score loads (0.43 s of 0.62 s at 1m). The peak pass at
  `:387-393` then repeats each histogram that `_mirror` (`:63-140`) computes again.
- **Change.** The refusal block of `positivity_report` (`sensitivity/positivity.py`: the
  augmented-trial and continuous-survival refusals, the natural-course refusal and the
  continuous-treatment `DataError`) moves into a private `_refuse_unreportable(result)` that
  `positivity_report` calls first and `overlap` calls instead of the report, so the same errors,
  messages, reason codes and alternatives are raised in the same order. The point-treatment
  overlap computes each arm's two histograms once, takes the peak from them, and passes the
  counts to `_mirror` through a new optional `counts=` argument; `_mirror` without `counts` (the
  over-time and continuous callers) is unchanged.
- **Risk named.** `_binary_positivity_report` and `_multi_arm_positivity_report` raise nothing
  themselves; NumPy could raise on an empty arm (`np.quantile` of an empty array), which no
  fitted point result can have (the fit refuses an empty arm). The matrix test pins every family's
  overlap outcome, and a directed test runs `overlap` on every family whose `positivity_report`
  succeeds or refuses and requires the same outcome.
- **Cells.** Point fixture at 100k, 300k, 1m; a three-arm fixture at 1m (multi-arm route),
  reported only, not gated (m5).
  **Threshold** 1.5 on `construction` at 100k and 1m.
- **Witnesses.** (W-F4c-sweep) on every matrix family and every capability-sweep kind (114), the
  figure (bars, y-limits, annotations, notes) or refusal (type, message, reason) and the warnings
  recorded with `catch_warnings(record=True)` equal those drawn when the full report is built for
  the refusals (m5); (W-F4c-bars) bar heights, edges and the y-limits of every panel bitwise equal to
  the baseline's on binary, three-arm and weighted fixtures, read through a baseline copy of the
  two histogram passes kept in the test; (W-F4c-refuse) every refusal `positivity_report` raises
  (augmented trial, continuous survival, natural course, continuous treatment) is raised by
  `overlap` with the same type, message, reason and alternative, before and after; a mutation
  control that drops the continuous-treatment check from `_refuse_unreportable` must fail it.

### F4d: forest question (E, diagnosis-gated)

- `_forest.py:157` builds `summary()` for its Question fact. Stage 0 (before any implementation)
  measures `summary()` and `forest(result)` construction, 3 runs each, on: the point fixture at
  1m, the assessment's longitudinal no-band fixture at 1m, the conditional effect curve fixture at
  100k, and a `TMLEResultSet` of two point fits at 1m.
- **Rule, fixed now.** If in any cell the median `summary()` time is at least 0.1 s and at least a
  quarter of the median `forest` construction, F4d is implemented with its own section added to
  this plan and reviewed before code. Otherwise F4d is closed with the stage-0 records.

- **Stage 0 result (2026-11-14, `evidence/2026-11-14/stage0_forest.jsonl`).** Median `summary()`
  and `forest` construction: point 1m 0.037 s and 0.049 s; one-level `TMLEResultSet` 1m 0.082 s
  and 0.105 s; longitudinal no-band 1m 0.049 s and 0.068 s; conditional fit 100k 0.004 s and
  0.013 s. No cell reaches 0.1 s, so F4d is closed with no change.

### F4e: balance ranks covariates once (E, bitwise)

- **Bottleneck.** `_shown_covariates` (`_weights.py:591-624`) calls `largest()` per covariate
  and attribute, each scanning every row: O(P^2 A). `covariates.index` in the final sort key and `len(set(kept))` on each loop
  iteration add O(P^2) and O(P |kept|) (m7); `ranked` sorting and
  the final sort key are otherwise unchanged.
- **Change.** One pass over `summary.rows` builds, per covariate, the largest finite absolute
  `smd_unweighted` and `smd_weighted` (0.0 when none is finite) in first-appearance order, and a
  position map replaces `covariates.index`. The kept set, `max` tie rule (first maximum in
  covariate order), the `sorted` stability, and the final order are unchanged.
- **Cells.** Prepared `CovariateBalance` from point fits at n = 4,000 with P in {200; 1,000;
  5,000} independent normal covariates and L2-penalized logistic learners (fixture recorded with
  its seed); the public call is `balance(prepared)`. P = 5,000 is extrapolated from P = 1,000, so
  stage 0 records the baseline `balance(prepared)` at P = 5,000 (3 runs, one profile) before the
  pilot (m7). **Threshold** 1.5 on `construction` at
  P = 5,000; P = 200 is the small-data control (limits of section 0).
- **Witnesses.** (W-F4e) `(order, hidden)` equal to a baseline copy of the old function kept in
  the test, on fixtures with ties in before and after values, NaN and infinite SMDs, categorical
  covariates with several level rows, several panels (arms), every covariate flagged, none
  flagged, and `max_covariates` in {1, 3, 30, P}; a mutation control that takes the last maximum
  on ties must fail it.

### F4f: balance pagination (D)

- **Entry.** `balance(source, *, max_covariates=30, page=None, ...)`, on every source `balance`
  draws: point results and prepared `CovariateBalance` (summary and panels views), and the
  over-time route that X103 added, which has the same soft cap (`_balance_time.py:220`,
  `(above + rest)[: max(max_covariates, len(above))]`) applied per panel.
- **Why.** Today `max_covariates` is a soft cap: every covariate flagged after weighting is drawn,
  so a fit with 800 flagged covariates draws 800 rows, and a covariate that is not flagged and
  not in the top 30 cannot be drawn at all.
- **Change, point route.** `None` keeps today's selection exactly. An `int` (not `bool`)
  `page >= 1` ranks every covariate (flagged first, largest after-weighting difference first,
  then the rest by the larger of the two differences, ties in covariate order) and draws ranks
  `(page - 1) * max_covariates + 1` to `page * max_covariates`, a hard count, sorted for drawing
  as today. Pages = `ceil(P / max_covariates)`; a page past the last, or any other value, raises
  `ValueError` naming the argument and the number of pages (m2).
- **Change, over-time route (M3).** Each panel (exposure node and contrast) keeps its own ranking,
  `above + rest` as that route builds it today, and page k draws ranks
  `(k - 1) * max_covariates + 1` to `k * max_covariates` of each panel. Pages = the largest
  panel's page count. A panel with fewer ranks than the page starts at draws no rows and is
  labelled "No covariates on this page"; the figure note names those panels. A page past the
  largest panel's last raises `ValueError` naming the number of pages.
- **Notes (B2).** With `page` set, the page note replaces the soft-cap note ("{hidden} covariates
  are not drawn. Every covariate above the threshold after weighting is drawn, then ...",
  `_weights.py:915-918`; over time `_balance_time.py:341-344`), which would be false on a page
  that leaves out flagged covariates. Point route: "Page {page} of {pages}: covariates ranked
  {first} to {last} of {P}, flagged covariates first ({flagged} flagged in all)." Over time:
  "Page {page} of {pages}: each panel's covariates ranked {first} to {last}, flagged covariates
  first; {panels} have none on this page." Subtitle, threshold line and every count are computed
  from all covariates, as today. The F4f display contract compares every other note.
- **Coordination.** X103 merged (#678); its thread is told before F touches `_weights.py` and
  `_balance_time.py`.
- **Witnesses.** (W-F4f-cover) concatenating every page's covariates gives every covariate once,
  on the point route and per panel over time; (W-F4f-flag) every flagged covariate is on a page
  before any unflagged one; (W-F4f-note) with `page` set the soft-cap sentence is absent and the
  page note present, and every other note equals the unpaged call's; (W-F4f-default) `page=None`
  draws exactly the baseline rows; (W-F4f-empty) an over-time panel past its end draws no rows and
  is named in the note.

## 3. Option table (plan.md M11)

| option | plot and families where it applies | elsewhere | pinned by | docs |
| --- | --- | --- | --- | --- |
| `max_points` | `influence`, every source it draws | none: only `influence` gains it | matrix limited call; `test_plotting_x106.py` | `influence` docstring; "Large data" section of `docs/api/plotting.md` |
| `max_rug_points` | `curve`, conditional-effect view | other `curve` routes: accepted, no rug to limit (docstring says so) | matrix limited call on every family `curve` draws | `curve` docstring; same section |
| `max_intervals` | `zipper`, every `StudyResult` | none | new module (zipper takes no fitted result, so it has no matrix row) | `zipper` docstring; same section |
| `page` | `balance`, point results, prepared balance, both views, over time | none | matrix limited call; new module | `balance` docstring; same section |

The matrix test (`tests/unit/test_plotting_result_matrix.py`) gains a `LIMITED` table (plot to
its limit keyword and a small value) and one parametrized test over every family (X2):

- where the plain call refuses, the limited call refuses with the same `outcome()`;
- where the option applies and reduces (the plain figure holds more than the limit), the drawn
  count is at most the limit and the display-limit note is present;
- where the option applies and does not reduce, or the table says no effect (the `curve` routes
  with no rug), the drawn arrays and every note equal the plain call's.

So an option that is silently ignored fails, and so does one that changes a figure it should not.
No family is added. The new module `tests/unit/test_plotting_x106.py` holds the witnesses above,
including zipper's. The PR merges main right before merging, as matrix-touching PRs must.

## 4. Docs

Docstrings for the four options with the display contract in plain words; a short "Large data"
section in `docs/api/plotting.md` naming the four limits, what each keeps exact, and that the
notes record displayed and original counts; the `overlap`, `influence` and `balance` speedups
need no reader text. Every doc change runs `python -m tests.prose`, judges each finding and
refreshes the ledger; new Python fences get their `PRELUDES` entry and the whole
`test_documentation_runtime.py` is run.

## 5. Order of work

1. Stage 0: F4d diagnosis; baseline display cells of F1a, F2, F3 (they need no candidate).
2. Implement F4c, F1c, F4e (E), then F1a, F2, F3, F4f (D), with their tests, one commit each.
3. Targeted fast tests: the plotting modules, the matrix, docs runtime, prose; `nox -s docs`.
4. Acceptance runs per component in this thread (each well under 90 minutes); packets in
   `rows/X106/F/acceptance.md`; implementation review; remediation.
5. PR after release #673 merges and every component is READY or split out; merge main right
   before merging; admin merge on green; after merge, rerun the 100k public calls once on main.
6. F4b's post-A measurement when part A merges, recorded in `acceptance.md` before F closes.
