# X106 part K2 comparison plan

Rev 2.1, 2026-11-18, with the rev 2.2 text corrections at the end (section "Rev 2.1" at the end: review 2's findings 15 and 16, Eric's
glmnet direction, the summary label). Rev 2 adopts every finding of [design review 1](design-review.md) (4 major,
7 minor, 2 nit; K2a and K2b REVISE). Rev 1's text is replaced where a finding required it; the
review records what rev 1 said. Owner (implementation): cloud thread "Speed up C-TMLE candidate search".
Design review and implementation review: Opus medium subagents, independent of the implementer's
context. Plan: `rows/X106/plan.md` rev 3, section 3.11 K2. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Harness and counting rules:
those of part K8 (`rows/X106/K8/evidence/2026-11-18/`), copied into this part's evidence directory
and changed only where this plan says.

Baseline: cleverly-tmle main `70ccd44` (after K1c, #711), re-pinned to the branch point when the PR
opens. Candidate: branch `claude/project-thread-dowgzn` (K2a), then `claude/x106-part-k2b` built on
it (K2b). Evidence: `rows/X106/K2/evidence/<date>/`. Machine: cloud 4-core class, the five thread
variables at 1, recorded in `environment.json`.

Plan 3.11 K2 has two halves: (1) fold-local caches and counts, (2) a compiled glmnet adapter for
the penalized logistic path. Half (2) is K2c, decided separately (section "Rev 2.1"); K2a and K2b
do not touch the penalized path.

## Stage-0 profile (main `70ccd44`)

Fixture: the assessment probe (`estimators/probe.py`): four normal covariates, binary treatment
and outcome, seed 20261114, `GLM(binomial)` outcome, sklearn `LogisticRegression(max_iter=1000)`
treatment, `n_folds=3`, default selection folds (5 selection, 2 selection-inner), estimand ATE.
cProfile, one thread. Scripts, raw output and commands: `evidence/2026-11-18/stage0/` (see its
`COMMANDS.md`; `prof.py` takes the explicit penalty pair, `prof_dflt.py` the default grid).

cProfile charges a fixed overhead to each Python call, so it inflates the share of a per-row
Python loop (review 1 finding 1). The unprofiled columns are the ones that size the claim.

| strategy at 100k | profiled fit | profiled `_fluctuate` own + `column_for` | unprofiled fit | unprofiled saving (rows x 0.247 us) |
| --- | ---: | ---: | ---: | ---: |
| greedy (default) | 17.67 s | 3.09 + 3.71 s (9.1 m calls) | 11.1 to 11.7 s | about 2.2 s (20%) |
| ordered (logistic preorder) | 10.33 s | 1.27 + 1.51 s | | about 1.0 s |
| discrete (3 sets) | 3.99 s | 0.52 + 0.62 s | | about 0.4 s |
| learners (1 entry) | 3.77 s | 0.48 + 0.57 s | | about 0.4 s |
| lasso, penalties (0.1, 0.01) | 4.27 s | 0.60 + 0.72 s | | about 0.4 s |
| lasso, default 101-penalty grid | 209.6 s | 36.75 + 44.03 s (108.7 m calls) | 149.5 s | 29.0 s measured (one run per arm, run concurrently) |
| derivative (0.1, 0.01) | 0.66 s | 0.04 s | | negligible |
| outcome adaptive | 0.66 s | none | | none |

The unprofiled per-row cost of the comprehension is 0.247 us (24.7 ms per 100k-row call, against
1.1 ms for the vectorized form; review 1's kernel measurement, repeated after acceptance on the K2a worktree as
`evidence/2026-11-18/kernel.py`: 0.2466 us per row, 24.66 ms against 1.10 ms).

The bottleneck is one line (`ctmle.py:4865-4867` on the baseline): every candidate scores its
treatment risk with a Python list comprehension that calls `Propensity.column_for(float(arm))` once
per row, an O(n) Python loop per candidate (110 candidates at 100k under greedy: 6 branches, each
the intercept, then trials over the remaining covariates, re-scored after a step retry).
Everything else in the search is vectorized.

What remains after it, greedy at 100k (prototype profile, 10.22 s profiled, 9.5 s unprofiled):
candidate treatment-mechanism fits 3.35 s (180 `LogisticRegression.fit` calls: 60 non-intercept
covariate sets, each cross-fitted over 3 fits; the other 18 learner fits are the outcome GLMs of
the analysis base and the five selection bases), fluctuation solves 3.07 s (110 in the search and
the final targeting), submodel restriction 0.73 s, influence curves 0.68 s, submodel construction
0.62 s. These are the method's work, not repeated invariant work.

### Fold-local invariants assessed and not taken

Plan 3.11 names fold-local invariant predictions and loss inputs. The search already caches each
candidate mechanism per branch (`_Selector._cache`, keyed by branch and covariate set) and never
refits one; the outcome fit is shared by every candidate. The remaining per-branch invariants,
measured on the prototype profile:

| invariant | where | cost at 100k |
| --- | --- | ---: |
| the observed-arm columns `columns_for(treatment[rows])`, identical for every candidate of a branch | `_fluctuate` | 0.12 s over 110 calls after K2a |
| `_restrict_fit(initial, rows)`, repeated for every trial of a step that shares one initial fit | `target` | 0.10 s |
| the second `restrict(submodel, rows)` (in `target`, then again through `penalty`) | `_fluctuate` | about 0.33 s |
| `scaled[rows]`, `weights[rows]`, `observed[rows]`, recomputed in `target`, `loss`, `influence` | `_Selector` | under 0.05 s |

Together about 0.5 s of a 9.5 s unprofiled candidate fit (about 5%). The practical threshold
applied is the plan 2.2 nonregression scale: a change under 10% of the public call is not worth a
cache with its own invalidation witnesses (m7). A per-branch column cache would remove the first
row bitwise, but it would hold an n-length int64 array per live branch (six under `patience=`)
for 0.12 s. Recorded as "assessed, below practical threshold"; a later part should not reopen
them without a new profile.

## K2a observed-arm columns in one pass (mode E, bitwise)

- Change: a new `Propensity.columns_for(levels)` in `estimators/_nuisance.py` returns the column of
  every level with one comparison per arm, iterating the arms from last to first so the first
  matching arm wins, and raising the same `KeyError` text as `column_for` for the first unmatched
  level in input order. The three per-row comprehensions in `ctmle.py` call it: candidate scoring
  in `_Selector._fluctuate` (the hot one), the derivative fit's treatment risk and the outcome
  adaptive fit's risk (once per fit each). `column_for` stays for scalar callers.
- Exactness, and its scope (review 1 finding 4). `data.treatment` is float64 by construction
  (`encode_treatment` returns `np.asarray(..., dtype=float)` or `searchsorted(...).astype(float)`;
  `subset` and `with_treatment` keep it), so the comprehension's `float(arm)` and `columns_for`'s
  `np.asarray(levels, dtype=float)` read the same doubles; integer, bool and float32 levels would
  also convert identically. The arms are `CausalData.arm_codes`, Python floats; the docstring
  states "Python floats or float64" as a precondition, since a NumPy float32 arm scalar would
  compare in float32 under NEP 50 on the scalar path only. NaN matches nothing in either path,
  `-0.0` matches `0.0` in both, and the `KeyError` text is identical, naming the first unmatched
  level in input order. The candidate and outcome adaptive sites built `int64` with `dtype=int`;
  the derivative site had no dtype, which gives int64 for any non-empty treatment (an empty one
  would be float64 and fail to index, but no fit has n = 0). The gather `g[np.arange(m), columns]`
  and the `np.sum(w * np.log(...))` reduction are byte-identical calls on byte-identical inputs,
  so the treatment risk, every candidate's record and every selection are bitwise unchanged. No
  float arithmetic changes, so M1 route (a) applies.
- Memory: the comprehension built a list of m references to cached small ints (8 bytes per slot)
  then an int64 array; the new code holds one int64 array and one boolean mask at a time. Peak is
  no larger.
- Expected (unprofiled): greedy fit at 100k from about 11.5 s to about 9.4 s (ratio about 1.22 to
  1.27, review 1's four spot pairs); default-grid lasso from 149.5 s to 120.5 s (one run per arm, 1.24x). The saving
  is linear in n times the candidate count and greedy candidates grow as p squared over 2, so the
  ratio holds at 300k and 1m and grows with p.
- Entry point: `CTMLE(...).fit` (and the `CausalStudy` facade through it). Stage `fit`.

### Acceptance cells (fixed before runs)

| cell | fixture | rule |
| --- | --- | --- |
| A1 | greedy, probe, 100k | lower 95% bound of the paired wall ratio (baseline over candidate) at least 1.10 (expected about 1.22 to 1.27) |
| N1 | greedy, probe, 10k | nonregression: upper 95% bound of candidate over baseline at most 1.10 (0.05 s floor); incremental stage RSS at most 1.05 (20 MiB floor), reported as under-sampled under 3 samples |
| D1 | greedy, probe, 300k | descriptive, 3 pairs |
| D2 | greedy, probe, 1m | descriptive, 3 pairs (the assessment's 120 s timeout cell; expected about 115 s against 140 s), budget 900 s |
| D3 | lasso, default grid, probe, 100k | descriptive, 3 pairs (expected ratio about 1.2 to 1.3), budget 600 s |
| D4 | greedy, p = 10 (probe law plus six N(0,1) noise covariates), 100k | descriptive, 3 pairs (stress dimension: covariates, so candidate count) |
| D5 | greedy, three-arm treatment (multinomial logistic law, same covariates), 100k | descriptive, 3 pairs (stress dimension: arms) |

A1's threshold is the practical value, fixed before any pilot: the saving is about 2.2 s per fit
at 100k and grows with n and p squared, and 1.10 is the scale plan 2.2 already treats as a
material wall-time change. With review 1's four pairs (sd of the paired log ratio about 0.018,
s_80 about 0.031) the 2.2 rule gives n = 7 at 1.10. Rev 1's 1.30 came from profiled shares and is
withdrawn (review 1 finding 1).

Pair counts: a 5-pair pilot for A1 and N1, n from the plan 2.2 rule (at least 7, REVISE above 30).
The seeds below seed only the arm order of each pair (K8's `drive.py --seed`: each pair's order
is drawn from a seeded generator, an inherited deviation from strict ABAB); the data seed
(20261114) and `random_state` are fixed in every cell. Arm-order seeds: pilots 401 (A1), 403
(N1); acceptance 411 (A1), 413 (N1); descriptive 421 to 425 (D1 to D5); untimed bitwise 431. Pilot pairs never count
toward acceptance. Budgets: 300 s at 100k and below unless stated, 900 s at 300k and 1m. RSS guard
12 GiB.

### Semantics and witnesses

- Every timed pair compares a digest of: psi, variance, influence curve and inference of every
  estimate of every draw; every dataclass field of the fit's `extra["ctmle"]` record (arrays by
  bytes, `folds.assignment` by bytes, the rest by `repr`), excluding by name only K2b's three new
  fields; and the selected mechanism (`nuisance.propensity.values`) and targeting outcome
  (`targeting_outcome` observed and arm columns). Any mismatch fails the cell (review 1 finding 5).
- Untimed bitwise cells, one pair each at 2k (seed 431): greedy; greedy with `patience=1`; ordered
  with logistic preorder; ordered with `preorder="partial_correlation"`; discrete; lasso default
  grid; lasso (0.1, 0.01); learners; derivative; outcome adaptive; three-arm greedy; greedy with
  sampling weights and 10% missing outcomes; greedy with `penalty=False`. Each digest must match.
- Unit witnesses (fast suite, extending the prototype's `tests/unit/test_ctmle_search_speed.py`):
  - `columns_for` equals `[column_for(x) for x in levels]` on two and three arms, arms in a
    non-sorted order (`(1.0, 0.0, 2.0)`), float and integer level arrays, an empty array, and
    `-0.0`; and raises the same `KeyError` message as the comprehension for an unmatched level,
    NaN included, naming the first unmatched level in input order.
  - Mutation controls: a lookup by sorted arm position (`np.searchsorted(sorted(arms), levels)`)
    differs from the reference on the non-sorted arms fixture; a last-match loop differs on a
    duplicate-arm fixture (arms `(1.0, 0.0, 1.0)`, levels `[1.0, 0.0]`: reference `[0, 1]`, last
    match `[2, 1]`), the only place first match is observable (review 1 finding 3).
  - `_fluctuate`'s treatment risk equals the baseline formula (the old comprehension, verbatim in
    the test) bitwise on a three-arm fixture with weights.
  - Deterministic work guard: a wrapper counts `Propensity.column_for` calls whose calling frame
    is one of the three scoring sites (`_fluctuate`, `_derivative_nuisances`,
    `_outcome_adaptive_nuisances`), so the scalar calls in `Propensity.truncate` are not counted
    (review 1 finding 2). A greedy fit (three covariates, two folds, two selection folds) must
    make zero such calls at n = 1,000 and at n = 2,000. The baseline makes 19,000 at n = 1,000
    (checked), so a reintroduced per-row loop fails by that factor.
- Existing C-TMLE tests (`tests/unit/test_ctmle*.py`) pass unchanged.

## K2b search counts (additive record fields)

Not mode I in plan 2.1's sense (a read-only API reporting planned work): K2b adds realized counts
to the fitted record, as J1's `target_solves` does, and leaves every existing output bitwise
(review 1 finding 10).

- Change: `CTMLESelection` gains three fields, each a tuple of int with the analysis-sample branch
  first and then each selection fold in fold order (the layout of J1's `target_solves`). Each is
  one event at one code site (review 1 finding 9):
  - `candidate_fits`: calls of `_Selector._fluctuate` on the branch. This covers every trial,
    trials re-scored after a step retry (the retry itself is not a candidate), every candidate of
    every indexed pass, and on the analysis sample the lasso final step's options.
  - `target_solves`: calls of `_Selector.target` on the branch: the candidates plus the logistic
    preorder's single-covariate solves. The estimator's final targeting solve (`tmle.py`
    `_solve_rows`) is outside every branch and not counted.
  - `mechanism_fits`: cache-miss calls of `_Selector._fit_propensity_with` on the branch (from
    `propensity`, the learners branch and the logistic preorder; the intercept candidate, computed
    by hand, is included and the docstring says so), plus `len(lambdas)` on the branch's first
    `_lasso_propensities` miss (each penalty of one warm-started path counts as one mechanism).
    `PropensityArrays` entries and cache hits are not counted.
  - Under `patience=`, the counts are the work done, which can exceed the positions read: lasso
    and learners compute every mechanism before position 0, and each indexed pass scores every
    remaining candidate.
  - Derivative and outcome-adaptive fits have no `CTMLESelection` and carry no counts. Under
    `repeats`, the record describes the first draw, as every other field of the record does.
  `summary()` adds one header row, labelled "Search work" because the summary already has a
  "Search" row (the strategy), for example `Search work: 110 candidate fits, 66 mechanism fits,
  110 solves; 21 candidate fits on the analysis sample`.
- Counters live on `_Selector` (one instance per branch) and increment at those sites. Fold
  selectors' counters are collected where `cross_validate` and `_cross_validate_patient` create
  them. No estimate, selection or array changes; the new fields default to `()`.
- Witnesses:
  - Hand count of the analysis branch only (fold branches' trials are not recorded): positions,
    trials and retries read off the returned record.
  - Every branch against independent wrappers on the names `ctmle.py` holds:
    `cleverly.estimators.ctmle.solve_submodel` (which excludes the final targeting in `tmle.py`),
    `_Selector._fit_propensity_with`, and cache misses of `_Selector._lasso_propensities` times
    `len(lambdas)` (review 2 finding 15: `penalty_path` runs once per fit layer, not per branch).
  - The greedy fixture has at least one step retry on each branch, so cache hits occur; a
    mutation control that also counts a cache hit as a fit must disagree with the wrapper.
  - A lasso fixture under `patience=1` pins counts above the positions read.
  - Ordered (logistic preorder, so `target_solves` exceeds `candidate_fits`), discrete and learners
    with one `PropensityArrays` entry are each pinned once.
  - The digest of every K2a bitwise cell is unchanged by K2b (new fields excluded from it).
    Summary text pinned in one test.
- No timing acceptance (counters are integer increments). The 10k N1 cell is rerun once with K2b
  on top of K2a, descriptive.
- Option table: no new option. Docs: the C-TMLE technical reference's selection-record list
  gains the three fields; `python -m tests.prose` and the ledger procedure.

## Library and native decision

NumPy only. No new dependency in K2a or K2b. The penalized path is below.

## Penalized path (plan 3.11 second half, for Eric's decision)

Unprofiled, default-grid lasso at 100k takes 149.5 s on the baseline and 120.5 s after K2a (one run per arm);
`penalty_path` takes 42 to 46 s of it (NumPy-bound, so profiled and unprofiled agree), the largest
single cost after K2a, about 35 to 40% of the fit. All of it is inside `learners/_l1_logistic.py`
(coordinate sweeps, objective and KKT checks). Readers: `strategy="lasso"` (candidate mechanisms,
so the indexed path and `final`), `strategy="derivative"` (its `cv_penalty` choice), and the
sensitivity refit `L1Logistic(0.0)` for lasso fits (`sensitivity/omitted_variable.py:1151`). The
default greedy strategy never calls it.

Alternatives (procedure: maintained libraries first):
- a compiled glmnet binding behind a verified adapter (new dependency; thinly maintained Python
  bindings, wheel coverage unverified);
- scikit-learn's L1 logistic (`liblinear`, `saga` with `warm_start`), already installed, compiled;
- exact NumPy speedups inside the existing sweeps (no dependency, bitwise or near);
- a shorter default grid or path screening (no dependency, but a changed analysis, mode A).
The first two converge to a tolerance and neither offers the weighted symmetric-multinomial
penalty with KKT at `1e-10` as a contract, so either changes the lasso candidate mechanisms and
needs plan 3.11's M1 (b) replay or a mode A support decision, with the lasso and derivative
studies in scope. A corrected brief went to the coordinator (review 1 finding 11). The outcome is
in section "Rev 2.1".

## Study impact

None. Both subparts are bitwise on every estimate and selection; K2b only adds fields. The
validation-grid rows that evaluate C-TMLE (`ctmle-*` studies) are not regenerated (plan 2.4, first
bullet). Python module hashes change and need nothing.

## Rollback

K2a is one helper and three call sites; K2b is additive fields. Either reverts alone.

## K2c exact speedups of the L1 sweeps (added in rev 2, its own design review before work)

Eric asked (2026-11-18) whether the penalized path is a nuisance the user supplies. It is not: it
is C-TMLE's own candidate generator under `strategy="lasso"`, so scaling it is the library's job.
The recommendation to the coordinator changed accordingly: no new compiled dependency, and a K2c
subpart that profiles `learners/_l1_logistic.py` (`penalty_path`, `_solve`, `_descend`,
`objective`, `_cd_class`, `_hessian_parts`, `kkt`) at 100k on the default grid and proposes NumPy
changes that keep every fitted coefficient bitwise, or declares M1 (b) with the replay where it
cannot. K2c gets its own section in rev 3 of this plan and its own design review once K2a is
merged; it waits on Eric if he prefers glmnet.


## Rev 2.1 (2026-11-18, after design review 2, before any acceptance run)

- **Amendment to plan 3.11 K2 (review 2 finding 16).** Plan 3.11 says to keep the Python sweeps
  unless a compiled dependency is approved. Eric (2026-11-18, thread) asked whether the path is a
  user-supplied nuisance (it is not; it is the lasso strategy's own candidate generator, so the
  library owns its scaling), then said "lets explore something like glmnet thats better
  maintained- we do want the speedup" and "glmnet could be a fallback if theres not another
  option". The survey (`evidence/2026-11-18/k2c-libraries/RESULTS.md`) found the maintained
  compiled options slower than the existing path under the 1e-10 KKT contract (glum 3.5.0 2.1x
  slower at p = 4, skglm 0.5 7x slower), and python-glmnet 2.6.1 about 3x faster once our own
  KKT check and polish run on the penalties it leaves above 1e-10 (11 or 12 of 101). Its wheels
  cover Linux and macOS only. A decision card offers Eric: an optional glmnet accelerator
  (recommended), speeding up the built-in solver first, or a required dependency. K2c's design
  follows his answer, gets its own comparison-plan section and design review, and leaves K2a and
  K2b unchanged. The rev 2 K2c stub's "no new compiled dependency" line is superseded.
- K2c's function list adds `_polish`, `_mle`, `cv_penalty` and `L1Logistic.fit`, and its
  equivalence check covers all three readers (lasso, derivative `cv_penalty`, the sensitivity
  `L1Logistic(0.0)` refit) (review 2, K2c stub note).
- Implementation notes, review 2 findings 14 and 17: the work guard has a positive control (the
  per-row lookup swapped back in must be counted at least n times) and runs on greedy,
  derivative and shared-design outcome-adaptive fits (the per-arm design scores binary factors
  and never reaches the lookup); `child.py` asserts the selector record and nuisance exist for
  selector strategies, and adds an `oat_per_arm` bitwise cell beside the shared-design `oat`.
- `environment.json` added (review 2, finding 6 remainder).

## Rev 2.2 text corrections (2026-11-18, after the acceptance review, no design change)

The acceptance review found that the implementation review's remediation note claimed corrections
this plan did not yet carry. K2b's first field is named `candidate_fits` (renamed from `candidates`
during implementation remediation), the summary text says "candidate fits", and under `repeats`
the record describes the first draw like every other field (the implementation never kept
per-draw counts). The kernel measurement was not repeated in the pilot, as review 2 asked; it was
repeated after acceptance (`kernel.py`, `kernel.log`), and the sentence above now says so. The extra seeds 426 (`desc`) and 427 (`desc2`, both K2a against K2b at 10k, descriptive)
and 432 (`bitwise3`, untimed baseline against K2a alone) were added after rev 2.1 for reruns and
evidence the reviews asked for; none is an acceptance cell.
