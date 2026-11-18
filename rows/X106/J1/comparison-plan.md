# X106 part J1 comparison plan: SurvivalCTMLE candidate retention

Rev 3, 2026-11-18. Rev 3 adopts every finding of [design review 2](design-review-2.md) (1 major,
5 minors, 4 nits; cited as R2-n) and the [implementation review](implementation-review.md)'s
major (shared row masks). Rev 2 adopted every finding of [design review 1](design-review.md)
(3 majors, 10 minors, 4 nits); its finding numbers are cited bare. Rev 1 (2026-11-15) and rev 2
are in git history. Design review 2 cleared rev 3 for runs once the owner checked that it adopts
R2-1 as written, without a third full review.

Owner (implementation): cloud thread "Cut survival C-TMLE candidate retention". Implementation
review: an Opus medium subagent of the same thread, independent of the implementer's context
(`implementation-review.md`). Plan: `rows/X106/plan.md` rev 3, section 3.10 J1. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Worked example:
`rows/X106/A/`.

Baseline: cleverly-tmle main `5d34744c` (no change to `collaborative.py` since rev 1's
`b2cc2573`), re-pinned to the branch point when the PR opens. Candidate: branch
`claude/project-thread-csqt70` (`1da5f7dc`). Evidence: `rows/X106/J1/evidence/<date>/`. Machine:
the assessment's cloud class (4-core quota, 16 GiB, `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`,
`MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS`, `NUMEXPR_NUM_THREADS` at 1), in `environment.json`.

One component, **J1, mode E, bitwise.** Claim: "proposed optimization" until its acceptance
packet. It changes no fitted number, selection, status, warning or RNG draw, so it regenerates no
study (plan 2.4). It adds two read-only fields to `SurvivalSelection` and one summary header row
(below, finding 8); everything present at the baseline is compared bitwise. J1 adds no guard
(section "No guard", finding 3).

## Public entry point and configurations

`cleverly.longitudinal.SurvivalCTMLE(...).fit(LongitudinalData)` and `CausalStudy` with
`method="collaborative_tmle"` on a time-to-event design, every configuration the constructor
accepts (static arms of a binary baseline treatment, `survival_model="hazard"`, any horizons,
`selection_folds`, `selection_split`, `penalty`, `n_folds`, `g_bounds`, observation weights).
Only `src/cleverly/longitudinal/collaborative.py` changes; the hazard solver is untouched.

**Dimensions not stressed, and why (13).** Causes: refused (`CAUSES_REFUSAL`). Treatment: only
static arms of one binary baseline treatment exist. Regimens beyond the two arms reuse an arm's
search (`by_arm`), so work scales with arms × horizons, not regimens (W7 shows the reuse). Nodes
and horizons: S1, S1p2 (T = 4) and the wide cell. Covariates: S1 (p = 6) against S1p2 (p = 2) at
equal n and T (R2-1). No cache spans fits, so cold and warm runs coincide.

## Diagnosed bottleneck (locators at the baseline)

The assessment measured 100k at 92.2 s and 2,170 MiB, with 300k and 1m budget stops by projection
(about 6,030 and 19,540 MiB; `longitudinal/findings.md`). Re-measured on the probe's call, threads
at 1: 100k fit 81.6 s, peak RSS 2,215 MiB (`evidence/2026-11-15-profile/`).

