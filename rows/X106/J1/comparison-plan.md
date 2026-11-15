# X106 part J1 comparison plan: SurvivalCTMLE candidate retention

Rev 1, 2026-11-15 (cloud thread "Cut survival C-TMLE candidate retention").

Owner (implementation): that thread. Implementation review: an Opus medium subagent of the same
thread, independent of the implementer's context. Plan: `rows/X106/plan.md` rev 3, section 3.10
J1. Procedure: `external-review/scaling-assessment-2026-11-14/review-procedure.md`. Worked
example followed: `rows/X106/A/`.

Baseline: cleverly-tmle main `b2cc2573` (after part E, #691), re-pinned to the branch point when
the PR opens. Candidate: branch `claude/project-thread-csqt70` (prototype `c8bdbce6`, written
before this review so the profile below could be measured; it is reviewed with this plan and is
not acceptance evidence). Evidence: `rows/X106/J1/evidence/<date>/`. Machine: the assessment's
cloud class (4-core quota, 16 GiB, `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`
at 1), recorded in `environment.json`.

One component, **J1, mode E, bitwise.** Its claim is "proposed optimization" until its acceptance
packet. It changes no fitted number, selection, status, warning or RNG draw, so it regenerates no
study (plan 2.4). It adds two read-only fields to `SurvivalSelection` (the counts the plan asks
for); every field that exists at the baseline is compared bitwise. J1 adds no guard (2.1 G): see
"No guard" below.

## Public entry point and configurations

`cleverly.longitudinal.SurvivalCTMLE(...).fit(LongitudinalData)`, every configuration the
constructor accepts (static arms of a binary baseline treatment, `survival_model="hazard"`,
any horizons, `selection_folds`, `selection_split`, `penalty`, `n_folds`, `g_bounds`,
observation weights). The code changed is the selection layer only,
`src/cleverly/longitudinal/collaborative.py`; the hazard solver (`hazard.py`) is not touched.

## Diagnosed bottleneck (locators at `b2cc2573`)

The assessment measured 100k at 92.2 s and 2,170 MiB, with 300k and 1m budget stops by projection
(about 6,030 and 19,540 MiB; `longitudinal/findings.md`, `source-audit.md`). Re-measured here on
the probe's call (below), threads at 1: 100k fit 81.6 s, whole-process peak RSS 2,215 MiB.
Measured contributors at 100k (diagnostic run, `sizes.py` in the evidence):

| retained object | locator | size at 100k |
| --- | --- | ---: |
| pair-product cache `_Mechanisms._pairs`: every candidate pair any search reached, with `unbounded` and `cumulative`, `L` arrays of `(n, T)` each | `:747`, `:886-922` | 102 pairs, 623 MiB |
| a path's trial positions: `path()` caches every scored `_Position` (state with logits, hazards, survival, incidence; inputs with its own inverse; candidate) until the path returns | `:1143-1171` | about 25 positions per path, 397 solves in the fit |
| finished full-data paths: `run_selection` keeps every position of each `(arm, horizon)` path in `by_arm` until the fit ends, and the full path is alive during that key's fold searches | `:1928-1941` | 6 positions per key |
| the previous fold's path, alive while the next fold searches | `cross_validate`, `:1180-1195` | 6 positions |
| fitted mechanism predictions `_g1`, `_g2` (kept) | `:745-746` | 24 + 98 MiB |

Peak live `_Position` objects in a fit at n = 5,000 (gc count after every fifth solve): 50 at
the baseline.

Time is not the target: 92% of the fit is the hazard targeting solves (`solve_per_horizon`,
`_secant_step`, `_score_parts`; cProfile at 10k in the evidence), the statistical search itself.
J1 does not shorten it.

## Change

1. **No pair-product cache.** `_Mechanisms.candidate` builds the pair from the cached `_g1` and
   `_g2` fits on every call, with the same arithmetic in the same order (the running product,
   then the bound on each prefix). A candidate then lives only as long as the position holding
   it. Cost: one pass over `(n, T, L)` per scored position, against a targeting solve.
2. **Scalar risks for rejected positions.** `path()` keeps every scored risk, and keeps a
   position's arrays only while the path can still read them: the first position, each accepted
   position (the restart start and the returned path), and the best position of the pass in
   progress, taken as `greedy_rule` takes it (`_finite` risk, strict `<`, so the first minimum in
   try order). A finished pass's best that was not accepted is released when the next pass
   starts. Any position the rule asks for that is no longer held is targeted again from the same
   start state, which reproduces it exactly (the solve is a pure function of its candidate, start
   state, horizon and weights); `PathCounts.rebuilt` counts these, and is zero under the shipped
   rule. So ties, restarts and the forced addition keep their order, and a monkeypatched or
   mutated rule still gets correct positions.
3. **Folds first, then the full path, and only the chosen position kept.** `run_selection` runs
   `cross_validate` before the full-data `path`, builds the `SurvivalSelection` fields from the
   path's scalars, and keeps only `path[chosen]` (needed by `_regimen_fit` and
   `assemble_mechanism`). The order moves no number: every fit and solve is a pure function of its
   inputs, the `_g1`/`_g2` caches return the same arrays whichever path fills them, and no
   warning is raised inside the search (solves run with `warn=False`; the two aggregate warnings
   come after the loop with the same counts, the double count for two plans on one arm kept).
