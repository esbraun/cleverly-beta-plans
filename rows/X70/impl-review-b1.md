# X70 (b1) implementation review

Reviewed: branch `x70-part-b1` in `/home/user/x70-b1`, commits 289a198..60b1e24 on base 7c81ba6,
against plan rev 3.2 (2.5, 3.4, 4.4) and the implementer's notes (`/home/user/x70-b1-notes.md`).
Reviewer: adversarial correctness review, 2026-11-13. No code under review was modified.

Targeted tests at head: `tests/unit/test_hazard_time_varying.py tests/unit/test_hazard_refusals.py`,
97 passed in 38 s (`-n 4`, with `PYTHONPATH=/home/user/x70-b1/src` because the shared venv imports
`cleverly` from `/home/user/cleverly-tmle/src` by default; anyone re-running must do the same, or
they test the wrong tree). Probe scripts are in
`/tmp/claude-0/-home-user/b976697b-405d-51bb-8295-65273d3dc964/scratchpad/probe*.py`.

## Verdict: fix, then proceed

The core design is right. The regrouped EIF is the shipped iterated-mean EIF. The node panel's
shipped score is the node bracket times `h_k`. The backward pass solves every term of `P_n D*`.
The influence curve is the right one, with no `n_k/n` factor and with cross-fit stitching as in
`sequential.py`. I found no error in the estimator's arithmetic on the configurations the tests
cover. One composition the docs call supported is silently wrong (finding 1, blocking). Most of the
mutation suite runs in a detection case where the covariate term is structurally zero at the
initial fit (findings 2 and 3). The tests do catch the defects, but only through second-order
effects, and the κ-tail mutation can vanish entirely. Both have cheap, concrete fixes, and no
redesign is needed.

## Findings

### 1. `markov_order=` drops the held treatment from the node hazard design (blocking)

`fit_hazards` builds the node-`k` design with `data.history_design(time, include_current=True)`
(`hazard.py:1162-1164`). Under a Markov window, `history_design` starts the treatment blocks at
`max(1, window_start(t) - 1)` and skips identity nodes (`data.py:3456-3461`). On a held design the
node-1 block, which is the treatment itself, therefore leaves every node with `window_start(t) > 2`.
At order 0 the node-3 hazard design of law (H) has 3 columns `(W1, W2, L3)` instead of 5. The fitted
hazards are then pooled over the arms. The plug-in also reads them at each arm's slot, so the
initial curve has no treatment effect at those nodes.

On the iterated-mean path, a static regimen regresses on followers only, so the missing column
there is constant and harmless. On the hazard path it is not. Evidence (`probe11.py`, `probe13.py`),
on law-as-data with saturated hazard and continuation learners and a **wrong** mechanism
(`DummyClassifier(strategy="prior")`), where outcome-side double robustness should make every fit
exact:

| fit | `markov_order` | miss |
| --- | --- | --- |
| hazard, later covariates (b1 path), `HeldLaw(censored=False)` | none | 3.3e-16 |
| hazard, later covariates (b1 path) | 0 | **4.6e-3** |
| iterated mean, same data, static arms | 0 | 2.2e-16 |
| hazard, `L1`-only design (shipped engine, newly reachable after the H2 narrowing), hazards reading `(k, A, W1)` only | 0 | **2.8e-3** (design at node 3: 1 column) |

At base, both rows were unreachable: H2 refused every block, `L1` included, and the data layer
refuses `markov_order` on a held design with no block at all. The docs now list `markov_order=`
among the carried settings ("the iterated-mean windows", longitudinal-tmle.md contract row
"settings"). `test_markov_order_zero_with_the_right_mechanism_is_exact` cannot see the defect,
because a correct mechanism makes the estimate exact whatever the hazard design is. This is the
CLAUDE.md "term that vanishes at the truth" case.

