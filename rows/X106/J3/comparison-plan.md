# X106 part J3 comparison plan: survival DR-TMLE, weights plot, regimen MSM, learned rules

Rev 3, 2026-11-18: pilots recorded and counts fixed (section "Pilots and counts (rev 3)"), and
the 10k timing reading of J3b and J3d set before their acceptance pairs. Rev 2 adopts every finding of design review 1 (`design-review.md`: major 1,
minors 2 to 13, nits 14 to 17); each change carries its finding number as (R1-n).

Owner (implementation): cloud thread "Trim survival DR-TMLE, MSM and learned-rule retention".
Design review and implementation review: Opus medium subagents, independent of the implementer's
context. Plan: `rows/X106/plan.md` rev 3, section 3.10 J3 ("each subpart is one PR"). Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Worked examples:
`rows/X106/K6/` (bitwise kernel change) and `rows/X106/J1/` (retention change).

Baseline: cleverly-tmle main `70ccd44` (after K1c #711), re-pinned to each PR's branch point.
Candidates: branches `claude/x106-part-j3a`, `claude/x106-part-j3b`, `claude/x106-part-j3d`, one
per subpart, each from the baseline. Evidence: `rows/X106/J3/evidence/<date>/`; the stage-0
profile scripts and logs are in `evidence/2026-11-18-profile/`. Machine: the assessment's cloud
class (4-core quota, 16 GiB, `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`,
`VECLIB_MAXIMUM_THREADS`, `NUMEXPR_NUM_THREADS` at 1, each child pinned to one core with
`taskset`), recorded in `environment.json`.

| subpart | mode | verdict sought | PR |
| --- | --- | --- | --- |
| J3a `SurvivalDRTMLE` | E, bitwise | accept | one |
| J3b longitudinal `weights` plot | D (bytes of every export unchanged) with an E helper | accept | one |
| J3c regimen MSM | none | assessed, below practical threshold | none |
| J3d learned rules and `LearnedRegimen` | E, bitwise | accept | one |

No subpart changes a fitted number, selection, status, warning or RNG draw, so none regenerates a
study (plan 2.4) and none adds a guard (plan 2.1 G: a subpart only removes memory). Python module
hashes of studies that import these modules change and need nothing (CLAUDE.md).

## Stage-0 profile (baseline `70ccd44`)

Fixtures are the assessment's probe calls (`longitudinal/probe.py`) with explicit cheap learners
(binomial GLM outcome, logistic mechanisms, 3 outer folds, `simultaneous=False`), extended along
the dimensions the plan names: nodes (`T`), regimens or cells (`R`, `C`), MSM terms (`p`) and outer
folds (`V`). Scripts: `prof.py` (cProfile, tracemalloc, retained bytes), `wrapmem.py` (traced
peak inside named functions), in the profile directory. Single runs, threads at 1.

| route | cell | fit s | finding |
| --- | --- | ---: | --- |
| survival DR-TMLE | 100k, T = 2 | 3.8 | small; the assessment's 1m cell took 41 s |
| survival DR-TMLE | 100k, T = 6 | 31.5 | `_kernel._loo_error` 11.5 s (37%), `smooth` 18.2 s cumulative, the targeting loop (`fluctuate_once`, `loglik`, `clever_covariates`) about 9 s |
| survival DR-TMLE | 300k, T = 6 | 92.4 | traced peak 1,492 MiB inside `run_drift`; each horizon's `target_drift` peaks higher, 145 to 648 MiB above its entry for horizons 1 to 6: the `n·τ²` terms |
| weights plot | 1m, T = 6, 3 of 7 regimens | 3.7 | library work about 2.0 s: `share_beyond_bounds` 1.44 s in 18 calls (the plot reads the whole per-node vector once per node, so `T²` work), `node_weights` 0.6 s; +295 MiB RSS for four `(n, T)` arrays per regimen |
| regimen MSM | 300k, T = 6, C = 7, p = 2 | 26.5 | `fit_regimens_msm` peaks 221 MiB above what it retains (1,505 MiB retained, nearly all in the result's steps) |
| regimen MSM | same, p = 6 (two modifiers and their interactions) | 32.9 | 369 MiB above 1,646 MiB retained |
| learned regimen | 1m, V = 3 | 12.7 | `learn_fold_rules` holds 137 MiB after it returns (three `(n, 2)` float arrays per fold) |
| learned regimen | 1m, V = 10 (the default) | 33.2 | peak RSS 1,588 MiB; `learn_fold_rules` holds 458 MiB until the fit ends; the overall traced peak, 1,349 MiB, is inside `learned_regimen_record` (+406 MiB: float stacks of every fold's codes and blips) |

## J3a `SurvivalDRTMLE` (E, bitwise)

**Entry point and configurations.** `SurvivalDRTMLE(...).fit(LongitudinalData)` and the
`CausalStudy` route to it: static arms of a binary baseline treatment, hazard nuisances, any
horizons, `guard=("Q", "g")`, any `n_folds`. Observation weights stay refused
(`WEIGHTS_REFUSAL`, roadmap X62), unchanged (R1-3). Only
`src/cleverly/longitudinal/drift.py` (`fit_coefficients`, `_Reductions`, `target_drift`) and
`src/cleverly/longitudinal/_kernel.py` change. `guard=()` runs hazard `LTMLE` and is untouched.

**Diagnosis (locators at the baseline).** `fit_coefficients` (`drift.py:477-541`) fits every
Step 1 regression of one arm and horizon through `_Reductions.fit`, which caches each fitted
`(n,)` array by key for the life of the horizon (`:359`, `:378-390`). The products read
`U_t(m)`, `V_t(m)` at one `t` only, and `B_k(m)`, `D_k(m)` through products over
`m = k+1..t-1` and `m = k..t-1` that grow by one factor per `t`; yet all of them, about `2τ²`
arrays, stay cached through the whole drift loop beside the `2τ²` columns of the fixed products
`r` and `l`. The kernel smoother's bandwidth scan (`_kernel.py:110-189`) recomputes `left + 1`
and uses two-dimensional fancy indexing for each of 21 candidates, and evaluates the masked
worst-case form even when every residual is finite; `_bin` uses `np.add.at`.

**Change.**

1. *Carried products (memory).* `fit_coefficients` keeps, per `k`, the running products
   `prod_{m=k+1}^{t-1} (1 - B_k(m))` and `prod_{m=k}^{t-1} (1 - D_k(m))` and multiplies in one new
   factor per `t`. `_forward` multiplies left to right from `np.ones(n)`, so the carried product
   performs the same multiplications in the same order: bitwise. Each factor is fitted at the
   point where the full list first asked for it (the same `(t, k)` iteration, `B` before `D` in a
   `k` branch and `D` before `B` in the `e_A` term), so `DriftRecord.reductions` keeps its order
   and content, and it is released once multiplied in. `U_t`, `V_t` are released after their `t`.
   After `fit_coefficients`, `target_drift` releases the remaining cached regressions; the loop
   reads only the fixed products, and the records stay. A skipped `k` (`e_R(k) = 0`) is skipped
   at every `t`, as before. `drift=False` returns before any fit, as before.
2. *Bandwidth scan (time).* `smooth` builds `right = left + 1` once for the 21 candidates;
   `_loo_error` gathers with `ndarray.take` on the one-dimensional rows of the grid sums (the same
   elements), and when every residual is finite returns `mean(residual**2)`, which is the masked
   form's own value there (`np.where(finite, residual, worst)` returns `residual`). The plan's
   "batch the scans" is met this way: a stacked `(21, m)` scan does the same per-element work and
   needs `21·m` temporaries, so it was measured and dropped (2x on the scan either way, at 100k
   rows: `loo_bench.py`).
3. *Binning (time).* `_bin` adds the left weights and then the right weights in row order with
   one `np.bincount` over the concatenated indices, which accumulates into each bin in exactly the
   sequence of the two `np.add.at` calls (left entries in row order, then right entries).

**Expected.** At 100k and 300k, T = 6, the prototype (`claude/x106-part-j3a` working tree) is
bitwise (digests equal at 2k/T3, 5k/T6, 20k/T4, 100k/T6, 300k/T6) with fit time 27.5 to 25.9 s and
92.4 to 83.0 s (about 1.1x), last-horizon `target_drift` incremental traced peak 205 to 140 MiB at
100k (1.46x), whole-process peak RSS 1,694 to 1,614 MiB at 300k. What remains expensive: the
targeting loop and `np.interp` of each fit at every row, and the fixed products `r`, `l`
(`2·n·τ²` floats), which the loop reads every iteration.

**Assessed and not taken.**

- *Sort and bin reuse across regressions.* No `(index, rows)` pair repeats inside one horizon
  (each family pairs an index with a different subpopulation), and the sort is keyed on the
  outcome too, so a shared order needs a second tie sort. Smooth's own time outside the scan is
  2.0 s of 31 s.
- *Triangular storage of `r` and `l`.* `clever_covariates` sums each `(n, τ)` row with
  `.sum(axis=1)`; dropping the zero columns changes NumPy's pairwise grouping once `τ ≥ 8`, so it
  is not bitwise.
- *One clever matrix per arm across horizons.* Each horizon's `RegimenFit.hazard_clever` is an
  `(n, T)` copy, so the result holds `R·H·n·T` floats (about 580 MB at 1m, T = H = 6). Sharing one
  array needs either a shape change of a field that hazard `LTMLE`, separable, collaborative and
  backward hazard fits also fill, or views whose columns past the horizon are nonzero. That field
  belongs to J2's retention work; it is handed to the X106 thread for J2.

**Acceptance cells (fixed before runs).** Fixture `sdr_hash.py`: `make_point_survival` with
`n_times = T`, grid `1..T`, the probe's learners, seed 20261114.

- Primary, time (R1-1): public fit at 300k, T = 6, stage `fit`. Lower 95% bound of the mean paired
  log ratio (baseline over candidate) at least `log(1.05)`. Expected 1.11 (92.4 and 92.5 s against
  83.0 s in `sdr-prototype-digests.log`). About 185 s per pair.
- Bounded, time: 100k, T = 6: upper bound of candidate over baseline at most 1.00. Expected 1.06 to
  1.08 (two baseline runs, one candidate run), so a ratio that lands near 1 here is reported, not
  failed, if the primary passes; it fails only above 1.00 on the upper bound.
- Secondary, memory (deterministic, R1-5): in one separate `tracemalloc` run per arm at 100k,
  T = 6, the statistic is the larger of the two last-horizon `target_drift` calls (arms `always`
  and `never`) of traced peak minus traced current at entry (`child.py --trace`). Candidate at
  least 1.3x lower. Expected 205 to 140 MiB (1.46x); the `wm-*` logs were written by
  `PYTHONPATH=<arm>/src python wrapmem.py
  cleverly.longitudinal.drift.target_drift,cleverly.longitudinal.drift.fit_coefficients,cleverly.longitudinal.drift.corrected_curve
  --case sdrtmle --n 100000 --times 6 --mode plain | grep "\[mem\]" | tail -n 3`, the last
  horizon's three calls (the J3a candidate then ran from the main checkout, which rev 2 forbids
  for counted runs).
- Secondary, RSS: whole-process peak RSS from the polled process tree and the child's
  `ru_maxrss` at the fit end marker, both from the primary's timed pairs (no `tracemalloc` in
  them); upper bound of candidate over baseline at most 1.02.
- Descriptive: 1m, T = 6, one pair in a runner thread if the baseline fits in 16 GiB, else
  candidate alone with the baseline's source bound; 100k, T = 10, 3 pairs (the cache grows with
  `τ²`, R1-14), seed 87.
