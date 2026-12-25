# X140 plan: collaborative covariate searches at wide p

Rev 7, 2026-12-25. Rev 6 dropped the node padding of part B, which X137's hazard walk makes needless. Rev 7 names the comparison baseline of the acceptance runs as the code with X137, and the `cv_risk` tolerance of part A

Comparison plan under the
[review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md). Baseline and
every `file:line`: cleverly-tmle `eccc61e2` (main, 0.2.12). `ctmle.py` is `src/cleverly/estimators/ctmle.py`,
`collaborative.py` is `src/cleverly/longitudinal/collaborative.py`. Probes: [`probes/`](probes/).

## 1. Scope

Two parts, one cleverly-tmle PR, both **equivalent implementations**: the candidates, folds, losses,
penalties, stopping rules, reported numbers, labels and refusals stay as they are.

- **Part A, point `CTMLE`: memory.** A search holds memory that does not grow with the path length times n.
- **Part B, `SurvivalCTMLE`: time.** A trial is scored by today's operations on the cells it can move, so its risk is
  today's risk bit for bit. A mechanism fit reads its design once a Newton step, not twice.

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

**Part B, exact trial scores.** Three reviews showed that a trial risk that is only close to today's is not enough: exact ties are part of the
algorithm, and the targeting solve is so sensitive on heavy-tailed data that a change in the last digits can move a risk by 44
([third review](plan-review-3.md), finding 1). So a trial now does today's operations, in today's order, on fewer cells.
`exact_check.py` scores every trial of whole searches both ways and compares the risk, the iteration count and `converged` for equality:

| data | trials | not equal | scored by today's code |
| --- | ---: | ---: | ---: |
| heavy-tailed covariate, with and without near copies (the failing designs of the third review), n 200, T 4, 9 and 12 | 5,786 | 0 | 47 |
| affine copy, complement-coded pair, `2A + 1`, no censoring, n 300 and 1,200 | 9,775 | 0 | 0 |
| treatment coefficients times 6, n 300, with lognormal weights (sigma 2.5, a tenth zero) or horizon 1 | 1,889 | 0 | 30 |
| plain and strong treatment, n 250, 4,000 and 30,000, horizons 10 and 20 | 2,473 | 0 | 0 |
| two outer folds, n 500 | 1,212 | 0 | 0 |

The runs cover `penalty=False`, `max_iter=1`, `g_bounds=(1e-6, 1)` and 2 and 5 selection folds. 3,024 of the trials stopped at the iteration
limit. A run at 4 BLAS threads (n 30,000, 31 trials) was equal too. "Scored by today's code" counts the trials that needed the fallback fluctuation.

**Part B, what it saves.** One trial, `exact_big.py`, n 50,000, T 20, one BLAS thread, best of 3:

| cell | shipped | exact trial, censoring move | exact trial, treatment move |
| --- | ---: | ---: | ---: |
| horizon 10, 31 censoring terms | 2.24 s | 0.25 s | 0.20 s |
| horizon 20, 31 terms | 2.43 s | 0.43 s | 0.35 s |
| horizon 10, 6 terms | 1.41 s | 0.23 s | 0.20 s |

A censoring Newton fit in one sweep a step, with the same bits (`onesweep.py`): 2.5 to 2.0 s (506,676 stacked rows, 25 columns), 6.3 to 4.8 s
(50 columns). The new times are the measured iteration plus the unchanged aliasing pass.

`exact_cost.py` runs one full-data path at the size of each acceptance cell and prices the parts (seconds; the shipped cost of a pass is its winner's
times its trials). It asserts at every pass that the winner's two risks are equal.

| cell | Newton | shipped solves, all trials | exact trials | one shipped solve a pass | passes / trials | new / baseline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B-main | 29.0 | 88.5 | 18.8 | 4.3 | 45 / 892 | 0.39 |
| B-large | 18.9 | 62.0 | 11.0 | 12.2 | 17 / 87 | 0.47 |
| B-overlap | 7.1 | 28.7 | 6.5 | 3.0 | 26 / 252 | 0.42 |
| B-uncensored | 0.2 | 13.8 | 3.8 | 1.1 | 34 / 327 | 0.36 |
| B-redundant | 7.1 | 25.6 | 5.7 | 2.6 | 30 / 283 | 0.43 |
| B-small | 0.2 | 0.6 | 0.2 | 0.2 | 9 / 33 | 0.60 |