The `L1`-only row has a second problem. The window also drops `L1`, a baseline confounder, at later
nodes. So the "same estimate as declaring it in `baseline=`" statement in survival.md and in
scope-and-refusals.md has an unstated exception, since the baseline declaration refuses
`markov_order=` outright.

Note: with a known *policy* at node 1, the iterated-mean path misses too (2.3e-3 against 2.3e-3 on
the hazard path, `probe12.py`). The window drops the node-1 policy block from `outcome_design`. That
is pre-existing and outside (b1). It should get a roadmap note, but it is not this PR's defect.

Fix (either):
- (a) On a held design, keep the node-1 treatment block in every hazard design under a window
  (`fit_hazards`, `slot_design`, and the b1 node designs). For `L1`-only designs, either keep `L1`
  in the window or refuse `markov_order=` there.
- (b) Refuse `markov_order=` beside `survival_model="hazard"` (before any learner), and remove it
  from the carried-settings row and plan 2.5.8.

In either case, add the witness above: saturated outcome learners, a wrong mechanism, `markov_order=0`
and a law whose order-0 window plus the held treatment suffices, exact to `1e-8`. It fails today.

### 2. The detection case of the covariate-term mutations is structurally degenerate on held laws (should-fix)

Answer to open question (a): **yes, change plan 4.4.** The implementer diagnosed the
"no continuation term" case correctly, and the defect is broader than that one test. With a hazard
learner without `L_k` and a cell-mean continuation over `(W, A, s)`, every fitted node hazard is a
function of `(W, A)`. So `Q_{k+1}(H_{k+1})` does not depend on `L_{k+1}`, and the cell-mean
continuation reproduces it exactly. The covariate term `Σ h_k (Q_{k+1} - M_k)` is therefore exactly
zero at the initial fit. Measured as `max |P_n|` of the covariate part of the node scores (`probe1.py`):

| detection case | covariate term, initial panels | after the walk | unmutated miss |
| --- | --- | --- | --- |
| plan 4.4 (hazard and continuation both without `L_k`) | **8.3e-17** | 2.7e-4 | 6.8e-11 |
| hazard `Logistic()` on the full design (reads `L_k`, additive, misspecified), continuation `NoL(CellMeans())` | 1.9e-3 | 2.0e-4 | 1.1e-10 |
| same, two causes | 1.4e-3 | 2.9e-4 | 1.7e-10 |

So the main positive witness (`test_a_wrong_hazard_and_continuation_with_the_right_mechanism_is_exact`)
never exercises a first-order covariate term: all its correction runs through the hazard term. A
covariate-term mutation is visible there only through the walk's own movement of the continuation,
which is second order. That explains the implementer's 7e-5 to 8e-5 signals and the lowered
`MISSED = 1e-5` (`test_hazard_time_varying.py:50`).

Measured misses per mutation (`probe2.py`, `probe6.py`, `probe8.py`; "Lhaz" = hazard `Logistic()`
reading `L_k`; "Dummy" = continuation `DummyRegressor()`):

| mutation | plan case | Lhaz + `NoL(CellMeans)` | Lhaz + Dummy |
| --- | --- | --- | --- |
| no hazard term | 1.9e-2 | 3.2e-3 | 3.4e-3 |
| stale pseudo-outcome | 1.9e-2 | 3.9e-3 | 1.5e-2 |
| hard at-risk | 1.9e-1 | 1.9e-1 | n/m |
| weight with its own retention | **7.2e-5** | 2.1e-3 | 3.4e-3 |
| observed slot at a policy node | 6.8e-3 | 6.9e-3 | 4.7e-3 |
| κ without its tail, all horizons | **7.6e-5** | **8.1e-5** | **1.3e-10 (invisible)** |
| no continuation term | ~1e-7 (implementer) | 1.9e-3 at T=3 (implementer) | n/m |

(n/m: not measured.)

