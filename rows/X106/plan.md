# X106 plan: scaling and efficiency work from the 2026-11-14 assessment

Rev 3, 2026-11-14 (cloud thread "Implement plans PR 646 next"). Rev 3 adopts every finding of
[plan review 2](plan-review-2.md) (R1 to R9, N3, N4); rev 2 adopted every finding of
[plan review 1](plan-review.md) (amend then implement: 2 blockers, 12 majors, 8 minors, 2 nits);
the finding ids are cited where each change lands.

Eric 2026-11-14 18:58Z: once 0.2.6 is on PyPI, this work is the top priority, ahead of every row
not already in flight (TRACKER "Scaling work first after 0.2.6").

Sources, which this plan does not repeat:

- the assessment, [`external-review/scaling-assessment-2026-11-14.md`](../../external-review/scaling-assessment-2026-11-14.md)
  (plans #645), with its evidence directory, the [native-speedup audit](../../external-review/scaling-assessment-2026-11-14/native-speedups.md),
  the [cross-cutting audit](../../external-review/scaling-assessment-2026-11-14/cross-cutting-audit.md),
  the [longitudinal source audit](../../external-review/scaling-assessment-2026-11-14/longitudinal/source-audit.md),
  the [refuter inventory](../../external-review/scaling-assessment-2026-11-14/refuters/inventory.md) and
  the [plot inventory](../../external-review/scaling-assessment-2026-11-14/plots/inventory.md);
- the [review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
  (plans #646), which every part below follows. Its terms (assessed bottleneck, accepted
  optimization, equivalent implementation, display-only, changed analysis, READY/REVISE/BLOCKED,
  acceptance packet) are used as it defines them.

Source locators below are the assessment's, at `619ce112`. Each part re-locates them at its own
baseline revision; main has moved (`git diff --stat 619ce112 origin/main -- src` touches five
files, none of the locators of parts A and B).

## 1. Scope

### 1.1 In scope

Every recommendation of the assessment's "Recommended efficiency work" section, of its
per-component estimator, refutation and plot tables, and of the native-speedup audit, for the
TMLE-family estimators, their assessments and the plots. Each one sits in a part of section 3 or
in 1.2 with a reason; section 3.13 maps the items review 1 found unplaced (M9).

### 1.2 Out of scope, and why

- **Efficiency work on non-TMLE estimators.** `SequentialGComputation`, `SequentialIPW`,
  `ParametricGFormula` and `StructuralNestedMean` get no optimization part. Eric's 2026-11-14
  decision (guide/decisions.md) bars new work that extends a non-TMLE estimator unless a TMLE row
  needs it. Their measured 1m fits already complete (longitudinal findings table). Shared code
  they also call (history designs, validation) improves for them as a side effect, and their
  tests must stay green.
- **Changing defaults to cheaper analyses.** Fewer learners, trees, folds, draws, bins, or
  Gaussian instead of Mammen multipliers are analysis changes, not optimizations (assessment,
  "Shared costs"). No part changes a default learner, fold count, draw count, bin rule or time
  grid. Project rule: never pick a cheaper option that gives poorer results.
- **Bespoke C++ or Rust.** No part adds a native extension. Part K is the only place one might
  be considered, and only through the procedure's gate after its library candidate fails.
- **Renderer-only plot items with no row scaling**: `confounding` panels or display resolution
  and `forest` pagination are display layout choices on small prepared inputs (plot table: "no
  subject-row fix is needed"). They are left to a user request. `forest`'s full-summary build for
  its question label is in part F (F4).
- **A global "big data" flag.** Display limits and sampled analyses are separate options on the
  calls they affect (assessment, "Sample limits should say what they limit").

## 2. Shared method for every part

### 2.1 Modes

Each component is declared as one of:

- **E, equivalent implementation.** Public results must match the baseline. Default tolerance:
  bitwise for integer outputs, statuses, refusals, selections and RNG-consuming draws; `1e-12`
  relative (with an absolute floor of `1e-14` times the scale of the quantity) for floats whose
  summation order changes. A component that cannot keep same-seed equality declares
  distributional equivalence instead and says why, before implementation.
  **Floats that feed a comparison (M1).** For every float that feeds an exact comparison (a
  selection `risk == risk.min()`, a KKT acceptance, a finding threshold such as `auc > 0.9`, a
  greedy choice), the comparison plan either (a) keeps that arithmetic bitwise, which is the
  preferred route (A3a does so by vectorizing the same accumulation order), or (b) declares a
  "decision-equivalent except within δ of a threshold" contract, with a witness that counts the
  decisions within δ on its fixtures and the replay of 2.4. A witness on a few fixtures never
  certifies bitwise decisions on all data.
- **D, display-only.** Every computed estimate, band, moment, warning and label is unchanged.
  Only drawn artists and exported bytes change, and the default (`None`) draws what it draws
  today.
- **A, changed analysis or inference.** A new opt-in option whose result describes a different
  analysis. It needs its own support decision and registered evidence under guide/studies.md. A
  performance comparison never grants it support.
- **G, guard (M2).** An allocation preflight that refuses an infeasible request before
  allocating, defined as:
  - default budget `utils.memory.available_memory()`, and no check where it returns `None`
    (the convention of `learners/density.py:177`), so the guard refuses only what could not have
    fit on this machine;
  - `max_memory_bytes=` on every guard (B2, C1, D3, J), `None` meaning that default and an
    explicit value overriding it in both directions;
  - the refusal names the predicted bytes, the budget and the override argument;
  - the refusal raises the error class the package already uses for resource refusals
    (`MethodConfigurationError`, as `learners/density.py:211-216`, or `DataError`, as dose
    response) and names no roadmap id, because a guard is a permanent part of the method, not a
    gap (R3). Part B may instead add a resource code to `RefusalReason` with its
    `test_refusal_codes.py` registration and an alternative that names `max_memory_bytes=`;
    later guards then reuse it;
  - **existing guards (R2).** A part that extends a guard already shipped (dose response's fixed
    4 GiB `NODE_MEMORY_BUDGET` with `DataError`; the hazard path's fixed 2 GiB `PATH_PEAK_LIMIT`
    with `API_REDIRECTION`, `longitudinal/hazard.py:1876-1926, 2122-2136`) keeps that guard's
    budget, code and message and adds only `max_memory_bytes=`, unless its comparison plan moves
    it to the available-memory default and lists every request whose outcome changes;
  - each G part lists the registered cells on its path with the predicted bytes per worker at the
    study's declared `--jobs`, and shows they sit below the machine's per-worker share;
  - a guard refuses only when its prediction exceeds the budget. The prediction may exceed the
    true peak by up to the declared factor k, and `available_memory()` is a point-in-time
    reading, so a request that would just fit can refuse; `max_memory_bytes=` is the escape and
    the message says so (R7). No guard refuses a fixture or registered cell that completes today
    under the existing checks; D3 therefore lands only with D2's tiling and counts only buffers
    that coexist after tiling.
  - **One facade-level override, last.** Each guard first takes `max_memory_bytes=` on its own
    estimator or producer; the `CausalStudy` facade guards at the default budget and its refusal
    names the direct call. Once the B, C1, D3 and J2 guards exist, the last of those PRs adds one
    shared facade-level `max_memory_bytes` that every guarded path honours and every other path
    refuses explicitly (decided 2026-11-14 on C1's design review).
  - **Witnesses (M3)** for every preflight: at small n, predicted bytes are at least the
    `tracemalloc` peak of the guarded section and at most k times it (k declared per guard);
    refusal with the budget one byte below the prediction and completion one byte above; a
    mutation control that drops one array from the prediction and must fail the
    "predicted ≥ measured" test.
- **I, information.** A new read-only API that reports planned work and fits nothing (parts G2
  and I). Its counts are nominal upper bounds before fitting where a fit can prune work.

### 2.2 Comparison plans and evidence

- Each part writes `rows/X106/<part>/comparison-plan.md` before any acceptance run, filling every
  field the procedure's "Review the plan before implementation" lists. An Opus medium design
  review (`rows/X106/<part>/design-review.md`) checks it. Plan review of this file does not
  approve any component's comparison plan.
- Evidence goes in `rows/X106/<part>/evidence/<date>/`, with scripts, commands, environment
  record, raw stage records, failures and hashes. The assessment's directory stays immutable;
  parts reuse its scripts by copying them into their own evidence directory.
- Baseline is the cleverly-tmle main commit the part branches from; candidate is the part's
  branch head, each in its own worktree. **Code isolation (B1):** the venv's editable install
  points at the main checkout, so each arm's subprocess sets `PYTHONPATH=<arm worktree>/src` (or
  uses its own venv). Every stage record writes `cleverly.__file__` and that worktree's
  `git rev-parse HEAD`; the harness refuses a run whose imported path is not under the arm's
  worktree. Each comparison also reads back one sentinel that differs between the arms. Both
  arms use the same locked dependencies (`uv sync --locked --extra all`).
- **Machine.** Comparisons run on the cloud machine class the assessment used (4-core quota,
  16 GiB, thread variables at 1), so the baseline numbers are comparable. A comparison that
  needs more than about 90 minutes goes to a run-only runner thread under the study-runner
  rules (Sonnet medium, foreground polling, checkpoints); shorter ones run in the part's thread.
  The local machine is not used for timing, because its load from the study queue is not
  controlled.
- **Default numbers**, which a part's comparison plan may tighten but not loosen without saying
  why before runs:
  - ladder 100k, 300k, 1m where safe, plus a 10k small-data control;
  - a pilot of 5 alternating baseline/candidate pairs at 100k to estimate noise; the acceptance
    count n is the smallest count of at least 7 with
    `t(0.975, n-1) * s_80 / sqrt(n) <= (log(observed pilot ratio) - log(threshold)) / 2`, where
    `s_80` is the upper 80% confidence bound of the pilot SD of paired log ratios. If n exceeds
    30, the verdict is REVISE (redesign the measurement or the claim), never an acceptance at 30
    pairs (M10). If the pilot ratio is at or below the threshold, the formula has no n and the
    claim is REVISE. Pilot pairs set n and do not count toward it (R6);
  - **acceptance**: the lower 95% bound of the mean paired log ratio (baseline over candidate)
    is at least `log(threshold)`;
  - alternating order (ABAB...) in fresh subprocesses, stage markers flushed;
  - small-data nonregression, judged on the upper 95% bound over its own pairs, sized by the
    same formula applied to the 10k pilot SD against the 1.10 limit (at least 7, REVISE above
    30): 10k wall time ratio at most 1.10,
    with a 0.05 s absolute floor; incremental stage RSS (labelled as the procedure requires,
    reported beside whole-process peak, which imports dominate at 10k) ratio at most 1.05 with a
    20 MiB floor;
  - a memory-focused component states its primary peak-RSS reduction and bounds added wall time
    (default at most 1.15 at 100k).
- **CI holds no wall-clock threshold.** Each component adds to the fast suite: the equivalence
  witnesses of 2.3, and where the change is about work or memory, a deterministic guard (a call
  count, an operation count, or a `tracemalloc` peak bound at a small n that the baseline would
  exceed by a wide factor).

### 2.3 Witnesses

The procedure's witness table binds. In addition, by CLAUDE.md, an early exit, mask or guard that
can hide a term gets a deliberate-mutation control: a test that fails when the shortcut fires on
an input where it must not (for A1, a saturated categorical pattern set with `P == q`).

### 2.4 Registered studies

- An E component that keeps bitwise output moves no study and regenerates none.
- An E component that is not bitwise (B2). The fast suite recomputes verdicts from committed
  artifacts and refits nothing, so it cannot gate this. Instead the component:
  1. lists the validation-grid rows whose studies evaluate its path;
  2. declares, before its run, a replay witness per affected study: a fixed set of committed
     replication keys (including every replicate whose selection or status sits near a decision
     threshold), refit at baseline and at candidate under the 2.2 isolation rule
     (`PYTHONPATH=<arm worktree>/src`, `cleverly.__file__` and HEAD recorded per arm, refusal on
     mismatch, sentinel read back) (R1). The shared driver
     (`tests/canonical/regenerate.py:990-1012`) has no key selection, so the replay calls the
     study's own per-key fit function in a subprocess of each arm's worktree over the declared
     keys, or the part adds a key-list option to the shared driver as a test-only change. Keys and
     both arms' rows go in the evidence directory;
  3. requires exact keys, counts, selections and statuses, and the declared float tolerance on
     estimates and SEs (testing-strategy.md "tolerances").
  If the replay holds, the study is result-neutral and is not regenerated. If a discrete decision
  moves, the component either keeps that arithmetic bitwise or regenerates the study under the
  normal rule (testing-strategy.md: a change to targeting or nuisance prediction regenerates
  the rows that evaluate the path). A near-tie flip is an expected effect of reordering, not a
  defect. Replays that take more than 90 minutes go to a runner thread.
- A G component regenerates nothing, provided no registered study's cell exceeds the guard. Each
  G part lists the registered cells near its threshold and shows they stay below it.
- An A component registers its own study (part H).
- A study whose module hashes change only because of these refactors is declared result-neutral
  in `tests/canonical/provenance-revisions.md` only where a container or R-runner hash is gated
  (CLAUDE.md); Python module hashes need nothing.

### 2.5 Acceptance and merge

Each component's acceptance packet (procedure template) goes in `rows/X106/<part>/acceptance.md`
and is linked from the part's implementation review. A part's cleverly-tmle PR opens when every
component in it is READY, or when the not-ready components are split out to a later PR of the
same part. Merge rules are Eric's project instructions (admin merge on green CI after
implementation review and remediation). After merge, the part reruns its 100k public workflow
once on main to confirm the effect (procedure, "After merge").

## 3. Parts

Each part is one cleverly-tmle PR unless it says otherwise. Effort: model per Eric's project
instructions (Opus medium plans, implements and reviews; Sonnet medium runs long comparisons and
replays). Every new option gets a row in its part's option table (M11): families where it
applies, behavior elsewhere (explicit refusal with reason code and roadmap id, per CLAUDE.md, or
documented no effect where the option is display-only and harmless), the matrix or sweep test
that pins it (`test_plotting_result_matrix.py`, `test_sweep_coverage.py`, the capability rows in
`assessment.py` `ASSESSMENT_CAPABILITIES`), and the docs page. Every doc change runs
`python -m tests.prose` and the ledger procedure.

### 3.1 Part A: exact hot-path corrections (E)

Small, independent, source-located. One PR, five component verdicts. Comparison plans re-locate
the Fix-3 consumers of A1 and A3 outputs at their baseline (m8); A1's public-level witness reads
the status after Fix-3 PR 2 if that has merged, not a fixed interval (M8).

| id | component | change | witnesses beyond the procedure's table | deterministic CI guard |
| --- | --- | --- | --- | --- |
| A1 | conditional TMLE / projection constant-cell check (`tmle.py` `_coefficients_on_constant_cells`) | in the contrast branch only, return `frozenset()` before the cell loop when the count of unique positive-weight patterns, counted with the same `np.unique(signature[rows], axis=0)` on `rows = flatnonzero(positive)`, exceeds `terms`. The MSM branch is unchanged (a pattern there can add zero cells, so `P > q` does not imply more cells than terms). No sort-and-slice rewrite: after the exit the loop is `O(n*min(P, q+1))`, which a full sort would not beat for small `q` (M6) | `P < q`, `P == q`, `P == q + 1`; saturated categorical cells with constant and varying arm outcomes; zero weights; missing outcomes; `-0.0` basis entries; a randomized differential test against the baseline function (review 1 ran 3,000 cases, 0 mismatches); mutation control: an exit at `P >= q` must fail a test | lift `constant` to a module-level helper and count its calls: 0 when `P > q` on a 10k continuous modifier (m2) |
| A2 | Cox Breslow event counts (`survival/cox.py:84`) | `times, deaths = np.unique(time[events], return_counts=True)` (the same call already gives `times` at `:81`) | ties, signed zero, one event, all events, no events (the existing refusal) | equality tests only |
| A3a | nuisance-report weighted AUC (`validation/nuisance.py` `_weighted_auc`, `:1309-1338`) | vectorize the tie-block loop with NumPy while keeping the same accumulation order (`cumulative`, `below + 0.5*block`, `np.sum`), so outputs stay bitwise and the `auc > 0.9` findings (`:769, 779`) cannot flip (M1). scikit-learn AUC is not adopted (about `2.6e-14` different) | weighted half-credit ties, zero weights, one effective class (NaN, guard kept), all-tied predictions, absent class; bitwise equality on 1k to 1m fixtures | none beyond bitwise tests |
| A3b | `top_weight_share` (`data/weighting.py:655-681`; callers `weighting.py:649-650, 861`, `sensitivity/positivity.py:699-700, 791-792, 921-922`) | one shared `np.sort` per weight vector for the 1% and 5% calls (bitwise). `np.partition` is not used, as it reorders the tail sum (M4) | `ceil(fraction*size)` ties, non-positive totals, one row | none beyond bitwise tests |
| A4 | duplicate-covariate detection (`data/validate.py:631-652`) | fixed-size `hashlib.blake2b` digests of each column's contiguous bytes, exact byte comparison on digest collision, retained index map only. The `matrix[:, keep]` copy stays: the callers convert before `check_covariates` (`data/causal_data.py:675`, `longitudinal/data.py:1870-1871`), so an alias check there could not tell the user's array apart, and the copy is what keeps stored covariates independent of it (M5, N4) | duplicated, distinct, signed-zero (`0.0` vs `-0.0` stay distinct), forced collisions by monkeypatching the digest to a constant; first-column retention and drop order; mutate the input array after `from_arrays` and assert stored covariates are unchanged (M5) | `tracemalloc` peak at n = 200k, p = 20 below the baseline's key payload |

Primary benefits, stated without overreach (N1): A1 removes the quadratic constant-cell path
(5.685 s of a 16.317 s 100k conditional profile whose bands took 10.154 s); A3a removes a Python
loop over up to n tie blocks (the assessment's 1.161 s vs 0.472 s was the scikit-learn kernel,
not this route, so A3a's comparison plan measures its own gain); A4 removes about `8np` bytes; A2
removes an `O(n*M_event)` scan. Each comparison plan sets its threshold before runs.

Studies: all five are bitwise, so none moves (2.4).

### 3.2 Part B: targeting-curve half samples in bounded batches (E, G)

`targeting_curves.py:417` builds `(draws, units)` keys, argsort and masks before any chunking:
at least `24*D*U` bytes (48 GB at U = 1m, D = 2,000).

- B1 (E): generate keys, selection and masks in draw blocks sized by a byte budget, feed each block
  through the existing reductions for every score, then release it. Review 1 checked that
  `Generator.random` split into row blocks reproduces one `(D, U)` call bitwise (NumPy 2.5.4), and
  row-wise argsort depends only on its row, so every draw stays bitwise. Keep exactly
  `floor(U/2)` units per draw, whole clusters as units, recomputed within-draw ranks and tie
  blocks. `paired=False` keeps one generator per score (`:494-496`), each carried across blocks;
  caller-supplied `masks=` are used as given, not blocked (m1). `argpartition` is out: it changes
  which unit wins a key tie.
- B2 (G): the 2.1 guard over the remaining allocation (draws, units, scores, block size), with
  `max_memory_bytes=`; never lowers draws; never refuses caller-supplied `masks=`. B2 settles the
  refusal code question of 2.1.
- Witnesses: bitwise equality of every reported fraction, area and band at 1k, 10k and 100k with
  several seeds, with clusters, with `paired=False`; block sizes 1, 7 and D; paired-mask identity
  across scores; the 2.1 guard witnesses.
- CI guard: `tracemalloc` peak of a 5k-unit, 2,000-draw call below an analytic bound well under the
  baseline's `24*D*U` (240 MB by formula), without running the baseline in CI (m1).
- Primary benefit: peak RSS at 100k and 300k; feasibility at 1m (new capacity; no runtime ratio,
  as the baseline is unsafe there).
- Option table: `max_memory_bytes=` on the targeting-curve producers and every result facade
  that forwards to them.

### 3.3 Part C: continuous-time survival memory (G now, then E by design)

The capacity blocker: `(2,J,n,M)` cause hazards plus `(2,n,M)` censoring hazards
(`survival/engine.py:724-725`), `16*(J+1)*n*M` bytes, with `M` the distinct observed times through
the last horizon.

- C1 (G, a new guard under the 2.1 default budget): the 2.1 guard over every dense array the engine and its targeting workspace allocate,
  predicted from `n`, `J`, `M`, arms and horizons, placed in the engine's allocation function so
  every caller is covered, including X101/X105 assessment replays such as
  `continuous_truncation_curve`, which refits the initial hazards (`survival/diagnostics.py`)
  (M8). The X6 parts that add arrays (B, D, F) keep its "predicted ≥ measured" test green (M3).
  Option row (R9): `max_memory_bytes=` on `ContinuousSurvivalTMLE`, stored on the fit; refits by
  `continuous_truncation_curve` and the X101/X105 assessment replays reuse the stored value, pinned
  by a capability-sweep test that a stored override reaches a replay; docs in the
  continuous-time survival technical reference.
- C2 (E, design first): an exact factored or subject-blocked representation of the initial hazards
  and of each targeting sweep, keeping every observed jump, competing-cause sums, target weights,
  score stops and convergence checks, so that peak memory is `O(n*k + M*k)` for small `k` or
  `O(block*M)`. It needs an algorithm design first (does the initial hazard estimator factor into
  subject terms times a baseline over time, and does targeting keep that form?). The design note
  `rows/X106/C/design.md` is planned at Opus high effort (a genuinely difficult design problem by
  Eric's model rule) and reviewed at Opus medium. Its outcome is either an exact bounded-memory
  engine or a documented finding that only `O(n*M)` work in blocks is possible, with the remaining
  compute cost stated. C2 is not bitwise; it uses the replay of 2.4 over the continuous-survival
  studies.
- Ownership: the X6 thread has PR A open on this engine; X101/X104/X105 replay it. C1 lands in its
  own function and coordinates with X6; C2 starts after X6 PR A merges and coordinates with X6
  parts B, D and F.
- Coarsening the time grid is an analysis change and is not part of C.

### 3.4 Part D: binned density and dose-response quadrature (E, G), after Fix-9

Fix-9 rewrites the shared `fit_nuisances(..., dose_nodes=...)` path that dose response uses
(`dose_response.py:652-665`), the density preflight (`learners/density.py` `_refuse_unaffordable`,
`hazard_design_bytes`) and `dose_response.py:643-667, 763-766` (`9ffab52:rows/Fix-9/plan.md`). So all of D
starts after Fix-9's cleverly-tmle PR merges and builds on its code (M8).

- D1 (E per learner): binned-density training designs (`O(n*B^2)` dense, `B ~ 2 n^(1/3)`) in a
  sparse or matrix-free form for the learners that accept it. Row-batched prediction alone does not
  shrink the dense training design, which is the 3.29 GiB term at 100k, so D1 states a memory claim
  and a tolerance per learner; sparse input can change iterative-solver paths beyond `1e-12`, in
  which case that learner's route is declared non-bitwise and replayed (2.4) (m6). Learners that
  declare `bin_design == "index"` keep their route.
- D2 (E): `DoseResponseTMLE` quadrature tiled over nodes: predict and integrate one tile at a time,
  keep every node and the refinement check.
- D3 (G): lands with D2. Keeps the fixed 4 GiB `NODE_MEMORY_BUDGET`, its `DataError` and
  message (2.1 existing-guard rule) and adds `max_memory_bytes=` to `DoseResponseTMLE`. It extends
  the prediction to the density and targeting buffers that coexist after tiling; because tiling
  shrinks the node term, D3's comparison plan lists the assessment's requests (100k growing bins,
  1m fixed 10 bins) and every registered dose-response cell, and shows each request that passes
  today still passes (R2). Option row: `max_memory_bytes=` on `DoseResponseTMLE` only; docs in
  the dose-response technical reference.
- Lower-priority density integration and drift smoothing (native-speedups "lower" row): profiled in
  D's comparison plan after D2; fixed under E if the profile shows a material repeated allocation.

### 3.5 Part E: adaptive TMLE working-model selection (E)

The 100k profile: 3,024 `coefficients` calls took 36.1 s of 62.5 s; the `_lasso` solver 2.1 s.

- E1: hoist held-fold slices and unpenalized-term QR factors out of the 100-lambda loop; reuse
  cross-products; remove repeated row scans in `coefficients` and the KKT check. The selection
  `risk == risk.min()` and the KKT acceptance `solution.kkt <= problem.tolerance()`
  (`estimators/atmle.py:622-625`) read these floats, so E1 either keeps them bitwise or takes the
  M1 (b) contract with the 2.4 replay over the adaptive-TMLE studies.
- E2: only if a post-E1 profile still attributes material time to the solver, compare scikit-learn
  `lasso_path` on the identical residualized, scaled objective. Adopt only on equivalence.
- Witnesses: selected working model, coefficients, KKT residuals, cross-validated risks and ties at
  every lambda; near-collinear dictionary; rare outcome; nonzero scores; cache-key and invalidation
  witnesses across changed data, folds and targets (m7).

### 3.6 Part F: plot display limits and shared preparation (D, E)

- F1 `influence(..., max_points=None)`: exact full-data ordering, moments, top shares and endpoints,
  then a monotone screen-resolution reduction of the drawn line only. The comparison plan also
  measures rasterizing the curve artist in vector output (native-speedups row 8) and adopts the one
  that meets the display contract; both are D. Share grouping, order and moments between the
  diagnostic and the plot (E).
- F2 conditional-effect `curve(..., max_rug_points=None, random_state=None)`: replaces the fixed
  20,000-tick stride with an explicit choice; `None` keeps today's cap so the default draw is
  unchanged.
- F3 `zipper(..., max_intervals=None)`: draws a labelled subset; coverage printed from every
  replication.
- F4 (E): `calibration` and `learners` share one prepared nuisance report on the result instead of
  each preparing it cold; `overlap` reuses its histogram counts across normalization and drawing;
  `forest` stops building a full result summary only for its question label; `balance` ranks
  covariates once (pagination of flagged covariates is coordinated with X103, which owns
  `balance` changes in flight).
- Each limit records displayed and original counts in the figure's notes. Option table: each
  argument applies to its own plot on every family the plot accepts; the matrix test adds one
  limited call per plot; no other plot gains the argument.
- Ownership: X103 is the plot thread in flight; F adds its own arguments and test module and
  rebases on X103's PR if that merges first.

### 3.7 Part G: refuter and sensitivity memory, budgets and progress (E, I)

- G1 (E): `subset` and banded-support `placebo` stop retaining every draw. `refute()` shares one
  generator across tests (`validation/refute.py:5324`, `:5600`, `:4837-4880`), so per-draw seeds
  would change every draw (M7). Instead pass 1 records `rng.bit_generator.state` before each draw,
  keeping today's consumption and preflight order, and pass 2 regenerates each draw from a separate
  `np.random.Generator(type(rng.bit_generator)())` set to its snapshot, leaving the shared `rng`
  where pass 1 left it (R5). Witness: the draws
  of the test and of every later test in the same `refute()` call are bitwise unchanged.
- G2 (I): a fit-count preview, `refute(..., preview=True)` (name settled in the comparison plan),
  returning planned full refits per test, including `seed_spread=True` doubling, and the nested
  learner fit count from part I. Option table: covers every refute adapter (point, longitudinal,
  structural, continuous survival); an adapter that cannot price its tests refuses with a reason
  code and roadmap id.
- G3: restartable checkpoints and progress for the opt-in 400-draw generated-outcome tests and the
  100-draw bootstrap tests, keyed by generator state, storing scalar records only. A resumed run
  must equal an uninterrupted one bitwise.
- G4: profile `tipping_gamma()` with missing outcomes (did not finish at 100k in 60 s), the
  continuous-outcome marginal sensitivity (did not finish at 100k in 90 s) and the guarded DR-TMLE
  truncation curve (refits reduced regressions at every bound). Fix what the profiles show under
  mode E; changing quantile or tail learners, the root search or the HiGHS LP is an analysis change
  and out of G.
- G5 (E): the refuter-table input reuse items: `random_common_cause` reuses immutable input
  storage; `negative_control_outcome` reuses covariate storage and shows the control learner and
  family; `future_treatment` builds the history once and shows the resolved learner;
  `simulated_outcome` caches process components invariant across draws; `plasmode` avoids repeated
  encoding copies; `bootstrap_measurement_error` caches column locations. Each keeps its draw law;
  cache invalidation witnesses (m7).
- Ownership: the refutation thread owns Fix-15, X101 and X104 on the same modules; G waits for all
  three to merge (M8).

### 3.8 Part H: sampled refutation (A, opt-in)

`sample_limit=`, `sampling=`, `random_state=` on the refuters only (diagnostics are left out: the
assessment found cached diagnostics already cheap at 1m, and sampling them would discard
information). Sample independent units or whole clusters with full trajectories, refit a paired
baseline on the same sample before any perturbation, and report original and effective counts,
inclusion rule, seed and weights. The result is labelled as a sampled analysis and carries no
full-data calibrated verdict.

Before H's design review, a support decision states (M12): the estimand of a sampled verdict
(the refutation procedure applied at m rows sampled from n, not a check of the full-n fit), and
the outer-sample reference for the bootstrap and subset refuters. The registered study is
parameterized by m and m/n (iid and whole clusters), at sizes it can afford, and reads size under
each null and power against a declared alternative, compared with the full-data refuter at
moderate n. Default `None` keeps the full-data analysis. (H support decision rev 2: "no
full-data calibrated verdict" means the `n`-unit rule's verdict is never inherited; the sampled
analysis prints the `m`-unit rule's verdict where the registry covers a fit of `m` units, by the
exchangeability argument of `rows/X106/H/support-decision.md` D3.) Option table: point, longitudinal,
structural and continuous-survival adapters each apply it or refuse with a reason code and
roadmap id. H starts after G (it reuses G1's replayable draws).

### 3.9 Part I: fit-budget preview for estimators (I)

A function that, from a study and a method with its learners, returns the planned nuisance fits:
outer folds times inner selection folds times candidates times nuisance roles, plus nodes,
regimens, repeats, IPSI deltas and targets, MTP policy branches and candidate searches (C-TMLE,
EP sieve sizes, ATMLE lambdas), with arm and stratum counts. SuperLearner refits only retained
candidates (`super_learner.py:340-411`), so the counts are nominal upper bounds before fitting and
say so (m4). Witness: an instrumented counting learner on several methods, not a hand count. It
fits nothing. G2 reads it. EP sieve counts coordinate with P1 (M8). Name and placement are
settled in its comparison plan against the repo's API style.

### 3.10 Part J: TMLE longitudinal and survival retention (E, G)

- J1 `SurvivalCTMLE`: keep scalar risk records and only the states needed for accepted and best
  candidates; release rejected candidates' hazard and input arrays, keeping ties and restarts;
  report candidate and target-solve counts (100k took 92 s and 2.2 GiB; 300k and 1m were budget
  stops).
- J2 `LTMLE`, `SDR`, `IPSI`, hazard-targeted LTMLE, longitudinal MTP: cache immutable
  observed-history designs, build counterfactual blocks on demand, release training-only state.
  Hazard LTMLE reuses initial hazards and cumulative buffers and exposes target iterations. Its
  path budget (`longitudinal/hazard.py:1876-1926`) is already a calibrated whole-fit peak model
  (`PEAKS` in `tests/unit/test_hazard_multinode.py:982-994`), so J2 re-measures `PEAKS` after its
  retention change and refits the constants, raises the prediction only for arrays outside the
  calibrated peak, keeps the fixed 2 GiB limit and `API_REDIRECTION` (2.1 existing-guard rule) and
  adds `max_memory_bytes=`. Witness: every fixture that completes today stays under the limit.
  Deterministic multi-node hazard fits, which never reach that guard (it runs only for
  known-policy regimens, `:2103-2109`), get the 2.1 guard over `n*T*R*H`, as do `LTMLE`, `SDR`
  and `IPSI` (R2). Option row (R9): `max_memory_bytes=` on these estimators, stored on the fit
  and reused by their refits; docs in the longitudinal technical reference.
- J3 the rest: `SurvivalDRTMLE` (reuse sort and bin indices, batch leave-one-out bandwidth scans,
  release completed horizon reductions; bins and bandwidth unchanged); longitudinal `weights` plot
  (exact per-node summaries without materializing every NodeWeights matrix); regimen MSM (stream
  weighted cross-products, clustering and weights kept); learned rules and `LearnedRegimen`
  (release training-only predictions, compact assignment codes).
- Each subpart is one PR, with cache invalidation witnesses (m7) and the 2.4 replay where not
  bitwise.
- Ownership: J2 waits on X70 (b2) (`longitudinal/hazard.py`) and X54 PR B (boundary-node variance
  in `longitudinal/estimator.py`) (M8).

### 3.11 Part K: collaborative, doubly robust and point TMLE paths (E)

Profile-first, because the assessment measured none of these at scale.

- K1 point TMLE and its target family: remove redundant arm-design copies; separate training,
  prediction and targeting stage records; share compatible fitted nuisance state across supported
  targets (ATT, ATC, counterfactual means, RR, OR, PAR, PAF, natural-course mean). Controlled
  direct effect: batch counterfactual predictions, 2.1 guard on the arm-by-level design.
  *Amended by the K1 comparison plan (rev 2, design review 1 finding 11):* no guard is added.
  Intermediate levels are only 0 and 1, so a CDE fit has at most `2K` counterfactual designs, the
  order of a `K`-arm fit, its predictions are already batched in one fold pass, and K1a stops
  holding those designs whole.
- K2 C-TMLE: cache fold-local invariant predictions and loss inputs; report candidate and fit
  counts. Then the penalized logistic path: a dependency and compatibility audit of a maintained
  compiled glmnet implementation behind a verified adapter (weighted binary and symmetric
  multinomial loss, the lambda grid with zero, warm starts, separation refusal, KKT at `1e-10`).
  The adapter converges to a tolerance, not bitwise, so a changed greedy path is declared: either
  decision-equivalent within δ (M1 (b)) with the replay, or mode A if candidate paths can change.
  Any new compiled dependency needs Eric's OK. Otherwise keep the Python sweeps.
- K3 DR-TMLE: reduce fold-slab copies, reuse state-independent arrays, expose pair fits and
  correction rounds; foldwise independence kept. Waits on X54 PR A (DR-TMLE one-class
  leave-two-out) (M8).
  Note (2026-11-18, after K3's design review): time is learner-bound and the slab state is
  necessary; the bitwise copy cuts moved the traced peak 1.09x and RSS 1.03x at 300k, 10 folds, so
  K3 is withdrawn as below practical threshold and ships no code (`rows/X106/K3/comparison-plan.md`
  rev 1.1). Pair fits and rounds were already exposed by part I and the reduction record.
- K4 `AdaptiveIPTW`: cache terms invariant across updates.
- K5 `EPMethod`: reuse nuisance predictions across sieve sizes; cache common basis prefixes.
  Coordinates with P1 (M8).
- K6 conditional TMLE bands and bases: reuse basis cross-products (bands took 10.2 s of the 16.3 s
  100k profile; the multiplier code is already byte-bounded, so the target is repeated basis work,
  not the draws).
  Note (2026-11-15, after K6's acceptance): a profile found repeated basis work under 0.6 s of a
  9.4 s fit at 100k, and the Mammen multiplier fill 7.1 s. K6's target moved to the fill, changed
  bitwise (`rows/X106/K6/acceptance.md`); basis reuse is withdrawn at the profiled fixtures.
- K7 `variable_importance`: an explicit retention option (summaries only) and the part I count.
- K8 Cox `n*p*p` risk products (`cox.py:105`): profiled as `p` grows; fixed under E only if
  material.
- Score accumulation (native-speedups "lower" row) is profiled inside K1 and K3.
- Cache invalidation witnesses for every cache (m7). Each subpart is one PR.

### 3.12 Part L: assessment cache budget

Inventory retained payload sizes in `_assessment_cache.py` and add a documented clear and budget
policy. A recomputed unseeded assessment draws a fresh seed (`utils/random.py:23`), so eviction
could change a repeated call's numbers; L never evicts entries whose recomputation draws a fresh
seed, which keeps replayed results reproducible as the roadmap contract says (m5, R8). Witnesses:
cache keys distinguish changed data, arguments and settings; a repeated call after a budget
eviction returns bitwise the same report; an unseeded entry survives eviction (m7).

### 3.13 Where review 1's unplaced items went (M9)

| assessment item | placed in |
| --- | --- |
| point TMLE arm-design copies, stage profiles | K1 |
| shared nuisance state across ATT/ATC/RR/OR/PAR/PAF; arm and stratum counts | K1, I |
| hazard LTMLE buffers, target iterations, path budget | J2 |
| IPSI deltas and targets; MTP policy branches | I, J2 |
| SurvivalCTMLE candidate and target-solve counts | J1 |
| refuter input reuse (random common cause, negative control, future treatment, simulated outcome, plasmode, measurement error) | G5 |
| guarded DR-TMLE truncation curve | G4 |
| `forest` summary for the label | F4; pagination in 1.2 |
| `confounding` panels | 1.2 |
| `overlap` count reuse | F4; row-chunked bins dropped, as the 40-bin histogram is already exact and linear |
| `balance` rank once; paginate flagged covariates | F4, with X103 |
| `calibration` and `learners` shared report | F4 |
| `influence` shared grouping and moments; rasterization | F1 |
| density integration, drift smoothing | D (after D2) |
| score accumulation | K1, K3 |
| Cox `n*p*p` products | K8 |

## 4. Order and parallel threads

Order follows the assessment's ranking: capacity blockers and cheap exact fixes first, then
targeted solver work, then retention and lower items.

| wave | parts | waits on |
| --- | --- | --- |
| 1 | A, B, C1, E, F, I | 0.2.6 release (main freeze); this plan's merge |
| 2 | C2 design, G, J1, K1, K4, K6, K7, K8, L | C2: X6 PR A merged; G: Fix-15, X101 and X104 merged |
| 3 | D (all), H, J2, J3, K2, K3, K5 | D: Fix-9 merged; H: G merged and its support decision and study design reviewed; J2: X70 (b2) and X54 PR B; K3: X54 PR A; K5: P1 PR 1 |

Parts in one wave can run in parallel, each in its own thread. Overlaps with threads in flight
(M8): A1 with Fix-3; C with X6, X101, X104, X105; D with Fix-9; F with X103; G with Fix-15, X101,
X104; I and K5 with P1; J2 with X70 and X54; K3 with X54. Each part thread tells the owning
thread before it touches a shared file and rebases on that thread's merged PR.

This thread keeps the plan, part A and the roadmap PR (R4), and asks the coordinator for threads for
B, C1, E, F and I once this plan merges. Part status lives in `rows/X106/progress.md`, one line per
part event, and in the X106 TRACKER row's status; part threads edit only their own lines.

## 5. Roadmap

The roadmap change is committed on cleverly-tmle branch `claude/project-thread-s366xu`
(`9c4fdf86`, not yet on main; review 2's R4 read it as merged because the review ran on that
branch). It adds the `scale` tier to the legend and to `tests/unit/test_roadmap_layout.py`, a
"Scaling and efficiency" topic table and the `### X106.` contract with parts (a) to (l) and
their kinds; no release wording; prose check clean. Its PR opens when release PR #673 merges.
Each part's PR updates its contract row when it lands; the last one moves X106 to the delivered
page.

## 6. Done

X106 closes when every part has merged or has a recorded BLOCKED verdict with an owner, the 100k
and 1m public workflows of the assessment's blocked cells (continuous survival, targeting curves,
dose response growing bins, conditional TMLE at 1m, SurvivalCTMLE at 300k) have a post-merge
measurement in `rows/X106/evidence/final/`, and the roadmap item is delivered. Acceptance applies
to the listed configurations only; nothing here claims that every workflow is certified at one
million rows.
