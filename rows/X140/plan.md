# X140 plan: collaborative covariate searches at wide p

Rev 3, 2026-12-24

Comparison plan under the
[review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md). Baseline and
every `file:line`: cleverly-tmle `eccc61e2` (main, 0.2.12). `ctmle.py` is `src/cleverly/estimators/ctmle.py`,
`collaborative.py` is `src/cleverly/longitudinal/collaborative.py`. Probes: [`probes/`](probes/).

## 1. Scope

Two parts, one cleverly-tmle PR, both **equivalent implementations**: the candidates, folds, losses,
penalties, stopping rules, reported numbers, labels and refusals stay as they are.

- **Part A, point `CTMLE`: memory.** A search holds memory that does not grow with the path length times n.
- **Part B, `SurvivalCTMLE`: time.** A cheap score ranks the trials of a pass, and today's score decides
  between the best of them. A mechanism fit reads its design once a Newton step, not twice.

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
| propensity cache never evicted; every candidate keeps its arrays | fixed for the covariate-set strategies (X153-F1, F8). Left: the path keeps one `(n, K)` propensity per position (`ctmle.py:4989`), and the cross-validated curve is `(positions, n, targets)` (`ctmle.py:5427`) |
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

**Part B, one candidate**, `bench_cand.py`, `bench_newton.py` and `onesweep.py`:

| cell | shipped | new |
| --- | ---: | ---: |
| build + solve + score, n 50,000, T 20, horizon 10, 31 censoring terms | 3.1 to 3.5 s | 0.23 to 0.31 s |
| same, horizon 20 | 2.8 to 4.4 s | 0.39 to 0.61 s |
| same, n 10,000, horizon 10, 6 terms | 0.27 to 0.31 s | 0.05 s |
| censoring Newton fit, 506,676 stacked rows, 25 columns | 2.5 s | 2.0 s (B3; the coefficients are the same bits) |
| same, 50 columns | 6.3 s | 4.8 s |

The two "new" Newton times are the measured one-sweep iteration (1.6 and 3.7 s) plus the unchanged aliasing pass (0.4 and 1.1 s).
In 400 small dense fits, many separated or near singular, no coefficient differed either.

**Part B, the decision rule.** The reduced score alone is not safe: exact ties are part of the algorithm. A move that changes
nothing, such as every censoring move of an uncensored panel, must tie the accepted risk and force a restart. The
[first review](plan-review.md) found another selection when a rounding error broke that tie, and the
[second](plan-review-2.md) found one when a trial's mechanism fit was not the shipped fit. So trials now use the shipped mechanism
fits, and the shipped score decides. `rule3.py` runs this rule beside the shipped search (n 300, 3 covariates, 3 nodes, 2 selection folds):

| design | fits | fits that differ | largest risk gap | shipped solves / trials |
| --- | ---: | ---: | ---: | ---: |
| 32-bit Fahrenheit copy of a covariate | 15 | 0 | 8.2e-9 | 1,152 / 3,096 |
| copy plus noise of 1e-8 | 6 | 0 | 7.8e-9 | 493 / 1,266 |
| three 32-bit shares summing to 1 | 6 | 0 | 7.6e-10 | 540 / 1,265 |
| affine copy | 8 | 0 | 6.2e-9 | 759 / 1,820 |
| sum of two covariates | 8 | 0 | 5.4e-9 | 800 / 1,822 |
| complement-coded pair | 6 | 0 | 2.9e-11 | 576 / 1,364 |
| covariate `2A + 1` (separated treatment model) | 5 | 0 | 1.3e-8 | 380 / 1,143 |
| rare covariate (2 ones in 300) | 8 | 0 | 9.8e-9 | 569 / 1,649 |
| no censoring | 7 | 0 | 7.6e-9 | 526 / 1,852 |
| treatment coefficients times 6 | 11 | 0 | 1.0e-6 | 770 / 2,484 |
| plain | 5 | 0 | 8.4e-9 | 283 / 979 |

No pass needed the rescoring of step 4. "Differ" compares every number of `to_frame()`, the moves and the restart counts exactly. The gap is absolute. It does not grow with n:
at n 1,000 to 30,000, with strong treatment models and lognormal weights, the largest was 1.9e-8 (`gapabs.py`). The best trial by
the reduced score alone was the wrong one in 78 passes, all in designs with a redundant covariate, so the shipped
decision is needed, not a precaution. The probe covers `penalty=False` and the shared no-op score. It does not run B3 inside a
search, or the final estimate from kept arrays: the pinned tests of section 4 do.