- Nonregression: 10k, T = 6: upper bound of candidate over baseline at most 1.10 with a 0.05 s
  floor; incremental stage RSS at most 1.05 with a 20 MiB floor.

**Witnesses (fast suite).**

- Bitwise digests (psi, variance, influence curve of every estimate; every `DriftRecord`'s
  epsilon path, reduction records, scores, iteration count) against values recorded at the
  baseline, on small fixtures that reach: a non-finite leave-one-out residual, the degenerate
  branches (fewer than 20 rows, constant outcome, zero index spread), a held censoring node, a held
  treatment, `e_R(k) = 0` for some `k` (skipped branch), `e_A = 0`, `drift=False` and the `regress`
  check device. Each fixture's reach is asserted from its records, not assumed.
- `fit_coefficients` against a verbatim copy of the baseline function on randomized views at
  τ = 1, 2, 5, 8 and 9 (`a`, `r`, `l`, `c`, `hits` byte-equal; record order equal).
- `_bin` against the two `np.add.at` calls on ties, a single bin holding most rows, both clip
  edges and `m = 20`; `_loo_error` against the baseline body on all-finite and partly non-finite
  inputs. The non-finite leave-one-out branch is not visible in `ReductionFit`, so its reach is
  asserted at the kernel level: the gapped `_loo_error` input has finite and non-finite residuals
  (R1-4a). The order-sensitive skip, `e_R(0) = 0` with `e_A != 0`, is the fixture
  `held_censoring = (0, 3)` with estimated treatment (R1-4b).
