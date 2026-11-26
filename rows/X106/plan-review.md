# X106 plan review 1 (plan rev 1)

**Verdict: amend then implement.** No part thread starts until blockers B1 and B2 and every major
below are fixed in rev 2. None of them needs a new decomposition, so this is not a replan.

Counts: 2 blockers, 12 majors, 8 minors, 2 nits.

Reviewed at cleverly-tmle `57ed060e` (= origin/main), plans `1943d16`. Locators at `619ce112` were
re-checked at `57ed060e`. `git diff --stat 619ce112 HEAD -- src` touches `_inference_status.py`,
`longitudinal/{estimator,hazard,sequential}.py` and `sensitivity/marginal.py`, so no part A or B
locator moved. The last two files matter to parts J and G4, which re-locate anyway.

## Verified plan claims

| claim | verdict |
| --- | --- |
| A1: in the contrast branch, `P > terms` already ends in `frozenset()` after the loop (`tmle.py:7056-7135`) | **true.** In the contrast branch each pattern appends exactly one cell (`:7114-7117`) and nothing returns inside the loop, so `len(cells) == P` at `:7126`. `P > terms` makes `len(cells) != terms`, which returns `frozenset()`. `constant()` has no side effects, so skipping it changes nothing. |
| A1: an early exit `P > terms → frozenset()` is exactly equivalent, including identical design rows under different signatures | **true for the contrast branch only.** There `signature = design` (`:7097-7099`), so two signatures cannot share a design row. In the MSM branch the signature adds `msm.weights` (`:7101-7103`), and a pattern can add 0 cells (all arm weights 0), so `P > q` does not imply `cells > q`. The plan keeps MSM unchanged, which is right. Randomized check below: 3,000 cases, 0 mismatches, 731 non-empty results. |
| A1: stable sort plus contiguous slices give the same `members` | true (a stable argsort of `label` keeps rows ascending inside each label, as `rows[label == p]` does). The *benefit* is not supported: see M6. |
| A1 profile: 5.685 s of 16.317 s at 100k | true (assessment l. 411-416). "Dominated" is wrong: bands took 10.154 s (N1). |
| A2: `cox.py:84` scans all n per event time; `np.unique(time[events], return_counts=True)` is exact | true. The same `np.unique` call produces `times` (`:81`), so signed zeros merge identically, and the counts cover event rows only, as `events & (time == t)` does. |
| A3: `validation/nuisance.py:1322-1330` loops over tie blocks | true (`_weighted_auc`, `:1309-1338`) |
| A3: "top-weight summaries" are in the same place, sharing one sort with AUC | **false**: see M4 |
| A4: `data/validate.py:631-652` keeps full column bytes and copies with `matrix[:, keep]` | true. Skipping the copy is unsafe: see M5 |
| B: `targeting_curves.py:417` builds keys, argsort and mask before any chunking; ≥ 24·D·U bytes | true (`:417-426`; reductions are chunked only at `:510-516`) |
| B1: row blocks can keep the draws bitwise | **true** within one NumPy version. Generator.random fills float64 in C order, one 64-bit draw per value, so block calls reproduce one `(D, U)` call exactly (check below). Row-wise `argsort` depends only on the row. |
| C: `(2,J,n,M)` + `(2,n,M)` at `survival/engine.py:724-725` | true |
| D: existing 4 GiB dose-response preflight | true (`estimators/dose_response.py:55` `NODE_MEMORY_BUDGET`, `:734-745`) |
| E: 3,024 `coefficients` calls 36.1 s of 62.5 s; `_lasso` 2.1 s | true (assessment l. 424-431) |
| Out of scope: non-TMLE estimators | consistent with guide/decisions.md (2026-11-14 row) |
| 2.4 bullet 5 (only gated container and R-runner hashes are declared in provenance-revisions.md) | true; matches CLAUDE.md "Tests and tooling" |
| 2.4 bullet 2 ("fast suite's refit tolerance checks") | **false**: see B2 |
| 2.2 "separate worktrees in the same venv" give two different code versions | **false**: see B1 |
| F shares plotting files "with the X100 and X103 threads" | X100 closed 2026-11-14 (archive/INDEX.md l. 13); only X103 is in flight |