| retained object | locator | size |
| --- | --- | ---: |
| pair-product cache `_Mechanisms._pairs` (every reached pair's `unbounded` and `cumulative`) | `:747`, `:886-922` | 102 pairs, 623 MiB at 100k |
| row predictions `_g1`, `_g2`, one `(n, L)` or `(n, T, L)` array per branch and reached term set | `:745-746`, `:776-847` | 24 + 98 MiB at 100k, p = 2; O((1 + selection_folds) × (p + 1)(p + 2)/2 × n·T·L), about 19 GB at p = 30, T = 4, 100k (3) |
| a path's trial positions, cached until the path returns | `:1143-1171` | about 25 per path at p = 2 |
| finished full-data paths in `by_arm`, and each full path alive during that key's fold searches | `:1928-1941` | 2p + 2 positions per key |
| the previous fold's path, alive during the next fold's search | `:1180-1195` | 2p + 2 positions |

Peak live `_Position` objects: 50 (timing law, n = 3,000), 115 (instrument law), 141 (heavy
censoring law) at the baseline (design review's weakref count). S1 (p = 6, T = 4, 10k): 138.7 s,
4,561 MiB peak.

Time is not the target: 92% of the fit is the hazard targeting solves (cProfile at 10k), the
statistical search itself, which J1 does not shorten.

## Change

1. **Fits, not predictions, are cached.** `_Mechanisms` caches per branch and term set the
   logistic fits (`_TreatmentFits`, `_RetentionFits`: coefficients, the predicted-row mask, the
   held nodes) and predicts rows on each `treatment()` / `retention()` call with the same
   `_predict` and design calls in the same order, held all-censored nodes first. No pair cache:
   `candidate()` builds the products from fresh predictions each call. A candidate lives only as
   long as the position holding it. Cost: one pass of predictions over `(n, T, L)` per scored
   position, against a targeting solve.
2. **Positions visited as the rule accepts them.** `path()` keeps every scored risk and a
   position's arrays only while the search can still read them: the latest accepted position
   (the first position before any move; its state is the start of a restart) and the best of
   the pass in progress. The pass best follows the rule exactly: both map risks through `_finite`
   and the rule's `np.argmin` takes the first minimum, so the retention replaces its incumbent
   only on a strict `<` (17). Each path position goes to `visit(index, position)` in order as soon
   as the rule accepts it and is then released unless `visit` keeps it; without `visit`, `path()`
   keeps and returns all positions, as before. A position the rule accepts after its arrays went
   (any rule other than the shipped one) is targeted again from the current pass's start, which
   reproduces it exactly; `_PathCounts.rebuilt` counts these and is zero under the shipped rule.
   Explicit checks (a `RuntimeError`, not a bare `assert`, so `python -O` keeps them) refuse a
   visited sequence other than the rule's path in order, a build outside the current pass, and
   an accepted key that was never scored (14).
3. **Folds first, chosen position only.** `run_selection` runs `cross_validate` (each fold's
   positions scored on its test rows from `visit`, no fold path kept) before the full path, then
   runs the full path with a `visit` that records each position's scalars (`_PathRow`) and keeps
   only `path[chosen]` for `_regimen_fit` and `assemble_mechanism`. Order moves no number: every
   fit and solve is a pure function of its inputs, the fit caches separate branches, and no warning
   is raised inside the search; the two aggregate warnings follow the loop with the same counts
   (the double count for two plans on one arm kept). When every cross-validated risk is non-finite
   the same `LongitudinalError` is raised without running the full path.
4. **Counts.** `SurvivalSelection.target_solves` and `.candidate_pairs`: tuples, full-data path
   first, then each selection fold. `selector.counts[(label, horizon, branch)]` holds a
   `_PathCounts`; a missing entry raises a `RuntimeError` naming it rather than shortening the
   tuple (11). The
   summary header gains one row, `Solves: <total>, <full> on full data` (8). Counts of work done;
   part I owns previews.

**What remains.** The solve count (the greedy search: O(p²) positions per path, times arms,
horizons and 1 + `selection_folds` paths). Live positions: at most 4 + k, independent of p
(latest accepted, pass best, the one being built, the full path's chosen position, and k chosen
positions of finished `(arm, horizon)` keys, k < arms × H for H horizons), plus one start state
per pass; measured at the bound, 7, 9 and 11 at H = 2, 3, 4 (R2-2). Each position holds about
nine `(n, T, L)` arrays, so retained positions are O((4 + arms·H) · n·T·L): linear in n,
quadratic in T when H = T. The chosen positions of every `(arm, horizon)` stay because a later
regimen on the same arm reuses its arm's search and fits from them; only the diagnostic
horizon's candidates feed `assemble_mechanism`, so reordering the loop could cut k to arms − 1,
a follow-up outside J1. `_g2_design` also builds a transient O(n·p) design per node and level,
the size of the data. The fit caches are O(branches × term sets ×
(p + T)) floats plus one fit mask and one predicted-row mask per branch split, made once per
branch, read-only, and shared by every term set's fits (implementation review major 1). The initial hazard fit and the data.

**Prototype numbers (not acceptance; one run per arm).** 100k at `461c20af`: fit 86.6 s against
81.6 s, peak 737 MiB against 2,215 MiB, digests equal. S1 at `461c20af`: 142.4 s against 138.7 s,
439 MiB against 4,561 MiB, digests equal. Live positions at n = 5,000: 50 to 11 (rev 1 prototype),
bounded by 4 + k at the head (fast-suite guard). The unpinned-thread run changed 100k bits between
two baseline runs, so every comparison pins the thread variables.

## Mode and library decision

Equivalent implementation, bitwise. NumPy and the standard library; no dependency, no native code.

## Harness

`evidence/2026-11-15/`: `child.py` (one case per fresh subprocess), `drive.py` (pairs, polling),
`stats.py` (paired summaries), `witnesses.py` (W laws), `replay.py` (study keys). Part A's pattern:

- **Isolation.** `PYTHONPATH=<arm worktree>/src`; each record writes `cleverly.__file__` and the
  worktree's `git rev-parse HEAD`; a run importing outside its worktree is refused (exit 3).
  Sentinel: part A's recursive code hash of `_HazardSelector.path`, recorded for both arms in
  `sentinels.json` before the pilot with each worktree's HEAD; a run is refused unless the two
  hashes differ, its hash equals its arm's and its worktree HEAD equals its arm's declared commit
  (R2-4).
- **Stages.** Flushed JSON start and end markers for `import`, `fixture`, `fit`, `digest`.
- **Budgets (R2-3).** Wall per subprocess: 300 s below 10k and for witnesses, 120 s for the
  timing law at 10k, 300 s at 100k, 900 s at 300k, 2,400 s at 1m; 600 s for S1, S1p2 and S2 at
  10k; 1,800 s for every `tracemalloc` run; 3,600 s for the wide cell. The brief passes the last
  three as `--budget`. Memory: 16 GiB cgroup, no
  `RLIMIT_AS`; the parent kills the tree above 12 GiB. Termination reason: completed, refused,
  timed out (last start marker), memory-guarded, or failed. A budget stop is censored.
- **Memory.** Parent polls the process-tree RSS with `psutil` every 20 ms (interval and samples
  recorded; fewer than 3 samples in a stage is reported as under-sampled). Primary: whole-process
  peak RSS (polled). Beside it: the child's kernel high-water `ru_maxrss` at the fit end marker
  (10), and incremental fit-stage RSS (polled peak during `fit` minus the child's RSS at the fit
  start marker, labelled incremental). `tracemalloc` only in separate runs.
- **Order.** Per-pair arm order from a recorded seed; every attempt, failure and retry kept.
- **Digest (7).** SHA-256 with no depth cutoff that refuses an object with no data form, over
  `estimates`, `fits`, `selection` (every baseline field), `mechanism`, `fit_warnings`,
  `inference_status`, `identified_effect`, `fitted_method`, the result's `summary()` text, each
  record's `summary()` text with `target_solves=()` (so without the new row), and the warnings
  caught during the fit. The new count fields and the sorted warning texts (`warning_texts`,
  R2-5) are recorded separately.
- **Paired summaries.** `stats.py` prints `ratio` (the direction, `baseline/candidate` or
  `candidate/baseline`) beside `ratio_geomean` (R2-6). `pscale.py` computes the p and wide gates
  below from `results.jsonl`.

## Fixture (timing cells)

The assessment probe's `survival_ctmle` case: `make_point_survival(n, seed=20261114, n_times=2)`,
`from_time_to_event(..., baseline=['W1','W2'], grid=[1, 2])`, `SurvivalCTMLE({'always': 1,
'never': 0}, outcome_learner=GLM(family='binomial'), n_folds=3, random_state=20261114,
simultaneous=False, horizons=[1, 2], survival_model='hazard', selection_folds=3)`.

## Cells, counts and limits (fixed now)

Plan 2.2 rules: 5-pair pilot per cell; pilot pairs set n and do not count; n from the 2.2 formula
against the cell's limit (at least 7, REVISE above 30); acceptance on the lower 95% bound of the
mean paired log ratio (baseline over candidate); nonregression on the upper 95% bound of
candidate over baseline. The 100k memory and time cells share one pilot and one set of pairs, n
being the larger of the two formulas (9).

| cell | metric | rule |
| --- | --- | --- |
| **primary, 100k** | whole-process peak RSS, baseline over candidate | lower 95% bound at least **1.5** |
| time, 100k | fit-stage wall, candidate over baseline | upper 95% bound at most **1.15** |
| small data, 10k | fit-stage wall | upper bound at most 1.10, 0.05 s floor |
| small data, 10k | incremental fit-stage RSS | upper bound at most 1.05, 20 MiB floor |
| capacity, 300k | both arms, 3 descriptive pairs | time, peak RSS, status, digests |
| capacity, 1m | candidate 2 runs, baseline 1 attempt | candidate completes inside 2,400 s and 12 GiB; the baseline (projected 19.5 GiB) is expected memory-guarded and is then censored with its bound |
| **p growth, 10k, T = 4** (R2-1) | candidate incremental fit-stage RSS, S1 (p = 6) over S1p2 (p = 2), 3 pairs of each, medians | at most **1.25**, or a difference of at most 20 MiB; the baseline's values recorded beside it |
| **wide, 50k, p = 6, T = 4** (3, R2-1) | S1's law at 50k, both arms, 1 pair; incremental fit-stage RSS | candidate completes inside 3,600 s and 12 GiB with incremental fit RSS at most 5 × its median S1 10k incremental fit RSS + 20 MiB (linear in n, fixed import and fixture cost excluded); baseline status recorded (censored if guarded) |

The time limits cover the probe's p = 2. Every candidate build re-predicts g1 and g2 at a cost
proportional to p, so S1's, S1p2's and the wide cell's time ratios are reported descriptively
beside them (R2-8).

Same-pair digests must be equal at every completed cell, or the component is withdrawn.

## Stress cells (descriptive, bitwise)

Both arms, one run each, with a separate `tracemalloc` run: **S1** p = 6, T = 4, 10k (adds 4
independent normal columns from `default_rng(20261115)`, grid and horizons 1..4; its untraced runs
are the p-growth cell's three pairs, beside **S1p2**, the same law without the added columns); **S2** the
timing law at 10k with `selection_folds=5`; **S3** 100k `tracemalloc` peak.

## Semantics (witnesses)

Public bitwise witnesses, both arms, n = 3,000 (`witnesses.py`):

- W1 the timing law. Natural exact ties: at horizon 1 every g2 move scores bitwise the same risk
  (`('always', 1)` repeats 1050.4866693898234), each forced in after a restart (1).
- W2 the instrument law of the unit tests (restarts up to `n_steps` 7, exact ties at horizon 1).
- W3c a coarsened-risk variant of W2 (loss rounded to tens, penalty to units, both arms patched
  alike): many ties; descriptive.
- W4 the heavy-censoring law (3 nodes, g2 moves). It holds no all-censored node (4); that branch
  is covered by the fast-suite reference-mechanism test with a crafted training mask.
- W5 observation weights and a declared `selection_split` (4 folds).
- W6 `penalty=False`.
- W7 W9's separation law with `{'a1': 1, 'b1': 1, 'a0': 0}`: nonzero unconverged-fit count,
  double counted for the reused arm (2). The warning texts are in the digest at both arms and
  recorded in `warning_texts` (R2-5); the packet reads W7's aggregate `ConvergenceWarning` count
  beside W9's two-regimen count, which must be nonzero and smaller.
- W8 `n_folds=2`.
- W9 a near-separation law (g1 coefficient 40): unconverged candidate fits and the aggregate
  `ConvergenceWarning`.

Fast suite (`tests/unit/test_survival_ctmle_retention.py`, 14 tests, about 30 s on 8 workers
together with `test_survival_ctmle.py`):

- **Reference path.** A test-local copy of the baseline `path()` (caches every position); the
  shipped path's moves, `n_steps`, loss, penalty, clipped, record convergence and every array of
  every position (state, inputs, candidate) equal it by bytes, at horizons 1 and 2 on the full
  data and on a selection fold. `rebuilt == 0`. The law has an exact tie and a restart (asserted).
- **Mutation (a):** the pass-best comparison `<` mutated to `<=`; the path still equals the
  reference (rebuilds) but `rebuilt > 0`; the unmutated source compiled the same way gives 0 (1).
  The witness law has several moves of one pass tied at that pass's minimum (asserted).
- **Mutation (rule, 6):** `greedy_rule` sending ties to the last minimum; shipped and reference
  paths equal by bytes, `rebuilt > 0`, and at least one rebuilt key has `n_steps > 0`.
- **Retention guard (5).** Weakrefs on every built position; across `run_selection` at horizons
  1 and 2 the largest live count is at most 4 + (keys − 1), the derivation above; the
  reference-path policy exceeds twice that bound on the same fit. `rebuilt == 0` on every path.
- **Fit caches.** Every cached entry holds one row-sized member, a read-only boolean mask, and
  across every term set of a branch there are exactly as many distinct masks as the branch has
  splits (full data and a selection fold); no `_pairs`.
- **Reference mechanisms.** Test-local copies of the baseline `treatment()` and `retention()`
  (which cached predictions); shipped outputs equal them by bytes for several term sets on the
  full branch, a selection fold and a crafted training mask whose rows at risk at the last node
  are all censored, which must produce an all-censored held node (4); repeated with the
  `evaluate_at_observed` hook on.
- **Counts.** The full entry equals the spy's `position()` calls and distinct term pairs; tuple
  lengths are `1 + n_folds`; the summary's `Solves` fact; a missing path count raises with its
  key; and `test_check_10_the_fit_is_deterministic_and_round_trips` (one added assertion pair)
  checks two fits give equal counts.
- **Double count.** On the separation law, the unconverged-fit count with three regimens on two
  arms exceeds the two-regimen count, both nonzero (2).

The existing 68 tests of `test_survival_ctmle.py` pass, one with the count assertions added, including the scripted rule,
the `greedy_rule` spy and forced-addition mutant, the score monkeypatch (check 4) and the poisoned
cross-validated risk.

## Study impact

`tests/studies/survival_ctmle.py` (rows G50) evaluates this path. Bitwise, so no study moves and
none is regenerated (plan 2.4). Spot replay, each key refit in each arm's worktree, digests equal
(12), the replay digest covering `estimates`, `fits`, `selection` and the warnings
(`child_hash.py`), which are the study's outputs (R2-10): `or15_qcorrect` r = 0, 1, 2; `or10_qcorrect_crossfit` r = 0; and the reported cells
`or15_qcorrect_glower`, `or15_binarized`, `s2_or15_qcorrect` r = 0 (drawn from their reported
streams).

## No guard (3)

Rev 1 argued linearity in n alone, which the review showed false for p and T: the kept prediction
caches grew as folds × p² × n·T. J1 now removes that growth instead of guarding it (change 1):
the caches hold fits, and the live positions are bounded independently of p (change 2). The peak
is then about (4 + k) × 9 × n·T·L × 8 bytes plus the initial hazard fit and the data, linear in n
and in T, constant in p apart from the solver's own working set and the transient O(n·p) design (R2-2). There is no existing guard on
this path, and plan 3.10 assigns the part-J guards to J2. If the 1m or the wide cell is
memory-guarded, the wide cell exceeds its linear limit, or the p-growth cell fails (R2-1), J1 is
REVISE and a 2.1
guard with `max_memory_bytes=` and its witnesses is added under a rev 3.

## Campaign and routing (9)

About 2.5 h on the cloud class: 100k pilot and pairs (about 12 pairs × 170 s, 35 min), 10k cells
(10 min), 300k (25 min), 1m (40 min), wide cell (one pair, about 25 min), p-growth pairs (about
25 min), S1 to S3 with `tracemalloc` (25 min), witnesses and replay (10 min). Over plan 2.2's 90 minutes, so it goes to a
run-only runner thread (Sonnet medium, foreground polling, resumable per cell) under a brief in
`rows/X106/J1/runner-brief.md`. The runner writes `environment.json` (package
versions, thread variables, `nproc --all`, memory, both commits and the sentinels, R2-9).
Results go to `evidence/2026-11-15/results/` on a runner branch; this thread reads them and writes
the acceptance packet.

## Option table

No new option. New result fields `SurvivalSelection.target_solves` and `.candidate_pairs`
(class docstring) and the summary row `Solves`, documented by two sentences, the second saying
that regimens on one arm report their shared search's counts (R2-7), in
`docs/technical-reference/collaborative-tmle.md` (prose check and ledger procedure). No refusal,
sweep or plot-matrix change.

## Rollback

One module and one test file. A regression found after merge reverts the PR.
