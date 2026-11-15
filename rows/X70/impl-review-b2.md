# X70 (b2) implementation review

Reviewed: branch `x70-part-b2` in `/home/user/x70-b2-impl`, commits a26bf829 (code), 07ad6f44
(study declaration) and bf41ad21 (docs) on base 695adae2 (main 619ce112, #677 and the unmerged
`x70-a-report` fix). The spec is plan rev 3.6: 1.2 (H2, H23, H26 and H27), 2.5.7, 3.4 ("(b2) at
`main` da494a02"), 4.4 ("(b2) additions"), section 5 (the (b2) declared design and its cost) and
section 6. I also read plan review 4, the implementer's account of the witness shortfalls, and
`CLAUDE.md`, `contributing.md`, `testing-strategy.md`, `method-benchmarking.md` and
`guide/studies.md`. Reviewer: independent implementation review, 2026-11-14. I modified no code
under review.

Tests at head ran with `PYTHONPATH=/home/user/x70-b2-impl/src:/home/user/x70-b2-impl`, one BLAS
thread and `-n 4`. These passed:
- `test_hazard_time_varying_multinode.py`, the study design test, `test_hazard_refusals.py` and
  `test_longitudinal_mixed_node.py`: 216 in 41 s;
- the plot matrix, capability-row sweep and sweep-coverage tests, restricted to hazard kinds and
  the new family: 32 and 77;
- `test_documentation_prose.py`: 25;
- links, roadmap layout, refusal codes and study provenance: 5,144.

The probe scripts are in `/tmp/claude-0/-home-user/b976697b-405d-51bb-8295-65273d3dc964/scratchpad/b2/`:
`witness.py`, `run0.py` to `run7.py`, `margins.py`, `held_status.py`, and the `mut_*.py` pytest
plugins.

## Verdicts

**Implementation: approve after the should-fixes.** The estimator is right. With covariates after
baseline, (b2) is the (b1) backward pass with a multi-node slot rule. It builds no treatment path
and never reaches the path engine or H17. On law (M) with saturated learners the influence curve
equals the iterated-mean curve and the exact EIF within `1e-10`, for static arms, the rule and a
policy that reads $A_{k-1}$. The refusals match plan 1.2, and I found no silent path to a
different estimand. I applied three independent mutations, and the suite caught each one. The
should-fixes are about the docs, the smoke gate and coverage. None of them is in the arithmetic.

**Study design: not ready for pilots. Change the law (course (ii) below), then pilot.** The
shortfalls are only partly structural. The rule's slot witnesses are structural under
`outcome_correct`. The walk repairs a slot defect at a static or rule node under any mechanism I
tried. The untargeted plug-in shows the same defects at -4.19 and +1.49 SE. The policy's two
witnesses are not structural. With one plan revision of the 0.2 coefficient, both pass 1 SE on
every arm, `both_correct` and calibration included. The declaration also states a false reason
for the rule's shortfall. And its smoke gate is read by no code.

## Findings

### 1. The policy witnesses can reach 1 SE, and the rule's shortfall has the wrong reason (must-fix for the study)

**Evidence.** `witness.py` rebuilds the design test's exact limits on law-as-data (`run0.py`
reproduces `WITNESS_GAPS` exactly) and varies the law. All gaps are in efficiency SEs at
n = 2,000.

| witness | declared, `outcome_correct` | declared, untargeted (correct hazard and continuation) | declared, `both_correct` | policy $0.05 + 0.3[L_k=+1] + 0.6A_{k-1}$, `outcome_correct` | same policy, `both_correct` | same policy, untargeted |
| --- | --- | --- | --- | --- | --- | --- |
| level plan, rule | 0.112 | **-4.186** | 0 | 0.112 | 0 | **-4.186** |
| held slot, rule | -0.190 | **1.493** | 0 | -0.190 | 0 | **1.493** |
| level plan, policy | 1.626 | -0.421 | 0 | 0.857 | 0 | -0.514 |
| held slot, policy | -0.496 | 0.775 | 0.557 | **1.325** | **2.193** | **1.951** |
| policy prefix | 0.150 | 0.150 | 0.150 | **1.143** | **1.143** | **1.143** |
| observed slot, policy | 2.157 | n/m | n/m | 3.497 | n/m | 3.497 |

(n/m: not measured.)