- Observation weights refuse with `WEIGHTS_REFUSAL`, unchanged (R1-3).
- Mutation controls: a carried product started at `m = k` instead of `k + 1`, and a release
  before the factor is multiplied in (which refits it and duplicates a record), must each fail
  the comparison; a one-ulp change to one factor must fail it; and the all-finite early exit
  taken on `finite.any()` must give a non-finite error on the gapped input (R1-4c).
- Memory guard (R1-2), deterministic: (a) cache entries left after `fit_coefficients` at most
  `2τ + 2` (the once-read `e_L`, `e_R`, `e_A`, `q`), where the baseline leaves more than 8x that
  (about `2τ²` entries); the most entries held at once during the loop at most `4τ + 2`; (b) the
  `tracemalloc` peak minus the fixed products' `2τ²` arrays at most `16τ` arrays of `n` floats,
  and the baseline's net peak more than 1.5x the candidate's (relaxed from `10τ` and 2x after the
  implementation review's finding 4: the candidate measured 73 arrays against 80; the entry
  counts are the exact guard).

## J3b longitudinal `weights` plot (D, with an E helper)

**Entry point.** `cleverly.plotting.weights(result, ...)` on a `LongitudinalResult` (every
estimator `node_weights` accepts), with any `regimens=`, `horizon=`, `cause=`, `repeat=`. The
continuous-time survival branch (`plotting/_continuous.py`) is untouched.