Commands for the checks above (scratch under `/tmp/claude-0/x106-review`, since deleted):

```text
$ .venv/bin/python a1.py   # compares tmle._coefficients_on_constant_cells with a wrapper that first
                           # returns frozenset() when np.unique(design[positive rows], axis=0) has
                           # more rows than terms. Random contrasts: n 5-39, q 1-4, indicator and
                           # continuous bases, -0.0 entries, zero weights, missing outcomes,
                           # binary and continuous y
cases 3000 mismatches 0 nonempty results 731

$ .venv/bin/python rng.py  # numpy 2.5.4
seeds 0, 7, 12345; (D,U)=(2000,1001) blocks [1,7,500,1492]; (13,5) blocks of 1; (10,3) blocks [7,3]
-> all True (np.array_equal of one rng.random((D,U)) with the concatenated block calls)
argsort rows blockwise equal: True
```

## Findings

### B1 (blocker). The shared venv imports one checkout for both arms

Section 2.2 runs baseline and candidate "from separate worktrees in the same venv". The venv has an
editable install whose `.pth` points at the main checkout:

```text
$ cat .venv/lib/python*/site-packages/_editable_impl_cleverly.pth
/home/user/cleverly-tmle/src
$ cd /tmp/claude-0/x106-review && .venv/bin/python -c "import cleverly; print(cleverly.__file__)"
/home/user/cleverly-tmle/src/cleverly/__init__.py
$ PYTHONPATH=/tmp/claude-0/x106-review/fake/src .venv/bin/python -c "import cleverly; print(cleverly.__file__)"
/tmp/claude-0/x106-review/fake/src/cleverly/__init__.py
```

The `src` layout means the working directory never shadows the install. Both arms would run the
same code. Every equivalence witness would then pass trivially and every timing ratio would be
noise, so the gate passes for the wrong reason.

**Remediation.** In 2.2, require each arm's subprocess to set `PYTHONPATH=<arm worktree>/src`
(or use one venv per arm). Every stage record must write `cleverly.__file__` and that worktree's
`git rev-parse HEAD`. The harness must refuse a run where the imported path is not under the arm's
worktree. Add one sentinel check per comparison: a constant that differs between the arms is read
back from each arm.

### B2 (blocker). The 2.4 gate for summation-order changes does not exist

2.4 bullet 2 says the fast suite's "refit tolerance checks" must stay green and that a moved
recomputed verdict is a semantic failure. The fast suite recomputes verdicts from committed
artifacts and does not refit replications (`docs/development/testing-strategy.md:15-16`). A code
change cannot move a verdict recomputed from bytes that did not change. `grep` finds no general
replay or refit-tolerance check in `tests/unit` (only per-study comparator tests such as
`test_ltmle_canonical_r.py:107`). So the gate is vacuous. It also clashes with
testing-strategy.md:72: a change to "targeting ... or nuisance prediction" regenerates every row
that evaluates the path. A1, A2 and A4 are bitwise and are not affected. A3, E1, C2, D1, D2, J and K
change floats on paths that registered studies evaluate.

**Remediation.** Replace bullet 2 with a replay rule. Each E component that is not bitwise:

1. lists the validation-grid rows that evaluate its path;
2. before the run, declares a replay witness: a fixed set of committed replication keys per
   affected study (including any replicate whose selection or status sits near a decision
   threshold), refit at baseline and candidate with the study's own driver;
3. requires exact keys, counts, selections and statuses, and the declared float tolerance on
   estimates and SEs (testing-strategy.md:108).

If the replay holds, the study is result-neutral and is not regenerated. If a discrete decision
moves, either keep that arithmetic bitwise or regenerate under the normal rule. Do not label that
outcome a "semantic failure": a near-tie flip is an expected effect of reordering, not a defect.

### M1 (major). The E contract requires bitwise decisions that reordered floats feed

2.1 asks for bitwise selections and statuses but allows reordered sums at `1e-12`. Several E
components feed exact comparisons:

- ATMLE selection `index = flatnonzero(risk == risk.min())[0]` and the KKT refusal
  `solution.kkt <= problem.tolerance()` (`estimators/atmle.py:622-625`): E1 recomputes risk and
  KKT from sufficient statistics.