Three readings follow.

- **The rule's slot defects are large but repaired.** The level-plan defect moves the rule's
  untargeted plug-in by -4.19 SE, and the held slot moves it by +1.49 SE. The targeted
  `outcome_correct` limit keeps 0.11 and -0.19 of that. At a static or rule node every follower's
  observed $A_k$ is the slot, so the walk fits the slot's hazard to the followers' own events. Any
  positive weight removes most of the defect. A cruder `outcome_correct` mechanism reaches only
  -0.71 (logistic in $W$ alone) and -0.61 (a constant prior). A stronger $b_L$ reaches 0.32 at
  2.7, but there the cumulative mechanism falls to 0.008, below 0.01 (`run1.py`, `run2.py`). So the
  shortfall is structural for the targeted arm. The stated reason is wrong, though. Both the design
  test's `BELOW_FALLBACK` comment and the evidence page say "the rule's followers hold different
  treatments at consecutive nodes only when $L$ changes, which the Markov covariate makes rare".
  At node 2 the rule's $A_2 = [L_2 = +1]$ differs from $A_1 = W_1$ for about 35% to 65% of
  followers, and the untargeted gap of -4.19 shows the defect is not small. CLAUDE.md requires
  every statistical claim to be accurate.
- **The policy-side defects change the regimen's mixture**, so the walk cannot repair them. The
  prefix mutation and the held branch at a policy node (one slot, $q = 1$ at $A_1$) both change
  $q$, the density that defines the target. The fit then targets that other estimand exactly, under
  every configuration: the prefix gap is 0.150 under `both_correct`, `outcome_correct` and
  untargeted alike (`run7.py`). These witnesses therefore show on every policy arm, the 4,000-draw
  calibration arm included, not only on `outcome_correct`. Their size is set by the policy's
  $A_{k-1}$ coefficient alone. The implementer is right that 0.2 caps them.
- **Raising that coefficient** to $q_k = 0.05 + 0.3[L_k=+1] + 0.6A_{k-1}$, with every other
  coefficient as declared, lifts the prefix gap to 1.14 SE and the policy's held slot to 1.33 SE
  (2.19 SE under `both_correct`). The policy's level-plan gap falls from 1.63 to 0.86 SE, and the
  observed slot rises to 3.50 SE (`run3.py`, `run6.py`). The static arms, the rule, positivity and
  follower mass do not change, because the policy keeps $q \in [0.05, 0.95]$ on every path. The
  largest weight ratio is $0.95 / 0.198 = 4.8$. Other points tried: (0.1, 0.4, 0.45) gives 1.01,
  0.88 and 1.00 SE (level plan, held slot, prefix). Combining (0.05, 0.3, 0.6) with $b_L = 2.3$,
  $b_0 = -1.5$ puts all three policy witnesses at 0.94 to 1.21 SE, with $g \in [0.18, 0.82]$ and a
  cumulative mechanism of 0.0107 (`run5.py`).

**What a gated arm can detect.** A double-robustness arm fails when its 99% interval of
standardized bias clears the 0.25 margin. At 1,200 draws that takes a gap above
$0.25 + 2.576/\sqrt{1200} = 0.32$ spreads. By `sizing.bias_discriminated_probability`, the gaps
0.11, 0.15 and 0.19 SE are detected with probability 0. The gap of 0.50 SE is detected with
probability 1.00, 0.99 and 0.59 at spreads of 1, 1.25 and 1.5. The gap of 0.80 SE is detected
with probability 1.00 up to spread 1.5. So under the declared law no gated cell can see the rule's
slots or the policy's prefix. That is a real hole, not a missed floor that is only nominal.

**Fix.** Take course (ii) (see "Witness recommendation" below). The plan's text should then record
discrimination probabilities next to the SE gaps.

### 2. The smoke gate is read by no code, and its time threshold sits at the measured time (should-fix)

**Evidence.**
- `SMOKE_GATE` (`canonical_hazard_time_varying_multinode.py:578`) computes `cleared` and writes
  `smoke.json`. No entry point calls it: no `__main__`, and neither the pilot nor `regenerate.py`
  runs it. Nothing reads `smoke.json`, which is not committed.
- `TestTheSmokeGate` checks the gate's logic on a monkeypatched cell only. Plan section 5 says "the
  design test fails when a measured per-fit time exceeds twice the cost table's", and
  `guide/studies.md` says "Declared smoke and exactness gates must be read by code, not by eye".