**Diagnosis.** The plot builds a full `NodeWeights` per regimen (`plotting/_weights.py:300-303`):
four `(n, T)` arrays (25 bytes per unit and node), filled column by column into C-ordered arrays.
It then reads `item.share_beyond_bounds[node]` inside a loop over nodes (`:379`), and that
property recomputes every node's share on each call, `T²` strided column reads per regimen;
`effective_n` and the follower counts read the same columns again.

**Change.** `longitudinal/weights.py` gains the private `_node_summaries(fit)` and
`_weight_summary(result, ...)`, with private `_NodeSummary` and `_WeightSummary` dataclasses;
`__all__` is unchanged and no API page is added (R1-17): per node, the followers' weights `(obs_weights * clever)[trained_on]`, the share
`mean(cumulative_unbounded[rows, t-1] != cumulative[rows, t-1])`, the Kish size of the same
weights and the follower count, from the same values in the same row order as `NodeWeights` gives
them. Selection and refusals move into one `_resolve` that `node_weights` and `weight_summary`
share, so both refuse identically. The plot reads `_weight_summary`; `node_weights` and
`NodeWeights` are unchanged in output.

**Expected.** Prototype at 300k, T = 6, 3 regimens (fit loaded from a pickle, matplotlib warmed
by one prior call): construction 1.79 to 2.05 s against 1.01 to 1.13 s (about 1.8x), traced peak
of the call 134.2 to 11.2 MiB, SVG bytes and `notes(fig)` identical. What remains: quantiles of
each node's weights and the drawing. A hazard fit's `scored_nodes` builds all T boolean masks at
once, and `_resolve` and `_node_summaries` each call it; that is `n·T` bytes and harmless (R1-7).