The last column takes B3 at 0.79 of today's Newton time, from the 25-column fit.

By the shipped price terms (`_selection_cost.py`), n 100,000, w 100, 20 horizons, 2 arms is about 2,250
core-hours of solves, 7,950 of builds and 1,970 of Newton fits, 12,200 in all. At trial ratios of 0.11 to 0.18 the new total is about 2,800 to 3,600:
**three to four times less**. This is a projection from the pilots. **It stays quadratic in w**: the row makes w of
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

The rule, its ties, the mechanism fits and their caches do not change. Only the way a trial's risk is computed does. The aim is
today's bits, so each step below is stated by what it leaves out, and nothing may be reordered.

- **B1. Exact trial solve.** Targeting arm a at horizon t moves no other level and no later node, and reads neither. A trial calls the shipped
  `solve_per_horizon` with the state, risk set, events and inverse cut to level a and nodes up to t (`q`, `empty` and `full` too; `observed` is zero; the logits are copied to a C-ordered array). Four things keep the bits:
  - **Every row stays.** Rows with `A != a` get `at_risk` false. The finite-difference step reads the largest covariate over all rows
    (`hazard.py:3747`), so dropping them changes the step.
  - **Scores.** A row with `A != a`, no weight or no person-node at risk has an exactly zero score and scale. The score
    terms are computed on the other rows and written into arrays of zeros of the shipped length and memory order, and the shipped mean runs over those.
  - **Sums over nodes.** At the baseline the scale row of `_score_block` was one NumPy sum over the nodes, which groups 10 numbers and the same 10 with 10 zeros
    differently, so a trial needed padding. X137 (`_closed_scale`, f6c19d1f) adds the nodes one after another, which gives the same bits on t nodes as on T. Part B is built on it, so there is no padding.
  - **The loss** is summed over the shipped `(n, T)` array. The cells of the other arm do not move within a pass, so they are filled once per pass; a trial
    writes its own cells. `selection_loss` has a clipped and an unclipped form, chosen by the clip count over all rows; both forms of the other arm's cells are kept.

  The penalty is `source_penalty` on every row, as now, and zero under `penalty=False`. The fallback fluctuation (`hazard.py:_newton`) sums over nodes in many
  places, so a trial that needs it stops and is scored by today's `position()`. The best such
  position is kept until the pass ends, and is not built again if it wins.
- **B2. Exact trial build.** The inverse is made for level a and nodes up to t only, by the shipped operations: the running product, `bound`, one over it.
  A split's censoring design is built once, by the shipped `_g2_design` and `_predict` steps, and only its node-indicator columns are overwritten from node to node. An indicator that is not an active column is skipped, and
  the others are placed by the active flags. So each
  node's product sees the same matrix, in the same shape and memory order, as today. Reusing one product of the baseline columns for all nodes would be faster but adds
  the terms in another order, and is not done. The last treatment prediction and the last two censoring predictions at level a are kept, because the trials of one
  mechanism in a pass share the other.
- **Winner and self-check.** `path` scores a pass at a time, when the rule asks for the first move of a pass. It then builds the pass's best trial, the first minimum in try
  order, by today's `position()` and keeps those arrays, as it keeps the best of a pass now. If the two risks are not equal (two NaNs count as equal), the pass is
  scored again by `position()`, without repeating any trial that `position()` has already scored in the pass. This should never happen. It protects a platform whose arithmetic
  depends on more than the values, shape and memory order, but it sees the best trial only. Everything the search hands on, the restart
  state, the fold scores, the selected position, comes from `position()`.