- I reran `SMOKE_GATE(replicates=2, output=None)`. `mechanism_correct` took 2.37 and 2.32 s, and
  2.57 s in a separate timing. The threshold is $2 \times 1.3 = 2.6$ s, so the gate is within 1% to
  10% of failing on an idle machine. A loaded cloud runner will likely fail it.
- The other cells took 0.81 to 1.47 s (`crossfit` 1.49 to 1.65 s). Walk steps were 5,919 to 6,070
  for `mechanism_correct`, against 735 to 2,819 elsewhere.
- The smoke times only the n = 2,000 configurations and `crossfit`. It does not time the ladder
  rungs, the untargeted plug-in or the iterated-mean difference fits. The plan says "each smoke
  times one replicate of every cell".

**Fix.**
- Give `COST_SECONDS` an entry per configuration. Declare `mechanism_correct` at 2.5 s and the
  others at 1.3 s. The cost line is re-declared anyway; see "Cost" below.
- Add the missing cells to the smoke.
- Give the smoke an entry point, and commit `smoke.json`.
- Add a design-test check that reads `smoke.json`: `cleared` is true, and every time is at most
  `COST_FACTOR` times its entry. It is written with the smoke commit, as the pilot readings are.

### 3. Roadmap closed, and a delivered row that calls an unregistered study "registered" (should-fix)

**Evidence.** bf41ad21 removes X70 from `docs/roadmap.md`, including its acceptance line "a
registered study for each part". It adds a `roadmap-delivered.md` row that says (b2)'s "registered
study `hazard-time-varying-multinode` is written and not yet run". The record is not registered:
`test_the_study_waits_for_its_run` asserts `study.STUDY not in registered()`. If the branch merges
only after the declared run, as (b1) did, the row is wrong until then and must be rewritten at
registration. If it merges earlier, X70 closes before its acceptance holds.

**Fix.** Keep X70 in the roadmap, with "(b2) shipped, its study declared", until the registration
commit. Move it to delivered in that commit, in the words of the passed run. Alternatively, keep
the row and add its rewrite to `regenerate.py`'s registration step. In either case, drop
"registered" from the row now.

### 4. Doc accuracy on the reader and evidence pages (should-fix)

**`docs/user-guide/survival.md`**, in the dropdown "what the hazard model refuses":
- "refuses a plan that shifts a dose or tilts the odds of treatment". Every node is categorical
  here (H22), so a modified treatment policy moves a level and shifts no dose. The page already
  says "moves everyone up one treatment level" two paragraphs earlier.
- "Its message points to the default model, which fits that plan." This is false for a tilt of an
  estimated mechanism. That tilt meets `LTMLE_TILT_REFUSAL`, and the default model refuses it too.
  Say "tilts known treatment probabilities". Alternatively, name the second case and its route
  (`IPSI`).
- In the new paragraph, "No registered study measures this fit yet" leans on the package's
  registry vocabulary, which CLAUDE.md asks the data-scientist pages to avoid.

**`method-evidence/hazard-time-varying-multinode.md`**:
- The limitations row "the slot witnesses above their floor" should read "below".
- The shortfall paragraph repeats the wrong rule reason (finding 1).
- If course (i) is taken instead, the page should give each witness's discrimination probability
  at its arm's size, not only "below 1 SE".

**`longitudinal-tmle.md`**, new section: "a known rule $d_k(H_k)$" with
$H_k = (W, \bar L_k, \bar A_{k-1})$. A rule reads `history_frame`, $[W, L_1, \ldots, L_k]$, and
never the earlier treatments (`regimen.py:22-27`). Only a policy reads them. Write
$d_k(W, \bar L_k)$.

### 5. Overlap on the new plot family is covered only by its refusal (nit)

The plot matrix expects `overlap` to refuse on `hazard_time_varying_multinode`, because the sweep
fit's known policy is a ratio of probabilities. `overlap()` with no `regimen=` draws every regimen,
so the static arms' draw path on a (b2) fit is never exercised. The plan said the entry would equal
`hazard_time_varying`'s (draws). The refusal has a stated reason, so the coverage rule is met. The
deviation is not in the implementer's list, though. Add one call with `regimen="a1"` that draws, or
record the deviation.