**Acceptance cells.** Prepared input: a pickled fit, so the cell times the plot only (the
procedure's prepared-versus-cold rule; the fit's own cost is J2's). One pickle per cell, written
once by the baseline arm before the pilot; its sha256 is recorded in the evidence and checked by
every run (R1-8). In each child, the first call (one regimen) is the cold call, recorded as
descriptive; its figure is closed before the timed call.

- Primary, time: construction (the `weights()` call through its return, after the cold call in
  the same process) at 300k, T = 6, 3 of 7 regimens; lower bound at least `log(1.4)`. Expected 1.8.
- Secondary, memory (deterministic): traced peak of the timed call, one `tracemalloc` run per arm,
  at least 5x lower at 300k.
- Descriptive: 1m, T = 6, 3 pairs, seed 88; 300k, T = 12, 3 pairs, seed 89 (the removed work grows
  with `T²`, R1-14).
- Nonregression: 10k, T = 2, 2 regimens: upper bound at most 1.10 with a 0.05 s floor.

**Witnesses.** Byte equality of PNG and SVG exports (`svg.hashsalt` and `metadata={"Date":
None}` fixed) and of `notes(fig)` between baseline and candidate on: iterated-mean `LTMLE`,
hazard `LTMLE` (the `hazard_clever` nodes), `IPSI` (tilt nodes, no limit line), an `SDR` fit with
a policy node, a modified treatment policy with zero weights (the zero-weight note), observation
weights not all one, cross-fitting repeats (`repeat=2`), a competing-risks `cause=`, one regimen
and three. The bounded fixture (`g_bounds = (0.3, 1)`) has a nonzero share at some node and
shares that differ by node, asserted in the test (R1-6). In the fast suite: every `NodeSummary` field equals the `NodeWeights`-derived value
bitwise on those fits, and `node_weights` returns arrays byte-equal to a verbatim baseline copy
of its body. A mutation control (share read from the wrong column) must fail. Deterministic guard (R1-7):
`plotting.weights` runs on three routes with `node_weights` patched to raise, so the plot builds
no `NodeWeights` and none of its four `(n, T)` arrays. The plot matrix
test (`test_plotting_result_matrix.py`) covers the routes already.

## J3c regimen MSM: assessed, below practical threshold

Plan J3 proposes streaming the weighted cross-products of the stacked live-cell fluctuation.
The stacked arrays a node builds (`longitudinal/msm.py:690-760`: initial, outcome, design `C·n·p`,
weights, mask) are what streaming would remove. At 300k, T = 6, C = 7 the fit's peak exceeds what
it retains by 221 MiB at p = 2 and 369 MiB at p = 6, against 1,505 and 1,646 MiB retained, about
13 to 18% of the peak at most, and less than that is the stacked copy (the rest is the recursion's
own per-node temporaries). The retained memory is the result's per-cell `SequentialStep` arrays,
the same retention as any iterated-mean fit, which J2 owns. Streaming the solve would also change
the Newton summation order of the shared `solve_fluctuation` (not bitwise; a replay of the MSM
studies under plan 2.4). The stacked design alone is `C·n·p·8` bytes, 16 MiB per term at 300k
rows and C = 7 (32 and 96 MiB at p = 2 and 6); at today's retention it would reach 20% of the peak
only near p = 20 (R1-15). Recorded as assessed; no change. Reopen if J2 removes the step retention
and the stacked copy becomes the peak.

## J3d learned rules and `LearnedRegimen` (E, bitwise)

**Entry point.** `LTMLE(regimens=LearnedRegimen(), ...).fit(...)` (two binary treatment nodes,
end-of-study outcome, at least two outer folds) and the `CausalStudy` route. Files:
`longitudinal/learned.py`, the learned branch of `longitudinal/estimator.py` (`_fit_draw`).

**Diagnosis.** `learn_fold_rules` returns, per fold, three `(n, 2)` float64 arrays: the arm
codes, the blips at them and the second-node blips under each first-node arm (`learned.py:826-855`).
The estimator holds that `LearnedRules` from before the mechanism fit to the end of the fit
(`estimator.py:7221-7234`, `:7363-7375`, `:7474-7475`): 458 MiB at 1m, V = 10. The record is built
last and stacks every fold's codes and blips as float (`learned.py:1141-1142`) before casting the
codes to int8, which makes it the fit's peak (+406 MiB). The second-node blips are read by no
estimator code, only by witnesses on `learn_fold_rules`' return.

**Change.**

1. Arm codes are int8 from the fold's return (`0`/`1` exactly, so the conversion is lossless);
   `stitched()` and the per-fold plans read them as float through the existing `with_assignment`
   calls, one fold at a time.
2. The estimator builds `learned_regimen_record` right after learning, from the same data, plan
   label, masks and rules (no input it reads changes later in the fit; checked in implementation
   and pinned by the witness below), stacks the int8 codes directly and the blips once (that stack
   is the record's `fold_blips`), and then keeps only the fold codes and the split for the
   recursion. `learn_fold_rules` still returns the second-node blips for its witnesses.
   `learned_regimen_record` keeps `.astype(np.int8, copy=False)` on the stacked codes, because two
   tests and the registered study law supply float codes (R1-10); the `LearnedRules` docstring
   says int8.

**Expected.** At 1m, V = 10: the learning phase's own accumulation shrinks by 14 MiB per fold,
`LearnedRules` held through the recursion falls from 458 MiB to 20 MiB of codes beside the
record's 153 MiB of blips (19 MiB of codes; 13.4 MiB per fold saved, R1-16), and the record no
longer peaks. Estimated whole-fit traced peak about 950 against 1,349 MiB. Peak RSS can fall less
than the traced peak, because glibc serves 16 MB arrays from the heap once its mmap threshold has
risen; the pilot shows how much (R1-11). No time change expected. A later step could skip the
second-node blips on the estimator path (about 137 MiB at the last fold), not taken here.

**Acceptance cells.** Fixture: the probe's learned call (`make_longitudinal`, two nodes, explicit
learners), `n_folds = 10`.

- Primary, memory: whole-process peak RSS (polled) at 1m, V = 10, paired; lower bound of the mean
  paired log ratio at least `log(1.2)`. Expected about 1.3 (one run per arm: 1,587 to 1,200 MiB
  maxrss). `ru_maxrss` at the fit end marker is reported beside it.
- Time, on the primary's pairs (R1-11): upper bound of candidate over baseline at most 1.15 (plan
  2.2 memory-focused limit).