4. **The previous fold's path is released** before the next fold's search (`del path`).
5. **Counts (plan J1 "report candidate and target-solve counts").** `SurvivalSelection` gains
   `target_solves` and `candidate_pairs`, tuples with the full-data path first, then each
   selection fold, and its summary prints the solve total. The selector records a `PathCounts`
   per `(label, horizon, branch)`. These are counts of work done, not a pre-fit estimate (part I
   owns previews).

**What remains expensive.** The solve count is unchanged (it is the greedy search: O(p²)
positions per path, times arms, horizons and 1 + `selection_folds` paths). Memory that remains:
the `_g1`/`_g2` prediction caches, O(branches × reached term sets × n·T·L) (122 MiB at 100k with
p = 2, linear in n and growing with p); the live path's accepted positions (at most 2p + 2); the
chosen positions of earlier keys; the initial hazard fit and the data. The `_g1`/`_g2` caches are
kept because they hold logistic fits that every arm and horizon reuses; replacing them with
coefficient caches is a further option recorded as a follow-up, not in J1.

**Prototype measurement (not acceptance, one run each, threads at 1, 100k):** fit 81.6 s
baseline, 82.1 s candidate; peak RSS 2,215 MiB baseline, 809 MiB candidate; estimates, fits and
every baseline selection field bitwise equal (digests in the evidence); peak live positions at
n = 5,000: 50 to 11. A run without thread variables at 1 changed the 100k bits between two
baseline runs (BLAS threading), so every comparison here pins them.

## Mode and library decision

Equivalent implementation, bitwise. NumPy and the standard library only; no new dependency, no
native code. The retention policy is bookkeeping; no maintained library replaces it.

## Harness

`rows/X106/J1/evidence/<date>/run.py`, copied from part A's `child.py`/`drive.py` pattern:

- **Isolation.** One fresh subprocess per case, `PYTHONPATH=<arm worktree>/src`; each record
  writes `cleverly.__file__` and the worktree's `git rev-parse HEAD`, and a run whose import path
  is outside the arm's worktree is refused. Sentinel: the code-object hash of
  `_HazardSelector.path` (part A's recursive `co_code`/`co_consts` hash, no filenames or line
  numbers), recorded for both arms before the pilot; a run is refused unless the two differ and
  the run's equals its arm's. Both arms use one venv from `uv sync --locked --extra all`.
- **Stages.** Flushed JSON start and end markers for `import`, `fixture` (data and
  `LongitudinalData`), `fit`, `digest`. The fit stage is the measured one.