### 6. Smaller items (nits)

- `test_unequal_level_counts_key_each_node_by_its_own_levels`: the mutation half returns early on
  any `IndexError` or `ValueError`, so an unrelated crash counts as detection. Assert the error's
  origin, or drop the `try`.
- The plan's second current-level witness was "a fit whose slot reads the observed $A_k$ ... at
  least 3 SEs from each regimen's truth". It is not computed for static arms. The contrast's
  -31.3 SE from zero is the proxy, and `observed_slot` covers policy nodes only. That is
  acceptable, but say so on the page.
- `G63.multinode.*` rows land with registration, not as `experimental` rows in (b2) as plan 3.4
  says. This matches (b1)'s practice, whose rows "were added because every declared verdict
  passed". It is an unlisted deviation, and harmless.
- The accepted deviations are acceptable:
  - the retuned coefficients;
  - `NewtonLogistic` in the study only (same model, needed for the `1e-8` exactness gate);
  - `cleared` for `passed`;
  - the unit law's hazard prefix coefficient of 1.2;
  - the promoted heading.

## Review task 1: correctness of the estimator and the refusals

- **EIF and multi-node pass.**
  - `test_the_influence_curve_is_the_efficient_influence_function`: with saturated learners no
    walk moves, and the curve equals the iterated-mean fit's curve and `LAW.eif` within `1e-10` for
    all four regimens and every horizon.
  - `test_the_weight_is_the_iterated_mean_clever_covariate`: $w h^r_k$ equals the iterated-mean
    clever covariate at every node, with the mechanism fitted without level plans.
  - The design test's `test_the_exact_fit_influence_curve_is_the_efficient_one` repeats this on
    the study law.
- **Slots** (`hazard_backward._multinode_slots`).
  - A static or rule node takes one slot at `plan.values[:, k-1]` (`nan` filled with 0), $q = 1$
    and observed key 0. That is right because `plan.values` is evaluated at the observed history,
    and non-followers carry zero loss weight.
  - A policy node takes every level of node $k$, $q =$ `plan.policy_at(k)` (evaluated on the policy
    frame with the observed earlier treatments), keys `arange(L_k)` and `n_keys = L_k`. Its
    observed key is the observed $A_k$ code, and its designs are `outcome_design(..., arm=code)`.
  - No modified treatment policy or tilt reaches the branch.
  - `n_keys` is node $k$'s own level count, so `soft_held_cells` keys a three-level node 2
    correctly.
- **Prediction at the observed earlier treatments** (`fit_hazards(current_levels=True)`,
  `_current_level_designs`).
  - The observed code matrix takes column $k-1$ set to each code, plus the fit design under
    `_OBSERVED_SLOT`.
  - The fit design and the fit rows are unchanged.
  - The level axis is the largest count, with zeros past a node's own count. The guard refuses
    `levels`, slots or pooling beside it.
  - `fold_hazards` passes the flag under cross-fitting.
  - `test_the_slot_hazards_are_the_current_level_predictions` checks this against a hand-built
    design within `1e-12`.
- **At-risk masks.** Unchanged from (b1): the panel uses `at_risk(k)` and the continuation uses
  `at_risk(k+1)`. For a follower of a static arm or rule the observed prefix is the regimen's, so
  they are right.
- **Routing.**
  - `estimator.py` skips the `path_slots` preflight, and keeps `levels = ()`, when
    `later_covariates`.
  - The new `and not is_multinode` on the `level_plans` branch changes only that case.
  - `test_the_estimator_routes_..._past_the_paths` asserts that no path is enumerated and no
    internal level plan reaches the mechanism.