- Secondary, memory (deterministic, R1-11): whole-fit traced peak, one `tracemalloc` run per arm
  at 1m, candidate at least 1.25x lower. Expected about 1.4.
- Bounded, 100k, V = 10 (R1-11): time upper bound at most 1.15, its own 5-pair pilot (seed 77) and
  acceptance (seed 97), sized by the nonregression rule.
- Descriptive: 1m, V = 3, 3 pairs, seed 90.
- Nonregression: 10k, V = 10: time upper bound at most 1.10 (0.05 s floor), incremental RSS at
  most 1.05 (20 MiB floor).

**Witnesses.** Bitwise: every estimate's psi, variance and influence curve; the record's
`fold_rules` (bytes and dtype int8), `fold_blips`, `fold_sizes` and every `LearnedRegimenNode`
field; the fit's stitched assignment; the warnings list; on fits with censoring after the first
node (nan blips, uncensored mask), tied blips (the lower arm), and `n_jobs = 2`. Two degenerate
folds are separate fixtures (R1-12): a fold whose rule treats nobody (share 0) and a fold with no
held row at risk at node 2 under its own rule (empty `treated`, share NaN), each compared with the
verbatim baseline record. The existing witnesses on `LearnedRules` keep passing with the
int8 codes (`tests/unit/test_longitudinal_learned_regimen.py`). Deterministic guard (R1-9): spies
on `learn_fold_rules`, `learned_regimen_record` and `fit_learned_regimen` assert that the rules
the recursion receives hold the same int8 code tuple and no blips or second-node blips, and that
the record was built before the recursion started (the baseline fails all three).

## Counts, harness, budgets

Counts as part A and K6: per acceptance, bounded or nonregression cell a 5-pair pilot, n from the
plan 2.2 rule (at least 7, REVISE above 30), pilot pairs not counted. Harness (R1-13), adapted from
J1's, in `evidence/<date>/`: `drive.py` (pairs, polling), `child.py` (one case per fresh
subprocess), `stats.py` (paired summaries).