Fix:
- Amend 4.4 so the detection case of every mutation of a covariate-term component (no
  continuation term, own-retention weight, hard at-risk, stale pseudo-outcome, κ tail) is
  "hazard reading `L_k` but misspecified (additive logistic on the full node design),
  continuation without `L_k` (`DummyRegressor` or `NoL(CellMeans())`), correct mechanism". Keep the
  plan's case for the hazard-term mutations if wanted.
- Add the unmutated detection case as a positive exact witness at one and two causes. It is exact
  to about 1e-10 today, and it is the only exact witness in which the covariate term is first order.
- With those cases, restore `MISSED = 1e-3` (the plan's bar), except where finding 3 applies.

### 3. The κ-tail mutation is masked by joint targeting of every horizon (should-fix)

When every horizon `t >= k` is a target of the node walk, the walk solves the per-horizon prefix sums
of the continuation residuals. If the tail ratio `(F^ν(t) - F^ν(s))/S^ν(s)` is the same for every unit,
the mutated score family spans the correct one, so the mutation changes nothing. With a `Dummy`
continuation the κ-tail mutation is **undetectable** (1.3e-10). With the test's learners it shows only
through the unit variation of the tail (8e-5). This is a property of the construction, not a bug.
But it means the current test (`test_mutation_continuation_kappa_without_its_tail`, `T = 4` and all
horizons) is near-blind.

Fix: run the detection on a fit reporting `horizons=[t_max]` only, where the walk solves one target
per node and the tail enters at first order (`probe7.py`). The measured misses are 1.0e-3 (plan case),
5.5e-4 (Lhaz + `NoL(CellMeans)`) and **1.4e-2 (Lhaz + Dummy)**. Keep the `T = 2` control. Record the
masking argument in 4.4 so that nobody later "simplifies" the test back to all horizons.

### 4. Node-bound diagnostics are dropped on the b1 path (should-fix)

The shipped path stamps `share_clipped` and `bound_excludes_data` on every record and warns once
(`HAZARD_BOUND_EXCLUDES_DATA`, `ConvergenceWarning`) when a bound excludes a cell
(`hazard.py:2765-2795`, called from `target_regimens`). `target_time_varying` never calls
`_bounded_records` or `clipped_shares`. So on a b1 fit with `node_bounds=` a bound that excludes data
is silent. The record's fields stay empty, and the summary line (`_summary.py:1166-1171`) never
prints. The panel does compute `excluded` (`hazard_backward.py:586-603`). Fix: stamp each node panel's
sub-node-0 shares and excluded cells onto the regimen record (mapping sub-node 0 to node `k`), warn
once, and add a test with a bound that excludes a cell.

### 5. Untested branches and newly opened configurations (should-fix)

- A continuous-dose modified treatment policy at node 1 runs the `slots is not None` branches of
  `node_slots` (`hazard_backward.py:349-353`, `365-377`), which no test reaches. It works:
  `Shift(1.0, cap=2.0)` on `HeldLaw(arms=3)` read as `continuous_treatment=["A"]`, with `exact_bins()`
  and `_ATOM_CHECK=False`, is exact to 8.4e-11 (wrong learners) and 1.4e-10 (Lhaz)
  (`probe3.py`). Add it as a witness, then drop "the tests cover a modified treatment policy on a
  categorical node only" from the contract row.
- Iterated-mean pooled censoring on an `L1`-only design is newly reachable (open question (b)), and
  only the hazard path is tested. The iterated-mean fit equals the baseline-declared fit exactly
  (difference 0.0, `probe5.py`). Add `survival_model="iterated_mean"` to the parametrization of
  `test_a_covariate_at_node_one_alone_is_the_baseline_fit`.
- `clusters`, `iterate="best"` and `n_bootstrap` are listed as carried, and none is exercised on this
  path. A one-line smoke of each would do.

### 6. Continuation fits are absent from `nuisance_models()` without an omission (should-fix)

Deviation 3 leaves the continuation learners out of the nuisance report, and the report says nothing
about it. `validation/longitudinal.py:_hazard_nuisances` reports the node hazards only. A user who
reads that report on a b1 fit sees every nuisance model except the regressions of the future. At
minimum, add one `LongitudinalNuisanceOmission` per node and regimen that names the continuation.
Better, score each continuation against its soft pseudo-outcome.

### 7. `_TARGETED` module flag (nit now, should-fix before the study uses it)

`target_time_varying` reads the global once at entry (`hazard_backward.py:1229`). No production code
writes it, so a single-process fit cannot leak it. Tests use `MonkeyPatch`, and xdist workers are
processes. The risk arrives with the study's targeting-necessity family. If that family flips the
global in a process that also runs targeted fits in threads (or under a joblib threading backend),
fits interleave unpredictably. The untargeted run also reports Wald intervals and statuses as if
targeted, with `warn=False`. Fix: pass `walk: bool` through `target_time_varying` from a private
`LTMLE` attribute, or use a `contextvars.ContextVar`. Stamp the untargeted run on the record (for
example `algorithm="untargeted"`), so that its intervals cannot be mistaken for a fit's.

### 8. Fold collapse under cross-fitting (no defect; doc nit)

Question 5: `g_bounds=(0.01, 1.0)` in `test_cross_fitting_covers_the_truth_and_solves_every_node` is
`DEFAULT_LTMLE_G_BOUNDS` (`utils/bounds.py:38`), so a real user gets that bound unless they override
it. With an explicit `g_bounds=(1e-8, 1.0)` on the same draw (`probe4.py`, seeds 0-2), the "never"
arm reaches `max_weight` 1e8. A `ConvergenceWarning` follows ("stopped after 20000 step(s) with a
relative score of 0.37"), then an SE of about 1,870 and a `SparseInfluenceWarning`. That is loud,
not silent, and it is the shared mechanism code of the iterated-mean path. The zero predictions come
from the test learner `CellMeans` on unseen cells. No refusal is needed. Nit: say in the test
docstring that `(0.01, 1)` is the default, or omit the argument.

### 9. Smaller items (nits)

- `initial_levels` on the regimen record is node 1's initial plug-in, whose continuation was already
  fitted on *targeted* later nodes. It is not the untargeted estimator's plug-in, so it must not be
  used as "the initial misses" evidence, as `test_hazard_mtp.py` uses its counterpart. Say so in the
  `HazardFit.nodes` docstring.
- `_regimen_fits` flags node `k` as constant when any held cell of the node-`k` panel lies in a
  continuation sub-node (`hazard_backward.py:1380-1384`). That gives `constant_node_plugin`
  statuses at nodes whose own hazard is not held, which is conservative. Either document it or
  restrict the flag to sub-node 0 plus held continuation cells that mirror a held node hazard.
- The support reason reads "...differing on treatment. Survival_model='hazard' with covariates..."
  (the condition text is capitalized mid-sentence).
- `assert msm is None and not separable` (`estimator.py:5587`) guards a refusal invariant with an
  `assert`. The upstream refusals cover it today, but an explicit `RuntimeError` would survive `-O`.
- With no `pseudo_learner` and a bare classifier as `outcome_learner`, the fit fails inside sklearn
  ("Unknown label type: continuous"). The iterated-mean path behaves the same (pre-existing), but H6's
  narrowing now sends hazard users there, so the docs' "defaults to `outcome_learner`'s library read
  as a regression" deserves "a library; pass `pseudo_learner` for a single classifier".

## Checks that passed

1. **EIF.** The identity `Z_k - Q̄_k = Σ_l (dN_l - λ_l)κ^l + (1 - ΣdN)(Q_{k+1} - M_k)` holds. The panel
   reads `_score_parts` with `inverse = hρ` and `events = p/ρ`, giving `h κ (p - ρν)`, which is the
   soft identity, and `κ` on the combined curve reduces to `1{l=j} - M_k` at sub-node 0 and the
   continuation's own ratio after it. Both terms carry `h_k` including `c_k`, as Rytgaard's
   `h^G_t` at `t = k + 1` requires. The test of own-node retention pins this, and it detects at
   2e-3 under the Lhaz case. The IC equals the iterated-mean IC and the exact EIF to 1e-10 under
   saturation, which pins the assembly and the `w/E[w]` scaling.
2. **Solving both terms.** Each node walk solves the node-`k` total score for every `t >= k`. No later
   score reads an earlier node: pseudo-outcomes flow down only, and `backward_pass` never revisits a
   node. The record sums `n_k/n` times the node scores, which is `P_n D*` exactly. Scale is a mean of
   absolute terms, so the `n_k/n` sum is the shipped scale (`test_a_panel_holds...` checks it to
   1e-12).
3. **Variance.** The curve is the per-unit sum of final-panel terms plus `Q_1 - ψ`, times the
   weight, with no `n_k/n` factor, which is correct, since that factor belongs to means only.
   Cross-fitting follows `sequential.py:51-64`. Each fold's untargeted pass trains its hazards and
   continuations on its training rows only (`fit_rows=train`, `train & at_risk(k+1)`). Held-out rows
   are stitched, and one pooled pass walks with the stitched offsets and the pooled targeted pseudo.
4. **Soft labels.** The sequential pseudo-hazards are `ν_j = ρ_j(1 - Σ_{i<j} ν_i)` with target
   `p_j/(ρ - Σ_{l<j} p_l)` and weight `w(ρ - Σ_{l<j} p_l)`, clipped into [0, 1] both by the learner
   and after it. The stacked node-major layout and the reshape agree. `soft_held_cells` reproduces
   `_held_cells` on binary events and fixes the review panel's 6 false-full cells. `node_bounds`
   apply to sub-node 0 only (`node_panel` builds `bounded[0]` alone).
5. **Refusals.** H2 (several nodes, any block, checked before H1), H6 (fit time, baseline-only),
   H28-H30 before any learner, H31 at the replay entry, pooled trigger (`k >= 2`), and the
   companions' triggers kept (`L1` included) all raise with explanations. Every hazard replay goes
   through `_refit_bound`, so H31 covers `truncation_curve()` and the bound sweeps.
6. **Docs.** Apart from findings 1, 4 and 5, the technical-reference section, the scope-and-refusals
   rows and order note, the user-guide paragraph and the invariants text match the code.

## Open question (b): pooled-censoring narrowing on the iterated-mean path

**Not result-moving on any shipped configuration, and correct.** `refuse_pooled_designs` runs only
when `hazard_pooling="pooled"` is declared (`estimator.py:5273`). The old trigger refused
every design with any block. The new one differs only on designs whose sole block is at node 1, and
those raised `CapabilityError` at base. So no committed study row can come from them, and no study,
hazard or iterated-mean, can move. The 11-study gate is sufficient for this change, and widening it
buys nothing.

The new iterated-mean configuration is correct. The stacked censoring design is `history_design`,
which reads `L1` at every node exactly as a baseline column (`stacked_design`,
`pooled_hazards.py:193-197`). Its fit equals the baseline-declared fit with difference 0.0
(`probe5.py`). Add that comparison as a test (finding 5). The one exception is `markov_order=` on an
`L1`-only design, where the window drops `L1` at later nodes (finding 1).

## Open question (a): the plan's 4.4 mutation case

**Change it**, as finding 2 states. The plan's detection case makes the covariate term exactly zero at
the initial fit on any held law, because a hazard without `L_k` plus a cell-mean continuation without
`L_k` keeps every fitted `Q_{k+1}` a function of `(W, A)`, which the continuation then reproduces.
Use "hazard reading `L_k`, misspecified; continuation without `L_k`; correct mechanism" for every
covariate-term mutation, add its unmutated fit as an exact witness, and run the κ-tail detection on
`horizons=[t_max]` (finding 3). With these cases the plan's `1e-3` bar holds for every mutation
measured. The "no continuation term" control's slow frozen walk at `T = 4` is a property of a walk
with frozen directions, not a defect. `T = 3`, as the implementer chose, is fine, and the plan should
say so.

## Re-review (commits b8be299..8978098)

**Verdict: merge-ready for (b1)'s scope.** The study (`hazard-time-varying`) and the G63 rows stay
open, as planned. Targeted tests at 8978098: `test_hazard_time_varying.py`,
`test_hazard_refusals.py` and `test_refusal_codes.py` give 178 passed (`-n 2`,
`PYTHONPATH=/home/user/x70-b1/src`). The probe is
`/tmp/claude-0/-home-user/b976697b-405d-51bb-8295-65273d3dc964/scratchpad/rr1.py`.

**Finding 1 (H32): fixed.** `refuse_hazard_markov` runs inside `refuse_hazard_design` after H3, H2
and H1, before any learner.
- Check order. A multi-node design with a block and `markov_order` gets H2 first. On a held design,
  H32 comes before H28 (`targeting="iterative"`), before the pooled trigger, and before H6 (an
  `L1`-only design with `pseudo_learner=`), which matches the documented order "H3, H2, H1, H32".
  The type is `CapabilityError` with code `api_redirection`. The message names the cause (the held
  treatment and an `L1` block leave the window) and both alternatives.
- The iterated-mean fit with `markov_order=0` still runs.
- The witness `test_the_window_would_pool_the_node_hazards_over_the_arms` is real. With the refusal
  patched off, the miss is 4.6e-3, above the 1e-3 bar, while the iterated-mean fit on the same data
  is exact. The patch targets `hazard_backward.refuse_hazard_markov`, which `hazard.py` calls through
  the module attribute, so the patch takes effect.
- I agree that no shipped result moves. At base, a held design with no block refused `markov_order`
  in the data layer. Any block hit H2, and a multi-node design hit H1. So `markov_order` never
  reached a hazard fit.

**Findings 2 and 3: fixed.** `covariate_case()` is a `Logistic()` hazard that reads `L_k`, a
`DummyRegressor` continuation and the correct mechanism. `MISSED` is back to 1e-3. The κ-tail
detection runs on `horizons=[t_max]`. The new test
`test_a_misspecified_hazard_reading_the_covariate_is_exact` is the unmutated exact witness with a
first-order covariate term.

**Finding 4: fixed.** `_bound_stamps` keeps sub-node 0 only. `clipped_shares` returns sub-nodes
counted from one, so its `sub == 1` filter is right, and `argwhere` counts from zero, so its
`sub == 0` filter is right. Both map to node `k`. `warn_bound_excludes` warns once per fit, and a
test pins the warning, the record fields and the summary line.

**Finding 5: fixed.** The suite now has the continuous-dose `Shift` witness, the pooled
iterated-mean `L1`-alone case, and a smoke test of clusters, `iterate="best"` and the bootstrap.

**Finding 6: fixed.** The nuisance report has one `continuation` omission per regimen, node
`1..t_max-1` and cause, which matches the nodes that have a continuation.

**Finding 7: fixed.** `_UNTARGETED` is a `ContextVar`. The `untargeted()` context gives records with
`algorithm="untargeted"` and a summary line that says so. After the block, a fit is targeted again
(`one_step`, miss 1.2e-10). The fold passes' discarded records also carry "untargeted", which is
harmless.

**Nits: fixed.** These are the `RuntimeError` in place of the assert, the condition text, the
constant-node comment, and the `initial_levels` docstring.

Remaining (non-blocking):
- The H32 message says "after node 1", which is exact only for nodes past `k + 2`. It reads
  correctly in context.
- The pre-existing iterated-mean policy-block drop under a window (finding 1, note) still deserves a
  roadmap line. It is outside (b1).