- **Boundary nodes (#677).** A (b2) fit has later covariates, so `_boundary_out_of_reach` returns
  `hazard_later_covariates`, and the fit keeps `constant_node_plugin`. On the unit law with no
  event at node 3 under $A_3 = 1$, the held estimates read `constant_node_plugin`, those without a
  hold read `influence_curve`, and `boundary_cells` raises nothing (`held_status.py`).
- **H2.** The block and `HAZARD_ROADMAP` are removed, with no stale reference in `src/` or
  `docs/`. A multi-node design whose only block is $L_1$ reaches `refuse_multinode_design` and
  (a)'s engine, so H23 and H26 still fire (tested).
- **H23 and H26.** Both are checked only by `refuse_multinode_design`. Their docstrings say they
  belong to the path engine. On (M), `markov_order=0` and declared factors at every node fit, and
  their witnesses and mutations pass.
- **H27.**
  - The message and the alternative are the plan's text verbatim, `api_redirection`, with no
    roadmap.
  - Order: H3, then H28 to H30, then H22 (`_refuse_node_kinds`), then H27 per regimen and node,
    a modified treatment policy before a tilt.
  - A regimen with any tilt node whose factor `divided_treatment_at` does not give is skipped
    whole. That is the same test `_resolve_tilts` applies (`estimator.py:5268`), so H27 never
    recommends a route that refuses the same regimen.
  - The modified treatment policy and the declared tilt are pinned at nodes 1 and 2. The estimated
    tilt at node 2, alone and beside a modified treatment policy at node 3, meets
    `LTMLE_TILT_REFUSAL`.
- **No silent wrong estimand.** Each of these is refused before any learner:
  - a learned regimen (`refuse_learned_regimen_settings`, "survival_model='hazard'");
  - `msm=` (H29);
  - a separable regimen;
  - pooled hazards (its trigger at $k \ge 2$);
  - the per-horizon algorithm (H28);
  - a replay (H31).

  A natural-course node does not exist on a multi-node design, since identity nodes are
  held-design only.
- **Spot mutations** (pytest plugins, not edits).
  - `mut_obs`, the observed key 0 at a policy node: 15 tests fail, the law-as-data witnesses
    included.
  - `mut_static`, the hazard at the observed $A_k$ at a static or rule node $k \ge 2$: at least 20 fail,
    the influence-curve test included.
  - `mut_tilt`, H27 blind to tilts: the two declared-tilt refusal cases fail, as does the
    estimated-tilt case beside a modified treatment policy.

## Review task 2: tests

- **Mutation controls.** Each named control holds its term at zero and passes within `1e-8`. Each
  mutation misses by a margin above `MISSED = 1e-3` (`margins.py`):

  | mutation | miss |
  | --- | --- |
  | held slot, rule and policy | 1.4e-2 |
  | held slot, rule alone | 3.9e-3 |
  | level plan | 1.0e-2 |
  | policy at a counterfactual prefix | 3.1e-3 |

  The one-hot policy control is renamed a no-touch check and says so, as plan 4.4 allows.
- **Sweep kind.** `ltmle_hazard_time_varying_multinode` has `*_READ` and `"refute"`, with the
  truncation row unavailable under H31. All capability-row tests for hazard kinds pass, and
  `test_sweep_coverage` needs no `UNSWEPT` entry.
- **Plot family.** Every plot draws or refuses with its stated reason. See finding 5 for overlap.
- **Shared-test edits.** Each is needed and none games a test.
  - `test_longitudinal_mixed_node`: the level-reader and dispatch registries must list
    `_multinode_slots`, `_current_level_designs` and `fit_hazards`. Each reason names H22, which
    is true: `refuse_multinode_time_varying` runs H22 first.
  - `test_hazard_refusals`: H2's refusal test becomes the fit test the plan asks for. The unused
    `_assert_gap` is removed.
  - `test_plotting_result_matrix` and `_capability_sweep_support`: the plan's coverage entries.

## Review task 3: study design

**Witness recommendation: course (ii), change the law.**

1. Revise the plan's policy at $k \ge 2$ from $0.2 + 0.4[L_k=+1] + 0.2A_{k-1}$ to
   $q_k = 0.05 + 0.3[L_k=+1] + 0.6A_{k-1}$. Keep node 1 and every other coefficient. This lifts
   the policy prefix to 1.14 SE and the policy's held slot to 1.33 SE on `outcome_correct` (2.19
   on `both_correct`). The observed slot rises to 3.50 SE. The policy's level-plan gap falls to
   0.86 SE, still discriminated with probability 1 at spread 1.5. The static arms and the rule do
   not change, so the contrast, the `both_wrong` and baseline-only controls, the held-cell
   allowances and the follower masses do not either. Re-record the policy truths, bounds and
   gaps in the design test.