**Part B, what it saves.** `cellcost.py` runs one full-data path at the size of each acceptance cell and prices the parts (seconds;
the shipped cost of a pass is its winner's times its trials):

| cell | Newton | shipped solves, all trials | reduced, all trials | shipped solves, contenders | contenders / trials | new / baseline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B-main | 39.7 | 116.1 | 21.7 | 7.4 | 60 / 892 | 0.39 |
| B-large | 22.6 | 74.5 | 11.1 | 19.7 | 23 / 87 | 0.50 |
| B-overlap | 9.5 | 39.4 | 7.6 | 4.3 | 28 / 252 | 0.40 |
| B-uncensored | 0.2 | 18.3 | 4.2 | 2.3 | 43 / 327 | 0.36 |
| B-redundant | 8.8 | 31.2 | 5.8 | 9.1 | 91 / 283 | 0.55 |
| B-small | 0.3 | 0.8 | 0.2 | 0.2 | 9 / 33 | 0.62 |

The last column takes B3 at 0.79 of today's Newton time, from the 25-column fit.

By the shipped price terms (`_selection_cost.py`), n 100,000, w 100, 20 horizons, 2 arms is about 2,250
core-hours of solves, 7,950 of builds and 1,970 of Newton fits, 12,200 in all. At reduced-to-shipped ratios of 0.10 to 0.15 and one or two contenders a
pass, the new total is about 2,700 to 3,400, half of it Newton fits: **about four times less**. This is a projection from the pilots. **It stays quadratic in w**: the row makes w of
10 to 40 practical, and w 100 possible at one horizon.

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
  takes it. Both read a non-finite score as `inf`, so the first option wins when none is finite, as today. The branch's `(penalties, n, K)` propensities stay: every pass reads them.
- **A3. Row designs.** `_selection_base` passes `data.observed_rows()` and `data.counterfactual_rows(arm)` to
  `cross_fit_predictions`, as `_nuisance.py:4422-4425` does. `RowDesign.rows` returns the same bytes.
  `_cross_fit_outcome_adaptive` calls its models directly and needs every row's prediction, so it builds one arm's
  design at a time there and releases it. `_oat_stack.py` already does so and does not change.
- **A4. Pooled penalty without the curves.** The penalty is `tr(Cov) + n |mean|²` of the curve pooled over
  folds (`_penalty_of`, `ctmle.py:6098`). One accumulator holds the count, mean and centred sum of squares
  per position and target, merged fold by fold. `cross_validate` and `_cross_validate_patient` both use it, so
  they still agree bit for bit. `cv_risk` moves in its last digits; equal candidates still tie exactly,
  because they run the same arithmetic on the same input. A fold's rows enter in fold order in both.

The selection folds now run before the analysis path. So a learner that fails in a selection fold raises before one that
fails on the analysis sample, and a learner that draws from NumPy's global generator (no `random_state`) gets other
draws under a user's `np.random.seed`. Seeded learners keep their digits.

### Part B

**Decision rule.** `greedy_rule` (`collaborative.py:1242`) and its tie rule do not change; `path` supplies its scores a
pass at a time, when the rule asks for the first move of a pass (the moves left, in try order, from the current
start).

1. Score every trial of the pass by B1 and B2, on the shipped mechanism fits (`_g1`, `_g2`).
2. The **contenders** are the trials whose reduced risk is within 1e-4 (absolute) of the smallest finite reduced risk of the pass,
   and every trial whose reduced risk is not finite or whose reduced targeting did not converge. The smallest is
   taken over unconverged trials too.
3. Score each contender by today's `position()` (`collaborative.py:1397`). Contenders that are **no-op moves** share one such score,
   the first one's. The winner still carries its own move, term sets and `dropped` count.
   - A treatment move is a no-op when the accepted treatment model is not empty and the move's column is aliased in every split. From the empty
     model it is never one: that model is a weighted share computed by hand (`collaborative.py:1011-1014`), whose last digits differ from an intercept-only
     Newton fit.
   - A censoring move is a no-op when, in every split, its column is aliased or the split has no fitted node.
   - An aliased column enters neither the fit nor the prediction, and aliasing it leaves the other columns' status as it was, so
     the fit is then the accepted one, bit for bit.
4. If a contender with a finite reduced risk has a shipped risk that is not finite, or that differs from it by more than 1e-5, score the whole
   pass by `position()`. A trial that is not finite in both is no disagreement.
5. The rule reads the shipped risk of a contender and the reduced risk of every other trial. So the winner's risk, and
   `current` in the next pass, are always shipped values, and exact ties are decided as today.

The winner's arrays are kept from step 3. Restart states, the selected position, losses, penalties and estimates are
therefore today's bits. The rule can choose another trial only if a reduced risk is too high by nearly 1e-4 on a trial that is not a
contender. The largest gap measured is 1.0e-6, 100 times smaller. The band is absolute because the loss is a sum of unit losses with weights of
mean one: trials differ by amounts that do not grow with n, while a relative band takes in every trial at n 30,000 (second review). At the
cell sizes bands of 1e-4 and 1e-6 give nearly the same contenders, except with redundant covariates, whose no-op moves share a score. The two thresholds are
constants with this reason beside them.
The origin of a path is scored by `position()`. A branch with no positive-weight row in the arm uses `position()`
throughout, because the reduced solve would have no rows.

- **B1. Reduced solve.** Targeting arm a at horizon t moves no other level and reads no later node. A row with
  `A != a` has a zero clever covariate at its observed level, so it adds nothing to the score or its scale. The
  trial solve calls the shipped `solve_per_horizon` on the rows with `A = a` and positive weight, nodes up to
  t, and level a alone. The score and its scale both divide by the row count, so their ratio, which the
  stopping and step rules read, does not depend on it. (The fallback fluctuation, `hazard.py:_newton`, scales its
  gradient over every row at risk, so there the inner stop can differ; the reviewer measured a 6e-14 gap.) Two terms are restored outside the solve: the loss of
  the other arms' rows, constant within a pass, and the penalty (24) over **every** row of positive weight
  (zero under `penalty=False`, as in `score`).
  The finite-difference step reads the largest covariate over the cells it is given, so iterates agree
  to that step's error, not bitwise.
- **B2. Reduced build.** The censoring linear predictor is a node intercept, plus the treatment term at a, plus
  one product of the baseline columns; today that product is recomputed for each node and level
  (`collaborative.py:1038-1042`). Only active columns enter it, as in `_predict`, in the shipped
  order. A fit that did not converge is predicted by today's `retention()`: its coefficients can be so large that the order
  of the sum shows in the risk. The last treatment prediction and the last
  censoring product are kept, because every trial of one mechanism in a pass shares the other.
- **B3. One sweep a Newton step.** `_newton_passes` (`collaborative.py:720`) reads the design twice for each step: once for the deviance of the
  new coefficients, then again at the same coefficients for the score and information. One sweep computes all of them, and the
  largest linear predictor that the separation check reads after the loop. The sums, halvings, stopping rule and
  least-squares fallback are the same operations in the same order, so the coefficients and `converged` are the same bits.
  It applies to every fit of the search.

**Considered and dropped.** Starting a trial's Newton fit at the accepted coefficients (rev 2) saves more, but near-collinear covariates
then stop at other coefficients and the estimate changed (second review, finding 1). A guard on the residual closes the cases found, not
the class. Deciding aliasing once per split from a shared factor would save about a sixth more of the Newton time, but it takes
a threshold decision from other arithmetic. Neither is needed for the gain.

**Records.** `candidate_pairs` and `target_solves` keep today's meaning, the trials scored, so the planned pairs and
solve range stay as they are. Mechanism fits and their caches do not change, so neither does the planned Newton count.
`_PathCounts` keeps `rebuilt` (a position built a second time) and gains `exact`, the calls of `position()`. `SearchWork` says that a trial's solve is the
reduced one. The price's solve and build terms become reduced ones, plus shipped solves: one per pass at the low end; at the high end two passes per step and,
in each, a quarter of the trials (B-large, the largest share measured without redundancy) or one, whichever is more. The reduced and
Newton terms are calibrated with the X169 method (`_selection_cost.py` names the grid and the archived
scripts). The memory guard is checked again on its own grid (`_memory_guard.py`, `SELECTION`); B adds one reduced candidate, the two kept
predictions of B2 and one risk per trial, and constants move only if a cell reads above its prediction.

### Files

`ctmle.py`, `collaborative.py`, `_selection_cost.py`, and `_memory_guard.py` only if its check
fails. No edit to `hazard.py` or `glm.py`; both are called as they are.

**Shared files.** Batch H row X230 (docs) edits the width rule in "The search's cost" of
`collaborative-tmle.md`, and batch E row X279 edits the clustered refusal text in `ctmle.py`. Neither touches a
function this plan changes; `crossfit.py` is batch E and H's, not this row's. Whoever merges second resolves
text only. X137's remaining parts work in the hazard walk, the sequential baselines, the g-formula and panel
ingestion. The one possible meeting point is `_memory_guard.py`, where X140 touches only `SELECTION`.

## 4. Tests

These pass unedited: `test_ctmle_candidate_sequences.py`, `test_ctmle_search_counts.py`, `test_ctmle_multi_arm_selector.py`,
`test_survival_ctmle.py`, `test_survival_ctmle_blocked.py`. `build_path` and the pure function `_indexed_path` stay,
because these tests and the witness harness use them. `cross_validate` takes the path length instead of the path.

Edited, each keeping the property it guards:

| file | edit | still fails when |
| --- | --- | --- |
| `test_survival_ctmle_retention.py` | the assertions on `rebuilt` stay; new: no `(terms, n_steps)` key reaches `position()` twice in a pass; the source-line mutation moves to the pass code | a position is built twice, or more than the accepted, the best and one trial are alive |
| `test_survival_ctmle_planned_work.py` | the build bound reads `exact`; the Newton count does not change | a term set or a split is miscounted |
| `test_patience.py` | the stub sets the declared length | a fold path is read past the analysis path |
| `test_ctmle.py`, `test_simulated_confounding.py` | `cross_validate(len(path))` where they call it | as now |
| `test_ctmle_cache_retention.py`, `test_ctmle_slim_path.py` | the analysis path holds one position's arrays, not slim candidates with recipes | an array per position returns |
| `tests/canonical/ctmle_sequence_witness/harness.py`, `ctmle_sequences/power_probe.py` | the capture hooks the iterator the fit now reads | the replay finds no analysis selector (it raises) or another path |

New tests:

| new test | fails when |
| --- | --- |
| A: pinned estimates and `CTMLESelection` fields per strategy, taken at the baseline, estimates exact and `cv_risk` to 1e-12 relative; binary and three-arm, weights, missing outcome, single split, `repeats=2`, a bootstrap replicate, `PropensityArrays`, `patience=` | any A step changes a result |
| A: accumulator against `_penalty_of` on curves with a nonzero mean per fold, unequal folds, two targets | the between-fold term is dropped (mutation: remove it) |
| A: traced peak of a path of L and of 2L positions at fixed n and p (`discrete`), and of 20 and 40 penalties | an array per position returns |
| A: a NaN first option in a pass and in `final_step`, and all options NaN | the non-finite rule is lost |
| B: reduced against shipped risk, 1e-5 absolute, over every trial of small paths: horizon 1, middle and T; both arms; weights with zeros; an outer split; a held empty cell and a held full cell; a node with no censoring and one with all censored; the fallback fluctuation forced; `max_iter=1`; `penalty=False`; the near-collinear designs of section 2 | a cell the score reads is dropped |
| B: mutations of B1: penalty over `A = a` rows only; no other-arm loss; nodes cut at t - 1. Each must break the test above | the comparison is blind |
| B: pinned `SurvivalSelection` and estimates, bit for bit, with B1 to B3 together: every design of the rule table in section 2, with and without the penalty. Each redundant or uncensored design first asserts that a trial ties `current` exactly | a ranking or a kept array changes |
| B: mutations of the decision rule: the reduced risk stands as `current`; the contender band is zero. Each must change the search on a pinned design above | the pinned designs do not reach a tie |
| B: no-op rule. A rare covariate, constant in a training fold, is the first treatment move: its score is its own `position()` value. Mutation: drop the "not empty" condition. On an uncensored panel no treatment move is a no-op | a shared score is not the shipped one |
| B: a reduced risk 5e-5 too **low** on the winner triggers step 4, and the result is unchanged; so does a shipped risk that is not finite on a finite reduced one | the self-check is dead |
| B: a reduced risk 1e-3 too **high** on the winner loses that trial without a rescore: the documented limit of the rule | the limit moves unnoticed |
| B: a selection fold with no training row in the arm (declared split) gives today's result | the empty solve returns |
| B3: new against the present `_newton_passes`, kept in the test as the reference, equal bits: dense and blocked fits, separated, near singular, a halved step, a non-finite deviance, zero weights | the iteration changes |

## 5. Acceptance runs

Fixed now, before any candidate run. Fresh process per run, baseline and candidate alternating, 3 pairs per
cell, one BLAS thread, `n_jobs=1`; report every pair, the median ratio and the range. A
cell passes when its median meets the limit and no pair is worse than 1.10 times the limit. Budget: 60 min
and 14 GB a run. Every cell must also give the baseline's selection and estimates, exactly.

**Fixtures.** Part A: `make(n, p, seed=1)` of `probes/prof_point_common.py`, a binary outcome and treatment on normal covariates,
`estimands=["ate"]`, default folds (5 outer, 5 selection), `random_state=0`, outcome learner scikit-learn
`LogisticRegression()`, treatment learner L0 of the same file (a logistic fit on the last five columns it is given). Part B: `make(...)` of
`probes/rule_common.py` (which reads `probes/proto_surv.py`) with seed 1 (half normal, half binary covariates), arms 1 and 0, scikit-learn `LogisticRegression()` for the
outcome, 5 selection folds, no outer split, `random_state=0`. The runner copies the three files unchanged and corrects only the path by which `rule_common.py` finds `proto_surv.py`.

| cell | primary limit | other limits |
| --- | --- | --- |
| A-ordered: n 100,000, p 100, `ordering=` given | peak RSS above the input at most 0.60 of baseline | wall at most 1.05 |
| A-ordered-300k: n 300,000, p 50 | at most 0.65 | wall at most 1.05 |
| A-lasso: n 100,000, p 20, default grid | at most 0.30 | wall at most 1.10 |
| A-greedy: n 20,000, p 20 | at most 1.05 | wall at most 1.05 |
| A-oat: n 100,000, p 100, `GLM()` for both learners | at most 0.90 | wall at most 1.05 |
| A-small: n 1,000, p 5, ordered and lasso | none | wall at most 1.10 or 0.2 s more |
| B-main: n 4,000, w 20, T 20, horizon 10 | wall at most 0.50 of baseline | peak RSS at most 1.10 |
| B-overlap: n 4,000, w 10, T 20, horizon 10, `strong=5` | at most 0.55 | peak RSS at most 1.10 |
| B-uncensored: n 4,000, w 10, T 20, horizon 10, `cens=False` | at most 0.50 | peak RSS at most 1.10 |
| B-redundant: n 4,000, w 10, T 20, horizon 10, `mode="scaled"` | at most 0.70 | peak RSS at most 1.10 |
| B-large: n 30,000, w 5, T 20, horizon 10, 2 selection folds | at most 0.65 | peak RSS at most 1.10 |
| B-small: n 500, w 3, T 5, horizon 3 | none | wall at most 1.10 or 0.5 s more |
| B-wide: 40 trials at n 100,000, w 100, T 20, horizons 5, 10, 20, with 30 accepted censoring terms | seconds per trial, Newton and one shipped solve included, at most 0.35 | risks within 1e-5 |
| 1M x 500 (A-ordered) | not run: traced slopes in n and p give the projection, labelled as one | |

The part B limits are the estimates of section 2 plus about a fifth. B-wide is a kernel measurement; its claim is stated as one. The public claim for part B is limited to the sizes the B cells
ran. The limits loosen at small w because each pass pays at least one shipped solve. A failed primary limit drops that
part and is reported; limits do not move. A-oat's saving is one design, so A3 stays for `oat` only if it passes.
If a baseline run passes the budget, its cell runs at half the n, and the packet says so.

**Registered studies.** None reruns: the change is result-preserving, and the pinned tests and the replay
tests of `ctmle-sequences` check it. If a recorded digest of `ctmle.py` or `collaborative.py` is gated, declare the
edit in `provenance-revisions.md`.

## 6. Plots and assessment

Unchanged for every plot, refutation, validation and sensitivity operation: no estimator, engine, target,
option, result class or support key is added. `CTMLESelection.plot` and `to_frame` read scalars that stay.
Refits (`_configured_for_refit`) and replays run the same search and are covered by the existing replay tests.

## 7. Docs

- `docs/technical-reference/collaborative-tmle.md`: "The search's cost" (the memory of a search), and lines 636-680 (what a
  solve and a Newton count are, the price terms, their calibration and the example prices).
- The `SurvivalCTMLE` docstring, and the module docstring of `_selection_cost.py`.
- `docs/technical-reference/longitudinal-tmle.md:4543-4570`: the positions the search holds and the guard's terms.
- `docs/technical-reference/point-treatment-tmle.md:3879`: `CTMLE` "builds whole designs the model does not count" is
  read again after A3; other `CTMLE` routes may still build them.
- `docs/roadmap.md` lines 692 and 693, optimization parts (j) and (k): what was delivered.
- `python -m tests.docs_impact` decides the rest.

## 8. Order of work

1. Pinned baseline tests, on main's code, first commit.
2. A4, A1, A2, A3, one commit each, with their tests.
3. B3, then the decision rule with B1 and B2, one commit each; the pinned survival tests after each.
4. Implementation review. Then acceptance runs (a runner thread; about 30 core-hours at most), then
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