- The nuisance-report findings `auc > 0.9` (`validation/nuisance.py:769, 779`): A3's scikit-learn
  route differs by about `2.6e-14` (assessment l. 433-437).
- `top_weight_share` (M4) with `np.partition`.
- K's glmnet adapter, which converges to KKT `1e-10` and cannot meet `1e-12`; C-TMLE's greedy
  choices read those losses.

A witness on a few fixtures cannot certify "bitwise selections" on all data.

**Remediation.** Add to 2.1: for each float that feeds a comparison, the comparison plan either
(a) keeps that arithmetic bitwise (A3 can: vectorizing the same `cumulative`, `below + 0.5*block`
and `np.sum` order reproduces today's floats, so prefer it to scikit-learn), or (b) declares a
"decision-equivalent except within δ of a threshold" contract. Under (b) it needs a witness that
counts decisions within δ on the fixtures and the B2 replay. For K, state the solver tolerance and
treat C-TMLE path changes as a declared difference, or as mode A if candidate paths can change.

### M2 (major). Guard mode G leaves the default budget undefined and can refuse requests that complete today

2.1 says G "changes no number on any request that completes today below the guard". But a request
above a fixed default that completes today on a larger host would start refusing. D3 extends the
4 GiB `NODE_MEMORY_BUDGET` to density and targeting buffers, so requests that pass today's
node-only check (`dose_response.py:734-745`) and complete would refuse. The repo has two
conventions: a fixed budget (`dose_response.py:55`) and `utils.memory.available_memory()`
(`learners/density.py:177`: "where the platform reports no available memory, nothing is
checked"). The plan picks neither. An available-memory guard is machine-dependent. Under local
`--jobs 16` study runs, each worker sees its siblings' memory, so the 2.4 promise that "no
registered cell exceeds the guard" is not a fixed fact. Only B2 has a `max_memory_bytes=` override.

**Remediation.** Define G as:

- default budget = `available_memory()` (no check when it is `None`), so the guard refuses only
  what could not have fit;
- `max_memory_bytes=` on every guard (B2, C1, D3, J), where `None` means that default and an
  explicit value overrides it in both directions;
- the refusal names the prediction, the budget and the override;
- each G part lists registered cells with the predicted bytes at the study's declared `--jobs`;
- D3 must not refuse any request that today passes the node check and completes. Either D3 lands
  only with D2's tiling, or D3 counts only the buffers that coexist after tiling.

Name the refusal reason. `RefusalReason` has no resource code (`_refusal.py:49-53`), so choose
`IMPLEMENTATION_GAP` with the part's roadmap id, or add a code with its `test_refusal_codes.py`
registration.

### M3 (major). C1, D3 and J preflights have no witness or mutation control

Only B2 has a CI guard. A preflight that undercounts passes every test and still OOMs.

**Remediation.** For each preflight:

- a test at small n that the predicted bytes are at least the `tracemalloc` peak of the guarded
  section and at most k times it;
- a refusal test with the budget one byte below the prediction, and completion one byte above;
- a mutation control: drop one array from the prediction and the "predicted ≥ measured" test must
  fail.

For C1, the X6 parts that add arrays (B, D, F) must keep this test green. For the G2/I preview,
see m4.

### M4 (major). A3 points top-weight summaries at the wrong code, and the shared sort is impossible

The top-weight summaries are `top_weight_share` (`data/weighting.py:655-681`). Its callers are
`data/weighting.py:649-650, 861` and `sensitivity/positivity.py:699-700, 791-792, 921-922`
(refuters/inventory.md, `positivity_report` row). They are not in `nuisance.py`. AUC sorts
predictions and top-weight sorts weights, so "share one exact sort between AUC and top-weight"
cannot work.

**Remediation.** Split A3:

- A3a: AUC tie blocks, vectorized bitwise (M1).
- A3b: `top_weight_share`, one shared `np.sort` per weight vector for the 1% and 5% calls, which
  is bitwise. `np.partition` reorders the tail sum, so it is E-with-tolerance under M1. Add
  witnesses for `ceil(fraction*size)` ties and non-positive totals.

Re-locate the callers in positivity and support.

### M5 (major). A4's copy skip makes stored covariates alias the user's array

`check_covariates` does `matrix = np.asarray(w, dtype=float)` (`validate.py:588`). `from_arrays`
passes `np.asarray(covariates, dtype=float)` (`causal_data.py:705`), and longitudinal data passes
`np.asarray(baseline, dtype=float)` (`longitudinal/data.py:1870-1871`). For a float64 input,
`matrix` *is* the user's array. Today `matrix[:, keep]` always copies (`:652`). Returning `matrix`
without the copy would let a later in-place edit of the user's array, or of a DataFrame view,
silently change `result.data.covariates`. Later `refute()`, `assess()` and plot calls would then
read changed data. "The caller does not mutate the returned array" does not cover this.

**Remediation.** Skip the copy only when `not np.shares_memory(matrix, w)` (the conversion
already made a fresh array). Otherwise keep the copy, or drop the copy-skip from A4. Add a witness
that mutates the input after construction and asserts the stored covariates are unchanged.

### M6 (major). A1's sort-and-slice change is not backed by a bottleneck and can slow common cases

After the early exit, the loop runs only for a contrast with `P ≤ q` or an MSM with at most `q+1`
cells. That is `O(n·min(P, q+1))` work with small q. One full argsort of `label` is
`O(n log n)`, which is slower than a few boolean scans for typical `q ≤ 10`. The 10k control uses
a continuous modifier, which exits early, so it never exercises this code.

**Remediation.** Drop the sort from A1, or make it a separate component with its own profile on a
saturated high-q fixture and a small-q nonregression cell. State that the early exit counts
patterns with the same `np.unique(signature[rows], axis=0)` on `rows = flatnonzero(positive)`
(procedure: "count patterns on the same eligible rows").

### M7 (major). G1's "recorded per-draw seed" cannot reproduce today's draws

`refute()` uses one generator for every test (`refute.py:5324`, `rng = np.random.default_rng(seed)`).
Subset draws consume it in sequence, `[_subset_draw(data, rng, ...) for _ in range(...)]`
(`:5600`, `rng.choice` at `:5012, 5016`). `_band_placebo_sets` draws every set from the same `rng`
(`:4837-4880`). Seeding each draw afresh changes every draw, and also every later test's draws in
the same call, so the E claim "same draws bitwise" fails.

**Remediation.** Specify generator-state snapshots: store `rng.bit_generator.state` before each
draw in pass 1, which keeps today's consumption and preflight order. Restore it in pass 2 to
regenerate. Add a witness that the draws of every later test in the same `refute()` call are
bitwise unchanged.

### M8 (major). The ownership table misses in-flight overlaps

- **D2/D3 with Fix-9.** Quadrature predictions come from the shared `fit_nuisances(...,
  dose_nodes=...)` (`dose_response.py:652-665`), which is the `_nuisance.py` path Fix-9 rewrites.
  The density preflight `_refuse_unaffordable` and `hazard_design_bytes` (`learners/density.py`
  122-218, preflight 821-888) and `dose_response.py` 643-667, 763-766 are all in Fix-9's plan
  (`9ffab52:rows/Fix-9/plan.md` l. 188-189). "D2 and D3 touch dose response only" is false. Move D2/D3 after
  Fix-9 merges, or confine them to code Fix-9 does not touch and coordinate with its thread.
- **K DR-TMLE with X54 PR A** (DR-TMLE one-class leave-two-out, the pair fits K restructures).
- **K EPMethod and part I's EP sieve counts with P1** (EP compositions; PR 1 implemented).
- **J with X70 (b2)** (`longitudinal/hazard.py`, which main changed by +33 lines since
  `619ce112`) and **X54 PR B** (boundary-node variance in `longitudinal/estimator.py`).
- **C with X101/X105**, whose continuous-survival assessments replay the engine.
  `continuous_truncation_curve` refits the initial hazards (`survival/diagnostics.py` around
  `:394`). Put C1 in the engine's allocation function so every caller is covered.
- **A1 with Fix-3**, which changes what `constant_arm_cell_plugin` withholds (Fix-3 plan l. 62,
  160). A1's public-level witness must read the status after Fix-3, not a fixed interval.
- **Wave 2: G should also wait on X104** (same assessment modules). Replace "X100" with X103 in F.

### M9 (major). Not every assessment recommendation is placed or excluded

1.1 claims full coverage. These TMLE-family items are in no part and have no exclusion reason:

- **Estimator table:**
  - point TMLE: "remove redundant arm-design copies" and separate training, prediction and
    targeting profiles;
  - ATT/ATC/RR/OR/PAR/PAF row: share fitted nuisance state across supported targets and report
    arm and stratum counts;
  - hazard-targeted LTMLE: reuse initial hazards and cumulative buffers, expose target
    iterations, and extend the existing path budget (`longitudinal/hazard.py:1887-1926`) rather
    than adding a second `n*T*R*H` preflight;
  - IPSI: price deltas and targets;
  - longitudinal MTP: preflight policy branches;
  - SurvivalCTMLE: report candidate and target-solve counts.
- **Refutation table:**
  - `random_common_cause`: reuse immutable inputs;
  - `negative_control_outcome`: reuse covariate storage and show the control learner and family;
  - `future_treatment`: build the history once and show the resolved learner;
  - `simulated_outcome`: cache process components that are invariant across draws;
  - `plasmode`: avoid repeated encoding copies;
  - `bootstrap_measurement_error`: cache column locations;
  - the adjacent guarded DR-TMLE truncation curve, which refits at every bound.
- **Plot table:**
  - `forest`: no full summary only for the question label, and paginate long target lists;
  - `confounding`: panels or display resolution;
  - `overlap`: reuse counts and optional row-chunked exact bins;
  - `balance`: rank once, and paginate flagged covariates instead of dropping failures (check
    against X103);
  - `calibration` and `learners`: share the nuisance report;
  - `influence`: share grouping, order and moments.
- **Recommended work and native-speedups.md:**
  - lower-priority density integration, drift smoothing and score accumulation;
  - Cox `n×p×p` risk products (`cox.py:105`, "profile separately when p grows");
  - influence-curve rasterization as an alternative to `max_points`.

**Remediation.** Add each item to a part, with its mode, or to 1.2 with a reason (for example
"no row-scaling fix needed; renderer only"). Correct 1.1.

### M10 (major). 2.2 sets a count rule but no acceptance rule

The defaults leave four things open:

- which interval condition accepts a component: the lower 95% bound of the paired log ratio
  above 0, or above `log(threshold)`;
- what happens when the computed count exceeds 30;
- whether the 10k ratios (≤ 1.10 time, ≤ 1.05 RSS) are read on point estimates or on upper
  bounds;
- how a 5-pair pilot (4 df) feeds the count.

With a half-width of `log(th)/3` and a "CI excludes 0" rule, a gain of `th^(1/3)` would be
accepted. Whole-process peak RSS at 10k is dominated by imports, so the 1.05 RSS ratio barely
binds.

**Remediation.** State all of these:

- accept when the lower 95% bound of the mean paired log ratio is at least `log(threshold)`;
- size the count with the t quantile and the pilot SD's upper 80% confidence bound;
- if more than 30 pairs are needed, the verdict is REVISE, not an acceptance at 30;
- nonregression is judged on the upper 95% bound;
- the RSS limits use incremental stage RSS (labelled as the procedure requires) beside
  whole-process peak.

### M11 (major). The new options have no answer for the plot matrix, the sweeps, capability rows, docs or refusals

guide/process.md step 2 requires every new option to answer for each plot and each refutation,
validation and sensitivity operation. `test_plotting_result_matrix.py` calls every plot with
defaults only. `test_sweep_coverage.py` and the capability rows (`ASSESSMENT_CAPABILITIES`,
`assessment.py:410`) decide where refute options apply. The plan does not say:

- what `max_points`, `max_rug_points` and `max_intervals` do on families where they do not
  apply (refuse explicitly, per CLAUDE.md, or have no effect, documented);
- whether `refute(preview=True)` and `sample_limit=` reach the longitudinal, structural and
  continuous-survival refute adapters, or refuse there with a reason code and roadmap id;
- which user-guide and technical-reference pages document each option, and that
  `python -m tests.prose` runs;
- which refusal code a memory refusal uses (M2).

**Remediation.** Add a per-option table to F, G2, H, B2, C1 and D3. Columns: families where it
applies, behavior elsewhere (refusal with reason and roadmap id), the matrix or sweep test that
pins it, and the docs page.

### M12 (major). Part H's evidence is underspecified

"A registered study that checks each verdict rule's calibration ... at the sizes it targets" cannot
be afforded at 100k-1m, where each replicate is 60 to 400 refits. It is also the wrong axis. A
sampled refuter refits the nuisances at m rows, so it checks the procedure at m, not the full-n
fit, and its power falls with m. The plan also never names which "diagnostics the assessment
names" get `sample_limit`.

**Remediation.** Before H's design review, the support decision states:

- the estimand of a sampled verdict: the procedure at m, sampled from n;
- the bootstrap and subset outer-sample reference.

The study is parameterized by m and m/n (iid and whole clusters). It reads size under each null
and power against a declared alternative, compared with the full-data refuter at moderate n. List
the diagnostics, or limit H to refuters.

### Minors

- **m1. B1 omits two mask routes, and its CI guard is unaffordable.** B1 must keep
  `paired=False`, which uses one generator per score (`targeting_curves.py:494-496`), each kept
  across blocks, and caller-supplied `masks=` (not blocked; B2 must not refuse it). The CI guard
  at 50k units and 2,000 draws costs seconds, and the baseline it is compared with (2.4 GB) cannot
  run in CI. Use about 5k units and 2,000 draws (baseline about 240 MB by formula) with an
  analytic bound.
- **m2. The A1 CI guard cannot count `constant`.** `constant` is a nested closure and cannot be
  patched. Count calls by lifting it to module level, or patch `np.unique` and count calls on the
  label vector.
- **m3. Section 5 conflicts with the roadmap layout test.** A main row's tier must start with one
  of `fix, 2, 3, 4, 5, 6` (`tests/unit/test_roadmap_layout.py:61-69`), so "ranks first" needs a
  new tier in both the legend and that test in the same PR. "After 0.2.6" is release-ordering
  that the file's own test rejects in spirit ("the roadmap orders work by tier, not by release")
  and goes stale. Say "ahead of every row not in flight". Run the prose check for
  `docs/roadmap.md`.
- **m4. Part I is mislabelled, and its witness is a hand count.** Part I is "E", but it is a new
  informational API. SuperLearner refits only retained candidates (`super_learner.py:340-411`),
  so the count is a nominal upper bound before fitting; say so. Use an instrumented counting
  learner as the witness, not the assessment's hand count of 360.
- **m5. Part L's eviction can change results.** A recomputed unseeded assessment draws a fresh
  seed (`utils/random.py:23`), so a repeated call after eviction can return different numbers.
  Either exclude such entries from eviction or label L's policy as an API change.
- **m6. D1's E claim does not hold for every learner.** Sparse input changes iterative-solver
  paths beyond `1e-12`. Row-batched prediction does not shrink the dense *training* design, which
  is the 3.29 GiB term. Declare per-learner tolerance and memory claims.
- **m7. Caches need invalidation witnesses.** The procedure's solver/cache row asks for key and
  invalidation witnesses across changed data, folds, targets and settings. Add them for the E1, J,
  K and L caches.
- **m8. Comparison plans must re-locate Fix-3 consumers.** A1 and A3 outputs feed statuses and
  findings that Fix-3 PR 2 touches, so each comparison plan re-locates them at its baseline.

### Nits

- **N1.** A1 "dominated the 100k conditional profile": bands took 10.154 s of 16.317 s. A3
  "roughly halves AUC time" is the scikit-learn kernel on unique predictions (0.472 s vs 1.161 s),
  not the NumPy route or the public call.
- **N2.** A4's witness "NaN payloads as today" is vacuous: non-finite covariates are refused
  before duplicate detection (`validate.py:605-611`).

## Checks with no finding

- Check 1, B1 RNG stream: no finding (bitwise, see above).
- Check 6, post-hoc risk: the numbers are fixed before runs; the gaps are in M10.
- Check 8, beyond m3: no finding.