- **B3. One sweep a Newton step.** `_newton_passes` (`collaborative.py:720`) reads the design twice for each step: once for the deviance of the
  new coefficients, then again at the same coefficients for the score and information. One sweep computes all of them, and the
  largest linear predictor that the separation check reads after the loop. The sums, halvings, stopping rule and
  least-squares fallback are the same operations in the same order, so the coefficients and `converged` are the same bits.
  It applies to every fit of the search. The linear predictor and the deviance have their own `errstate` scope inside the sweep, and a
  rejected or last step makes no score and information, so no step raises or warns about a sum that today's code does not make.

**Considered and dropped.** A cheaper score that is only close to today's, with today's score deciding among the best (rev 1 to 3), failed three reviews,
each time on data where close was not enough; the exact trial is as fast. Warm starts of the Newton fits change the estimate for near-collinear covariates
(second review). Deciding aliasing once per split from a shared factor would save about a sixth more of the Newton time, but takes
a threshold decision from other arithmetic.

**Records.** `candidate_pairs` and `target_solves` count the trials scored, as today, so the planned pairs and
solve range stay. Mechanism fits and caches do not change, so neither does the planned Newton count.
`_PathCounts` keeps `rebuilt`, now the positions built at acceptance because the pass had not kept them, and gains `full`, the calls of `position()`, with a default. The price's solve and build terms become those of an exact trial, plus one shipped build and
solve per pass: one pass per step at the low end, two at the high end. The trial and
Newton terms are calibrated with the X169 method (`_selection_cost.py` names the grid and the archived
scripts). The memory guard is checked again on its own grid (`_memory_guard.py`, `SELECTION`). A trial's arrays are cut to one level and t nodes and it never
coexists with a second candidate under construction; the loss cells of a pass, the kept predictions and the censoring design of B2 (one column per fitted node of the whole panel, whatever the horizon) are new. Constants move only if a cell reads above its prediction.

### Files

`ctmle.py`, `collaborative.py`, `_selection_cost.py`, `hazard.py`, and `_memory_guard.py` only if its check fails. No edit to `glm.py`.
In `hazard.py`: `HazardInputs` gains one optional field, `cut` (the rows that score), `None` everywhere but in a trial. `_score_parts` hands a cut input
through a branch that does B1's scores, `_score_block` is unchanged, and `solve_per_horizon` raises a private exception
instead of the fallback when `cut` is set. With `cut=None` every path runs the lines it runs now.

**Shared files.** Batch H row X230 (docs) edits the width rule in "The search's cost" of
`collaborative-tmle.md`, and batch E row X279 edits the clustered refusal text in `ctmle.py`. Neither touches a
function this plan changes; `crossfit.py` is batch E and H's, not this row's. Whoever merges second resolves
text only. X137's remaining parts work in the hazard walk, the sequential baselines, the g-formula and panel
ingestion. They meet X140 in `_memory_guard.py`, where X140 touches only `SELECTION`, and in `hazard.py`, where X140 touches the two functions
named above. X137 is being built now: read its state before part B, and rerun `exact_check.py` on the merged code.

## 4. Tests

These pass unedited: `test_ctmle_candidate_sequences.py`, `test_ctmle_search_counts.py`, `test_ctmle_multi_arm_selector.py`,
`test_survival_ctmle.py`, `test_survival_ctmle_blocked.py`. `build_path` and the pure function `_indexed_path` stay,
because these tests and the witness harness use them. `cross_validate` takes the path length instead of the path.

Edited, each keeping the property it guards:

| file | edit | still fails when |
| --- | --- | --- |
| `test_survival_ctmle_retention.py` | the assertions on `rebuilt` stay; new: no key reaches `position()` twice in a pass; the source-line mutation moves to the pass code; `test_the_record_counts_the_solves_and_candidates_of_each_path` compares `solves` and `candidates` with the trials scored, and `full` with the calls of `position()`; `test_a_rule_the_retention_does_not_follow_gets_rebuilt_positions` asserts instead that an accepted key with a restart was not its pass's first minimum and was built when the rule asked for it | a position is built twice, or more than the accepted, the best and one trial are alive |
| `test_survival_ctmle_planned_work.py` | the build bound reads `full`; the lower bound of 1,000 core-hours in `test_r0_price_states_its_extrapolation` and its docstring follow the new calibration | a term set or a split is miscounted |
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
| B: trial against `position()`: risk, iteration count and `converged` **equal**, over every trial of small searches on every design of section 2, and: horizon 1, middle and T, with T on both sides of 8 and 16; both arms; weights with zeros; an outer split; a held empty cell and a held full cell; a node with no censoring and one with all censored; the clipped loss; the fallback; `max_iter=1`; `penalty=False`; more rows than one row block. The heavy-tailed design asserts that a trial reaches the iteration limit | any bit of a trial moves |
| B: mutations, each of which must break the test above: rows with `A != a` dropped; the off-arm loss left out; the off-arm clip count left out; the penalty over the arm's rows only; nodes cut at t - 1; the baseline product shared between nodes | the comparison is blind |
| B: pinned `SurvivalSelection` (with `cv_risk`) and estimates, bit for bit within a run: the new search against a search with every trial scored by `position()`, on the same designs, with B3 in both. Each redundant or uncensored design first asserts that a trial ties `current` exactly | a decision or a kept array changes |
| B: a trial risk changed by one unit in the last place on the best trial triggers the rescoring, `full` counts it, no key repeats, and the result is unchanged | the self-check is dead |
| B: a trial makes no array of the shipped `(n, T, L)` size: at T 40 and horizon 5 the traced peak of a later trial of a pass is below a quarter of `position()`'s, and of the first trial below half | the cut is lost |
| B: a selection fold with no training row in the arm (declared split) gives today's result | the empty solve returns |
| B3: new against the present `_newton_passes`, kept in the test as the reference, equal bits: dense and blocked fits, separated, near singular, a halved step, a non-finite deviance, zero weights | the iteration changes |

## 5. Acceptance runs

Fixed now, before any candidate run. Fresh process per run, baseline and candidate alternating, 3 pairs per
cell, one BLAS thread, `n_jobs=1`; report every pair, the median ratio and the range. A
cell passes when its median meets the limit and no pair is worse than 1.10 times the limit. Budget: 60 min
and 14 GB a run. Every cell must also give the baseline's selection, `cv_risk` and estimates, exactly; in the A cells `cv_risk` within 1e-12 relative (A4, section 3).
**The baseline of these runs is the code with X137 and without X140**: cleverly-tmle `394c8a57`, or main once X137 is on it. X137 moves the last digits of survival fits (at most 4.4e-12) and their speed, and neither belongs to this row. No limit changes.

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
| B-redundant: n 4,000, w 10, T 20, horizon 10, `mode="scaled"` | at most 0.55 | peak RSS at most 1.10 |
| B-large: n 30,000, w 5, T 20, horizon 10, 2 selection folds | at most 0.60 | peak RSS at most 1.10 |
| B-small: n 500, w 3, T 5, horizon 3 | none | wall at most 1.10 or 0.5 s more |
| B-wide, trials: n 100,000, w 100, T 20; at each of the horizons 5, 10 and 20, 20 censoring and 20 treatment trials beside 30 accepted censoring terms (the treatment term and the first 29 covariates) and 5 accepted treatment terms (the first 5), arm 1, full branch, start state of the first pass, mechanism fits made before the clock starts | build, solve and score: the 40 exact trials plus one shipped solve, at most 0.25 of 40 shipped trials, at each horizon | risks equal |
| B-wide, fits: one censoring fit of the same data, 30 covariates and the treatment term | at most 0.90 | coefficients equal |
| 1M x 500 (A-ordered) | not run: traced slopes in n and p give the projection, labelled as one | |

The part B limits are the estimates of section 2 plus 28 to 39%, because the estimates leave out what a fit does around its paths. B-wide's trial limit comes from measured trials of 0.07 to 0.18
of the shipped time and its fit limit from 0.82 ([fourth review](plan-review-4.md)). It is a kernel measurement; its claim is stated as one. The public claim for part B is limited to the sizes the B cells
ran. The limits loosen at small w because each pass pays one shipped solve. The B-wide fit limit decides B3 alone: if it fails, B3 is dropped and the other B cells run again without it. Any other failed primary limit drops that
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
3. B3, then B1 and B2 with the pass-at-a-time `path`, one commit each; the pinned survival tests after each.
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