- **Isolation.** Each arm runs from its own worktree, never the shared main checkout: baseline
  detached at the baseline commit, each candidate on its part branch. `PYTHONPATH=<arm
  worktree>/src`; each record writes `cleverly.__file__` and the worktree's HEAD; a run importing
  outside its worktree exits 3 (refused). Sentinels, recorded for both arms in `sentinels-all.json`
  with each worktree's HEAD before the pilot: J3a the code hash of `fit_coefficients` and `_bin`,
  J3b the sha256 of the sources of `plotting/_weights.py` and `longitudinal/weights.py` (the
  `weights` function's own code does not change), J3d of `learned_regimen_record`. A run counts only if the two
  arms' hashes differ, its hash equals its arm's and its HEAD equals its arm's declared commit.
- **Stages.** Flushed JSON start and end markers: `import`, then `fit` (J3a, J3d) or `cold` and
  `construct` (J3b); the end marker carries the stage's seconds, `ru_maxrss` and, in trace runs,
  the traced statistic.
- **Order and slots.** Pairs run whole and in sequence within a cell, arm order per pair from a
  generator seeded by the cell's seed; every attempt, failure and retry is kept. At most two cells
  run at once, each pinned to its own core with `taskset`, so the two arms of a pair never overlap.
- **Budgets.** Wall per child: 300 s at 100k and below, 900 s at 300k, 1,800 s at 1m, 2,700 s for
  any `tracemalloc` run. Termination reason: completed, refused, timed out (with the last stage
  started), memory-guarded or failed; a budget stop is censored.
- **Memory.** The parent polls the child's process-tree RSS with `psutil` every 20 ms (interval
  and sample count recorded; fewer than 3 samples in a stage is reported as under-sampled) and
  kills the tree above 12 GiB (16 GiB machine, no `RLIMIT_AS`). Primary: whole-process peak RSS
  (polled). Beside it: `ru_maxrss` at the stage end and incremental stage RSS (polled peak during
  the stage minus the child's RSS at its start marker). `tracemalloc` only in separate runs.
- **Seeds.** Pilots 71 (J3a), 73 (J3b), 75 (J3d); nonregression pilots 72, 74, 76; acceptance 81,
  83, 85 and nonregression 82, 84, 86 in the same order; J3a's bounded 100k cell pilot 70 and
  acceptance 80; J3d's bounded 100k cell 77 and 97; descriptive cells 87 to 90 as named above.
  Deterministic `tracemalloc` runs draw no arm order (one run per arm, baseline first).
- Cells over 90 minutes in total go to a Sonnet runner thread with a mechanical brief; the rest run
  in this thread.

## Pilots and counts (rev 3)

Five pairs per cell at the heads the sentinels record (J3a `51635a3`, J3b `e737bd8`, J3d
`811fa17`, baseline `70ccd44`), every pair bitwise and isolated. n from the plan 2.2 rule.

| cell | pilot ratio | sd log | n |
| --- | ---: | ---: | ---: |
| J3a 300k T = 6, time (base/cand, threshold 1.05) | 1.120 | 0.037 | 15 |
| J3a 100k T = 6, time (cand/base, bound 1.00) | 0.886 | 0.030 | 7 |
| J3a 10k T = 6, time (cand/base, limit 1.10) | 0.911 | 0.094 | 12 |
| J3b 300k T = 6, construct (base/cand, threshold 1.4) | 2.748 | 0.092 | 7 |
| J3d 1m V = 10, peak RSS (base/cand, threshold 1.2) | 1.324 | 0.0004 | 7 |
| J3d 1m V = 10, time (cand/base, on the same pairs) | 0.973 | 0.021 | 7 |
| J3d 100k V = 10, time (cand/base, bound 1.15) | 0.981 | 0.034 | 7 |

The single-call 10k pilots of J3b (a 0.15 s call) and J3d (a 0.4 s fit) were centred near zero
but asked for 134 and 103 pairs (sd 0.21 and 0.18). As part F's R1 did for calls of this size,
their stage time is the median of five warm calls in the same subprocess (`--repeats 5`; J3b's
cold call stays first and separate), with the rules and limits unchanged. Re-piloted (seeds 74 and
76, label `pilot-r5`): J3d asks for 24 pairs; J3b asks for 35, and every J3b pilot difference is
under the 0.05 s floor, so J3b runs 7 pairs and is judged by the floor rule as part F reads it:
upper bound at most 1.10, or a mean paired difference below 0.05 s.

## Library and native decision

NumPy only (`bincount`, `take`); no new dependency.

## Study impact

None. Every subpart is bitwise in what any registered study reads; the survival DR-TMLE,
learned-regimen and longitudinal studies keep their artifacts.

## Rollback

Each subpart is one PR touching one or two modules; a regression reverts that PR.