2. Add one positive arm per regimen: the untargeted backward plug-in of the rule and policy
   contrasts on the `outcome_correct` draws. With a correct hazard and continuation, its limit is
   the truth (0.0 on the exact sample, as `test_the_untargeted_pass_of_the_correct_learners_is_the_truth`
   asserts for the same learners). This is the arm where the rule's slot defects show
   unrepaired: level plan -4.19 SE and held slot +1.49 SE, and on the revised policy the held slot
   +1.95 and the prefix +1.14. It costs 1,200 untargeted fits at 0.14 s, about 170 fit-seconds,
   on the existing draws. Plan 4.4 already uses the untargeted pass as an instrument.
3. Declare the one remaining shortfall, the `continuation_wrong` untargeted gap of 0.80 SE,
   against the 1 SE floor. Back it with its discrimination probability, 1.00 at spreads up to 1.5,
   and the 4.4 witness. Correct the rule reason (finding 1).

Course (i) alone would leave the rule's slots and the policy's prefix detectable by no gated cell
(probability 0), when items 1 and 2 cost almost nothing.

**Other checks.**

| check | result |
| --- | --- |
| seeds 20261902 and 2026190201 | unused elsewhere: a grep of `*.py`, `*.json`, `*.md` and `*.toml` finds them only in the runner. `test_the_seeds_are_distinct` scans every `PILOT_SEED` under `tests/` and the sibling records, and checks the first 50 replicate, property and pilot seeds for collisions. It passes |
| calibration sizing | arm-pooled: the provisional 4,000 is `smallest_replicates(1.0, 8000, 6)` (cell ≥ 0.90, family ≥ 0.95), asserted in the design test. The committed pilot replaces it, as in (b1). The wrong-learner arms stay at a provisional 1,200 until their 800-draw pilots |
| gated and reporting cells fixed before the run | `PROPERTY_CELLS` and `DOUBLE_ROBUST_ARMS` declare the six calibration arms with controls, eleven robustness arms, the necessity pair, the ladder, the power cell, the band and the reporting-only `iterated_mean_difference`. `regenerate.py` declares the red-cell readings. Item 2 above adds two arms, which must be declared before the pilots |
| exactness gate read by code | yes: `EXACT = 1e-8` in `test_the_exact_sample_fit_returns_every_truth` and `test_every_positive_limit_is_the_truth` |
| smoke gate read by code | no (finding 2) |
| one n per record | yes: the primary record holds n = 2,000 for all 21 rows. Each property cell carries its own n, and each ladder rung is its own cell, as in (b1) |
| held cells | `TestTheHeldCells` bounds the expected held fits inside each allowance |

**Cost, reworked from measured single-thread times** (this machine; `SMOKE_GATE` plus extra
timings).

| configuration | seconds per fit |
| --- | --- |
| `both_correct` | 1.27 |
| `outcome_correct` | 0.92 |
| `mechanism_correct` | 2.45 |
| `continuation_wrong` | 1.07 |
| `both_wrong` | 1.42 |
| `crossfit` | 1.57 |
| n = 1,000 | 1.0 |
| n = 8,000 | 2.9 |
| untargeted | 0.14 |

The run then costs:

| cells | fit-seconds |
| --- | --- |
| primary, 2,400 | 3,050 |
| calibration, `multinode` and `crossfit` | 5,080 and 6,280 |
| robustness, five configurations × 1,200 | 8,560 |
| untargeted | 170 |
| ladder, 800 × 5.15 s | 4,120 |
| iterated-mean difference, about 1.7 s each | 1,360 |
| total | about 28,600 |

At (b1)'s ratio of 2.5 core-seconds per fit-second, that is about 20 core-hours.

The pilot costs:

| cells | fit-seconds |
| --- | --- |
| calibration, 8,000 on each label | 22,700 |
| wrong learners, 4 × 800 | 4,700 |
| fits-differ and the influence-curve gap | about 3,000 |
| total | about 30,400 |

That is about 21 core-hours.

The total is about 41 core-hours, 61 with the 1.5× margin. The plan's 42 and 60 stand. The slow
`mechanism_correct` (2.4 s against 1.3 s) adds about 2,500 fit-seconds, and the other cells run
faster than the 1.3 s assumed (`both_correct` 1.27 s, the ladder triple 5.15 s against 6.5 s).
Course (ii) adds about 170 fit-seconds. The plan's cost line should list `mechanism_correct`
separately, at 2.5 s.

## Review task 4: docs

