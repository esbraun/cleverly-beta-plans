# X140 plan: collaborative covariate searches at wide p

Rev 1, 2026-12-24

Comparison plan under the
[review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md). Baseline and
every `file:line`: cleverly-tmle `eccc61e2` (main, 0.2.12). `ctmle.py` is `src/cleverly/estimators/ctmle.py`,
`collaborative.py` is `src/cleverly/longitudinal/collaborative.py`. Probes: [`probes/`](probes/).

## 1. Scope

Two parts, one cleverly-tmle PR, both **equivalent implementations**: the candidates, folds, losses,
penalties, stopping rules, reported numbers, labels and refusals stay as they are.

- **Part A, point `CTMLE`: memory.** A search holds memory that does not grow with the path length times n.
- **Part B, `SurvivalCTMLE`: time.** A trial candidate is scored on the cells its score reads, and its
  mechanism fits start from the accepted fit.

Out of scope:

- The number of candidates. The greedy search is the analysis. Point `CTMLE` already offers the published
  cheaper searches (`ordered`, `lasso`) and `patience=`, and states a large count before it runs
  (`SEARCH_FIT_LINE`). A cheaper `SurvivalCTMLE` search is a possible later row
  ([section 9](#9-a-possible-later-row)).
- Covariate screening before the search: an analysis change, and the user can restrict the pool already.
- Learner time in the point search. It is the user's learner on a stated number of fits.
- Running survival paths in parallel. It saves no core time and multiplies memory. Each horizon's search is
  independent of the others, so a user can already split the horizons over calls.

**Not a statistical row.** Nothing changes an estimate, interval, label, support rule or decision rule, and no
study is added, so the early challenge does not apply. It would apply if a reviewer found that a part cannot
keep the results.

### Chokepoints of the scope file, checked at the baseline

| scope item | now |
| --- | --- |
| greedy search has no cost statement | fixed (X153-F2): a `CostWarning` by count |
| propensity cache never evicted; every candidate keeps its arrays | fixed for the covariate-set strategies (X153-F1, F8). Left: the path keeps one `(n, K)` propensity per position (`ctmle.py:5000`), and the cross-validated curve is `(positions, n, targets)` (`ctmle.py:5427`) |
| full per-arm designs | open: `ctmle.py:5576`, `5602`, `5632` per selection fold; `ctmle.py:4169-4170`; `_oat_stack.py:867-878` |
| lasso keeps all its candidates | open, and the largest: `_indexed_path_iter` holds every try of a pass (`ctmle.py:5745`), the analysis path keeps them all, and `final_step` lists every option (`ctmle.py:5211`) |
| survival search, about 2w² solves with no guard | memory guard and price shipped (X169-F1, F2). Time is open: part B |
| survival `_newton` stack copies | fixed (X169-F2) |

## 2. Evidence for the design (pilots, not acceptance runs)

One BLAS thread, 4-core cloud container. "n-vectors" is traced peak over 8n bytes, input excluded.

**Part A**, `mem_proto.py`, the estimate identical in every digit in each group:

| cell | baseline | patched |
| --- | ---: | ---: |
| ordered, n 20,000, p 80 | 694 n-vectors | 290 (A1 to A3); 532 with A3 alone |
| lasso, 60 penalties, n 10,000, p 20 | 1,601 | 282; 1,240 with A2 alone |
| lasso, default 101 penalties, n 20,000, p 20 | 2,764 (22 GB at 1M rows, by scaling) | not run |

**Part B**, one candidate, `bench_cand.py` and `bench_newton.py`:

| cell | shipped | reduced |
| --- | ---: | ---: |
| build + solve + score, n 50,000, T 20, horizon 10, 31 censoring terms | 3.1 to 3.5 s | 0.23 to 0.31 s |
| same, horizon 20 | 2.8 to 4.4 s | 0.39 to 0.61 s |
| same, n 10,000, horizon 10, 6 terms | 0.27 to 0.31 s | 0.05 s |
| censoring Newton fit, 510,254 stacked rows, 51 columns | 6.7 s | 1.6 s (3 passes, not 8) + 1.5 s once per split |

The reduced score differed from the shipped risk by at most 4e-11 relative over 1,363 scored candidates
(`proto_surv.py`), with the same iteration count in each. When the reduced scores drove the rule, all
six designs tried gave the same selection and bit-identical estimates (`equal.py`, `equal_mode.py`, without
the B3 and B4 fits): treatment and event coefficients scaled by 6 and by 10, a duplicated covariate, a near-duplicate (1e-7 noise), a covariate
equal to treatment, and a covariate with six ones.

By the shipped price terms (`_selection_cost.py`), n 100,000, w 100, 20 horizons, 2 arms is about 2,250
core-hours of solves, 7,950 of builds and 1,970 of Newton fits. At the pilot ratios that is roughly 1,200
in all. **It stays quadratic in w**: the row makes w of 10 to 40 practical, and w 100 possible at one horizon.

## 3. Design

### Part A

- **A1. Cross-validate first, then build the analysis path.** The risk needs only the path length, which is
  known before any fit (`_plan_selector` computes the same length, `ctmle.py:3604-3625`). With the selected
  index known, the analysis path is read once and keeps each position's scalars, and arrays only for the
  selected position. `SurvivalCTMLE` already works in this order (`collaborative.py:2689-2696`). Under
  `patience=` the fold paths alone give the risks and the stop, so the analysis path is then read up to the
  stop. `_Recipe`, `_slim` and `materialize` go away for the covariate-set strategies, and the analysis
  branch evicts its cache as a fold branch does (`ctmle.py:5288`).
- **A2. Lasso and learners.** A pass keeps the arrays of its best try and the propensity, `epsilon` and scalars
  of the others. A position is rebuilt when it is yielded, by one `apply` from that pass's starting fit,
  which solves nothing. `final_step` keeps its best option only, the first of tied losses, as `np.argmin`
  takes it. The branch's `(penalties, n, K)` propensities stay: every pass reads them.
- **A3. Row designs.** `_selection_base` and `_cross_fit_outcome_adaptive` pass `data.observed_rows()` and
  `data.counterfactual_rows(arm)`, as `_nuisance.py:4422-4425` does. `RowDesign.rows` returns the same bytes.
  In `_oat_stack.py` the arm's design is released once its feature matrix exists.
- **A4. Pooled penalty without the curves.** The penalty is `tr(Cov) + n |mean|²` of the curve pooled over
  folds (`_penalty_of`, `ctmle.py:6098`). One accumulator holds the count, mean and centred sum of squares
  per position and target, merged fold by fold. `cross_validate` and `_cross_validate_patient` both use it, so
  they still agree bit for bit. `cv_risk` moves in its last digits; equal candidates still tie exactly,
  because they run the same arithmetic on the same input. A fold's rows enter in fold order in both.

Failures surface in a new order: a learner that fails in a selection fold now raises before one that fails on
the analysis sample. The messages stay.

### Part B

The rule is: **trials may be scored by the reduced arithmetic; everything kept or reported is computed by
today's code.** `greedy_rule` (`collaborative.py:1242`) and its tie rule do not change. When the rule accepts
a move, `path` builds and targets that one position with `position()` (`collaborative.py:1397`) as it does
now, from cold-started mechanism fits. So the restart states, the selected position, the losses and penalties
in `SurvivalSelection`, and the estimates are today's bits unless a ranking differs. A ranking can differ only
for two candidates whose risks agree to about 1e-10 relative, below what the solver tolerance decides.

- **B1. Reduced solve.** Targeting arm a at horizon t moves no other level and reads no later node. A row with
  `A != a` has a zero clever covariate at its observed level, so it adds nothing to the score or its scale. The
  trial solve calls the shipped `solve_per_horizon` on the rows with `A = a` and positive weight, nodes up to
  t, and level a alone. The score and its scale both divide by the row count, so their ratio, which the
  stopping and step rules read, does not depend on it. Two terms are restored outside the solve: the loss of
  the other arms' rows, constant within a pass, and the penalty (24) over **every** row of positive weight.
  The finite-difference step reads the largest covariate over the cells it is given, so iterates agree
  to that step's error, not bitwise.
- **B2. Reduced build.** The censoring linear predictor is a node intercept, plus the treatment term at a, plus
  one product of the baseline columns; today that product is recomputed for each node and level
  (`collaborative.py:1038-1042`). Only active columns enter it, as in `_predict`, so an aliased move reproduces
  the accepted candidate exactly and stays "not strictly better". The last treatment prediction and the last
  censoring product are kept, because every trial of one mechanism in a pass shares the other.
- **B3. Aliasing once per split.** The triangular factor of the weighted stack over all terms is made once per
  branch split; each trial runs the shipped `_gram_schmidt_keep` on its columns of that factor, in the shipped
  column order. The factor is `O((T + w)²)` memory.
- **B4. Warm starts.** A trial Newton fit starts at the accepted fit's coefficients with zero for the new
  term. If the accepted fit did not converge, the active set is not the accepted one plus the new column,
  or the warm fit does not converge, the trial is fitted cold by today's code. A separated fit therefore keeps
  today's last iterate. Trial fits have their own cache and never enter `_g1` or `_g2`.

**Records.** `target_solves` and `candidate_fits` keep today's meaning, the scored trials; the second solve
of an accepted position is counted in `_PathCounts.rebuilt`, whose docstring changes. The planned counts stay
exact for the same reason. The three price terms are calibrated again with the X169 method (`_selection_cost.py`
names the grid and the archived scripts), and the price gains the accepted positions' full solves and cold
fits. The memory guard is checked again on its own grid (`_memory_guard.py`, `SELECTION`); B adds the
factor of B3 and one reduced candidate, and constants move only if a cell reads above its prediction.

### Files

`ctmle.py`, `_oat_stack.py`, `collaborative.py`, `_selection_cost.py`, and `_memory_guard.py` only if its check
fails. No edit to `hazard.py` or `glm.py`; both are called as they are.

**Shared files.** Batch H row X230 (docs) edits the width rule in "The search's cost" of
`collaborative-tmle.md`, and batch E row X279 edits the clustered refusal text in `ctmle.py`. Neither touches a
function this plan changes; `crossfit.py` is batch E and H's, not this row's. Whoever merges second resolves
text only. X137's remaining parts work in the hazard walk, the sequential baselines, the g-formula and panel
ingestion. The one possible meeting point is `_memory_guard.py`, where X140 touches only `SELECTION`.

## 4. Tests

Existing witnesses that must pass unedited: `test_ctmle_cache_retention.py`, `test_ctmle_candidate_sequences.py`,
`test_ctmle_search_counts.py`, `test_patience.py`, `test_ctmle_sequence_witness.py`, `test_ctmle_sequence_replay.py`,
`test_survival_ctmle.py`, `test_survival_ctmle_blocked.py`, `test_survival_ctmle_retention.py`. A test of a
removed helper (`test_ctmle_slim_path.py`) is replaced by one of the same property.

| new test | fails when |
| --- | --- |
| A: pinned estimates and `CTMLESelection` fields per strategy, taken at the baseline, estimates exact and `cv_risk` to 1e-12 relative; binary and three-arm, weights, missing outcome, single split, `patience=` | any A step changes a result |
| A: accumulator against `_penalty_of` on curves with a nonzero mean per fold, unequal folds, two targets | the between-fold term is dropped (mutation: remove it) |
| A: traced peak of a path of L and of 2L positions at fixed n and p (`discrete`), and of 20 and 40 penalties | an array per position returns |
| A: position count of the fold and analysis paths, at the end and at a patience stop | the length known in advance is wrong |
| B: reduced against full risk, 1e-8 relative, over every trial of small paths: horizon 1, middle and T; both arms; weights with zeros; an outer split; a held empty cell and a held full cell; a node with no censoring and one with all censored | a cell the score reads is dropped |
| B: mutations of B1: penalty over `A = a` rows only; no other-arm loss; nodes cut at t - 1. Each must break the test above | the comparison is blind |
| B: pinned `SurvivalSelection` and estimates, bit for bit, on the six designs of section 2 | a ranking or a kept array changes |
| B: aliased and duplicated terms keep the first-in-order tie, and `dropped` | B2 or B3 changes a tie |
| B: warm against cold coefficients at 1e-8; separated, near-separated and newly aliased trials take the cold path (counted by a spy) | the fallback is lost |
| B: planned pairs, solves and Newton fits still equal the counted ones | the records drift |

## 5. Acceptance runs

Fixed now, before any candidate run. Fresh process per run, baseline and candidate alternating, 3 pairs per
cell, one BLAS thread, same data, folds and seeds; report every pair, the median ratio and the range. A
cell passes when its median meets the limit and no pair is worse than 1.10 times the limit. Budget: 60 min
and 14 GB a run. Every cell must also give the baseline's selection and estimates.

| cell | primary limit | other limits |
| --- | --- | --- |
| A-ordered: n 100,000, p 100, cost learner L0, `ordering=` given | peak RSS above the input at most 0.60 of baseline | wall at most 1.05 |
| A-lasso: n 100,000, p 20, default grid | at most 0.30 | wall at most 1.10 |
| A-greedy: n 20,000, p 20, L0 | at most 1.05 | wall at most 1.05 |
| A-oat: n 100,000, p 100 | at most 0.90 | wall at most 1.05 |
| A-small: n 1,000, p 5, ordered and lasso | none | wall at most 1.10 or 0.2 s more |
| B-main: n 8,000, w 10, T 20, horizon 10 | wall at most 0.40 of baseline | peak RSS at most 1.10 |
| B-overlap: B-main with treatment and censoring coefficients times 5 | at most 0.50 | peak RSS at most 1.10 |
| B-small: n 500, w 3, T 5 | none | wall at most 1.10 or 0.5 s more |
| B-wide: 40 trials at n 100,000, w 100, T 20, horizons 5, 10, 20, with 30 accepted censoring terms | seconds per trial, Newton included, at most 0.25 | risks within 1e-8 relative |
| 1M x 500 (A-ordered) | not run: traced slopes in n and p give the projection, labelled as one | |

B-wide is a kernel measurement; its claim is stated as one, and B-main carries the public claim. A failed
primary limit drops that part and is reported; limits do not move. A-oat's saving is one design, so A3 stays
for `oat` only if it passes.

**Registered studies.** None reruns: the change is result-preserving, and the pinned tests and the replay
tests of `ctmle-sequences` check it. If a recorded digest of `ctmle.py` or `collaborative.py` is gated, declare the
edit in `provenance-revisions.md`.

## 6. Plots and assessment

Unchanged for every plot, refutation, validation and sensitivity operation: no estimator, engine, target,
option, result class or support key is added. `CTMLESelection.plot` and `to_frame` read scalars that stay.
Refits (`_configured_for_refit`) and replays run the same search and are covered by the existing replay tests.

## 7. Docs

- `docs/technical-reference/collaborative-tmle.md`, "The search's cost": the memory of a search.
- The survival price, from the new calibration: `collaborative-tmle.md:674-677` and the `SurvivalCTMLE` docstring.
- `docs/roadmap.md` lines 692 and 693, optimization parts (j) and (k): what was delivered.
- `python -m tests.docs_impact` decides the rest.

## 8. Order of work

1. Pinned baseline tests, on main's code, first commit.
2. A4, A1, A2, A3, one commit each, with their tests.
3. B1 with B2, then B3, then B4, one commit each; the pinned survival tests after each.
4. Implementation review. Then acceptance runs (a runner thread; about 20 core-hours at most), then
   the price calibration and guard check, then docs and the PR.

No dependency on another row.

## 9. A possible later row

A cheaper `SurvivalCTMLE` search, such as a fixed order. The coordinator settled on 2026-12-24 that X140 stays
result-preserving; Eric can open the other row at any time. It would be a statistical row, because it changes
the analysis. What is missing: Stitelman and van der Laan (2010) state only the greedy search, and the ordered
search of Ju et al. (2019) orders the covariates of one treatment mechanism. A survival search picks moves for
two mechanisms, treatment and censoring, so it needs a stated rule for interleaving them, and a study.
Roadmap X62 part (f) holds the refusal of every strategy but `greedy`.

## 10. Open questions

None.