- **Budgets, declared now.** Wall per subprocess: 120 s at 10k, 300 s at 100k, 900 s at 300k,
  2,400 s at 1m (the 1m candidate is projected at about 850 s from linear time). Memory: the
  16 GiB cgroup, no `RLIMIT_AS`; the parent kills the process tree when its RSS passes 12 GiB.
  Termination reason recorded: completed, refused, timed out (with the last start marker),
  memory-guarded, or failed. A budget stop is censored, never a speedup.
- **Memory.** Parent polls the process tree RSS with `psutil` every 20 ms (interval and sample
  count recorded; a stage with fewer than 3 samples is reported as under-sampled). Whole-process
  peak RSS is the primary metric; incremental fit-stage RSS (polled peak during `fit` minus the
  child's RSS at the fit start marker, labelled incremental) is reported beside it.
  `tracemalloc` peaks only in separate runs.
- **Order.** Each pair's arm order is drawn from a recorded per-pair seed; every attempt,
  failure and retry is kept.
- **Digests.** SHA-256 over `result.estimates`, `result.fits`, `result.mechanism` and every
  `SurvivalSelection` field present at the baseline (dataclass fields recursively; arrays by
  dtype, shape and bytes), plus `result.fit_warnings` text. The new count fields are recorded
  separately.

## Fixture (timing cells)

The assessment probe's `survival_ctmle` case exactly: `make_point_survival(n, seed=20261114,
n_times=2)`, `LongitudinalData.from_time_to_event(frame, time='time', event='event',
treatment='A', baseline=['W1','W2'], grid=[1, 2])`, `SurvivalCTMLE({'always': 1, 'never': 0},
outcome_learner=GLM(family='binomial'), n_folds=3, random_state=20261114, simultaneous=False,
horizons=[1, 2], survival_model='hazard', selection_folds=3)`. Two censoring nodes, about 19%
events.

## Cells, counts and limits (fixed now)

Plan 2.2 rules: a 5-pair pilot per acceptance and nonregression cell; pilot pairs set n and do
not count; n from the 2.2 formula against that cell's limit (at least 7, REVISE above 30);
acceptance on the lower 95% bound of the mean paired log ratio (baseline over candidate);
nonregression on the upper 95% bound of candidate over baseline.

| cell | metric | rule |
| --- | --- | --- |
| **primary, 100k** | whole-process peak RSS, baseline over candidate | lower 95% bound at least **1.5** (minimum useful size; the prototype reads 2.7) |
| time, 100k | fit-stage wall, candidate over baseline | upper 95% bound at most **1.15** (memory-component default) |
| small data, 10k | fit-stage wall | upper bound at most 1.10, 0.05 s floor |
| small data, 10k | incremental fit-stage RSS | upper bound at most 1.05, 20 MiB floor |
| capacity, 300k | both arms, 3 descriptive pairs | report time, peak RSS, status; bitwise digests |
| capacity, 1m | candidate 2 runs, baseline 1 attempt | candidate must complete inside 2,400 s and the 12 GiB guard; the baseline is expected to be memory-guarded (projected 19.5 GiB) and is then a censored cell with its bound, not a ratio |

Same-pair digests must be equal at every completed cell, or the component is withdrawn.

## Stress cells (descriptive, bitwise)

Each at both arms, one run per arm, fit-stage time, peak RSS and a `tracemalloc` run, digests
compared:

- **S1 more covariates and nodes:** the timing law with 4 extra independent standard-normal
  baseline columns (`default_rng(20261115)`), p = 6, `n_times=4`, grid 1..4, horizons 1..4,
  n = 10,000 (about 140 s per fit; it is where `_g1`/`_g2` growth in p shows).
- **S2 default selection folds:** the timing law at 10k with `selection_folds=5`.
- **S3 100k tracemalloc:** absolute `tracemalloc` peak of the fit, both arms, to separate the
  Python-heap reduction from allocator retention in RSS.

## Semantics (witnesses)

Public bitwise witnesses, run by the harness at both arms (n = 2,000 to 5,000, fixed seeds), on:

- W1 the timing law (also at 10k and 100k in the cells);
- W2 a law that restarts (`n_steps > 0` on some path; the instrument law of
  `tests/unit/test_survival_ctmle.py`, whose `test_check_10` asserts a restart);
- W3 a tie: a duplicated baseline column, so two g1 moves score identical risks and the first in
  try order wins;
- W4 heavy censoring with a selection fold that holds an all-censored node
  (`_heavy_censoring` of the unit tests) and g2 moves;
- W5 observation weights and a declared `selection_split`;
- W6 `penalty=False`;
- W7 three regimens with two on one arm (`{'a': 1, 'b': 1, 'c': 0}`), which reuses `by_arm` and
  double counts unconverged candidate fits in the warning;
- W8 `n_folds=2` outer cross-fitting;
- W9 a candidate whose logistic fit does not converge (separation), so the aggregate
  `ConvergenceWarning` text is compared.

Fast-suite witnesses (CI, no wall clock), in `tests/unit/test_survival_ctmle.py`:

- **Reference path.** A test-local copy of the baseline `path()` (cache every position) run with
  the same selector; the shipped path's moves, `n_steps`, risks and every array of every returned
  position (state, inputs, candidate) equal it by bytes, on W1-W3 at small n.
- **Retention guard (deterministic).** Weakrefs registered on every `_Position` the selector
  builds; the largest live count during a fit is at most `(2p + 2) + 3` plus one chosen position
  per earlier `(arm, horizon)` key, and the baseline policy (the reference path plugged in)
  exceeds that bound on the same fit. `PathCounts.rebuilt == 0` on every path of the fit.
- **Mutation controls.** (a) The pass-best comparison mutated from `<` to `<=` (keep the last
  minimum): on W3 the fit is still bitwise (rebuild path) but `rebuilt > 0`, so the rebuilt-zero
  assertion fails; the unmutated source compiled the same way passes. (b) The existing
  forced-addition mutant of `greedy_rule` (`test_check_10`) still yields positions equal to the
  reference path under that mutant. (c) Dropping the "folds first" order is not a semantic
  mutation (both orders are bitwise); its control is the live-count bound, which the
  full-path-first order exceeds by the six positions.
- **Counts.** `target_solves` and `candidate_pairs` have `1 + selection_folds` entries; their
  full-data entry equals the number of `position()` calls of the full path (spy) and the distinct
  term pairs it built; a refit from `replay_recipe` reproduces them.

## Study impact

`tests/studies/survival_ctmle.py` (rows G50) evaluates this path. J1 is bitwise, so no study
moves and none is regenerated (plan 2.4). Spot replay as an extra witness: three replicates of
`or15_qcorrect` (r = 0, 1, 2, `draw_scenario` then `fit(..., CTMLE_ARM)`) and one of
`or10_qcorrect_crossfit`, refit in each arm's worktree subprocess; digests equal. Other modules
that import `collaborative` (`tests/unit/test_treatment_covariates_collaborative.py`,
`test_hazard_block_pin.py`, the sweep and plot matrices) run in the targeted tests.

## No guard

J1 adds no allocation preflight. After the cut, the fit's peak is linear in n with no row-sized
object outside the hazard solver's own working set and the cached mechanism predictions; there is
no existing guard on this path to extend; and the 1m cell is expected to fit the machine. If the
1m candidate cell is memory-guarded or the peak grows faster than linearly from 100k to 1m, J1
is REVISE and a 2.1 guard (with `max_memory_bytes=` and its witnesses) is added before
acceptance, under a revised plan.

## Option table

No new option. New result fields `SurvivalSelection.target_solves` and `.candidate_pairs`,
documented in the class docstring; the survival C-TMLE technical-reference page gains one
sentence naming them (prose check and ledger procedure). No refusal, sweep or plot-matrix change.

## Rollback

One module. A regression found after merge reverts the PR; the count fields go with it.