- Accurate against the code:
  - the refusal table (the H2 row removed, H23 and H26 narrowed, H27 added, H28 to H30 widened to
    any design with later covariates, and the order paragraph);
  - the architecture invariant;
  - the new section of `longitudinal-tmle.md` (one nit, finding 4);
  - the test-table rows;
  - the evidence index rows;
  - the (a) and (b1) limitation rows.
- Inaccurate: finding 3 (roadmap) and finding 4 (`survival.md`, the evidence page).
- Reader rules on `survival.md`: the new paragraph leads with what fits and keeps its condition
  ("No registered study... experimental"). It uses no em dashes and no paragraph runs over six
  sentences. "Registered study" is registry vocabulary.
- The prose ledger test passes, and so do the link and roadmap-layout tests.

## Re-check (commits 70ecdd83, fab7c122, 8d025733; plan rev 3.7 a4d61e6)

I ran the targeted tests in the same environment: `test_hazard_time_varying_multinode.py`, the
study design test, and the plot matrix restricted to the new family plus the new overlap test.
231 passed in 37 s. I reran the probe scripts on the new head. `run6.py` reproduces every new
`WITNESS_GAPS` entry exactly:
- untargeted `outcome_correct`: level plan -4.186 (rule) and -0.514 (policy), held slot 1.493
  (rule) and 1.951 (policy);
- targeted: level plan 0.857 and held slot 1.325 (policy), policy prefix 1.143, observed slot
  3.497;
- `both_correct`: held slot 2.193.

Positivity is unchanged: $g \in [0.198, 0.786]$, cumulative mechanism 0.01356, smallest follower
mass 0.072.

- **Finding 1 (must-fix): resolved.**
  - The policy at $k \ge 2$ is $0.05 + 0.3[L_k=+1] + 0.6A_{k-1}$ (`law.POLICY_LATER`, read by
    both the runner and the law).
  - The untargeted rule and policy arms on the `outcome_correct` draws are declared positive
    cells. They are filled from `records.untargeted` and listed in `PROPERTY_CELLS`, so the cell
    test covers them.
  - `test_the_untargeted_positive_limits_are_the_truth` pins their exact limit to the truth.
  - `test_each_component_is_discriminated` and `test_the_declared_shortfall_is_discriminated`
    read discrimination probabilities at spreads up to 1.5. `continuation_wrong` (0.80 SE) is the
    one declared shortfall.
  - The wrong reason for the rule's shortfall is gone from the design test, the properties
    docstring, `regenerate.py` and the evidence page.
- **Finding 2: resolved.**
  - `SMOKE_CELLS` covers every fit kind the run makes: the five configurations, `crossfit`,
    n = 1,000 and 8,000, both untargeted passes and both iterated-mean fits.
  - `COST_SECONDS` has one entry per cell, with `mechanism_correct` at 2.5 s.
  - The study module has a `__main__` entry, and `smoke.json` is committed (cleared; the largest
    ratio is `mechanism_correct` at 2.33/2.5 s).
  - `test_the_committed_smoke_cleared` reads the record and fails if it is missing.
  - Plan rev 3.7 re-declares the cost (+1,600 fit-seconds).
- **Finding 3: resolved.** X70 is back in the roadmap ("(b2) shipped, its study declared"), and
  the delivered row is removed.
- **Finding 4: resolved.**
  - `survival.md` now says "moves people to another treatment level" and confines the tilt case
    to supplied treatment probabilities, so "the default model fits that plan" is true. The
    registry wording is gone.
  - On the evidence page the limitation row says "below their floor".
  - The rule is written $d_k(W, \bar L_k)$.
- **Finding 5: resolved.** `test_a_static_arm_of_a_multinode_hazard_fit_draws_its_overlap` draws
  `overlap(result, regimen="a1")`.
- **Nit, unequal level counts: resolved.** The mutation must raise `IndexError` from
  `held_cells`.

Still open, two nits. Neither blocks the pilot:
- The restored X70 roadmap section keeps the stale sentence "H2 names
  `survival_model="iterated_mean"` ... as the working alternative" (`docs/roadmap.md:856`). H2
  no longer exists, so drop it or reword it at registration.
- `smoke_cleared` defaults a missing `largest_node_score` to 0.0. A hazard run always carries
  the score, so this is harmless today.

**Verdict: ready for pilot.**
